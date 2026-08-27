from fastapi import APIRouter, Depends,HTTPException, status,Request
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User

from app.schemas.user import (
    UserCreate,
    UserResponse,
    LoginRequest,
    TokenResponse
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token
)

from app.core.exceptions import BadRequestException
from app.core.rate_limit import (
    is_login_blocked,
    record_failed_login,
    reset_login_attempts
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


# =========================
# REGISTER
# =========================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # Kiểm tra email trùng
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise BadRequestException(
            "Email already exists"
        )

    # Hash password
    hashed_password = hash_password(
        user_data.password
    )

    # Tạo user
    user = User(
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        role="USER",
        is_active=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


# =========================
# LOGIN
# =========================
@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):

    # =========================
    # 1. Lấy IP client
    # =========================

    client_ip = request.client.host

    # =========================
    # 2. Kiểm tra IP bị block
    # =========================

    if is_login_blocked(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Try again later."
        )

    # =========================
    # 3. Tìm user
    # =========================

    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    # =========================
    # 4. Email sai
    # =========================

    if not user:

        record_failed_login(client_ip)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # =========================
    # 5. Password sai
    # =========================

    if not verify_password(
        login_data.password,
        user.password_hash
    ):

        record_failed_login(client_ip)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # =========================
    # 6. Account inactive
    # =========================

    if not user.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # =========================
    # 7. Login thành công
    # =========================

    reset_login_attempts(client_ip)

    # =========================
    # 8. Tạo token
    # =========================

    token_data = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role
    }

    access_token = create_access_token(
        token_data
    )

    refresh_token = create_refresh_token({
        "sub": str(user.id)
    })

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }