from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends, HTTPException, Response, status

from backend.app.crud import retrieval_log as retrieval_log_crud
from backend.app.db.session import get_db
from backend.app.schemas.retrieval_log import (
    RetrievalLogCreate,
    RetrievalLogRead,
    RetrievalLogUpdate,
)


router = APIRouter()


@router.get("/", response_model=list[RetrievalLogRead])
def list_retrieval_logs(db: Session = Depends(get_db)) -> list[RetrievalLogRead]:
    return retrieval_log_crud.list_all(db)


@router.post("/", response_model=RetrievalLogRead, status_code=status.HTTP_201_CREATED)
def create_retrieval_log(
    payload: RetrievalLogCreate,
    db: Session = Depends(get_db),
) -> RetrievalLogRead:
    try:
        return retrieval_log_crud.create(db, payload)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Retrieval log could not be created with the provided data.",
        ) from exc


@router.post(
    "/placeholders",
    response_model=RetrievalLogRead,
    status_code=status.HTTP_201_CREATED,
)
def create_retrieval_placeholder(
    payload: RetrievalLogCreate,
    db: Session = Depends(get_db),
) -> RetrievalLogRead:
    placeholder_payload = payload.model_copy(
        update={
            "strategy": payload.strategy
            if payload.strategy != "keyword_placeholder"
            else "manual_placeholder",
        }
    )
    try:
        return retrieval_log_crud.create(db, placeholder_payload)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Retrieval placeholder could not be created with the provided data.",
        ) from exc


@router.get("/{retrieval_log_id}", response_model=RetrievalLogRead)
def get_retrieval_log(
    retrieval_log_id: int,
    db: Session = Depends(get_db),
) -> RetrievalLogRead:
    item = retrieval_log_crud.get_by_id(db, retrieval_log_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Retrieval log not found.")
    return item


@router.put("/{retrieval_log_id}", response_model=RetrievalLogRead)
def update_retrieval_log(
    retrieval_log_id: int,
    payload: RetrievalLogUpdate,
    db: Session = Depends(get_db),
) -> RetrievalLogRead:
    item = retrieval_log_crud.get_by_id(db, retrieval_log_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Retrieval log not found.")
    try:
        return retrieval_log_crud.update(db, item, payload)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Retrieval log could not be updated with the provided data.",
        ) from exc


@router.delete("/{retrieval_log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_retrieval_log(
    retrieval_log_id: int,
    db: Session = Depends(get_db),
) -> Response:
    item = retrieval_log_crud.get_by_id(db, retrieval_log_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Retrieval log not found.")
    retrieval_log_crud.delete(db, item)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
