#!/usr/bin/env python3
"""列出本仓库已登记的技能，并汇总各自的接手字段（didiskill-handoff）。

用法：
    python3 skills/didiskill/scripts/list-skills.py            # 文本清单
    python3 skills/didiskill/scripts/list-skills.py --json     # 机器可读
    python3 skills/didiskill/scripts/list-skills.py --strict   # 缺接手字段时返回 1

权威源是仓库根的 .claude-plugin/marketplace.json：只有 source 指向
./skills/<名字> 的条目进入候选（兼容旧的三层 ./skills/<类>/<名字>），
调度台自身（source 为 ./，名字 didi）不在候选内。
"""

import json
import re
import sys
from pathlib import Path

HANDOFF_KEY = "didiskill-handoff"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def frontmatter(path: Path) -> dict:
    """解析 SKILL.md 的 frontmatter：name、description、metadata.didiskill-handoff。"""
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines or lines[0].strip() != "---":
        return {}
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return {}

    out = {"handoff": []}
    in_meta = False
    in_handoff = False
    for raw in lines[1:end]:
        line = raw.rstrip()
        if not line.strip():
            continue
        if re.match(r"^(name|description):", line):
            key, _, value = line.partition(":")
            out[key.strip()] = value.strip()
            in_meta = in_handoff = False
            continue
        if re.match(r"^metadata:\s*$", line):
            in_meta, in_handoff = True, False
            continue
        if in_meta and re.match(r"^\s{2}" + HANDOFF_KEY + r":\s*$", line):
            in_handoff = True
            continue
        if in_handoff:
            m = re.match(r"^\s{4}-\s*(.*)$", line)
            if m:
                out["handoff"].append(m.group(1).strip().strip('"').strip("'"))
            else:
                in_handoff = False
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
        m = re.match(r"^\./skills/(?:[^/]+/)?([^/]+)/?$", source)
        if not m:
            continue
        name = m.group(1)
        flat = root / "skills" / name / "SKILL.md"
        matches = [flat] if flat.exists() else list((root / "skills").glob(f"*/{name}/SKILL.md"))
        skill_md = matches[0] if matches else flat
        problems = []
        fm = {}
        if not skill_md.exists():
            problems.append("缺少 SKILL.md")
        else:
            fm = frontmatter(skill_md)
            if fm.get("name") and fm["name"] != name:
                problems.append(f"名称不一致：frontmatter 为 {fm['name']}")
            if not fm.get("handoff"):
                problems.append("缺少 metadata.didiskill-handoff")
        rows.append(
            {
                "name": name,
                "description": fm.get("description", plugin.get("description", "")),
                "handoff": fm.get("handoff", []),
                "problems": problems,
            }
        )

    if "--json" in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(f"# {data.get('name', 'skills')} · {len(rows)} 个候选技能\n")
        for row in rows:
            print(f"## {row['name']}")
            if row["description"]:
                print(row["description"])
            for line in row["handoff"]:
                print(f"- {line}")
            for p in row["problems"]:
                print(f"⚠ {p}")
            print()

    if "--strict" in sys.argv and any(row["problems"] for row in rows):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())