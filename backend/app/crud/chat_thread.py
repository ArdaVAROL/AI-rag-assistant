from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models.chat_thread import ChatThread
from backend.app.models.message import Message
from backend.app.schemas.chat_thread import ChatThreadCreate, ChatThreadUpdate, MessageCreate


def create(db: Session, payload: ChatThreadCreate) -> ChatThread:
    item = ChatThread(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def list_all(db: Session) -> list[ChatThread]:
    statement = (
        select(ChatThread)
        .options(selectinload(ChatThread.messages))
        .order_by(ChatThread.created_at.desc())
    )
    return list(db.scalars(statement))


def get_by_id(db: Session, thread_id: int) -> ChatThread | None:
    statement = (
        select(ChatThread)
        .options(selectinload(ChatThread.messages))
        .where(ChatThread.id == thread_id)
    )
    return db.scalar(statement)


def update(db: Session, item: ChatThread, payload: ChatThreadUpdate) -> ChatThread:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item: ChatThread) -> None:
    db.delete(item)
    db.commit()


def create_message(db: Session, thread: ChatThread, payload: MessageCreate) -> Message:
    item = Message(thread_id=thread.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
