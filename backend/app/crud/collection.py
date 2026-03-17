from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.collection import Collection
from backend.app.schemas.collection import CollectionCreate, CollectionUpdate


def create(db: Session, payload: CollectionCreate) -> Collection:
    item = Collection(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def list_all(db: Session) -> list[Collection]:
    return list(db.scalars(select(Collection).order_by(Collection.created_at.desc())))


def get_by_id(db: Session, collection_id: int) -> Collection | None:
    return db.get(Collection, collection_id)


def update(db: Session, item: Collection, payload: CollectionUpdate) -> Collection:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item: Collection) -> None:
    db.delete(item)
    db.commit()
