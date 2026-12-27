
# with open("chongqing_places.txt", "r",encoding="utf-8") as f:
#     text = f.read()
# def chunk(text,chunk_size,overlap):
#     n = chunk_size - overlap
#     result = []
#     for start in range(0, len(text), n):
#         paragraph = text[start:start + chunk_size]
#         result.append(paragraph)
#     return result
# chunks=chunk(text,300,50)
# print(f"总共切了{len(chunks)}段")
# print("第一段:",chunks[0])
# print("第二段",chunks[1])
# text = "重庆是一个美丽的山城"
# print(text[0:2])
# print(text[-2:])
# print(text[5:8])

# for i in range(0,21,5):
#     print(i)
def chunk(text,chunk_size,overlap):
    step = chunk_size - overlap
    paragraph = []
    for line in range(0,len(text),step):
        piece = (text[line:line+chunk_size])
        if len(piece) >= overlap:
            paragraph.append(piece)
    return paragraph

text = "0123456789"
chunks = chunk(text,5,2)
print(chunks)
