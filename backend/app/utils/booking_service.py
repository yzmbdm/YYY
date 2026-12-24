"""预约核心逻辑：API 与 AI Agent 共用，保证校验规则一致。"""
from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from ..core.response import ApiException
from ..models import Booking, Equipment, Lab

ACTIVE_STATUSES = ("pending", "approved")


def _normalize_date(value: str) -> str:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except (ValueError, TypeError):
        raise ApiException("日期格式应为 YYYY-MM-DD")


def _normalize_time(value: str) -> str:
    try:
        return datetime.strptime(value, "%H:%M").strftime("%H:%M")
    except (ValueError, TypeError):
        raise ApiException("时间格式应为 HH:MM，例如 14:00")


def check_availability(db: Session, lab_id: int, booking_date: str,
                       start_time: str, end_time: str, exclude_id: int = None) -> tuple[bool, str]:
    """检查时段是否可预约，返回 (是否可约, 说明)。"""
    d = _normalize_date(booking_date)
    s = _normalize_time(start_time)
    e = _normalize_time(end_time)
    if d < date.today().isoformat():
        return False, "预约日期不能早于今天"
    if s >= e:
        return False, "结束时间必须晚于开始时间"
    if datetime.strptime(e, "%H:%M") - datetime.strptime(s, "%H:%M") > timedelta(hours=4):
        return False, "单次预约最长 4 小时"
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        return False, "实验室不存在"
    if lab.status != 1:
        return False, "该实验室已停用"
    if s < lab.open_time or e > lab.close_time:
        return False, f"不在开放时间内（{lab.open_time}-{lab.close_time}）"
    query = db.query(Booking).filter(
        Booking.lab_id == lab_id,
        Booking.booking_date == d,
        Booking.status.in_(ACTIVE_STATUSES),
        Booking.start_time < e,
        Booking.end_time > s,
    )
    if exclude_id:
        query = query.filter(Booking.id != exclude_id)
    if query.count() > 0:
        return False, "该时段已被预约或有待审核申请，请换个时段"
    return True, "可预约"


def create_booking(db: Session, user_id: int, lab_id: int, booking_date: str,
                   start_time: str, end_time: str, equipment_id: int = None, purpose: str = "") -> Booking:
    ok, reason = check_availability(db, lab_id, booking_date, start_time, end_time)
    if not ok:
        raise ApiException(reason)
    if equipment_id:
        eq = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        if not eq or eq.lab_id != lab_id:
            raise ApiException("设备不属于该实验室")
        if eq.status != 1:
            raise ApiException("该设备当前不可用")
    booking = Booking(
        user_id=user_id, lab_id=lab_id, equipment_id=equipment_id,
        booking_date=_normalize_date(booking_date),
        start_time=_normalize_time(start_time), end_time=_normalize_time(end_time),
        purpose=purpose or "", status="pending",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking
