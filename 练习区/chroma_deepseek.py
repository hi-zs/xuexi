import chromadb
import requests


def load_key(name):
    # TODO 你自己写
    with open(".env","r",encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith(name + "="):
                return line.split("=",1)[1]
    return ""

DASHSCOPE_KEY = load_key("DASHSCOPE_API_KEY")
DEEPSEEK_KEY = load_key("DEEPSEEK_API_KEY")

def get_embedding(text):
    # TODO 你自己写
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings"
    headers = {
        "Authorization": "Bearer " + DASHSCOPE_KEY,
        "Content-Type": "application/json",
    }
    data = {
        "model": "text-embedding-v3",
        "input": text,
        "dimensions": 1024,
    }
    response = requests.post(url, json=data, headers=headers)
    result = response.json()
    return result["data"][0]["embedding"]

class MyEmbedding:
    # 核心逻辑放这里（add 和 query 都会用到）
    def _embed(self, input):
        result = []
        for text in input:
            vec = get_embedding(text)
            result.append(vec)
        return result

    # Chroma 创建 collection 时要检查这个方法
    def __call__(self, input):
        return self._embed(input)

    # Chroma query 时要调用这个方法
    def embed_query(self, input):
        return self._embed(input)


client = chromadb.Client()
collection = client.create_collection(
    name="chongqing_places",
    embedding_function=MyEmbedding(),   # 关键！把向量化交给你的函数
)

collection.add(
    documents=["洪崖洞看夜景", "解放碑是地标", "磁器口有陈麻花"],
    ids=["1", "2", "3"],
)

result = collection.query(
    query_texts=["重庆哪里看夜景好"],
    n_results=2,
)
# ---------- 接 DeepSeek 生成回答 ----------
context_texts = result["documents"][0]

def ask_ai(qusetion,context_texts):
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": "Bearer " + DEEPSEEK_KEY,
        "Content-Type": "application/json",
    }

    # 把检索到的几条知识,拼成一大段文字
    context = "\n".join(context_texts)
    system_content =(
        "你是重庆景点导游.请根据下面提供的资料回答问题,"
        "资料里没有的内容不要乱编,可以说不知道.\n\n"
        "[参考资料]\n" + context
    )

    messages = [
        {"role":"system","content":system_content},
        {"role":"user","content":qusetion},
    ]

    data = {
        "model": "deepseek-chat",
        "messages": messages,
    }
    response = requests.post(url, json=data, headers=headers)
    result = response.json()
    return result["choices"][0]["message"]["content"]

question = "重庆哪里看夜景好"
answer = ask_ai(question, context_texts)
print("\nAI 回答:", answer)