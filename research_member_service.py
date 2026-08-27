from sqlalchemy.orm import Session

from app.models.user import User
from app.models.research_member import ResearchMember


# =====================================================
# GET MEMBER
# =====================================================

def get_member(
    db: Session,
    project_id: int,
    user_id: int
):
    return db.query(ResearchMember).filter(
        ResearchMember.project_id == project_id,
        ResearchMember.user_id == user_id
    ).first()


# =====================================================
# GET MEMBERS
# =====================================================

def get_members(
    db: Session,
    project_id: int
):
    return db.query(ResearchMember).filter(
        ResearchMember.project_id == project_id
    ).all()


# =====================================================
# ADD MEMBER
# =====================================================

def add_member(
    db: Session,
    project_id: int,
    user_id: int
):
    member = ResearchMember(
        project_id=project_id,
        user_id=user_id,
        role="MEMBER"
    )

    db.add(member)
    db.commit()
    db.refresh(member)

    return member


# =====================================================
# COUNT OWNER
# =====================================================

def count_owners(
    db: Session,
    project_id: int
):
    return db.query(ResearchMember).filter(
        ResearchMember.project_id == project_id,
        ResearchMember.role == "OWNER"
    ).count()


# =====================================================
# DELETE MEMBER
# =====================================================

def delete_member(
    db: Session,
    member: ResearchMember
):
    db.delete(member)
    db.commit()