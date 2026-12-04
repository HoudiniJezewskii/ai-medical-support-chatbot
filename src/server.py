"""The web server.

Run it with:  uvicorn src.server:app --port 8000

Folder layout it expects relative to the repo root:
    webui/index.html, webui/style.css, webui/app.js
"""

import time
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Find webui/ from this files location so it works from any working directory
WEB_DIR = Path(__file__).resolve().parent.parent / "webui"

app = FastAPI(title="Medical Support Chatbot")


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


# style.css and app.js are reachable at /static/style.css, /static/app.js
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

class ChatRequest(BaseModel):
    message: str
    history: list = []
 
 
@app.post("/chat")
def chat(request: ChatRequest):
    time.sleep(1)  # pretend to think
    return {"answer": f"(placeholder reply) You said: {request.message}"}