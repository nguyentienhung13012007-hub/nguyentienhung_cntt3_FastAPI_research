from sqlalchemy import (Column,Integer,String,Text,ForeignKey,DateTime,Enum)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.database import Base


class ResearchTask(Base):
    __tablename__ = "research_tasks"

    id = Column(Integer,primary_key=True,index=True)

    project_id = Column(Integer,ForeignKey("research_projects.id"),nullable=False)

    title = Column(String(255),nullable=False)

    description = Column(Text,nullable=True)

    assignee_id = Column(Integer,ForeignKey("users.id"),nullable=True)

    status = Column(Enum("TODO","IN_PROGRESS","DONE",name="task_status"),
        nullable=False,
        default="TODO"
    )

    priority = Column(
        Enum("LOW","MEDIUM","HIGH",name="task_priority"),nullable=False,default="MEDIUM")

    due_date = Column(
        DateTime,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.now,
        nullable=False
    )

    # Task N-1 Project
    project = relationship(
        "ResearchProject",
        back_populates="tasks"
    )

    # Task N-1 User
    assignee = relationship(
        "User",
        back_populates="assigned_tasks"
    )