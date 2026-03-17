from datetime import datetime

from pydantic import Field

from backend.app.schemas.common import ORMBaseModel


class DocumentChunkRead(ORMBaseModel):
    id: int
    document_id: int
    chunk_index: int
    content: str
    token_count: int | None
    embedding_status: str
    created_at: datetime


class DocumentBase(ORMBaseModel):
    title: str = Field(min_length=1, max_length=255)
    source_uri: str | None = Field(default=None, max_length=500)
    file_name: str | None = Field(default=None, max_length=255)
    mime_type: str | None = Field(default=None, max_length=255)
    status: str = Field(default="pending", max_length=50)
    raw_text: str | None = None


class DocumentCreate(DocumentBase):
    collection_id: int


class DocumentUpdate(ORMBaseModel):
    collection_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    source_uri: str | None = Field(default=None, max_length=500)
    file_name: str | None = Field(default=None, max_length=255)
    mime_type: str | None = Field(default=None, max_length=255)
    status: str | None = Field(default=None, max_length=50)
    raw_text: str | None = None


class DocumentRead(DocumentBase):
    id: int
    collection_id: int
    chunk_count: int = 0
    created_at: datetime
    updated_at: datetime


class DocumentDetailRead(DocumentRead):
    chunks: list[DocumentChunkRead] = Field(default_factory=list)
