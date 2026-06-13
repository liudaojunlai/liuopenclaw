import re
from pathlib import Path

from config import BASE_DIR

SKILLS_DIR = BASE_DIR / "skills"
SNAPSHOT_PATH = BASE_DIR / "workspace" / "SKILLS_SNAPSHOT.md"


def parse_frontmatter(content: str) -> dict:
    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}
    meta = {}
    for line in match.group(1).strip().split("\n"):
        if ":" in line and not line.startswith(" ") and not line.startswith("-"):
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip()
    return meta


def scan_skills() -> list[dict]:
    skills = []
    if not SKILLS_DIR.exists():
        return skills
    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            continue
        content = skill_file.read_text(encoding="utf-8")
        meta = parse_frontmatter(content)
        if meta.get("name"):
            skills.append({
                "name": meta["name"],
                "description": meta.get("description", ""),
                "version": meta.get("version", "1.0.0"),
                "location": f"./skills/{skill_dir.name}/SKILL.md",
            })
    return skills


def generate_skills_snapshot() -> str:
    skills = scan_skills()
    if not skills:
        return "<available_skills>\n  (no skills installed)\n</available_skills>"
    lines = ["<available_skills>"]
    for s in skills:
        lines.append("  <skill>")
        lines.append(f"    <name>{s['name']}</name>")
        lines.append(f"    <description>{s['description']}</description>")
        lines.append(f"    <version>{s['version']}</version>")
        lines.append(f"    <location>{s['location']}</location>")
        lines.append("  </skill>")
    lines.append("</available_skills>")
    return "\n".join(lines)


def write_skills_snapshot():
    content = generate_skills_snapshot()
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(content, encoding="utf-8")
    return content
