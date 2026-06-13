from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from auth import verify_token
from utils.session_manager import (
    list_sessions, load_session, create_session, delete_session, update_session_title,
)

router = APIRouter()


class CreateSessionRequest(BaseModel):
    title: str = "新对话"


class RenameSessionRequest(BaseModel):
    title: str


@router.get("/api/sessions")
async def get_sessions(_=Depends(verify_token)):
    sessions = await list_sessions()
    return {"sessions": sessions}


@router.get("/api/sessions/{session_id}")
async def get_session(session_id: str, _=Depends(verify_token)):
    data = await load_session(session_id)
    if not data:
        raise HTTPException(status_code=404, detail="Session not found")
    return data


@router.post("/api/sessions")
async def new_session(request: CreateSessionRequest, _=Depends(verify_token)):
    session = await create_session(request.title)
    return session


@router.delete("/api/sessions/{session_id}")
async def remove_session(session_id: str, _=Depends(verify_token)):
    success = await delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"success": True}


@router.patch("/api/sessions/{session_id}")
async def rename_session(session_id: str, request: RenameSessionRequest, _=Depends(verify_token)):
    await update_session_title(session_id, request.title)
    return {"success": True, "title": request.title}
