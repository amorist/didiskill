#!/usr/bin/env python3
"""列出本仓库已登记的技能，供 didiskill 调度台发现候选。

用法：
    python3 skills/didiskill/scripts/list-skills.py          # 表格
    python3 skills/didiskill/scripts/list-skills.py --json   # 机器可读

权威源是仓库根的 .claude-plugin/marketplace.json；只有登记在案的
source 指向 ./skills/<名字> 的条目才会进入候选，其余忽略。
缺少 SKILL.md 或 frontmatter 名称与登记名不一致的副本会被标出。
"""

import json
import re
import sys
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def read_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}
    out = {}
    for line in lines[1:end]:
        m = re.match(r"^(name|description):\s*(.+)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def main() -> int:
    root = repo_root()
    manifest = root / ".claude-plugin" / "marketplace.json"
    if not manifest.exists():
        print("找不到 .claude-plugin/marketplace.json", file=sys.stderr)
        return 1

    data = json.loads(manifest.read_text(encoding="utf-8"))
    rows = []
    for plugin in data.get("plugins", []):
        source = (plugin.get("source") or "").strip()
        m = re.match(r"^\./skills/([^/]+)/?$", source)
        if not m:
            continue  # 聚合入口等非单技能条目跳过
        name = m.group(1)
        skill_md = root / "skills" / name / "SKILL.md"
        if not skill_md.exists():
            rows.append({"name": name, "status": "缺少 SKILL.md"})
            continue
        fm = read_frontmatter(skill_md)
        status = ""
        if fm.get("name") and fm["name"] != name:
            status = f"名称不一致：frontmatter 为 {fm['name']}"
        rows.append(
            {
                "name": name,
                "description": fm.get("description", plugin.get("description", "")),
                "status": status,
            }
        )

    if "--json" in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0

    print(f"# {data.get('name', 'skills')} · {len(rows)} 个技能\n")
    for row in rows:
        print(f"- `{row['name']}`")
        if row.get("description"):
            print(f"  {row['description']}")
        if row.get("status"):
            print(f"  ⚠ {row['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())