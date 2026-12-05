"""The web server.

Run it with:  uvicorn src.server:app --port 8000

Folder layout it expects relative to the repo root:
    webui/index.html, webui/style.css, webui/app.js
"""

import threading
from contextlib import asynccontextmanager
from pathlib import Path
 
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
 
from src.chatbot import answer_question
from src.llm import load_model
from src.prompts import text_message
from src.rag import build_retriever

# Find webui/ from this files location so it works from any working directory
WEB_DIR = Path(__file__).resolve().parent.parent / "webui"

bot = {}
 
# queue any generation queries
generation_lock = threading.Lock()

@asynccontextmanager
async def lifespan(app):
    print("Loading model...")
    bot["model"], bot["processor"] = load_model()
    print("Building retriever...")
    bot["retriever"] = build_retriever()
    print("Bot is ready.")
    yield

app = FastAPI(title="Medical Support Chatbot", lifespan=lifespan)


class Turn(BaseModel):
    role: str
    text: str = Field(max_length=2000)
 
 
class ChatRequest(BaseModel):
    message: str = Field(max_length=1000)
    history: list[Turn] = Field(default_factory=list, max_length=20)


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}
 
 
@app.post("/chat")
def chat(request: ChatRequest):
    # Conversation history is stored in the browswer
    # user could modify history to mess with the bot but that is fine for demo
    history = [
        text_message(turn.role, turn.text)
        for turn in request.history
        if turn.role in ("user", "assistant")
    ]
 
    with generation_lock:
        result = answer_question(
            request.message,
            bot["model"],
            bot["processor"],
            bot["retriever"],
            history,
        )
 
    # One entry per unique url (the page does not show these yet).
    sources = {s["url"]: s["title"] for s in result["sources"]}
 
    return {
        "answer": result["answer"],
        "sources": [{"title": t, "url": u} for u, t in sources.items()],
    }
 
 
# style.css and app.js are reachable at /static/style.css, /static/app.js
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")