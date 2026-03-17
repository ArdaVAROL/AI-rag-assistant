from datetime import datetime

from pydantic import Field

from backend.app.schemas.common import ORMBaseModel


class RetrievalLogBase(ORMBaseModel):
    thread_id: int
    message_id: int | None = None
    query_text: str = Field(min_length=1)
    strategy: str = Field(default="keyword_placeholder", max_length=100)
    top_k: int = Field(default=5, ge=1, le=100)
    results_snapshot: str | None = None


class RetrievalLogCreate(RetrievalLogBase):
    pass


class RetrievalLogUpdate(ORMBaseModel):
    thread_id: int | None = None
    message_id: int | None = None
    query_text: str | None = Field(default=None, min_length=1)
    strategy: str | None = Field(default=None, max_length=100)
    top_k: int | None = Field(default=None, ge=1, le=100)
    results_snapshot: str | None = None


class RetrievalLogRead(RetrievalLogBase):
    id: int
    created_at: datetime
