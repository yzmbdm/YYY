"""智能实验室预约系统 - FastAPI 入口。"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from .api import auth, bookings, chat, equipment, labs, upload, users
from .config import settings
from .core.response import (
    ApiException,
    api_exception_handler,
    http_exception_handler,
    ok,
    unexpected_exception_handler,
    validation_exception_handler,
)
from .database import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Vue3 + FastAPI + LangGraph 智能实验室预约系统",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.CORS_ORIGINS == "*" else settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(ApiException, api_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unexpected_exception_handler)

Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/static/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

for router in (
    auth.router, users.router, labs.router, equipment.router,
    bookings.router, upload.router, chat.router,
):
    app.include_router(router)


@app.get("/")
def index():
    return ok({"name": settings.APP_NAME, "version": "1.0.0", "docs": "/docs"})


@app.get("/health")
def health():
    return ok({"status": "ok"})
