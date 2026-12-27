import json

history = [
    {"问": "李子坝在哪里", "答": "在渝中区，轻轨穿楼。"},
    {"问": "重庆火锅辣吗", "答": "偏辣，可点鸳鸯锅。"},
]

with open("chat.json",'w',encoding='utf-8') as f:
    json.dump(history,f,ensure_ascii=False)

with open("chat.json",'r',encoding='utf-8') as f:
    data = json.load(f)

print(data)