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

def chunk(text, chunk_size, overlap):
    # 作用:把一篇长文切成固定长度、且有重叠的小段(防止一句话被切断)
    step = chunk_size - overlap          # 步长 = 块长 - 重叠量(关键公式)
    result = []                          # 装切好的段
    for start in range(0, len(text), step):   # 起点每次跳"步长"
        paragraph = text[start : start + chunk_size] # 从起点切"块长"个字
        if len(paragraph)>=overlap:# 如果切块大于等于重叠量再添加
            result.append(paragraph)
    return result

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
# ===== 把知识从文件读进来,切分后批量存进向量库 =====
with open("chongqing_places.txt","r",encoding="utf-8") as f:   # 打开21KB的景点长文
    text = f.read()                                             # 读成一大段字符串

chunks = chunk(text, 300, 50)     # 重叠切分:每段300字,重叠50字 → 切成31段

ids = []                           # 准备一个空列表装编号
for i, 段 in enumerate(chunks):    # 一边遍历,一边数"第几个"
    ids.append(str(i))             # 给每段一个字符串编号

collection.add(                    # 内容 + 编号 一起存
    documents=chunks,              # 存切好的31段
    ids=ids,                       # 存对应的31个编号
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

