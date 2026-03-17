from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.retrieval_log import RetrievalLog
from backend.app.schemas.retrieval_log import RetrievalLogCreate, RetrievalLogUpdate


def create(db: Session, payload: RetrievalLogCreate) -> RetrievalLog:
    item = RetrievalLog(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def list_all(db: Session) -> list[RetrievalLog]:
    return list(db.scalars(select(RetrievalLog).order_by(RetrievalLog.created_at.desc())))


def get_by_id(db: Session, retrieval_log_id: int) -> RetrievalLog | None:
    return db.get(RetrievalLog, retrieval_log_id)


def update(db: Session, item: RetrievalLog, payload: RetrievalLogUpdate) -> RetrievalLog:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item: RetrievalLog) -> None:
    db.delete(item)
    db.commit()
