"""Pydantic 请求/响应模型。"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- 用户 ----------
class UserCreate(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    email: EmailStr
    password: str = Field(min_length=6, max_length=64)
    real_name: str = ""
    phone: str = ""
    student_id: str = ""
    role: str = "student"


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    real_name: Optional[str] = None
    phone: Optional[str] = None
    student_id: Optional[str] = None
    avatar: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserOut(ORMModel):
    id: int
    username: str
    email: str
    real_name: str = ""
    phone: str = ""
    student_id: str = ""
    avatar: str = ""
    role: str
    is_active: bool
    created_at: Optional[datetime] = None


class LoginRequest(BaseModel):
    username: str = Field(description="用户名或邮箱")
    password: str


class ChangePassword(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6)


# ---------- 实验室 ----------
class LabCreate(BaseModel):
    name: str
    code: str
    location: str = ""
    capacity: int = 30
    open_time: str = "08:00"
    close_time: str = "22:00"
    description: str = ""
    cover: str = ""
    status: int = 1


class LabUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    location: Optional[str] = None
    capacity: Optional[int] = None
    open_time: Optional[str] = None
    close_time: Optional[str] = None
    description: Optional[str] = None
    cover: Optional[str] = None
    status: Optional[int] = None


class LabOut(ORMModel):
    id: int
    name: str
    code: str
    location: str
    capacity: int
    open_time: str
    close_time: str
    description: str
    cover: str
    status: int
    created_at: Optional[datetime] = None


# ---------- 设备 ----------
class EquipmentCreate(BaseModel):
    lab_id: int
    name: str
    code: str
    model: str = ""
    quantity: int = 1
    status: int = 1
    description: str = ""


class EquipmentUpdate(BaseModel):
    lab_id: Optional[int] = None
    name: Optional[str] = None
    code: Optional[str] = None
    model: Optional[str] = None
    quantity: Optional[int] = None
    status: Optional[int] = None
    description: Optional[str] = None


class EquipmentOut(ORMModel):
    id: int
    lab_id: int
    name: str
    code: str
    model: str
    quantity: int
    status: int
    description: str
    lab_name: str = ""
    created_at: Optional[datetime] = None


# ---------- 预约 ----------
class BookingCreate(BaseModel):
    lab_id: int
    equipment_id: Optional[int] = None
    booking_date: str = Field(description="YYYY-MM-DD")
    start_time: str = Field(description="HH:MM")
    end_time: str = Field(description="HH:MM")
    purpose: str = ""


class BookingUpdate(BaseModel):
    status: Optional[str] = None
    review_note: Optional[str] = None


class BookingOut(ORMModel):
    id: int
    user_id: int
    lab_id: int
    equipment_id: Optional[int] = None
    booking_date: str
    start_time: str
    end_time: str
    purpose: str
    status: str
    review_note: str = ""
    user_name: str = ""
    lab_name: str = ""
    equipment_name: str = ""
    created_at: Optional[datetime] = None
