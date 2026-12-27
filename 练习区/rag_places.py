# 重庆景点知识库 RAG

import requests
import math
import json
import os


# from ai_chat import system_content, messages


# ---------- 函数1：从 .env 读取 API Key ----------
# 提示：和 rag_food.py 里的 load_key 一模一样，传进 name，返回对应的 key
def load_key(name):
    # TODO 你自己写
    with open(".env","r",encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith(name + "="):
                return line.split("=",1)[1]
    return ""

DEEPSEEK_KEY = load_key("DEEPSEEK_API_KEY")
DASHSCOPE_KEY = load_key("DASHSCOPE_API_KEY")


# ---------- 函数2：把文字变成向量 ----------
# 提示：和 rag_food.py 里的 get_embedding 一模一样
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

def cosine_similarity(vec1, vec2):
    dot = 0
    for i in range(len(vec1)):
        dot += vec1[i] * vec2[i]
    s1 = 0
    for v in vec1:
        s1 += v * v
    len1 = math.sqrt(s1)
    s2 = 0
    for v in vec2:
        s2 += v * v
    len2 = math.sqrt(s2)
    return dot / (len1 * len2)

def build_knowledge_base():
    if os.path.exists("vectors.json"):
        with open("vectors.json","r",encoding="utf-8") as f:
            return json.load(f)
    with open("chongqing_places.txt","r",encoding="utf-8") as f:
    #     lines = [line.strip() for line in f if line.strip()]
    # knowledge = []
    # for line in lines:
    #     vec = get_embedding(line)
    #     knowledge.append((line,vec))   #双括号表示,先用括号把内容和向量捆绑在一起,再用括号框住被绑在一起的部分添加进列表
    # #     添加元素进列表的操作,一次只能添加一个元素,如果所以要捆绑成一体
        content = f.read()
    blocks = content.split("\n\n")
    knowledge = []
    for block in blocks:
        block = block.strip("\n")
        if not block:
            continue
        vec = get_embedding(block)
        knowledge.append([block,vec])
    with open("vectors.json","w",encoding="utf-8") as f:
        json.dump(knowledge,f)
    return knowledge

def search(query,knowledge,top_k=3):
    query_vec = get_embedding(query)
    scored = []
    for text,vec in knowledge:
        score = cosine_similarity(query_vec,vec)
        scored.append((score,text))
    scored.sort(reverse=True)
    return scored[:top_k]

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

# 主程序
print("正在把景点知识库向量化,请稍等...")
knowledge = build_knowledge_base()
print("知识库就绪!共",len(knowledge),"条知识\n")

while True:
    question = input("你:")
    if question == "退出":
        print("再见!")
        break
    # 检索相关知识点
    results = search(question,knowledge,top_k=3)
    # 把检索到的原文喂给AI
    context_texts = [text for score,text in results]  #从(分数,原文)里只取"原文"
    # 调用AI生成回答
    answer = ask_ai(question,context_texts)
    print("\nAI 回答:",answer)
