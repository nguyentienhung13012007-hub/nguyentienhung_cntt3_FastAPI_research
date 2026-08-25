from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime
)

from sqlalchemy.orm import relationship

from app.db.database import Base


class ResearchProject(Base):
    __tablename__ = "research_projects"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(255),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.now,
        nullable=False
    )

    # =========================
    # USER OWNER
    # =========================

    owner = relationship(
        "User",
        foreign_keys=[owner_id]
    )

    # =========================
    # MEMBERS
    # =========================

    members = relationship(
        "ResearchMember",
        back_populates="project",
        cascade="all, delete-orphan"
    )

    # =========================
    # TASKS
    # =========================

    tasks = relationship(
        "ResearchTask",
        back_populates="project",
        cascade="all, delete-orphan"
    )