"""Query endpoints: ask a question and read your history."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import enforce_rate_limit, get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.query import QueryLogRead, QueryRequest, QueryResponse
from app.services import query_service

router = APIRouter(prefix="/query", tags=["query"])


@router.post(
    "",
    response_model=QueryResponse,
    dependencies=[Depends(enforce_rate_limit)],
)
def ask(
    payload: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> QueryResponse:
    log = query_service.run_query(db, current_user, payload.question)
    return QueryResponse(answer=log.answer, sources=log.sources or [])


@router.get("/history", response_model=list[QueryLogRead])
def history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return query_service.list_history(db, current_user)
