from fastapi import APIRouter

from backend.app.api.routes import chat, collections, documents, retrieval_logs


api_router = APIRouter()
api_router.include_router(collections.router, prefix="/collections", tags=["collections"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(
    retrieval_logs.router,
    prefix="/retrieval-logs",
    tags=["retrieval-logs"],
)
