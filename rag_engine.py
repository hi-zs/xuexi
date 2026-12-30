import requests
import json
import chromadb
import markdown



def load_key(name):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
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
        "model": "text-embedding-v3",
        "input": text,
        "dimensions": 1024,
    }
    response = requests.post(url, headers=headers, data=json.dumps(data))
    result = json.loads(response.text)
    return result["data"][0]["embedding"]

def ask_ai(question, context_text,history):
    context = "\n".join(context_text)
    system_content = (
        "你是重庆景点导游,请根据下面提供的资料回答问题,"
        "资料里没有的内容不要乱编,你可以说不知道\n\n"
        "[参考资料]\n" + context
    )
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": "Bearer " + DEEPSEEK_API_KEY,
        "Content-Type": "application/json",
    }
    message = [
        {"role": "system", "content": system_content},
    ]
    recent = history[-4:]
    for item in recent:
        message.append({"role": "user", "content": item["问"]})
        message.append({"role": "assistant", "content": item["答"]})
    message.append({"role": "user", "content": question})
    data = {
        "model": "deepseek-chat",
        "messages": message,
    }
    response = requests.post(url, headers=headers, json=data)
    result = json.loads(response.text)
    return result["choices"][0]["message"]["content"]

class MyEmbedding:
    def name(self):
        return "my_embedding"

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

def chunk(text,chunk_size,overlap):
    step = chunk_size - overlap
    paragraph = []
    for line in range(0,len(text),step):
        piece = (text[line:line+chunk_size])
        if len(piece) >= overlap:
            paragraph.append(piece)
    return paragraph

def answer(question,history):
    result = collection.query(     # 拿问题去向量库里查
        query_texts=[question],
        n_results=2                # 取最相关的2段资料
    )
    context_text = result["documents"][0]   # 取出那2段资料
    answer_text = ask_ai(question, context_text,history)  # 资料+问题 → 问AI
    html = markdown.markdown(answer_text)
    return html            # 返回答案


# 顶层（谁 import 都执行，所以谁都能拿到 collection）
client = chromadb.PersistentClient(path="我的知识库")
collection = client.get_or_create_collection(
    name="text",
    embedding_function=MyEmbedding()
)

if __name__ == "__main__":   # 当程序时我自己打开运行时,运行下面的内容
    if collection.count() == 0:            # 如果资料库的内容是空的
        with open("chongqing_places.txt", "r", encoding="utf-8") as f:   # 打开本地的资料文件
            text = f.read()    #  将阅读出的内容赋值给text
        chunks = chunk(text,300,50)   #  执行切块函数,块长300步长50
        ids = []   #  给id一个存放的列表
        for i, 段 in enumerate(chunks):   # 遍历一遍chunks,告诉我这是第几段,内容是什么
            ids.append(str(i))   #  给将取出来的"第几段"转换成字符串放进id列表作为编号备用
        collection.add(documents=chunks,ids=ids)  # 往知识库里添加段落和id
        print("建库完成,共",len(chunks),"段")
    else:
        print("库里已有",collection.count(),"条数据,跳过建库")   #  如果上面的if不成立,库里有内容,就跳过建库