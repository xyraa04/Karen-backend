from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.ai.ollama_client import OllamaClient
from app.api.routes import health, chat_route
from app.db.database import init_db, close_db
from app.api.routes import conversation_route
from app.api.routes import message_route

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    ollama_client = OllamaClient()

    app.state.ollama_client = ollama_client

    yield

    await ollama_client.close()
    await close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="KAREN Personal AI Assistant Backend",
    lifespan=lifespan
)


app.include_router(health.router)
app.include_router(chat_route.router)
app.include_router(conversation_route.router)
app.include_router(message_route.router)

@app.get("/")
async def root():
    return {
        "message": "KAREN backend is running"
    }