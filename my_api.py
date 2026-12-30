from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware
from rag_engine import answer
import json
import uuid

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="xunxue-ai-secret-2026")


class AskRequest(BaseModel):
    question: str


@app.post("/ask")
def ask(req: AskRequest, request: Request):
    # 1) 发号牌：第一次来的浏览器，给一个唯一 id 存进 session
    if request.session.get("id") is None:
        request.session["id"] = str(uuid.uuid4())
    user_id = request.session["id"]

    # 2) 读这个号牌对应的历史
    filename = f"chat_{user_id}.json"
    try:
        with open(filename, "r", encoding="utf-8") as f:
            history = json.load(f)
    except Exception:
        history = []

    # 3) 处理问题
    question = req.question.strip()
    if question == "":
        raise HTTPException(status_code=400, detail="问题不能为空")

    try:
        html = answer(question, history)      # 这次带上历史，多轮记忆生效
    except Exception:
        raise HTTPException(status_code=503, detail="服务暂时不可用，请稍后再试")

    # 4) 写回历史
    history.append({"问": question, "答": html})
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False)

    return {"answer": html}
