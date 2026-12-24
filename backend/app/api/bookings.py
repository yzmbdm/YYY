"""预约接口：提交、我的预约、审核、取消。"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..core.response import ApiException, ok
from ..core.security import get_current_admin, get_current_user
from ..database import get_db
from ..models import Booking, Equipment, Lab, User
from ..schemas import BookingCreate, BookingOut, BookingUpdate
from ..utils.booking_service import create_booking

router = APIRouter(prefix="/api/bookings", tags=["预约"])


def _out(db: Session, b: Booking) -> BookingOut:
    data = BookingOut.model_validate(b)
    user = db.query(User).filter(User.id == b.user_id).first()
    lab = db.query(Lab).filter(Lab.id == b.lab_id).first()
    data.user_name = user.real_name or user.username if user else ""
    data.lab_name = lab.name if lab else ""
    if b.equipment_id:
        eq = db.query(Equipment).filter(Equipment.id == b.equipment_id).first()
        data.equipment_name = eq.name if eq else ""
    return data


@router.post("")
def submit_booking(payload: BookingCreate, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    booking = create_booking(
        db, user.id, payload.lab_id, payload.booking_date,
        payload.start_time, payload.end_time, payload.equipment_id, payload.purpose,
    )
    return ok(_out(db, booking), "预约提交成功，等待管理员审核")


@router.get("/mine")
def my_bookings(status: Optional[str] = None, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    query = db.query(Booking).filter(Booking.user_id == user.id)
    if status:
        query = query.filter(Booking.status == status)
    items = query.order_by(Booking.booking_date.desc(), Booking.id.desc()).all()
    return ok([_out(db, i) for i in items])


@router.get("")
def all_bookings(status: Optional[str] = None, user_id: Optional[int] = None,
                 lab_id: Optional[int] = None, db: Session = Depends(get_db),
                 _admin: User = Depends(get_current_admin)):
    query = db.query(Booking)
    if status:
        query = query.filter(Booking.status == status)
    if user_id:
        query = query.filter(Booking.user_id == user_id)
    if lab_id:
        query = query.filter(Booking.lab_id == lab_id)
    items = query.order_by(Booking.booking_date.desc(), Booking.id.desc()).all()
    return ok([_out(db, i) for i in items])


@router.post("/{booking_id}/review")
def review_booking(booking_id: int, payload: BookingUpdate, db: Session = Depends(get_db),
                   admin: User = Depends(get_current_admin)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise ApiException("预约不存在", code=404, status_code=404)
    if booking.status != "pending":
        raise ApiException("只能审核待审核的预约")
    status = (payload.status or "").lower()
    if status not in ("approved", "rejected"):
        raise ApiException("审核结果只能是 approved 或 rejected")
    from ..utils.booking_service import check_availability
    if status == "approved":
        can, reason = check_availability(
            db, booking.lab_id, booking.booking_date, booking.start_time,
            booking.end_time, exclude_id=booking.id,
        )
        if not can:
            raise ApiException(reason)
    booking.status = status
    booking.review_note = payload.review_note or ("审核通过" if status == "approved" else "审核驳回")
    booking.reviewed_by = admin.id
    booking.reviewed_at = datetime.now()
    db.commit()
    return ok(_out(db, booking), "审核完成")


@router.post("/{booking_id}/cancel")
def cancel_booking(booking_id: int, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise ApiException("预约不存在", code=404, status_code=404)
    if booking.user_id != user.id:
        raise ApiException("只能取消自己的预约", status_code=403)
    if booking.status not in ("pending", "approved"):
        raise ApiException("该预约当前状态不可取消")
    booking.status = "cancelled"
    booking.review_note = "用户主动取消"
    db.commit()
    return ok(_out(db, booking), "已取消")


@router.delete("/{booking_id}")
def delete_booking(booking_id: int, db: Session = Depends(get_db),
                   _admin: User = Depends(get_current_admin)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise ApiException("预约不存在", code=404, status_code=404)
    db.delete(booking)
    db.commit()
    return ok(None, "删除成功")
