# RAG 实战：重庆美食知识库问答机器人
# 流程：知识库 -> 向量化 -> 检索 -> 拼进提示词 -> AI 回答

import requests
import math

# ============ 1. 从 .env 读取两个 API Key ============
def load_key(name):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith(name + "="):
                return line.split("=", 1)[1]
    return ""

DEEPSEEK_KEY = load_key("DEEPSEEK_API_KEY")
DASHSCOPE_KEY = load_key("DASHSCOPE_API_KEY")


# ============ 2. 把一段文字变成向量（embedding） ============
def get_embedding(text):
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
    # 向量藏在 result["data"][0]["embedding"] 里
    return result["data"][0]["embedding"]


# ============ 3. 计算两个向量的余弦相似度 ============
def cosine_similarity(vec1, vec2):
    # 分子：两个向量对应位置相乘再求和（点积）
    dot = 0
    for i in range(len(vec1)):
        dot += vec1[i] * vec2[i]
    # 分母：两个向量的长度相乘
    len1 = math.sqrt(sum(v * v for v in vec1))
    len2 = math.sqrt(sum(v * v for v in vec2))
    return dot / (len1 * len2)


# ============ 4. 读取知识库，每条都向量化存起来 ============
def build_knowledge_base():
    with open("chongqing_food.txt", "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    knowledge = []  # 存 [(原文, 向量), ...]
    for line in lines:
        vec = get_embedding(line)
        knowledge.append((line, vec))
    return knowledge


# ============ 5. 检索：找出最相关的几条知识 ============
def search(query, knowledge, top_k=3):
    query_vec = get_embedding(query)
    # 算每条知识与问题的相似度
    scored = []
    for text, vec in knowledge:
        score = cosine_similarity(query_vec, vec)
        scored.append((score, text))
    # 按相似度从高到低排序
    scored.sort(reverse=True)
    # 取前 top_k 条
    return scored[:top_k]


# ============ 6. 调用 DeepSeek 回答（带上检索到的资料） ============
def ask_ai(question, context_texts):
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": "Bearer " + DEEPSEEK_KEY,
        "Content-Type": "application/json",
    }
    # 把检索到的资料拼成一段，塞进 system 提示词
    context = "\n".join(context_texts)
    system_content = (
        "你是重庆美食专家。请只根据下面提供的资料回答问题，"
        "资料里没有的内容不要乱编，可以说不知道。\n\n"
        "【参考资料】\n" + context
    )
    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": question},
    ]
    data = {
        "model": "deepseek-chat",
        "messages": messages,
    }
    response = requests.post(url, json=data, headers=headers)
    result = response.json()
    return result["choices"][0]["message"]["content"]


# ============ 主程序 ============
print("正在把知识库向量化，请稍等...")
knowledge = build_knowledge_base()
print("知识库已就绪！共", len(knowledge), "条知识\n")

while True:
    question = input("你：")
    if question == "退出":
        print("再见！")
        break

    # 检索相关知识点
    results = search(question, knowledge, top_k=3)

    print("\n（检索到以下资料）")
    for score, text in results:
        print("  [%.3f] %s" % (score, text[:30] + "..."))

    # 把检索到的原文喂给 AI
    context_texts = [text for score, text in results]
    answer = ask_ai(question, context_texts)

    print("\nAI 回答：", answer)
