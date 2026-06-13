import asyncio
import json
import time
from typing import AsyncGenerator

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from config import settings
from tools import all_tools
from utils.prompt_builder import build_system_prompt
from utils.session_manager import load_session, save_messages, update_session_title

_cached_agent = None
_cache_time = 0
_CACHE_TTL = 60  # rebuild agent every 60s to pick up prompt changes


def _get_agent():
    global _cached_agent, _cache_time
    now = time.time()
    if _cached_agent is None or (now - _cache_time) > _CACHE_TTL:
        llm = ChatOpenAI(
            model=settings.llm_model,
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key,
            streaming=True,
        )
        system_prompt = build_system_prompt()
        _cached_agent = create_react_agent(model=llm, tools=all_tools, prompt=system_prompt)
        _cache_time = now
    return _cached_agent


async def run_agent_stream(message: str, session_id: str) -> AsyncGenerator[dict, None]:
    """运行 Agent 并以 SSE 事件流形式 yield 结果。"""
    agent = _get_agent()

    session_data = await load_session(session_id)
    messages = []
    if session_data and session_data.get("messages"):
        for msg in session_data["messages"]:
            if msg["role"] == "user":
                messages.append({"role": "user", "content": msg["content"]})
            elif msg["role"] == "assistant":
                messages.append({"role": "assistant", "content": msg["content"]})

    messages.append({"role": "user", "content": message})

    final_content = ""
    retries = 0
    max_retries = 3
    delays = [1, 2, 4]

    while retries <= max_retries:
        try:
            async for event in agent.astream_events(
                {"messages": messages},
                version="v2",
            ):
                kind = event.get("event", "")
                data = event.get("data", {})

                if kind == "on_chat_model_stream":
                    chunk = data.get("chunk")
                    if chunk and hasattr(chunk, "content") and chunk.content:
                        final_content += chunk.content
                        yield {"type": "token", "data": {"content": chunk.content}}

                elif kind == "on_tool_start":
                    tool_name = event.get("name", "")
                    tool_input = data.get("input", {})
                    yield {"type": "tool_call", "data": {"tool": tool_name, "input": tool_input}}

                elif kind == "on_tool_end":
                    tool_name = event.get("name", "")
                    output = data.get("output", "")
                    if hasattr(output, "content"):
                        output = output.content
                    yield {"type": "tool_result", "data": {"tool": tool_name, "output": str(output)[:2000], "success": True}}

            break  # success
        except Exception as e:
            retries += 1
            if retries > max_retries:
                yield {"type": "error", "data": {"code": "llm_error", "message": str(e)}}
                return
            await asyncio.sleep(delays[retries - 1])

    # Save conversation
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).isoformat()
    session_messages = session_data["messages"] if session_data else []
    session_messages.append({"role": "user", "content": message, "timestamp": now})
    session_messages.append({"role": "assistant", "content": final_content, "timestamp": now})
    await save_messages(session_id, session_messages)

    # 自动生成标题（仅第一轮对话时）
    if session_data and session_data.get("title") in ("新对话", ""):
        title = message[:20].replace("\n", " ")
        await update_session_title(session_id, title)

    yield {"type": "done", "data": {"finish_reason": "stop"}}
