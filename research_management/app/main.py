from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from app.db.database import create_tables


# =====================================================
# IMPORT MODELS
# =====================================================

# Import tất cả models để SQLAlchemy
# nhận diện đầy đủ các bảng và relationship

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


# =====================================================
# LIFESPAN
# =====================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Chạy khi server khởi động
    create_tables()

    yield

    # Chạy khi server tắt
    # Hiện tại chưa cần xử lý gì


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
# HTTP EXCEPTION HANDLER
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

app.include_router(auth_router)

app.include_router(user_router)

app.include_router(
    research_project_router
)