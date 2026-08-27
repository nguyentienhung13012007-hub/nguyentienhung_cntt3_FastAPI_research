from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field
)


class UserRole(str, Enum):
    USER = "USER"
    ADMIN = "ADMIN"


# =========================
# REGISTER
# =========================

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=6,
        max_length=100
    )
    full_name: str = Field(
        min_length=2,
        max_length=255
    )


# =========================
# UPDATE USER
# =========================

class UserUpdate(BaseModel):
    email: EmailStr | None = None

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=255
    )

    role: UserRole | None = None

    is_active: bool | None = None


# =========================
# USER RESPONSE
# =========================

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# =========================
# LOGIN
# =========================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# =========================
# TOKEN RESPONSE
# =========================

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


# =========================
# REFRESH TOKEN REQUEST
# =========================

class RefreshRequest(BaseModel):
    refresh_token: str