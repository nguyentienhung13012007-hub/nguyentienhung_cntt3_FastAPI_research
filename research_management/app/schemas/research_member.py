from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


class ResearchMemberRole(str, Enum):
    OWNER = "OWNER"
    MEMBER = "MEMBER"


# =========================
# CREATE MEMBER
# =========================

class ResearchMemberCreate(BaseModel):

    user_id: int


# =========================
# RESPONSE
# =========================

class ResearchMemberResponse(BaseModel):

    project_id: int
    user_id: int
    role: ResearchMemberRole
    joined_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )