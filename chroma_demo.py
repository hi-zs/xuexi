from xmlrpc import client

import chromadb
# 第1步：创建客户端（就像打开一个数据库连接）
client = chromadb.Client()
# 第2步：创建或获取一个集合（collection 就是"知识库"）
collection =  client.create_collection(name="chongqing_places")
# 第3步：往集合里加文档（add 会自动把文字变成向量存进去）
collection.add(
    documents=[
        "洪崖洞是重庆著名的夜景打卡地，晚上灯光亮起非常壮观。",
        "解放碑是重庆的地标建筑，位于渝中区中心。",
        "磁器口古镇有很多特色小吃，比如陈麻花。",
    ],
    ids=["1","2","3"],
)
# 第4步：查询（query 会自动把问题向量化，然后找最相似的文档）
results = collection.query(
    query_texts=["重庆哪里夜景好"],
    n_results=2,
)
print(results)