import chromadb   # 添加这个功能
import requests



def load_key(name):
    with open(".env","r",encoding="utf-8") as f:    # 打开env文件,"r"读取,用 "utf-8"防止乱码
        for line in f :                         #  遍历整个文件内容
            if line.startswith(name + "=") :    # 如果内容是以名字加=的方式开头的
                return line.split("=")[1].strip()   # 返回这个内容,并且先用=号切块,取第二块返回,另外要去掉内容两边的换行符
        return ""                   # 如果没有读取到内容,返回空

DEEPSEEK_KEY = load_key("DEEPSEEK_API_KEY")
DASHSCOPE_KEY = load_key("DASHSCOPE_API_KEY")

def get_embedding(text):
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings"
    headers = {
        "Authorization": "Bearer " + DASHSCOPE_KEY,
        "Content-Type": "application/json",
    }
    data = {"model": "text-embedding-v3", "input": text, "dimensions": 1024}
    response = requests.post(url, json=data, headers=headers)
    result = response.json()
    return result["data"][0]["embedding"]

def ask_ai(question,context_text):
    context = "\n".join(context_text)
    system_content = (
            "你是重庆景点导游，请根据下面提供的资料回答问题，"  
            "资料里没有的内容不要乱编，可以说不知道。\n\n"  
            "[参考资料]\n" + context
    )
    messages = [
        {"role":"system","content":system_content},
        {"role":"user","content":question},
    ]
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": "Bearer " + DEEPSEEK_KEY,
        "Content-Type": "application/json",
    }
    data = {
        "model":"deepseek-chat",
        "messages":messages,
    }
    response = requests.post(url, json=data, headers=headers)
    result = response.json()
    return result["choices"][0]["message"]["content"]

class MyEmbedding:
    def __call__(self,input):
        result = []
        for text in input:
            vec = get_embedding(text)
            result.append(vec)
        return result

    def embed_query(self,input):
        result = []
        for text in input:
            vec = get_embedding(text)
            result.append(vec)
        return result

client = chromadb.Client()  # 创建一个客户端,固定动作
collection = client.create_collection(
    name="test",
    embedding_function=MyEmbedding(),
) # 创建一个向量化的知识库集合
# 具体执行的步骤是,对client使用create_collection这个方法,创建一个名字叫text的集合,来作为知识库
collection.add(                    # 在刚刚创建的知识库中,添加下面的知识,以及按添加的顺序来为每一条编号
    documents=["洪崖洞看夜景","解放碑是地标","磁器口有陈麻花"],
    ids=["1","2","3"]
)
question = input("你: ")
result = collection.query(query_texts = [question],n_results=2)   # query_texts必须是列表,即使只有一句也要用[]包起来
context_texts = result["documents"][0]
answer = ask_ai(question,context_texts)
print("AI:", answer)

