"""Shared dependencies used across routes.

`get_current_user` is the gatekeeper: it reads the JWT from the request's
Authorization header, verifies it, and loads the matching user. Any endpoint
that depends on it is automatically protected — no token, no access.
"""

import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import PyJWTError
from sqlalchemy.orm import Session

from app.cache import redis_client
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import User

# tokenUrl tells the /docs page where to get a token, enabling its
# "Authorize" button.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_access_token(token)
        subject = payload.get("sub")
        if subject is None:
            raise credentials_exception
        user_id = uuid.UUID(subject)
    except (PyJWTError, ValueError):
        raise credentials_exception

    user = db.get(User, user_id)
    if user is None:
        raise credentials_exception
    return user


def enforce_rate_limit(current_user: User = Depends(get_current_user)) -> None:
    """Blocks the request with 429 if the user has exceeded their query rate."""
    allowed, _remaining = redis_client.check_rate_limit(str(current_user.id))
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please slow down and try again shortly.",
        )
