
from fastapi import FastAPI

from app.core.config import settings
from app.api.routes import health


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="KAREN Personal AI Assistant Backend"
)


app.include_router(health.router)


@app.get("/")
async def root():

    return {
        "message": "KAREN backend is running"
    }
