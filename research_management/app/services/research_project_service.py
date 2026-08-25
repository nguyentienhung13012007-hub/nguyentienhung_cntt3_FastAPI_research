from sqlalchemy.orm import Session

from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.models.user import User

from app.schemas.research_project import (
    ResearchProjectCreate,
    ResearchProjectUpdate
)


# =====================================================
# CREATE PROJECT
# =====================================================

def create_project(
    db: Session,
    project_data: ResearchProjectCreate,
    current_user: User
):
    project = ResearchProject(
        name=project_data.name,
        description=project_data.description,
        owner_id=current_user.id
    )

    db.add(project)

    # Lấy project.id trước khi tạo member
    db.flush()

    # Người tạo tự động là OWNER
    owner = ResearchMember(
        project_id=project.id,
        user_id=current_user.id,
        role="OWNER"
    )

    db.add(owner)

    db.commit()
    db.refresh(project)

    return project


# =====================================================
# GET PROJECTS
# =====================================================

def get_projects(
    db: Session,
    current_user: User,
    search: str | None = None
):
    query = (
        db.query(ResearchProject)
        .join(
            ResearchMember,
            ResearchMember.project_id == ResearchProject.id
        )
        .filter(
            ResearchMember.user_id == current_user.id
        )
    )

    if search:
        search = search.strip()

        if search:
            query = query.filter(
                ResearchProject.name.ilike(
                    f"%{search}%"
                )
            )

    return query.all()


# =====================================================
# GET PROJECT
# =====================================================

def get_project(
    db: Session,
    project_id: int
):
    return db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()


# =====================================================
# CHECK MEMBER
# =====================================================

def get_project_member(
    db: Session,
    project_id: int,
    user_id: int
):
    return db.query(ResearchMember).filter(
        ResearchMember.project_id == project_id,
        ResearchMember.user_id == user_id
    ).first()


# =====================================================
# CHECK OWNER
# =====================================================

def get_project_owner(
    db: Session,
    project_id: int,
    user_id: int
):
    return db.query(ResearchMember).filter(
        ResearchMember.project_id == project_id,
        ResearchMember.user_id == user_id,
        ResearchMember.role == "OWNER"
    ).first()


# =====================================================
# UPDATE PROJECT
# =====================================================

def update_project(
    db: Session,
    project: ResearchProject,
    project_data: ResearchProjectUpdate
):
    if project_data.name is not None:
        project.name = project_data.name

    if project_data.description is not None:
        project.description = project_data.description

    db.commit()
    db.refresh(project)

    return project


# =====================================================
# DELETE PROJECT
# =====================================================

def delete_project(
    db: Session,
    project: ResearchProject
):
    db.delete(project)
    db.commit()