from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.dependencies.auth import get_current_user
from app.dependencies.role import require_role


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# GET /users/me
@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# GET /users
@router.get(
    "",
    response_model=list[UserResponse]
)
def get_users(
    search: Optional[str] = Query(
        default=None,
        description="Search by name or email"
    ),
    is_active: Optional[bool] = Query(
        default=None,
        description="Filter by account status"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("ADMIN")
    )
):
    query = db.query(User)

    # Search theo tên hoặc email
    if search:
        search_value = f"%{search}%"

        query = query.filter(
            (User.full_name.ilike(search_value)) |
            (User.email.ilike(search_value))
        )

    # Lọc trạng thái
    if is_active is not None:
        query = query.filter(
            User.is_active == is_active
        )

    return query.all()