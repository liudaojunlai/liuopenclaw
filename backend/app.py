import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from utils.skills_loader import write_skills_snapshot
from routers import chat, files, sessions, knowledge

app = FastAPI(title="Mini-OpenClaw", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(files.router)
app.include_router(sessions.router)
app.include_router(knowledge.router)


@app.on_event("startup")
async def startup():
    write_skills_snapshot()


@app.get("/api/health")
async def health():
    return {"status": "ok", "model": settings.llm_model}


if __name__ == "__main__":
    uvicorn.run("app:app", host=settings.api_host, port=settings.api_port, reload=True)
