# # 写一个程序，定义一个变量存你的年龄，再定义一个变量存你的名字，然后用 f-string 打印一句：我叫XX，今年XX岁
# name = "山寻"
# age = 25
# # f' 打印的时候可以不需要用逗号来隔开变量和字符串,字符串可以直接打,变量用{}框起来就可以.
# print(f"我的名字叫{name},今年{age}岁")
import math
import numbers

# from rag_food import results

#======================================================================#

# #写一个 if/elif/else，判断一个分数 score：90 以上打印"优秀"，60-89 打印"及格"，60 以下打印"不及格"。
# score = 55
# if score >= 90:
#     print("优秀!")
# elif 60<= score <= 89 :
#     print("及格")
# else:
#     print("不及格")

#======================================================================#

# # 用 for 循环，打印 1 到 10 里所有的偶数（提示：用 % 判断）。
# for v in range(1, 11):
#     if v % 2 == 0:
#         print(v)

#======================================================================#

# # 写一个函数 add(a, b)，返回两个数的和，然后调用它打印 add(3, 5) 的结果。
# def add(a, b):
#     return a + b
# print(add(3,5))

#======================================================================#

# #定义一个列表 [3, 1, 4, 1, 5]，用 for 循环求它们的总和（不要用内置 sum，自己写循环累加）。
# number = [3,1,4,1,5]
# score = 0
# for v in number:
#     score += v
# print(score)

#======================================================================#

# #用 with open 写一个文件 test.txt，内容是 "重庆火锅真好吃"，然后用 with open 读出来打印。（注意 encoding）
# with open("test.txt", "w", encoding="utf-8") as f:
#     f.write("重庆火锅真好吃!!!")
#
# with open("test.txt", "r", encoding="utf-8") as f:
#     content = f.readlines()
# print(content)

#======================================================================#

# # 定义一个字典 student = {"name": "山寻", "age": 18, "city": "重庆"}，用 for 循环遍历，打印出每一对"键: 值"。
# student = {"name": "山寻", "age": 18, "city": "重庆"}
# for key,value in student.items():
#     print(f"{key}:{value}")

#======================================================================#

# # 写一个 try/except，尝试把字符串 "abc" 转成整数（int("abc")），如果报错就打印 "转换失败，这不是数字"。
# try :
#     # 尝试做可能出错的事
#     int ("abc")
# except:
#     # 如果上面出错了,就执行这里
#     print("转换失败,这不是数字")

#======================================================================#

# # 默写 get_embedding 里"取向量"那一行（从 result 里取出 embedding）。
# return result["data"][0]["embedding"]

#======================================================================#

# # 默写完整的 cosine_similarity 函数（从 def 到 return）。
# def cosine_similarity(vec1,vec2):
#     dot = 0
#     for i in range(len(vec1)):
#         dot += vec1[i]*vec2[i]
#     s1 = 0
#     for v in vec1:
#         s1 += v * v
#     len1 = math.sqrt(s1)
#
#     s2 = 0
#     for v in vec2:
#         s2 += v * v
#     len2 = math.sqrt(s2)
#     return dot/(len1*len2)
# print(cosine_similarity((4,5,6,7,8,5), (5,6,8,7,9,1)))

#======================================================================#

# 默写 search 里"排序 + 取前3"那两行

# 切片函数,按步长,重叠量来切
# def split_by_size(text, chunk_size=300, overlap=50):
#     chunks = []
#     step = chunk_size - overlap
#     start = 0
#     while start < len(text):
#         end = start + chunk_size
#         chunks.append(text[start:end])
#         start += step
#     return chunks
#
# # 测试：造一段 1000 字的文字（用"啊"字重复）
# test_text = "重庆火锅真好吃" * 150   # 7个字 × 150 = 1050字
#
# chunks = split_by_size(test_text)
# print("一共切了", len(chunks), "块")
# for i, c in enumerate(chunks):
#     print(f"第{i+1}块：长度{len(c)}字，开头：{c[:10]}...")

# def chunk(text, chunk_size, overlap):
#     step = chunk_size - overlap
#     paragraph = []
#     for i in range(0, len(text), step):
#         piece = text[i:i + chunk_size]
#         if len(piece)>=overlap:
#             paragraph.append(piece)
#     return paragraph
#
# text = "ABCDEFGHIJ"
# chunks = chunk(text,5,2)
# print(chunks)
