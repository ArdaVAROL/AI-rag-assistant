from typing import Annotated

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status

from backend.app.crud import document as document_crud
from backend.app.db.session import get_db
from backend.app.schemas.document import (
    DocumentCreate,
    DocumentDetailRead,
    DocumentRead,
    DocumentUpdate,
)
from backend.app.services.ingestion_service import IngestionService


router = APIRouter()
ingestion_service = IngestionService()


def serialize_document(document: object) -> DocumentRead:
    payload = DocumentRead.model_validate(document).model_dump()
    chunk_count = len(getattr(document, "chunks", []))
    return DocumentRead.model_validate({**payload, "chunk_count": chunk_count})


def serialize_document_detail(document: object) -> DocumentDetailRead:
    payload = DocumentDetailRead.model_validate(document).model_dump()
    chunk_count = len(getattr(document, "chunks", []))
    return DocumentDetailRead.model_validate(
        {
            **payload,
            "chunk_count": chunk_count,
            "chunks": getattr(document, "chunks", []),
        }
    )


@router.get("/", response_model=list[DocumentRead])
def list_documents(db: Session = Depends(get_db)) -> list[DocumentRead]:
    documents = document_crud.list_all(db)
    return [serialize_document(document) for document in documents]


@router.post("/", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
def create_document(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
) -> DocumentRead:
    try:
        return serialize_document(document_crud.create(db, payload))
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document could not be created with the provided data.",
        ) from exc


@router.post("/upload", response_model=DocumentDetailRead, status_code=status.HTTP_201_CREATED)
async def upload_document(
    collection_id: Annotated[int, Form(...)],
    title: Annotated[str, Form(...)],
    file: Annotated[UploadFile, File(...)],
    source_uri: Annotated[str | None, Form()] = None,
    db: Session = Depends(get_db),
) -> DocumentDetailRead:
    document = await ingestion_service.ingest_text_upload(
        db,
        collection_id=collection_id,
        title=title,
        upload=file,
        source_uri=source_uri,
    )
    return serialize_document_detail(document)


@router.get("/{document_id}", response_model=DocumentDetailRead)
def get_document(document_id: int, db: Session = Depends(get_db)) -> DocumentDetailRead:
    item = document_crud.get_by_id(db, document_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return serialize_document_detail(item)


@router.put("/{document_id}", response_model=DocumentRead)
def update_document(
    document_id: int,
    payload: DocumentUpdate,
    db: Session = Depends(get_db),
) -> DocumentRead:
    item = document_crud.get_by_id(db, document_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    try:
        return serialize_document(document_crud.update(db, item, payload))
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document could not be updated with the provided data.",
        ) from exc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Session = Depends(get_db)) -> Response:
    item = document_crud.get_by_id(db, document_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    document_crud.delete(db, item)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
