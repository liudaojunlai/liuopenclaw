import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from config import BASE_DIR
from utils.file_lock import file_lock

SESSIONS_DIR = BASE_DIR / "sessions"


def _session_path(session_id: str) -> Path:
    return SESSIONS_DIR / f"{session_id}.json"


async def create_session(title: str = "新对话") -> dict:
    session_id = str(uuid.uuid4())[:8]
    now = datetime.now(timezone.utc).isoformat()
    data = {
        "session_id": session_id,
        "title": title,
        "created_at": now,
        "updated_at": now,
        "messages": [],
    }
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    async with file_lock.acquire(session_id):
        _session_path(session_id).write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return data


async def load_session(session_id: str) -> Optional[dict]:
    path = _session_path(session_id)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


async def save_messages(session_id: str, messages: list[dict]):
    path = _session_path(session_id)
    if not path.exists():
        await create_session("新对话")
    async with file_lock.acquire(session_id):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["messages"] = messages
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2))


async def list_sessions() -> list[dict]:
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    sessions = []
    for f in sorted(SESSIONS_DIR.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            sessions.append({
                "session_id": data["session_id"],
                "title": data.get("title", ""),
                "created_at": data.get("created_at", ""),
                "updated_at": data.get("updated_at", ""),
                "message_count": len(data.get("messages", [])),
            })
        except (json.JSONDecodeError, KeyError):
            continue
    return sessions


async def delete_session(session_id: str) -> bool:
    path = _session_path(session_id)
    if path.exists():
        path.unlink()
        return True
    return False


async def update_session_title(session_id: str, title: str):
    path = _session_path(session_id)
    if not path.exists():
        return
    async with file_lock.acquire(session_id):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["title"] = title
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
