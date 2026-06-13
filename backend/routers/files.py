from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from auth import verify_token
from config import BASE_DIR
from utils.file_lock import file_lock

router = APIRouter()


def _safe_path(relative: str) -> Path:
    target = (BASE_DIR / relative).resolve()
    if not str(target).startswith(str(BASE_DIR)):
        raise HTTPException(status_code=403, detail="Path traversal denied")
    return target


@router.get("/api/files")
async def read_file(path: str, _=Depends(verify_token)):
    target = _safe_path(path)
    if not target.exists():
        raise HTTPException(status_code=404, detail="File not found")
    if not target.is_file():
        raise HTTPException(status_code=400, detail="Not a file")
    content = target.read_text(encoding="utf-8")
    stat = target.stat()
    return {
        "path": path,
        "content": content,
        "size_bytes": stat.st_size,
    }


class FileSaveRequest(BaseModel):
    path: str
    content: str


@router.post("/api/files")
async def save_file(request: FileSaveRequest, _=Depends(verify_token)):
    target = _safe_path(request.path)
    if len(request.content.encode()) > 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (>1MB)")
    target.parent.mkdir(parents=True, exist_ok=True)
    async with file_lock.acquire(request.path):
        target.write_text(request.content, encoding="utf-8")
    return {"success": True, "path": request.path}
