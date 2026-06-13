from pathlib import Path

from langchain_core.tools import tool

from config import BASE_DIR

ROOT_DIR = BASE_DIR
MAX_FILE_SIZE = 50 * 1024  # 50KB


@tool
def read_file(path: str) -> str:
    """读取指定路径的文件内容。路径相对于项目 backend 目录。"""
    try:
        target = (ROOT_DIR / path).resolve()
        if not str(target).startswith(str(ROOT_DIR)):
            return "ERROR: 路径越权访问被拒绝"
        if not target.exists():
            return f"ERROR: 文件不存在: {path}"
        if not target.is_file():
            return f"ERROR: 不是文件: {path}"
        if target.stat().st_size > MAX_FILE_SIZE:
            return f"ERROR: 文件过大 (>{MAX_FILE_SIZE // 1024}KB)"
        return target.read_text(encoding="utf-8")
    except Exception as e:
        return f"ERROR: {e}"
