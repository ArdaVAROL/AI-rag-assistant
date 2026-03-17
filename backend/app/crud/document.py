from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models.document import Document
from backend.app.models.document_chunk import DocumentChunk
from backend.app.schemas.document import DocumentCreate, DocumentUpdate


def create(db: Session, payload: DocumentCreate) -> Document:
    item = Document(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def list_all(db: Session) -> list[Document]:
    statement = (
        select(Document)
        .options(selectinload(Document.chunks))
        .order_by(Document.created_at.desc())
    )
    return list(db.scalars(statement))


def get_by_id(db: Session, document_id: int) -> Document | None:
    statement = (
        select(Document)
        .options(selectinload(Document.chunks))
        .where(Document.id == document_id)
    )
    return db.scalar(statement)


def update(db: Session, item: Document, payload: DocumentUpdate) -> Document:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item: Document) -> None:
    db.delete(item)
    db.commit()


def replace_chunks(db: Session, document: Document, chunks: list[dict[str, object]]) -> Document:
    db.query(DocumentChunk).filter(DocumentChunk.document_id == document.id).delete()
    db.flush()

    for chunk in chunks:
        db.add(DocumentChunk(document_id=document.id, **chunk))

    db.add(document)
    db.commit()
    return get_by_id(db, document.id)  # type: ignore[return-value]
