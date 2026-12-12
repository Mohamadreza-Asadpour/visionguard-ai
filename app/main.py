
from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="AI-powered intelligent video surveillance system",
    version=settings.app_version,
    debug=settings.debug
)

app.include_router(router)


@app.get("/", tags=["System"])
def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "status": "running",
        "version": settings.app_version
    }
