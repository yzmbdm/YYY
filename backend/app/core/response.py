"""统一响应格式：{"code": 0, "msg": "success", "data": ...}"""
from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException


class ApiException(Exception):
    """业务异常，code 建议使用正数。"""

    def __init__(self, msg: str = "操作失败", code: int = 1, status_code: int = 400):
        self.msg = msg
        self.code = code
        self.status_code = status_code
        super().__init__(msg)


def ok(data: Any = None, msg: str = "success") -> dict:
    return {"code": 0, "msg": msg, "data": jsonable_encoder(data)}


def fail(msg: str = "操作失败", code: int = 1, data: Any = None) -> dict:
    return {"code": code, "msg": msg, "data": jsonable_encoder(data)}


async def api_exception_handler(_request, exc: ApiException):
    return JSONResponse(
        status_code=exc.status_code,
        content=fail(exc.msg, exc.code),
    )


async def http_exception_handler(_request, exc: StarletteHTTPException):
    detail = exc.detail
    if isinstance(detail, dict):
        content = fail(detail.get("msg", "请求失败"), detail.get("code", exc.status_code), detail.get("data"))
    else:
        content = fail(str(detail), exc.status_code)
    return JSONResponse(status_code=exc.status_code, content=content)


async def validation_exception_handler(_request, exc: RequestValidationError):
    errors = exc.errors()
    first = errors[0] if errors else {}
    loc = ".".join(str(x) for x in first.get("loc", [])[1:]) or "参数"
    return JSONResponse(status_code=422, content=fail(f"参数错误：{loc} {first.get('msg', '')}", 422))


async def unexpected_exception_handler(_request, exc: Exception):
    if isinstance(exc, SQLAlchemyError):
        return JSONResponse(status_code=500, content=fail("数据库操作失败", 500))
    return JSONResponse(status_code=500, content=fail(f"服务器内部错误：{exc}", 500))
