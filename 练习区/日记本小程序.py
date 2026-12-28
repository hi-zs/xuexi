import json
def keep_diary(time,line):
    new_diary = {"日期:":str(time),"内容:":str(line)}
    return new_diary

def read_diary():
    try:
        with open("日记.json","r",encoding = "utf-8") as f:
            diary = json.load(f)
        return diary
    except:
        return []

time = input("请输入今天的日期: ")
line = input("请输入今天的日记: ")
new_diary = keep_diary(time, line)
# if read_diary() == []:
#     with open("日记.json","w",encoding = "utf-8") as f:
#         json.dump([new_diary],f,ensure_ascii = False)
# else:
#     diary = read_diary()
#     diary.append(new_diary)
#     with open("日记.json", "w", encoding="utf-8") as f:
#         json.dump(diary,f,ensure_ascii = False)
diary = read_diary()
diary.append(new_diary)
with open("日记.json", "w", encoding="utf-8") as f:
    json.dump(diary, f, ensure_ascii = False)
diary = read_diary()
input(diary)


