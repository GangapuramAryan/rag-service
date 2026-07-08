"""Document business logic: saving uploads, listing, and background ingestion."""

import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.cache import redis_client
from app.db.session import SessionLocal
from app.models import Document, User
from app.rag import engine


def save_upload(db: Session, user: User, upload_file: UploadFile) -> Document:
    # Create the DB row first so we have an ID to name the stored file with.
    doc = Document(
        filename=upload_file.filename or "unknown.pdf",
        status="uploaded",
        user_id=user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Store the file under a per-user folder — never mixed between tenants.
    dest_dir = Path(settings.storage_dir) / str(user.id)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{doc.id}.pdf"
    with dest_path.open("wb") as f:
        f.write(upload_file.file.read())

    return doc


def list_documents(db: Session, user: User) -> list[Document]:
    return db.query(Document).filter(Document.user_id == user.id).all()


def process_document(document_id: uuid.UUID) -> None:
    """Background task: embed the document, flipping its status as it goes.

    Runs after the upload response is sent, so the user isn't kept waiting while
    a large PDF is processed. It opens its own DB session because the request's
    session is already closed by the time this runs.
    """
    db = SessionLocal()
    doc = None
    try:
        doc = db.get(Document, document_id)
        if doc is None:
            return
        doc.status = "processing"
        db.commit()

        file_path = str(
            Path(settings.storage_dir) / str(doc.user_id) / f"{doc.id}.pdf"
        )
        engine.ingest_document(
            file_path=file_path,
            document_id=str(doc.id),
            user_id=str(doc.user_id),
            filename=doc.filename,
        )

        doc.status = "ready"
        db.commit()

        # New content is available, so any previously cached answers for this
        # user could now be stale — drop them.
        redis_client.invalidate_user_answers(str(doc.user_id))
    except Exception:
        # If anything fails, mark it so the user can see it didn't succeed.
        if doc is not None:
            doc.status = "failed"
            db.commit()
        raise
    finally:
        db.close()
