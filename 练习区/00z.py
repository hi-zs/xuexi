import math  # 用数学函数,需要根号
import os.path  # 判断文件是否存在
import json
import os
import requests


# 读取key的函数
def load_key(name):
    with open(".env","r",encoding="utf-8") as f:    # 打开env文件,"r"读取,用 "utf-8"防止乱码
        for line in f :                         #  遍历整个文件内容
            if line.startswith(name + "=") :    # 如果内容是以名字加=的方式开头的
                return line.split("=")[1].strip()   # 返回这个内容,并且先用=号切块,取第二块返回,另外要去掉内容两边的换行符
        return ""                   # 如果没有读取到内容,返回空

DEEPSEEK_KEY = load_key("DEEPSEEK_API_KEY")

DASHSCOPE_KEY = load_key("DASHSCOPE_API_KEY")


# 向量化函数
def get_embedding(s):
    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings"
    headers = {
        "Authorization": "Bearer " + DASHSCOPE_KEY,
        "Content-Type": "application/json",
    }
    data = {
        "model":"text-embedding-v3",
        "input":s,
        "dimensions":1024,
    }
    response = requests.post(url, json=data, headers=headers)#发送请求,目标链接,json内容,请求头
    result = response.json()#收到回复,把回复变成一个字典
    return result["data"][0]["embedding"]#整个API回复的内容是一个字典,字典中data对应的值是一个列表
    # 取列表中的第一个字典(其实也就只有一个),返回这个字典中"embedding"对应的值

# 向量相似度计算函数
def cosine_similarity(vec1, vec2):
    dot = 0
    for i in range(len(vec1)):# range是一个循环从0,1,2,3...到无限,后面的长度计算得出一个数字来限制这个range的次数
        # 所以这里得出的 i 只是一个标记位置的作用,range3次,0,1,2停止,得出第0个元素*第0个元素,第1个*第1个,第二个*第二个
        dot += vec1[i] * vec2[i]

    s1 = 0
    for s in range(len(vec1)):
        s1 += vec1[s] **2
        len1 = math.sqrt(s1)

    s2 = 0
    for s in range(len(vec2)):
        s2 += vec2[s] **2
        len2 = math.sqrt(s2)

    return dot / (len1 * len2)

# 知识库建立并向量化函数
def build_knowledge_base():
    # 1.先看缓存文件在不在,在就直接读取,提前返回
    if os.path.exists("vectors.json"):   # os是一个内置模块,像一个工具箱,箱子里有一个格子里装着跟路径有关的工具
        #这个格子就是path,exists是这个格子中的一个工具,用来判断一个文件是否存在.
        with open("vectors.json","r",encoding="utf-8") as f:# 如果文件存在就会进入这一步,打开
             return json.load(f)
    with open("chongqing_places.txt","r",encoding="utf-8") as f:
        content = f.read() #一次性读全文,得到一大段字符串
        blocks = content.split("\n\n")      # 对全文按空行进行切块
    knowledge = []                          # 一个知识库列表
    for block in blocks:                    # 一块一块的遍历
        block = block.strip()               # 去掉每一块首尾的换行符
        if not block: continue              # 如果没有块(空行)就跳过
        vec = get_embedding(block)          # 用向量化函数,把块当做参数让函数把这个块的内容转换成向量
        knowledge.append([block,vec])       # 在知识库的列表中,添加一个元素(块,对应的向量)
    # 2.存进缓存文件
    with open("vectors.json","w",encoding="utf-8") as f:
        json.dump(knowledge,f)

    return knowledge

# 检索出结果的函数
def search(query,knowledge,top_k=3):
    scored = []  #一个存放相似度和原文的列表
    query_vec = get_embedding(query) # 问题的向量 = 向量函数，用问题做参数生成的向量
    for text,vec in knowledge:      # 在知识库中，遍历每一个原文和对应的向量
        score = cosine_similarity(query_vec,vec)  # 用cosine函数来计算问题的向量和刚刚遍历的知识库的向量的相似度
        scored.append((score,text)) #添加相似度,原文到列表里
        scored.sort(reverse=True)   #按相似度从大到小排序,默认排序是从小到大,所以设立reverse(反过来)为True
        return scored[:top_k]   #返回排名前三的元组,:top_k默认就是前三个

# 将问题发给AI并回收答案的函数
def ask_ai(question,context_texts):
    context = "\n".join(context_texts)      # 这里的context_texts这个参数的位置,在主程序中已经设定好了,参数一定是问题和上下文
    #  所以这里只是通过换行符来连接之前的上下文,合并成一个context方便调用
    system_content = (                      #  给系统的提示词,设定系统身份,强调根据资料回答,[]只代表让AI注意这个标记
            "你是重庆景点导游，请根据下面提供的资料回答问题，"#  给AI的设定尽量有足够的约束力,比如要根据下面的资料回答
            "资料里没有的内容不要乱编，可以说不知道。\n\n"  #  不可以乱编,可以说不知道
            "[参考资料]\n" + context
    )
    messages = [                            #  这个messages列表指的是用户和AI之间的对话,所以需要分清哪些是谁说的
        #  role是角色,也就是分别写出哪个角色说了什么
        {"role":"system","content":system_content},
        {"role":"user","content":question},
        ]
    url = "https://api.deepseek.com/chat/completions"   # DeepSeek的AI对话连接
    headers = {                                         # 请求头
        "Authorization": "Bearer " + DEEPSEEK_KEY,     # 递交申请:钥匙以及deepseek的钥匙码
        "Content-Type":"application/json"               # 内容形式依旧是json
    }
    data = {                                    # 内容,应用的模型是deepseek
        "model":"deepseek-chat",
        "messages":messages,                    # 这里AI对话用固定用messages来表示,和向量用input一样
    }
    response = requests.post(url, json=data, headers=headers)   #正式发送
    result = response.json()                            # 收到一个AI回复的字典
    return result["choices"][0]["message"]["content"]   # 找到字典中choices列表的第一个元素,在此元素中找到message列表
#  返回列表中的content对应的内容

#----------主程序-----------
print("正在向量化知识库...")
knowledge = build_knowledge_base()  # 向量知识库的函数
print(f"向量完成,共计",len(knowledge),"条!")
while True:                         # 无限循环
    question = input("你:")          # 用户输入内容
    if question == "退出":            # 如果输入退出
        break                       # 程序结束
    results = search(question,knowledge) # 将用户输入的问题向量化之后,放在知识库中检索相似度
    context_texts = [text for score,text in results]  # 检索完成后的结果是元组(向量,原文)
    # 这里的意思是遍历结果中的所有元组,取text = context_texts
    answer = ask_ai(question,context_texts) # 将以上内容喂给AI之后,拿到AI返回的答案
    print("AI:",answer)         # 打印AI的回答



