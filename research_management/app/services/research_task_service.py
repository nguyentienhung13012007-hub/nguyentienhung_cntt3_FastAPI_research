from enum import Enum

from fastapi import HTTPException, status
from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.models.research_task import ResearchTask

from app.schemas.research_task import (
    ResearchTaskCreate,
    ResearchTaskUpdate,
    TaskPriority,
    TaskStatus
)


# =====================================================
# CHECK USER ACCESS TO TASK
#
# OWNER      -> xem / sửa / xóa
# MEMBER     -> xem / sửa
# ASSIGNEE   -> xem / sửa
# NGOÀI TEAM -> 403
# =====================================================

def check_task_access(
    db: Session,
    task: ResearchTask,
    current_user: User
):
    member = db.query(ResearchMember).filter(
        ResearchMember.project_id == task.project_id,
        ResearchMember.user_id == current_user.id
    ).first()

    # Không thuộc project
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this research project"
        )

    # OWNER
    if member.role == "OWNER":
        return member

    # MEMBER
    if member.role == "MEMBER":
        return member

    # ASSIGNEE
    if task.assignee_id == current_user.id:
        return member

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this task"
    )


# =====================================================
# CREATE TASK
# =====================================================

def create_research_task(
    db: Session,
    project_id: int,
    task_data: ResearchTaskCreate,
    current_user: User
):

    # -------------------------------------------------
    # 1. Kiểm tra project
    # -------------------------------------------------

    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found"
        )

    # -------------------------------------------------
    # 2. Người tạo phải thuộc project
    # -------------------------------------------------

    member = db.query(ResearchMember).filter(
        ResearchMember.project_id == project_id,
        ResearchMember.user_id == current_user.id
    ).first()

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this research project"
        )

    # -------------------------------------------------
    # 3. Kiểm tra assignee
    # -------------------------------------------------

    if task_data.assignee_id is not None:

        assignee = db.query(ResearchMember).filter(
            ResearchMember.project_id == project_id,
            ResearchMember.user_id == task_data.assignee_id
        ).first()

        if assignee is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must be a member of this research project"
            )

    # -------------------------------------------------
    # 4. Tạo task
    # -------------------------------------------------

    task = ResearchTask(
        project_id=project_id,
        title=task_data.title,
        description=task_data.description,
        assignee_id=task_data.assignee_id,
        status=task_data.status.value,
        priority=task_data.priority.value,
        due_date=task_data.due_date
    )

    try:
        db.add(task)
        db.commit()
        db.refresh(task)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to create research task"
        )

    return task


# =====================================================
# GET TASKS BY PROJECT
#
# Filter:
# status
# priority
# assignee_id
# search
#
# Pagination:
# page
# size
#
# Sort:
# created_at
# due_date
# =====================================================

def get_tasks_by_project(
    db: Session,
    project_id: int,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee_id: int | None = None,
    search: str | None = None,
    page: int = 1,
    size: int = 10,
    sort_by: str = "created_at",
    sort_order: str = "desc"
):

    # -------------------------------------------------
    # Query task của project
    # -------------------------------------------------

    query = db.query(ResearchTask).filter(
        ResearchTask.project_id == project_id
    )

    # -------------------------------------------------
    # FILTER STATUS
    # -------------------------------------------------

    if status is not None:
        query = query.filter(
            ResearchTask.status == status.value
        )

    # -------------------------------------------------
    # FILTER PRIORITY
    # -------------------------------------------------

    if priority is not None:
        query = query.filter(
            ResearchTask.priority == priority.value
        )

    # -------------------------------------------------
    # FILTER ASSIGNEE
    # -------------------------------------------------

    if assignee_id is not None:
        query = query.filter(
            ResearchTask.assignee_id == assignee_id
        )

    # -------------------------------------------------
    # SEARCH TITLE
    # -------------------------------------------------

    if search:
        search = search.strip()

        if search:
            query = query.filter(
                ResearchTask.title.ilike(
                    f"%{search}%"
                )
            )

    # -------------------------------------------------
    # SORT COLUMN
    # -------------------------------------------------

    if sort_by == "created_at":

        sort_column = ResearchTask.created_at

    elif sort_by == "due_date":

        sort_column = ResearchTask.due_date

    else:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort_by must be created_at or due_date"
        )

    # -------------------------------------------------
    # SORT ORDER
    # -------------------------------------------------

    if sort_order == "asc":

        query = query.order_by(
            asc(sort_column),
            asc(ResearchTask.id)
        )

    elif sort_order == "desc":

        query = query.order_by(
            desc(sort_column),
            desc(ResearchTask.id)
        )

    else:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort_order must be asc or desc"
        )

    # -------------------------------------------------
    # PAGINATION
    #
    # page=1,size=2
    # offset=(1-1)*2 = 0
    #
    # page=2,size=2
    # offset=(2-1)*2 = 2
    # -------------------------------------------------

    offset = (page - 1) * size

    query = query.offset(
        offset
    ).limit(
        size
    )

    return query.all()


