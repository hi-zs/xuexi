# 第一个 AI 程序：调用 DeepSeek 大模型对话（带记忆 + 长期记忆版）
import requests

# 1. 从 .env 文件读取 API Key
def load_api_key():
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("DEEPSEEK_API_KEY="):
                return line.split("=", 1)[1]
    return ""

# 读长期记忆（程序启动时调用）
def load_memory():
    try:
        with open("memory.txt", "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""

# 写长期记忆（记住新东西时调用）
def save_memory(content):
    with open("memory.txt", "w", encoding="utf-8") as f:
        f.write(content)

api_key = load_api_key()

# 2. DeepSeek 的接口地址（固定）
url = "https://api.deepseek.com/chat/completions"

# 3. 请求头（固定不变，定义一次即可）
headers = {
    "Authorization": "Bearer " + api_key,
    "Content-Type": "application/json",
}

# 4. 启动时读取长期记忆，拼进 system 人设里
memory = load_memory()
if memory:
    system_content = "你是一个幽默的重庆导游，回答要热情有趣。另外你记得：" + memory
else:
    system_content = "你是一个幽默的重庆导游，回答要热情有趣"

# 用来记住历史对话的列表
messages = [
    {"role": "system", "content": system_content},
]
# exclude = ["什么","啥"]

# 5. 循环对话，直到用户输入"退出"
while True:
    # 获取用户输入
    question = input("\n你：")
    if question == "退出":
        print("再见！")
        break

    # 如果用户以"我叫"开头，就把这句话存进长期记忆
    if question.startswith("我叫") and "什么" not in question and "啥" not in question:
        save_memory(question)
        print("（已记住：", question, "）")

    # 把用户这句话，记进历史
    messages.append({"role": "user", "content": question})

    # 打包请求：把整个历史 messages 发过去
    data = {
        "model": "deepseek-chat",
        "messages": messages,
    }

    # 发送请求
    response = requests.post(url, json=data, headers=headers)

    # 解析并打印回答
    result = response.json()
    answer = result["choices"][0]["message"]["content"]
    print("AI 回答：", answer)

    # 把 AI 的回答，也记进历史
    messages.append({"role": "assistant", "content": answer})
