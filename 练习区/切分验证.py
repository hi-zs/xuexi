

with open("chongqing_places.txt","r",encoding="utf-8") as f:
    text = f.read()
def chunk(text,kl,cd):
    bl = kl - cd
    result = []
    for start in range(0,len(text),bl):
        paragraph = text[start:start+kl]
        result.append(paragraph)
    return result

chunks = chunk(text,300,50)
print(f"总共分了{len(chunks)}段")
print("第一段是:",chunks[0])
print("第五段是:",chunks[4])