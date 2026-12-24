"""演示数据：首次启动自动写入，可通过 INIT_DEMO_DATA=false 关闭。"""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from .core.security import hash_password
from .models import Booking, Equipment, Lab, User


def seed_demo_data(db: Session) -> None:
    if db.query(User).count() > 0:
        return

    admin = User(
        username="admin", email="admin@lab.com", password_hash=hash_password("admin123"),
        real_name="实验室管理员", role="admin", student_id="T00001", phone="13800000001",
    )
    students = [
        User(username="student", email="student@lab.com", password_hash=hash_password("123456"),
             real_name="张同学", role="student", student_id="20240001", phone="13800000002"),
        User(username="lily", email="lily@lab.com", password_hash=hash_password("123456"),
             real_name="李莉", role="student", student_id="20240002", phone="13800000003"),
        User(username="tom", email="tom@lab.com", password_hash=hash_password("123456"),
             real_name="汤姆", role="student", student_id="20240003", phone="13800000004"),
    ]
    db.add_all([admin, *students])
    db.flush()

    lab_data = [
        ("人工智能实验室", "LAB-AI-01", "科技楼 A301", 40, "08:00", "22:00",
         "配备 GPU 工作站，支持深度学习模型训练。预约需注明项目用途，单次最长 4 小时。"),
        ("网络安全实验室", "LAB-NET-02", "科技楼 B205", 30, "09:00", "21:00",
         "隔离内网环境，用于网络攻防与渗透测试实验。禁止外接存储设备。"),
        ("物联网实验室", "LAB-IOT-03", "工程楼 C102", 35, "08:30", "20:30",
         "提供单片机、传感器与嵌入式开发套件，适合课程设计和创新实践。"),
        ("机器人实验室", "LAB-ROBOT-04", "工程楼 C305", 25, "10:00", "21:00",
         "配备机械臂与移动机器人平台，使用前需通过安全培训。"),
        ("云计算实验室", "LAB-CLOUD-05", "信息楼 D401", 50, "08:00", "23:00",
         "提供云服务器与容器环境，支持大数据与分布式系统实验。"),
        ("电子电路实验室", "LAB-EE-06", "工程楼 A108", 30, "09:00", "18:00",
         "基础电路焊接与测试环境，需自备元器件，注意用电安全。"),
    ]
    labs = [
        Lab(name=n, code=c, location=loc, capacity=cap, open_time=ot, close_time=ct,
            description=desc, status=1)
        for n, c, loc, cap, ot, ct, desc in lab_data
    ]
    db.add_all(labs)
    db.flush()

    equipment_data = [
        (0, "GPU 工作站", "EQ-GPU-001", "RTX 4090 / 64G", 8),
        (0, "深度学习服务器", "EQ-SRV-002", "4×A100", 2),
        (1, "网络协议分析仪", "EQ-NET-001", "Wireshark Pro", 6),
        (1, "渗透测试靶机", "EQ-NET-002", "Kali-VM", 10),
        (2, "物联网开发套件", "EQ-IOT-001", "STM32F4", 20),
        (2, "传感器实验箱", "EQ-IOT-002", " SensorKit-V3", 15),
        (3, "六轴机械臂", "EQ-ROB-001", "UR3e", 3),
        (3, "移动机器人底盘", "EQ-ROB-002", "TurtleBot4", 5),
        (4, "云服务器账号", "EQ-CLD-001", "8C16G", 30),
        (5, "数字示波器", "EQ-EE-001", "DSO-2000", 12),
        (5, "焊台", "EQ-EE-002", "936A", 15),
    ]
    equipments = [
        Equipment(lab_id=labs[i].id, name=n, code=c, model=m, quantity=q, status=1)
        for i, n, c, m, q in equipment_data
    ]
    db.add_all(equipments)
    db.flush()

    today = date.today()
    d = lambda n: (today + timedelta(days=n)).isoformat()  # noqa: E731
    bookings = [
        Booking(user_id=students[0].id, lab_id=labs[0].id, equipment_id=equipments[0].id,
                booking_date=d(1), start_time="14:00", end_time="16:00",
                purpose="课程项目模型训练", status="approved"),
        Booking(user_id=students[1].id, lab_id=labs[2].id, equipment_id=equipments[4].id,
                booking_date=d(2), start_time="09:00", end_time="11:00",
                purpose="物联网课程设计", status="pending"),
        Booking(user_id=students[2].id, lab_id=labs[4].id,
                booking_date=d(3), start_time="19:00", end_time="21:00",
                purpose="分布式系统实验", status="rejected", review_note="该时段已安排课程"),
        Booking(user_id=students[0].id, lab_id=labs[1].id,
                booking_date=d(4), start_time="10:00", end_time="12:00",
                purpose="安全竞赛训练", status="cancelled"),
    ]
    db.add_all(bookings)
    db.commit()
