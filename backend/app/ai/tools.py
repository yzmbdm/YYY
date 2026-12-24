"""Tool Calling 工具集：让大模型能够查询实时业务数据、执行预约。"""
import json
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy import or_

from ..database import SessionLocal
from ..models import Booking, Equipment, Lab
from ..utils.booking_service import check_availability, create_booking
from .rag import search


def _dump(data) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


def resolve_lab_id(keyword: str) -> Optional[int]:
    """把用户口中的实验室名称/编号解析成数据库 ID，模糊匹配。"""
    if not keyword:
        return None
    db = SessionLocal()
    try:
        lab = db.query(Lab).filter(
            or_(Lab.name.like(f"%{keyword}%"), Lab.code.like(f"%{keyword}%"))
        ).first()
        return lab.id if lab else None
    finally:
        db.close()


@tool
def list_labs_tool(keyword: str = "") -> str:
    """查询实验室列表。可传关键词按名称、编号或位置模糊搜索，返回实验室的 id、名称、位置、开放时间和状态。"""
    db = SessionLocal()
    try:
        query = db.query(Lab)
        if keyword:
            query = query.filter(or_(
                Lab.name.like(f"%{keyword}%"), Lab.code.like(f"%{keyword}%"),
                Lab.location.like(f"%{keyword}%"),
            ))
        labs = query.filter(Lab.status == 1).all()
        return _dump([{
            "id": lab.id, "name": lab.name, "code": lab.code, "location": lab.location,
            "capacity": lab.capacity, "open_time": lab.open_time, "close_time": lab.close_time,
        } for lab in labs])
    finally:
        db.close()


@tool
def list_equipments_tool(keyword: str = "", lab_id: Optional[int] = None) -> str:
    """查询设备列表。可按设备名称/编号关键词和所属实验室 id 过滤，返回设备 id、名称、型号、数量和所属实验室。"""
    db = SessionLocal()
    try:
        query = db.query(Equipment).filter(Equipment.status == 1)
        if keyword:
            query = query.filter(or_(
                Equipment.name.like(f"%{keyword}%"), Equipment.code.like(f"%{keyword}%"),
                Equipment.model.like(f"%{keyword}%"),
            ))
        if lab_id:
            query = query.filter(Equipment.lab_id == lab_id)
        items = query.all()
        return _dump([{
            "id": eq.id, "name": eq.name, "code": eq.code, "model": eq.model,
            "quantity": eq.quantity, "lab_id": eq.lab_id,
        } for eq in items])
    finally:
        db.close()


@tool
def check_lab_availability_tool(lab_id: int, booking_date: str,
                                start_time: str, end_time: str) -> str:
    """检查某实验室在指定日期和时段是否可预约。日期格式 YYYY-MM-DD，时间格式 HH:MM。"""
    db = SessionLocal()
    try:
        ok, reason = check_availability(db, lab_id, booking_date, start_time, end_time)
        return _dump({"available": ok, "reason": reason})
    finally:
        db.close()


@tool
def my_bookings_tool(user_id: int, status: str = "") -> str:
    """查询指定用户的预约记录，可按状态 pending/approved/rejected/cancelled 过滤。"""
    db = SessionLocal()
    try:
        query = db.query(Booking).filter(Booking.user_id == user_id)
        if status:
            query = query.filter(Booking.status == status)
        rows = query.order_by(Booking.booking_date.desc()).all()
        return _dump([{
            "id": b.id, "lab_id": b.lab_id, "date": b.booking_date,
            "start": b.start_time, "end": b.end_time, "status": b.status,
            "purpose": b.purpose, "review_note": b.review_note,
        } for b in rows])
    finally:
        db.close()


@tool
def create_booking_tool(user_id: int, lab_id: int, booking_date: str,
                        start_time: str, end_time: str,
                        purpose: str = "", equipment_id: Optional[int] = None) -> str:
    """真正提交实验室预约。仅在用户已明确确认、且信息齐全时调用；返回预约 id 与状态。"""
    db = SessionLocal()
    try:
        booking = create_booking(
            db, user_id, lab_id, booking_date, start_time, end_time, equipment_id, purpose
        )
        return _dump({
            "success": True, "booking_id": booking.id, "status": booking.status,
            "date": booking.booking_date, "start": booking.start_time, "end": booking.end_time,
        })
    except Exception as exc:
        return _dump({"success": False, "reason": str(exc)})
    finally:
        db.close()


@tool
def search_knowledge_tool(query: str) -> str:
    """检索实验室规则知识库，用于回答预约规则、开放时间、设备使用规范等问题。"""
    hits = search(query, k=3)
    return _dump([{"source": h["source"], "content": h["content"]} for h in hits])


ALL_TOOLS = [
    list_labs_tool, list_equipments_tool, check_lab_availability_tool,
    my_bookings_tool, create_booking_tool, search_knowledge_tool,
]
