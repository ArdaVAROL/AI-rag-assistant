from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.api_router import api_router
from backend.app.core.config import settings


app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
    description="Starter scaffold for a retrieval-augmented knowledge assistant.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"message": f"{settings.project_name} is running."}


@app.get("/health", tags=["meta"])
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(api_router, prefix=settings.api_v1_prefix)
