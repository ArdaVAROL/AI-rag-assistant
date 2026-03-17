from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from backend.app.crud import collection as collection_crud
from backend.app.crud import document as document_crud
from backend.app.schemas.document import DocumentCreate, DocumentDetailRead
from backend.app.services.chunking_service import ChunkingService


class IngestionService:
    """Coordinates text-first document intake and chunk creation."""

    def __init__(self, chunking_service: ChunkingService | None = None) -> None:
        self.chunking_service = chunking_service or ChunkingService()

    async def ingest_text_upload(
        self,
        db: Session,
        *,
        collection_id: int,
        title: str,
        upload: UploadFile,
        source_uri: str | None = None,
    ) -> DocumentDetailRead:
        collection = collection_crud.get_by_id(db, collection_id)
        if collection is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Collection not found.",
            )

        mime_type = upload.content_type or "text/plain"
        file_name = upload.filename or "uploaded.txt"
        allowed_text_extensions = (".txt", ".md", ".csv", ".json", ".html", ".xml")
        is_text_upload = mime_type.startswith("text/") or file_name.lower().endswith(allowed_text_extensions)
        if not is_text_upload:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only text-based uploads are supported in this MVP.",
            )

        raw_bytes = await upload.read()
        try:
            raw_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file must be UTF-8 encoded text.",
            ) from exc

        if not raw_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )

        document = document_crud.create(
            db,
            DocumentCreate(
                collection_id=collection_id,
                title=title,
                source_uri=source_uri,
                file_name=file_name,
                mime_type=mime_type,
                status="processing",
                raw_text=raw_text,
            ),
        )

        chunks = self.chunking_service.chunk_text(raw_text)
        document.status = "ready"
        document = document_crud.replace_chunks(
            db,
            document,
            [
                {
                    "chunk_index": index,
                    "content": chunk,
                    "token_count": len(chunk.split()),
                    "embedding_status": "pending",
                }
                for index, chunk in enumerate(chunks)
            ],
        )
        return DocumentDetailRead.model_validate(document)
