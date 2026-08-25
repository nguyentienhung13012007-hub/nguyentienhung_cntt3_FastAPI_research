from sqlalchemy import (Column,Integer,String,Boolean,DateTime,Enum)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String(255),unique=True,nullable=False)

    password_hash = Column(String(255),nullable=False)

    full_name = Column(String(255),nullable=False)

    role = Column(Enum("USER", "ADMIN", name="user_role"),default="USER",nullable=False)

    is_active = Column(Boolean,default=True,nullable=False)

    created_at = Column(DateTime,default=datetime.now,nullable=False)

    # User 1-N ResearchProject
    research_projects = relationship("ResearchProject",back_populates="owner")

    # User N-N ResearchProject thông qua ResearchMember
    research_memberships = relationship("ResearchMember",back_populates="user",cascade="all, delete-orphan")

    # User 1-N ResearchTask
    assigned_tasks = relationship("ResearchTask",back_populates="assignee")