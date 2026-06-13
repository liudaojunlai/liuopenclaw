import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from auth import verify_token
from graph.agent import run_agent_stream
from utils.session_manager import create_session, load_session

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    session_id: str = ""
    stream: bool = True


@router.post("/api/chat")
async def chat(request: ChatRequest, _=Depends(verify_token)):
    session_id = request.session_id
    if not session_id:
        session = await create_session()
        session_id = session["session_id"]

    session_data = await load_session(session_id)
    if not session_data:
        await create_session()

    async def event_generator():
        async for event in run_agent_stream(request.message, session_id):
            yield f"event: {event['type']}\ndata: {json.dumps(event['data'], ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Session-Id": session_id},
    )
