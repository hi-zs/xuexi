from flask import Flask, request, render_template, session  # 从flask模块里导入工具,render_template是调用模板,session是用来给每个浏览器发"号牌"区分不同用户
from rag_engine import answer  # 从rag_engine文件中引用 answer函数
import json  # 导入json模块,用来把聊天记录存成文件再读回来
import uuid  # 导入uuid模块,用来生成每个用户独一无二的"号牌"
app = Flask(__name__)  # 建立一个网站
app.secret_key = "xunxue-ai-secret-2026"  # 设置session的"钥匙",用来给号牌加密防伪造,值自己随便设,不能泄露

@app.route("/",methods=['GET','POST'])  # 首页的地址是"/",接收的请求包括GET和POST
def home(): # 首页运行的函数
    # 第一段：发号牌，每个浏览器一个独立的号牌
    if session.get("id") is None:            # 如果这个浏览器还没有号牌(是None)
        session["id"] = str(uuid.uuid4())    # 就生成一个随机唯一的号牌,存进session
    user_id = session["id"]                  # 取出当前浏览器的号牌,存到变量user_id

    # 第二段：根据号牌拼出"这个人自己的文件名",再读他的历史
    filename = f"chat_{user_id}.json"        # f-string:把user_id的值填进文件名,每个人一个文件
    try:
        with open(filename, "r", encoding="utf-8") as f:  # 打开这个人的文件读取
            history = json.load(f)           # 读出他的历史记录
    except:
        history = []                         # 文件不存在(第一次来)就空列表

    error = None    # error 是"错误",这里用来存网页的错误提示,先设为空

    if request.method == 'POST':    # 如果用户发送的请求方式是POST
        q = request.form.get('q',"").strip()   # 从用户发来的请求中找到表单内容,取出标签为q的内容,去首尾空格
        if q =="":
            error = "请输入问题"
        else:
            ai = answer(q,history)  # 回答设为变量ai,来自把q交给answer函数计算出的结果
            history.append({"问": q, "答": ai})   # 在列表里添加这一问一答
            with open(filename, "w", encoding="utf-8") as f:  # 写回"这个人自己的文件"
                json.dump(history, f, ensure_ascii=False)
    return render_template("index.html", history=history, error=error)
    # 最后调用网页模板,把history和error传过去给模板渲染

if __name__ == "__main__":  # 当我运行这个py文件的时候,运行这个首页
    app.run()

