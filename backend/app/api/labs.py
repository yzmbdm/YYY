"""实验室管理接口。"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.response import ApiException, ok
from ..core.security import get_current_admin
from ..database import get_db
from ..models import Booking, Lab, User
from ..schemas import LabCreate, LabOut, LabUpdate

router = APIRouter(prefix="/api/labs", tags=["实验室"])


@router.get("")
def list_labs(keyword: Optional[str] = None, status: Optional[int] = None,
              page: int = Query(1, ge=1), size: int = Query(100, ge=1, le=100),
              db: Session = Depends(get_db)):
    query = db.query(Lab)
    if keyword:
        kw = f"%{keyword}%"
        query = query.filter(or_(Lab.name.like(kw), Lab.code.like(kw), Lab.location.like(kw)))
    if status is not None:
        query = query.filter(Lab.status == status)
    total = query.count()
    items = query.order_by(Lab.id.desc()).offset((page - 1) * size).limit(size).all()
    return ok({"list": [LabOut.model_validate(i) for i in items], "total": total})


@router.get("/{lab_id}")
def get_lab(lab_id: int, db: Session = Depends(get_db)):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise ApiException("实验室不存在", code=404, status_code=404)
    return ok(LabOut.model_validate(lab))


@router.post("")
def create_lab(payload: LabCreate, db: Session = Depends(get_db),
               _admin: User = Depends(get_current_admin)):
    if db.query(Lab).filter(Lab.code == payload.code).first():
        raise ApiException("实验室编号已存在")
    lab = Lab(**payload.model_dump())
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return ok(LabOut.model_validate(lab), "创建成功")


@router.put("/{lab_id}")
def update_lab(lab_id: int, payload: LabUpdate, db: Session = Depends(get_db),
               _admin: User = Depends(get_current_admin)):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise ApiException("实验室不存在", code=404, status_code=404)
    data = payload.model_dump(exclude_unset=True)
    if "code" in data and db.query(Lab).filter(Lab.code == data["code"], Lab.id != lab_id).first():
        raise ApiException("实验室编号已存在")
    for key, value in data.items():
        setattr(lab, key, value)
    db.commit()
    return ok(LabOut.model_validate(lab), "更新成功")


@router.delete("/{lab_id}")
def delete_lab(lab_id: int, db: Session = Depends(get_db),
               _admin: User = Depends(get_current_admin)):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise ApiException("实验室不存在", code=404, status_code=404)
    if db.query(Booking).filter(Booking.lab_id == lab_id).count():
        raise ApiException("该实验室存在预约记录，不能删除")
    db.delete(lab)
    db.commit()
    return ok(None, "删除成功")
