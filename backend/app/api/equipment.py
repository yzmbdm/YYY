"""设备管理接口。"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..core.response import ApiException, ok
from ..core.security import get_current_admin
from ..database import get_db
from ..models import Booking, Equipment, Lab, User
from ..schemas import EquipmentCreate, EquipmentOut, EquipmentUpdate

router = APIRouter(prefix="/api/equipments", tags=["设备"])


def _out(db: Session, item: Equipment) -> EquipmentOut:
    data = EquipmentOut.model_validate(item)
    lab = db.query(Lab).filter(Lab.id == item.lab_id).first()
    data.lab_name = lab.name if lab else ""
    return data


@router.get("")
def list_equipments(lab_id: Optional[int] = None, keyword: Optional[str] = None,
                    page: int = Query(1, ge=1), size: int = Query(100, ge=1, le=100),
                    db: Session = Depends(get_db)):
    query = db.query(Equipment)
    if lab_id:
        query = query.filter(Equipment.lab_id == lab_id)
    if keyword:
        kw = f"%{keyword}%"
        query = query.filter(or_(Equipment.name.like(kw), Equipment.code.like(kw), Equipment.model.like(kw)))
    total = query.count()
    items = query.order_by(Equipment.id.desc()).offset((page - 1) * size).limit(size).all()
    return ok({"list": [_out(db, i) for i in items], "total": total})


@router.post("")
def create_equipment(payload: EquipmentCreate, db: Session = Depends(get_db),
                     _admin: User = Depends(get_current_admin)):
    if not db.query(Lab).filter(Lab.id == payload.lab_id).first():
        raise ApiException("所属实验室不存在")
    if db.query(Equipment).filter(Equipment.code == payload.code).first():
        raise ApiException("设备编号已存在")
    item = Equipment(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return ok(_out(db, item), "创建成功")


@router.put("/{equipment_id}")
def update_equipment(equipment_id: int, payload: EquipmentUpdate, db: Session = Depends(get_db),
                     _admin: User = Depends(get_current_admin)):
    item = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not item:
        raise ApiException("设备不存在", code=404, status_code=404)
    data = payload.model_dump(exclude_unset=True)
    if "code" in data and db.query(Equipment).filter(
            Equipment.code == data["code"], Equipment.id != equipment_id).first():
        raise ApiException("设备编号已存在")
    for key, value in data.items():
        setattr(item, key, value)
    db.commit()
    return ok(_out(db, item), "更新成功")


@router.delete("/{equipment_id}")
def delete_equipment(equipment_id: int, db: Session = Depends(get_db),
                     _admin: User = Depends(get_current_admin)):
    item = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not item:
        raise ApiException("设备不存在", code=404, status_code=404)
    if db.query(Booking).filter(Booking.equipment_id == equipment_id).count():
        raise ApiException("该设备存在预约记录，不能删除")
    db.delete(item)
    db.commit()
    return ok(None, "删除成功")
