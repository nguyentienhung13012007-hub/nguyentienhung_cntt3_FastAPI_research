from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    Request,
    HTTPException,
    status
)

from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from sqlalchemy.exc import (
    IntegrityError,
    SQLAlchemyError
)

from app.db.database import create_tables


# =====================================================
# IMPORT MODELS
# =====================================================

from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.models.research_task import ResearchTask


# =====================================================
# IMPORT ROUTERS
# =====================================================

from app.routers.auth import router as auth_router
from app.routers.users import router as user_router

from app.routers.research_project import (
    router as research_project_router
)

from app.routers.research_task import (
    router as research_task_router
)


# =====================================================
# LIFESPAN
# =====================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    create_tables()

    yield


# =====================================================
# FASTAPI APP
# =====================================================

app = FastAPI(
    title="Research Group Management API",
    description="API quản lý nhóm và đề tài nghiên cứu",
    version="1.0.0",
    lifespan=lifespan
)


# =====================================================
# HTTP EXCEPTION
#
# 400 / 401 / 403 / 404...
# =====================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    return JSONResponse(
        status_code=exc.status_code,

        content={
            "status_code": exc.status_code,
            "message": "Request failed",
            "detail": exc.detail
        },

        headers=exc.headers
    )


# =====================================================
# VALIDATION ERROR
#
# 422
# =====================================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    errors = []

    for error in exc.errors():

        location = error.get("loc", [])

        field = ".".join(
            str(item)
            for item in location
            if item != "body"
        )

        errors.append({
            "field": field,
            "message": error.get(
                "msg",
                "Invalid value"
            ),
            "type": error.get(
                "type",
                "validation_error"
            )
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,

        content={
            "status_code": 422,
            "message": "Validation failed",
            "detail": errors
        }
    )


# =====================================================
# DATABASE INTEGRITY ERROR
#
# Duplicate
# Foreign Key
# Constraint
# =====================================================

@app.exception_handler(IntegrityError)
async def integrity_error_handler(
    request: Request,
    exc: IntegrityError
):

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,

        content={
            "status_code": 400,
            "message": "Database error",
            "detail": "Invalid or duplicate data"
        }
    )


# =====================================================
# SQLALCHEMY ERROR
# =====================================================

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(
    request: Request,
    exc: SQLAlchemyError
):

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

        content={
            "status_code": 500,
            "message": "Database error",
            "detail": "Internal database error"
        }
    )


# =====================================================
# UNEXPECTED ERROR
#
# Tránh trả stack trace ra client
# =====================================================

@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
):

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

        content={
            "status_code": 500,
            "message": "Internal server error",
            "detail": "An unexpected error occurred"
        }
    )


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get(
    "/health",
    tags=["Health"]
)
def health_check():

    return {
        "status": "ok",
        "message": "API is running"
    }


# =====================================================
# ROUTERS
# =====================================================

app.include_router(
    auth_router
)

app.include_router(
    user_router
)

app.include_router(
    research_project_router
)

app.include_router(
    research_task_router
)