from datetime import datetime

from pydantic import Field

from backend.app.schemas.common import ORMBaseModel


class MessageBase(ORMBaseModel):
    role: str = Field(min_length=1, max_length=50)
    content: str = Field(min_length=1)


class MessageCreate(MessageBase):
    pass


class MessageRead(MessageBase):
    id: int
    thread_id: int
    created_at: datetime


class ChatThreadBase(ORMBaseModel):
    title: str | None = Field(default=None, max_length=255)


class ChatThreadCreate(ChatThreadBase):
    pass


class ChatThreadUpdate(ORMBaseModel):
    title: str | None = Field(default=None, max_length=255)


class ChatThreadRead(ChatThreadBase):
    id: int
    created_at: datetime
    updated_at: datetime
    messages: list[MessageRead] = Field(default_factory=list)
