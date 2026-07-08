"""API-key endpoints. Both require a logged-in user (JWT)."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import generate_api_key
from app.db.session import get_db
from app.models import ApiKey, User
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreated, ApiKeyRead

router = APIRouter(prefix="/keys", tags=["api-keys"])


@router.post("", response_model=ApiKeyCreated, status_code=status.HTTP_201_CREATED)
def create_key(
    payload: ApiKeyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiKeyCreated:
    raw_key, hashed_key = generate_api_key()
    api_key = ApiKey(
        name=payload.name, hashed_key=hashed_key, user_id=current_user.id
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    # Return the raw key just this once.
    return ApiKeyCreated(
        id=api_key.id,
        name=api_key.name,
        created_at=api_key.created_at,
        api_key=raw_key,
    )


@router.get("", response_model=list[ApiKeyRead])
def list_keys(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ApiKey]:
    # Only the current user's keys — never anyone else's.
    return db.query(ApiKey).filter(ApiKey.user_id == current_user.id).all()
