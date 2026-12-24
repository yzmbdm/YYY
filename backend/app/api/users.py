"""用户管理 / 个人资料接口。"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.response import ApiException, ok
from ..core.security import get_current_admin, get_current_user, hash_password, verify_password
from ..database import get_db
from ..models import User
from ..schemas import ChangePassword, UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/api", tags=["用户"])


def _page(db: Session, keyword: Optional[str], page: int, size: int):
    query = db.query(User)
    if keyword:
        kw = f"%{keyword}%"
        query = query.filter(or_(User.username.like(kw), User.email.like(kw), User.real_name.like(kw)))
    total = query.count()
    items = query.order_by(User.id.desc()).offset((page - 1) * size).limit(size).all()
    return {"list": [UserOut.model_validate(u) for u in items], "total": total}


@router.get("/users")
def list_users(keyword: Optional[str] = None, page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100),
               db: Session = Depends(get_db), _admin: User = Depends(get_current_admin)):
    return ok(_page(db, keyword, page, size))


@router.post("/users")
def create_user(payload: UserCreate, db: Session = Depends(get_db),
                _admin: User = Depends(get_current_admin)):
    if db.query(User).filter(User.username == payload.username).first():
        raise ApiException("用户名已存在")
    if db.query(User).filter(User.email == payload.email).first():
        raise ApiException("邮箱已被注册")
    data = payload.model_dump()
    role = data.pop("role", "student")
    password = data.pop("password")
    user = User(**data, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(UserOut.model_validate(user), "创建成功")


@router.put("/users/{user_id}")
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db),
                _admin: User = Depends(get_current_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ApiException("用户不存在", code=404, status_code=404)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    db.commit()
    return ok(UserOut.model_validate(user), "更新成功")


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db),
                admin: User = Depends(get_current_admin)):
    if user_id == admin.id:
        raise ApiException("不能删除当前登录账号")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ApiException("用户不存在", code=404, status_code=404)
    db.delete(user)
    db.commit()
    return ok(None, "删除成功")


@router.get("/profile")
def get_profile(user: User = Depends(get_current_user)):
    return ok(UserOut.model_validate(user))


@router.put("/profile")
def update_profile(payload: UserUpdate, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    data = payload.model_dump(exclude_unset=True)
    data.pop("role", None)
    data.pop("is_active", None)
    if "email" in data and data["email"] and data["email"] != user.email:
        if db.query(User).filter(User.email == data["email"], User.id != user.id).first():
            raise ApiException("邮箱已被使用")
    for key, value in data.items():
        setattr(user, key, value)
    db.commit()
    return ok(UserOut.model_validate(user), "资料已更新")


@router.post("/profile/password")
def change_password(payload: ChangePassword, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    if not verify_password(payload.old_password, user.password_hash):
        raise ApiException("原密码错误")
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return ok(None, "密码修改成功")
