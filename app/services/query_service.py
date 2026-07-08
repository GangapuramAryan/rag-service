"""Query business logic: run a RAG query (with caching) and read history."""

from sqlalchemy.orm import Session

from app.cache import redis_client
from app.models import Document, QueryLog, User
from app.rag import engine


def run_query(db: Session, user: User, question: str) -> QueryLog:
    user_id = str(user.id)

    # 1. Check the cache first. A hit skips the expensive RAG pipeline entirely.
    result = redis_client.get_cached_answer(user_id, question)
    cache_hit = result is not None

    # 2. On a miss, run the engine over the user's ready documents and cache it.
    if not cache_hit:
        ready_docs = (
            db.query(Document)
            .filter(Document.user_id == user.id, Document.status == "ready")
            .all()
        )
        result = engine.answer_question(
            question=question, user_id=user_id, documents=ready_docs
        )
        redis_client.set_cached_answer(user_id, question, result)

    # 3. Log every question to history, cache hit or not.
    log = QueryLog(
        question=question,
        answer=result["answer"],
        sources=result["sources"],
        user_id=user.id,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def list_history(db: Session, user: User) -> list[QueryLog]:
    return (
        db.query(QueryLog)
        .filter(QueryLog.user_id == user.id)
        .order_by(QueryLog.created_at.desc())
        .all()
    )
