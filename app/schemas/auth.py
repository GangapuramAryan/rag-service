"""Request/response shapes for auth endpoints.

These Pydantic models define the API's contract and are deliberately separate
from the database models. Note there is no schema that exposes the password
hash — so it can never accidentally leak out through the API.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    id: uuid.UUID
    email: EmailStr
    created_at: datetime

    # Lets Pydantic read the fields off a SQLAlchemy model instance.
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
