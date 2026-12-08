import asyncio
import logging
from fastapi import FastAPI, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.core.auth import verify_user
from app.api.v1 import assistant, rag, history, leads, queue, analytics, admin, payment, trending, threads_extra, chat, agent
from app.workers.replies import reply_worker_loop
from app.services.agent_runner import agent_worker_loop

logging.basicConfig(level=logging.WARNING, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", force=True)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

app = FastAPI(title="Ixiera Threads AI Engine", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

user_auth = [Depends(verify_user)]

app.include_router(rag.router, prefix="/api/v1/rag", tags=["RAG"], dependencies=user_auth)
app.include_router(history.router, prefix="/api/v1/history", tags=["History Importer"], dependencies=user_auth)
app.include_router(leads.router, prefix="/api/v1/leads", tags=["Lead Detector"], dependencies=user_auth)
app.include_router(queue.router, prefix="/api/v1/queue", tags=["Queue Manager"], dependencies=user_auth)
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"], dependencies=user_auth)
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(payment.router, prefix="/api/v1/payment", tags=["Payment"])
app.include_router(trending.router, prefix="/api/v1/trending", tags=["Trending & Outreach"], dependencies=user_auth)
app.include_router(threads_extra.router, prefix="/api/v1/threads-extra", tags=["Threads Location & Mentions"], dependencies=user_auth)
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Support Chat"])
app.include_router(agent.router, prefix="/api/v1/agent", tags=["AI Agent & Bulk"])
app.include_router(assistant.router, prefix="/api/v1/assistant", tags=["Web AI Assistant"], dependencies=user_auth)


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(reply_worker_loop())
    asyncio.create_task(agent_worker_loop())


@app.api_route("/", methods=["GET", "HEAD"])
def root():
    return {"status": "ok", "service": "Ixiera Threads AI Engine"}
