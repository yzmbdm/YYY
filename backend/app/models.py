"""业务数据表模型：用户、实验室、设备、预约。"""
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False, comment="用户名")
    email = Column(String(128), unique=True, index=True, nullable=False, comment="邮箱")
    password_hash = Column(String(256), nullable=False)
    real_name = Column(String(64), default="", comment="姓名")
    phone = Column(String(32), default="", comment="手机号")
    student_id = Column(String(64), default="", comment="学号")
    avatar = Column(String(256), default="", comment="头像")
    role = Column(String(16), default="student", index=True, comment="student/admin")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    bookings = relationship("Booking", back_populates="user")


class Lab(Base):
    __tablename__ = "labs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False, index=True, comment="实验室名称")
    code = Column(String(64), unique=True, index=True, nullable=False, comment="实验室编号")
    location = Column(String(128), default="", comment="位置")
    capacity = Column(Integer, default=30, comment="人数上限")
    open_time = Column(String(16), default="08:00", comment="开放时间")
    close_time = Column(String(16), default="22:00", comment="关闭时间")
    description = Column(Text, default="", comment="简介与使用规则")
    cover = Column(String(256), default="", comment="封面图")
    status = Column(Integer, default=1, comment="1启用 0停用")
    created_at = Column(DateTime, server_default=func.now())

    equipments = relationship("Equipment", back_populates="lab")
    bookings = relationship("Booking", back_populates="lab")


class Equipment(Base):
    __tablename__ = "equipments"

    id = Column(Integer, primary_key=True, index=True)
    lab_id = Column(Integer, ForeignKey("labs.id"), nullable=False, index=True)
    name = Column(String(128), nullable=False, index=True)
    code = Column(String(64), unique=True, index=True, nullable=False)
    model = Column(String(128), default="", comment="型号")
    quantity = Column(Integer, default=1, comment="数量")
    status = Column(Integer, default=1, comment="1可用 0不可用")
    description = Column(Text, default="")
    created_at = Column(DateTime, server_default=func.now())

    lab = relationship("Lab", back_populates="equipments")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    lab_id = Column(Integer, ForeignKey("labs.id"), nullable=False, index=True)
    equipment_id = Column(Integer, ForeignKey("equipments.id"), nullable=True, index=True)
    booking_date = Column(String(16), nullable=False, index=True, comment="YYYY-MM-DD")
    start_time = Column(String(16), nullable=False, comment="HH:MM")
    end_time = Column(String(16), nullable=False, comment="HH:MM")
    purpose = Column(String(256), default="", comment="预约用途")
    status = Column(String(16), default="pending", index=True,
                    comment="pending/approved/rejected/cancelled")
    review_note = Column(String(256), default="", comment="审核意见")
    reviewed_by = Column(Integer, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="bookings")
    lab = relationship("Lab")
    equipment = relationship("Equipment")
