import sys
import io
import threading

from langchain_core.tools import tool

from config import settings


@tool
def python_repl(code: str) -> str:
    """执行 Python 代码。用于数据处理、计算、文件操作等。"""
    forbidden = ["os.system", "subprocess", "shutil.rmtree"]
    for f in forbidden:
        if f in code:
            return f"ERROR: 禁止使用 {f}"

    result = {"output": "", "error": None}

    def run():
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = io.StringIO()
        sys.stderr = io.StringIO()
        try:
            exec(code, {"__builtins__": __builtins__})
            stdout_val = sys.stdout.getvalue()
            stderr_val = sys.stderr.getvalue()
            result["output"] = stdout_val + stderr_val
        except Exception as e:
            result["error"] = f"{type(e).__name__}: {e}"
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

    thread = threading.Thread(target=run)
    thread.start()
    thread.join(timeout=settings.max_python_timeout)

    if thread.is_alive():
        return f"ERROR: 代码执行超时 ({settings.max_python_timeout}s)"
    if result["error"]:
        return f"ERROR: {result['error']}"
    return result["output"].strip() if result["output"].strip() else "(no output)"
