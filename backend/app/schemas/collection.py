from datetime import datetime

from pydantic import Field

from backend.app.schemas.common import ORMBaseModel


class CollectionBase(ORMBaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None


class CollectionCreate(CollectionBase):
    pass


class CollectionUpdate(ORMBaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None


class CollectionRead(CollectionBase):
    id: int
    created_at: datetime
    updated_at: datetime
