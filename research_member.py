from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    DateTime,
    Enum
)

from sqlalchemy.orm import relationship

from app.db.database import Base


class ResearchMember(Base):
    __tablename__ = "research_members"

    project_id = Column(
        Integer,
        ForeignKey("research_projects.id"),
        primary_key=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        primary_key=True
    )

    role = Column(
        Enum(
            "OWNER",
            "MEMBER",
            name="research_member_role"
        ),
        nullable=False,
        default="MEMBER"
    )

    joined_at = Column(
        DateTime,
        default=datetime.now,
        nullable=False
    )

    project = relationship(
        "ResearchProject",
        back_populates="members"
    )

    user = relationship(
        "User",
        back_populates="research_memberships"
    )