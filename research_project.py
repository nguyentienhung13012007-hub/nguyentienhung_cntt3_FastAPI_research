from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status
)

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.models.user import User
from app.models.research_member import ResearchMember

from app.schemas.research_project import (
    ResearchProjectCreate,
    ResearchProjectUpdate,
    ResearchProjectResponse
)

from app.schemas.research_member import (
    ResearchMemberCreate,
    ResearchMemberResponse
)

from app.dependencies.auth import get_current_user

from app.services import research_project_service
from app.services import research_member_service


router = APIRouter(
    prefix="/research-projects",
    tags=["Research Projects"]
)


# =====================================================
# POST /research-projects
# Tạo project
# Người tạo tự động OWNER
# =====================================================

@router.post(
    "",
    response_model=ResearchProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def create_research_project(
    project_data: ResearchProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return research_project_service.create_project(
        db,
        project_data,
        current_user
    )


# =====================================================
# GET /research-projects
# Chỉ project mà user là OWNER/MEMBER
# Có search theo name
# =====================================================

@router.get(
    "",
    response_model=list[ResearchProjectResponse]
)
def get_research_projects(
    search: str | None = Query(
        default=None
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return research_project_service.get_projects(
        db,
        current_user,
        search
    )


# =====================================================
# GET /research-projects/{project_id}
# Chỉ OWNER/MEMBER được xem
# =====================================================

@router.get(
    "/{project_id}",
    response_model=ResearchProjectResponse
)
def get_research_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    member = research_project_service.get_project_member(
        db,
        project_id,
        current_user.id
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this project"
        )

    return project


# =====================================================
# PUT /research-projects/{project_id}
# Chỉ OWNER được sửa
# =====================================================

@router.put(
    "/{project_id}",
    response_model=ResearchProjectResponse
)
def update_research_project(
    project_id: int,
    project_data: ResearchProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    owner = research_project_service.get_project_owner(
        db,
        project_id,
        current_user.id
    )

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can update this project"
        )

    return research_project_service.update_project(
        db,
        project,
        project_data
    )


# =====================================================
# DELETE /research-projects/{project_id}
# Chỉ OWNER được xóa
# =====================================================

@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_research_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    owner = research_project_service.get_project_owner(
        db,
        project_id,
        current_user.id
    )

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can delete this project"
        )

    research_project_service.delete_project(
        db,
        project
    )

    return None


# =====================================================
# POST /research-projects/{project_id}/members
# OWNER thêm MEMBER
# =====================================================

@router.post(
    "/{project_id}/members",
    response_model=ResearchMemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_project_member(
    project_id: int,
    member_data: ResearchMemberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Kiểm tra project
    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    # Kiểm tra OWNER
    owner = research_project_service.get_project_owner(
        db,
        project_id,
        current_user.id
    )

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can add members"
        )

    # Kiểm tra user
    user = db.query(User).filter(
        User.id == member_data.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Không cho thêm trùng
    existing_member = research_member_service.get_member(
        db,
        project_id,
        member_data.user_id
    )

    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a member of this project"
        )

    return research_member_service.add_member(
        db,
        project_id,
        member_data.user_id
    )


# =====================================================
# GET /research-projects/{project_id}/members
# Chỉ thành viên được xem
# =====================================================

@router.get(
    "/{project_id}/members",
    response_model=list[ResearchMemberResponse]
)
def get_project_members(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Kiểm tra project
    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    # Kiểm tra current user là member
    current_member = research_project_service.get_project_member(
        db,
        project_id,
        current_user.id
    )

    if current_member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this project"
        )

    return research_member_service.get_members(
        db,
        project_id
    )


# =====================================================
# DELETE /research-projects/{project_id}/members/{user_id}
# OWNER xóa MEMBER
# Không xóa OWNER cuối
# =====================================================

@router.delete(
    "/{project_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_project_member(
    project_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Kiểm tra project
    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    # Người gọi phải là OWNER
    owner = research_project_service.get_project_owner(
        db,
        project_id,
        current_user.id
    )

    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can remove members"
        )

    # Không cho OWNER tự xóa mình
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Owner cannot remove themselves"
        )

    # Tìm member cần xóa
    member = research_member_service.get_member(
        db,
        project_id,
        user_id
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User is not a member of this project"
        )

    # Nếu target là OWNER
    if member.role == "OWNER":

        owner_count = research_member_service.count_owners(
            db,
            project_id
        )

        if owner_count <= 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove the last owner of the project"
            )

    research_member_service.delete_member(
        db,
        member
    )

    return None