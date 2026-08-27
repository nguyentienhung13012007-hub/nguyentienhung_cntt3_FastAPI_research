from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


# =========================
# CREATE
# =========================

class ResearchProjectCreate(BaseModel):

    name: str = Field(
        min_length=1,
        max_length=255
    )

    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError(
                "Project name cannot be empty"
            )

        return value


# =========================
# UPDATE
# =========================

class ResearchProjectUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None):

        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError(
                "Project name cannot be empty"
            )

        return value


# =========================
# RESPONSE
# =========================

class ResearchProjectResponse(BaseModel):

    id: int
    name: str
    description: str | None
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )