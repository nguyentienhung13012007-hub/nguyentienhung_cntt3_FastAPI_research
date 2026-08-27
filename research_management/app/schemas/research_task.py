from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


# =====================================================
# TASK STATUS
# =====================================================

class TaskStatus(str, Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


# =====================================================
# TASK PRIORITY
# =====================================================

class TaskPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# =====================================================
# CREATE TASK
#
# project_id KHÔNG để trong body
# project_id lấy từ URL:
# /research-projects/{project_id}/research-tasks
# =====================================================

class ResearchTaskCreate(BaseModel):

    title: str = Field(
        ...,
        min_length=1,
        max_length=255
    )

    description: str | None = None

    assignee_id: int | None = Field(
        default=None,
        ge=1
    )

    status: TaskStatus = TaskStatus.TODO

    priority: TaskPriority = TaskPriority.MEDIUM

    due_date: datetime | None = None


# =====================================================
# UPDATE TASK
#
# Chỉ update field được gửi
# =====================================================

class ResearchTaskUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    description: str | None = None

    assignee_id: int | None = Field(
        default=None,
        ge=1
    )

    status: TaskStatus | None = None

    priority: TaskPriority | None = None

    due_date: datetime | None = None


# =====================================================
# RESPONSE
# =====================================================

class ResearchTaskResponse(BaseModel):

    id: int

    project_id: int

    title: str

    description: str | None

    assignee_id: int | None

    status: TaskStatus

    priority: TaskPriority

    due_date: datetime | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )