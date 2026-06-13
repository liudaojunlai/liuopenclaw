import os
import shlex
import subprocess

from langchain_core.tools import tool

from config import settings, BASE_DIR

BLOCKED_COMMANDS = [
    "rm -rf /", "rm -rf /*", "mkfs", "dd if=", ":(){ :|:& };:",
    "shutdown", "reboot", "halt", "poweroff",
    "chmod -R 777 /", "chown -R", "> /dev/sda",
]

WORKSPACE_DIR = str(BASE_DIR / "workspace")


@tool
def terminal(command: str) -> str:
    """在受限沙箱中执行 Shell 命令。工作目录为 workspace/。"""
    for blocked in BLOCKED_COMMANDS:
        if blocked in command:
            return f"ERROR: 命令被拦截 - 包含危险操作: {blocked}"

    os.makedirs(WORKSPACE_DIR, exist_ok=True)

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=settings.max_shell_timeout,
            cwd=WORKSPACE_DIR,
        )
        output = result.stdout + result.stderr
        return output.strip() if output.strip() else "(no output)"
    except subprocess.TimeoutExpired:
        return f"ERROR: 命令执行超时 ({settings.max_shell_timeout}s)"
    except Exception as e:
        return f"ERROR: {e}"