# =====================================================
# GET TASK BY ID
# =====================================================

def get_task_by_id(
    db: Session,
    task_id: int,
    current_user: User
):

    # -------------------------------------------------
    # Tìm task
    # -------------------------------------------------

    task = db.query(ResearchTask).filter(
        ResearchTask.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found"
        )

    # -------------------------------------------------
    # Kiểm tra quyền
    # -------------------------------------------------

    check_task_access(
        db,
        task,
        current_user
    )

    return task


# =====================================================
# UPDATE TASK
#
# OWNER / MEMBER / ASSIGNEE
# =====================================================

def update_research_task(
    db: Session,
    task_id: int,
    task_data: ResearchTaskUpdate,
    current_user: User
):

    # -------------------------------------------------
    # Tìm task
    # -------------------------------------------------

    task = db.query(ResearchTask).filter(
        ResearchTask.id == task_id
    ).first()

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found"
        )

    # -------------------------------------------------
    # Kiểm tra quyền
    # -------------------------------------------------

    check_task_access(
        db,
        task,
        current_user
    )

    # -------------------------------------------------
    # Chỉ lấy field được gửi
    # -------------------------------------------------

    update_data = task_data.model_dump(
        exclude_unset=True
    )

    # -------------------------------------------------
    # Nếu không gửi field nào
    # -------------------------------------------------

    if not update_data:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No data provided for update"
        )

    # -------------------------------------------------
    # Kiểm tra assignee
    # -------------------------------------------------

    if "assignee_id" in update_data:

        assignee_id = update_data["assignee_id"]

        # Cho phép bỏ assignee
        if assignee_id is not None:

            assignee = db.query(ResearchMember).filter(
                ResearchMember.project_id == task.project_id,
                ResearchMember.user_id == assignee_id
            ).first()

            if assignee is None:

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assignee must be a member of this research project"
                )

    # -------------------------------------------------
    # Update
    # -------------------------------------------------

    for field, value in update_data.items():

        if isinstance(value, Enum):
            value = value.value

        setattr(
            task,
            field,
            value
        )

    # -------------------------------------------------
    # Commit
    # -------------------------------------------------

    try:

        db.commit()
        db.refresh(task)

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to update research task"
        )

    return task


# =====================================================
# DELETE TASK
#
# CHỈ OWNER
# =====================================================

def delete_research_task(
    db: Session,
    task_id: int,
    current_user: User
):

    # -------------------------------------------------
    # Tìm task
    # -------------------------------------------------

    task = db.query(ResearchTask).filter(
        ResearchTask.id == task_id
    ).first()

    if task is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research task not found"
        )

    # -------------------------------------------------
    # Tìm membership
    # -------------------------------------------------

    member = db.query(ResearchMember).filter(
        ResearchMember.project_id == task.project_id,
        ResearchMember.user_id == current_user.id
    ).first()

    # -------------------------------------------------
    # Không thuộc project
    # -------------------------------------------------

    if member is None:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this research project"
        )

    # -------------------------------------------------
    # Chỉ OWNER
    # -------------------------------------------------

    if member.role != "OWNER":

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only project owner can delete research tasks"
        )

    # -------------------------------------------------
    # Xóa
    # -------------------------------------------------

    try:

        db.delete(task)
        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to delete research task"
        )

    return True