from typing import Literal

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

from app.schemas.research_task import (
    ResearchTaskCreate,
    ResearchTaskResponse,
    ResearchTaskUpdate,
    TaskPriority,
    TaskStatus
)

from app.services import (
    research_task_service,
    research_project_service
)

from app.dependencies.auth import get_current_user


router = APIRouter(
    tags=["Research Tasks"]
)


# =====================================================
# POST
# /research-projects/{project_id}/research-tasks
#
# OWNER + MEMBER tạo task
# =====================================================

@router.post(
    "/research-projects/{project_id}/research-tasks",
    response_model=ResearchTaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    project_id: int,
    task_data: ResearchTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return research_task_service.create_research_task(
        db=db,
        project_id=project_id,
        task_data=task_data,
        current_user=current_user
    )


# =====================================================
# GET
# /research-projects/{project_id}/research-tasks
#
# OWNER + MEMBER xem danh sách
#
# Filter + Search + Pagination + Sort
# =====================================================

@router.get(
    "/research-projects/{project_id}/research-tasks",
    response_model=list[ResearchTaskResponse],
    status_code=status.HTTP_200_OK
)
def get_research_tasks(
    project_id: int,

    # -------------------------------------------------
    # FILTER
    # -------------------------------------------------

    status_filter: TaskStatus | None = Query(
        default=None,
        alias="status",
        description="TODO / IN_PROGRESS / DONE"
    ),

    priority: TaskPriority | None = Query(
        default=None,
        description="LOW / MEDIUM / HIGH"
    ),

    assignee_id: int | None = Query(
        default=None,
        ge=1
    ),

    search: str | None = Query(
        default=None,
        min_length=1
    ),

    # -------------------------------------------------
    # PAGINATION
    # -------------------------------------------------

    page: int = Query(
        default=1,
        ge=1
    ),

    size: int = Query(
        default=10,
        ge=1,
        le=100
    ),

    # -------------------------------------------------
    # SORT
    # -------------------------------------------------

    sort_by: Literal[
        "created_at",
        "due_date"
    ] = Query(
        default="created_at"
    ),

    sort_order: Literal[
        "asc",
        "desc"
    ] = Query(
        default="desc"
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    # =================================================
    # 1. Kiểm tra project
    # =================================================

    project = research_project_service.get_project(
        db,
        project_id
    )

    if project is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    # =================================================
    # 2. OWNER + MEMBER
    #
    # OWNER cũng nằm trong ResearchMember
    # role = OWNER
    # =================================================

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

    # =================================================
    # 3. Lấy task
    # =================================================

    return research_task_service.get_tasks_by_project(
        db=db,
        project_id=project_id,
        status=status_filter,
        priority=priority,
        assignee_id=assignee_id,
        search=search,
        page=page,
        size=size,
        sort_by=sort_by,
        sort_order=sort_order
    )


# =====================================================
# GET
# /research-tasks/{task_id}
#
# OWNER / MEMBER / ASSIGNEE
# =====================================================

@router.get(
    "/research-tasks/{task_id}",
    response_model=ResearchTaskResponse,
    status_code=status.HTTP_200_OK
)
def get_research_task(
    task_id: int,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    return research_task_service.get_task_by_id(
        db=db,
        task_id=task_id,
        current_user=current_user
    )


# =====================================================
# PATCH
# /research-tasks/{task_id}
#
# OWNER / MEMBER / ASSIGNEE
# =====================================================

@router.patch(
    "/research-tasks/{task_id}",
    response_model=ResearchTaskResponse,
    status_code=status.HTTP_200_OK
)
def update_research_task(
    task_id: int,

    task_data: ResearchTaskUpdate,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    return research_task_service.update_research_task(
        db=db,
        task_id=task_id,
        task_data=task_data,
        current_user=current_user
    )


# =====================================================
# DELETE
# /research-tasks/{task_id}
#
# CHỈ OWNER
# =====================================================

@router.delete(
    "/research-tasks/{task_id}",
    status_code=status.HTTP_200_OK
)
def delete_research_task(
    task_id: int,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

    research_task_service.delete_research_task(
        db=db,
        task_id=task_id,
        current_user=current_user
    )

    return {
        "status_code": status.HTTP_200_OK,
        "message": "Đã xóa nhiệm vụ nghiên cứu thành công",
        "detail": None
    }