"""认证接口：注册、登录、当前用户。"""
from fastapi import APIRouter, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.response import ApiException, ok
from ..core.security import create_access_token, get_current_user, hash_password, verify_password
from ..database import get_db
from ..models import User
from ..schemas import LoginRequest, UserCreate, UserOut

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == payload.username).first():
        raise ApiException("用户名已存在")
    if db.query(User).filter(User.email == payload.email).first():
        raise ApiException("邮箱已被注册")
    data = payload.model_dump()
    role = data.pop("role", "student")
    password = data.pop("password")
    if role not in ("student", "admin"):
        role = "student"
    user = User(**data, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(UserOut.model_validate(user), "注册成功")


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        or_(User.username == payload.username, User.email == payload.username)
    ).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise ApiException("用户名或密码错误", code=1001)
    if not user.is_active:
        raise ApiException("账号已被禁用", code=1003)
    token = create_access_token(user.username)
    return ok({"token": token, "user": UserOut.model_validate(user)}, "登录成功")


@router.get("/me")
def current_user(user: User = Depends(get_current_user)):
    return ok(UserOut.model_validate(user))
