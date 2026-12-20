import requests
import json
import chromadb



def load_key(name):
    with open(".env","r",encoding="utf-8") as f:
        for line in f:
            if line.startswith( name + "="):
                return line.split("=",1)[1].strip()
        return ""

DEEPSEEK_API_KEY = load_key("DEEPSEEK_API_KEY")
DASHSCOPE_API_KEY = load_key("DASHSCOPE_API_KEY")

def get_embedding(text):
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings"
    headers = {
        "Authorization": "Bearer " + DASHSCOPE_API_KEY,
        "Content-Type": "application/json",
    }
    data = {
        "model":"text-embedding-v3",
        "input":text,
        "dimensions":1024
    }
    response = requests.post(url, headers=headers, data=json.dumps(data))
    result = json.loads(response.text)
    return result["data"][0]["embedding"]

def ask_ai(question,context_text):
    context = "\n".join(context_text)
    system_content = (
        "你是重庆景点导游,请根据下面提供的资料回答问题,"
        "资料里没有的内容不要乱编,你可以说不知道\n\n"
        "[参考资料]\n"+context
    )
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": "Bearer " + DEEPSEEK_API_KEY,
        "Content-Type": "application/json",
    }
    message = [
        {"role":"system","content":system_content},
        {"role":"user","content":question},
    ]
    data = {
        "model":"deepseek-chat",
        "messages":message,
    }
    response = requests.post(url, headers=headers, json=data)
    result = json.loads(response.text)
    return result["choices"][0]["message"]["content"]


class MyEmbedding:
    def name(self):
        return "my_embedding"   # 告诉Chroma这个翻译官叫什么名字(持久化保存时需要)

    def __call__(self, input):
        result = []
        for text in input:
            vec = get_embedding(text)
            result.append(vec)
        return result

    def embed_query(self, input):
        result = []
        for text in input:
            vec = get_embedding(text)
            result.append(vec)
        return result

client = chromadb.PersistentClient(path="我的知识库")   # 用硬盘版,数据存进"我的知识库"文件夹,不会丢
collection = client.get_or_create_collection(            # 有就拿,没有才建
    name="text",
    embedding_function=MyEmbedding()
)
# collection.add(                                          # 只在第一次运行时真正"存"进去
#     documents=["洪崖洞看夜景","解放碑是地标","磁器口有陈麻花"],
#     ids=["1","2","3"],
# )
with open("重庆景点.txt","r",encoding="utf-8") as f:   # 打开存了资料的文件,并阅读
    content = f.read()        # 阅读一遍这个文件的内容
    content = content.split("\n")   #  按换行符来切块资料中的内容
content = [line for line in content if line]   # 过滤掉空行(文件末尾的换行符会产生一个空字符串,空字符串发给阿里云会报错)
ids = []          #  建一个用来记录id的空列表
for i,line in enumerate(content):    #  一边遍历切块后的资料,一边报出这是第几个,赋值给变量i
    ids.append(str(i))  # 依次将i添加进记录ID的列表中,注意
collection.add(         # 向资料库添加内容
    documents=content,  # 添加切块后的资料
    ids = ids,          # 对应的编号
)
#========主程序===========
while True:
    question = input("你:")
    if question == "退出":
        break
    result = collection.query(
        query_texts=[question],
        n_results=2
    )
    context_text = result["documents"][0]
    answer = ask_ai(question,context_text)
    print("AI:", answer)

