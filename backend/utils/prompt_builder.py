from pathlib import Path

from config import BASE_DIR
from utils.token_counter import truncate_to_budget
from memory.compactor import compact_memory_sync

WORKSPACE_DIR = BASE_DIR / "workspace"
MEMORY_DIR = BASE_DIR / "memory"

PROMPT_FILES = [
    ("SKILLS_SNAPSHOT.md", WORKSPACE_DIR / "SKILLS_SNAPSHOT.md", 2000),
    ("SOUL.md", WORKSPACE_DIR / "SOUL.md", 1500),
    ("IDENTITY.md", WORKSPACE_DIR / "IDENTITY.md", 500),
    ("USER.md", WORKSPACE_DIR / "USER.md", 1000),
    ("AGENTS.md", WORKSPACE_DIR / "AGENTS.md", 2000),
    ("MEMORY.md", MEMORY_DIR / "MEMORY.md", 3000),
]

MAX_TOTAL_TOKENS = 10000


def build_system_prompt() -> str:
    compact_memory_sync()
    parts = []
    for name, path, budget in PROMPT_FILES:
        if not path.exists():
            continue
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            continue
        content = truncate_to_budget(content, budget)
        parts.append(content)
    return "\n\n---\n\n".join(parts)
