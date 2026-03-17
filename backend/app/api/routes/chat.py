import json

from openai import OpenAIError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends, HTTPException, Response, status

from backend.app.crud import chat_thread as chat_thread_crud
from backend.app.crud import retrieval_log as retrieval_log_crud
from backend.app.db.session import get_db
from backend.app.schemas.chat_thread import (
    ChatThreadCreate,
    ChatThreadRead,
    ChatThreadUpdate,
    MessageCreate,
    MessageRead,
)
from backend.app.schemas.retrieval_log import RetrievalLogCreate
from backend.app.services.answer_service import AnswerService
from backend.app.services.retrieval_service import RetrievalService


router = APIRouter()
retrieval_service = RetrievalService()
answer_service = AnswerService()


@router.get("/threads", response_model=list[ChatThreadRead])
def list_threads(db: Session = Depends(get_db)) -> list[ChatThreadRead]:
    return chat_thread_crud.list_all(db)


@router.post("/threads", response_model=ChatThreadRead, status_code=status.HTTP_201_CREATED)
def create_thread(
    payload: ChatThreadCreate,
    db: Session = Depends(get_db),
) -> ChatThreadRead:
    return chat_thread_crud.create(db, payload)


@router.get("/threads/{thread_id}", response_model=ChatThreadRead)
def get_thread(thread_id: int, db: Session = Depends(get_db)) -> ChatThreadRead:
    item = chat_thread_crud.get_by_id(db, thread_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat thread not found.")
    return item


@router.put("/threads/{thread_id}", response_model=ChatThreadRead)
def update_thread(
    thread_id: int,
    payload: ChatThreadUpdate,
    db: Session = Depends(get_db),
) -> ChatThreadRead:
    item = chat_thread_crud.get_by_id(db, thread_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat thread not found.")
    return chat_thread_crud.update(db, item, payload)


@router.delete("/threads/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_thread(thread_id: int, db: Session = Depends(get_db)) -> Response:
    item = chat_thread_crud.get_by_id(db, thread_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat thread not found.")
    chat_thread_crud.delete(db, item)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/threads/{thread_id}/messages",
    response_model=MessageRead,
    status_code=status.HTTP_201_CREATED,
)
def create_message(
    thread_id: int,
    payload: MessageCreate,
    db: Session = Depends(get_db),
) -> MessageRead:
    thread = chat_thread_crud.get_by_id(db, thread_id)
    if thread is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat thread not found.")
    if payload.role.lower() != "user":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This endpoint accepts user messages and generates an assistant reply.",
        )
    try:
        user_message = chat_thread_crud.create_message(
            db,
            thread,
            MessageCreate(role="user", content=payload.content),
        )
        retrieved_chunks = retrieval_service.retrieve(db, payload.content, top_k=5)
        assistant_text = answer_service.answer(
            question=payload.content,
            context_chunks=[chunk.content for chunk in retrieved_chunks],
        )
        assistant_message = chat_thread_crud.create_message(
            db,
            thread,
            MessageCreate(role="assistant", content=assistant_text),
        )
        retrieval_log_crud.create(
            db,
            RetrievalLogCreate(
                thread_id=thread.id,
                message_id=user_message.id,
                query_text=payload.content,
                strategy="keyword_match",
                top_k=len(retrieved_chunks),
                results_snapshot=json.dumps(
                    {
                        "chunk_ids": [chunk.id for chunk in retrieved_chunks],
                        "document_ids": [chunk.document_id for chunk in retrieved_chunks],
                    }
                ),
            ),
        )
        return assistant_message
    except OpenAIError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to get a response from the local Ollama model.",
        ) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message could not be created.",
        ) from exc
