"""文件上传接口：图片 / 附件保存到本地 uploads 目录。"""
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile

from ..config import settings
from ..core.response import ApiException, ok
from ..core.security import get_current_user
from ..models import User

router = APIRouter(prefix="/api/upload", tags=["文件"])

ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".doc", ".docx"}
MAX_SIZE = 10 * 1024 * 1024


@router.post("")
async def upload_file(file: UploadFile = File(...), _user: User = Depends(get_current_user)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXT:
        raise ApiException("不支持的文件类型")
    content = await file.read()
    if len(content) > MAX_SIZE:
        raise ApiException("文件大小不能超过 10MB")
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{suffix}"
    (upload_dir / filename).write_bytes(content)
    return ok({"filename": filename, "url": f"/static/uploads/{filename}"}, "上传成功")
