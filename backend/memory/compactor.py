import re
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Tuple, List

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from config import settings, BASE_DIR
from utils.token_counter import count_tokens, truncate_to_budget

logger = logging.getLogger(__name__)

MEMORY_PATH = BASE_DIR / "memory" / "MEMORY.md"
ARCHIVE_PATH = BASE_DIR / "memory" / "MEMORY_ARCHIVE.md"

DATE_PATTERN = re.compile(
    r"^## \[(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})[日]?\]\s+(.+)", re.MULTILINE
)


def _parse_date(year: str, month: str, day: str) -> Optional[datetime]:
    try:
        return datetime(int(year), int(month), int(day))
    except ValueError:
        return None


def parse_entries(text: str) -> Tuple[Optional[str], List[dict]]:
    lines = text.split("\n")
    existing_summary = None
    entries = []
    current_entry = None
    in_summary = False
    summary_lines = []

    for line in lines:
        if line.strip() == "# Long-term Memory":
            continue
        if line.strip() == "## Summary":
            in_summary = True
            continue

        match = DATE_PATTERN.match(line)
        if match:
            in_summary = False
            if summary_lines:
                existing_summary = "\n".join(summary_lines).strip()
                summary_lines = []
            if current_entry:
                current_entry["content"] = current_entry["content"].strip()
                entries.append(current_entry)
            date = _parse_date(match.group(1), match.group(2), match.group(3))
            current_entry = {
                "date": date,
                "title": match.group(4),
                "content": "",
                "raw": line + "\n",
            }
        elif in_summary:
            summary_lines.append(line)
        elif current_entry:
            current_entry["content"] += line + "\n"
            current_entry["raw"] += line + "\n"

    if summary_lines:
        existing_summary = "\n".join(summary_lines).strip()
    if current_entry:
        current_entry["content"] = current_entry["content"].strip()
        entries.append(current_entry)

    return existing_summary, entries


def _classify_entries(entries: List[dict]) -> Tuple[list, list, list]:
    now = datetime.now()
    expiry_cutoff = now - timedelta(days=settings.memory_expiry_days)
    keep_cutoff = now - timedelta(days=settings.memory_keep_days)

    expired, to_summarize, recent = [], [], []
    for entry in entries:
        if entry["date"] is None:
            recent.append(entry)
        elif entry["date"] < expiry_cutoff:
            expired.append(entry)
        elif entry["date"] < keep_cutoff:
            to_summarize.append(entry)
        else:
            recent.append(entry)
    return expired, to_summarize, recent


def _summarize(existing_summary: Optional[str], entries: List[dict]) -> str:
    context = ""
    if existing_summary:
        context += f"现有摘要:\n{existing_summary}\n\n"
    context += "需要压缩的记忆条目:\n"
    for e in entries:
        context += e["raw"] + "\n"

    llm = ChatOpenAI(
        model=settings.llm_model,
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
    )
    prompt = (
        "将以下记忆内容合并为一段简洁的摘要。保留关键事实、用户偏好和重要决策。"
        "使用与原文相同的语言。直接输出摘要内容，不要加标题或前缀。\n\n"
        f"{context}"
    )
    response = llm.invoke([HumanMessage(content=prompt)])
    summary = response.content.strip()
    return truncate_to_budget(summary, settings.memory_summary_max_tokens)


def _archive(entries: List[dict]) -> None:
    if not entries:
        return
    content = "\n".join(e["raw"] for e in entries)
    with open(ARCHIVE_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n---\nArchived: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write(content)


def compact_memory_sync() -> None:
    if not MEMORY_PATH.exists():
        return
    text = MEMORY_PATH.read_text(encoding="utf-8")
    if count_tokens(text) < settings.memory_compact_threshold:
        return

    existing_summary, entries = parse_entries(text)
    if not entries:
        return

    expired, to_summarize, recent = _classify_entries(entries)
    if not expired and not to_summarize:
        return

    _archive(expired + to_summarize)

    try:
        new_summary = _summarize(existing_summary, to_summarize) if to_summarize else existing_summary
    except Exception as e:
        logger.warning(f"Memory compaction skipped due to LLM error: {e}")
        return

    parts = ["# Long-term Memory\n"]
    if new_summary:
        parts.append(f"## Summary\n\n{new_summary}\n")
    for entry in recent:
        parts.append(entry["raw"])

    MEMORY_PATH.write_text("\n".join(parts), encoding="utf-8")
