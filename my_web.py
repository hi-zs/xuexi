from flask import Flask, request,render_template  # 从flask模块里导入三个工具,render_template的作用是调用模板index文件
from rag_engine import answer  # 从rag_engine文件中引用 answer函数
import json
app = Flask(__name__)  # 建立一个网站

try:
    with open("chat.json","r",encoding = "utf-8") as f:
        history = json.load(f)  # 这里的json是引用json这个模块的意思,在这个模块里调用load来处理f
except:
    history = []

@app.route("/",methods=['GET','POST'])  # 首页的地址是"/",接收的请求包括GET和POST
def home(): # 首页运行的函数
    error = None    # error 是“错误”，这里用来存网页的错误提示,假如网页报错,那么把错误设置为一个空值

    if request.method == 'POST':    # 如果用户发送的请求方式是POST
        q = request.form.get('q',"").strip()   # 从用户发来的的请求中找到表单的内容,把那个标签为q的内容取出来赋值给这个q
        # 另外如果取不到q,就取一个空值给q,不管结果如何,都去掉内容首尾的空格
        if q =="":
            error = "请输入问题"
        else:
            ai = answer(q)  # 网页最后显示的回答设置为变量ai,内容来自上面的q叫给answer函数计算出的结果
            history.append({"问": q, "答": ai})   # 在存放对话记录的列表里,添加上问和答,问就是q对应的值,答是ai对应的值
            with open("chat.json","w",encoding = "utf-8") as f:
                json.dump(history,f,ensure_ascii=False)
    return render_template("index.html",history=history,error=error)
    # 最后调用一个网页模板文件,将模板文件中的history赋值为当前文件里的history,也就是把这里已有内容的对话列表给模板用
    # 最后加上了error=error,当q有内容的时候,error就会是初始的空值,当q没有内容,error就会被赋值为请输入问题了

if __name__ == "__main__":  # 当我运行这个py文件的时候,运行这个首页
    app.run()

