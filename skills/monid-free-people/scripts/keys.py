#!/usr/bin/env python3
"""本地密钥存取（Monid 免费社媒 API）。

只做三件事：写入、检查、指出文件位置。密钥不打印明文。

用法：
  python3 keys.py set monid          # 交互式输入（不回显）
  python3 keys.py set monid --stdin  # 从标准输入读 NAME=VALUE，每行一个
  python3 keys.py check monid
  python3 keys.py path monid
"""

import argparse
import getpass
import os
import stat
import sys
from pathlib import Path

HOME = Path(os.environ.get("DIDISKILL_HOME") or (Path.home() / ".didiskill"))
KEYS_DIR = HOME / "keys"

PROFILES = {
    "monid": {
        "vars": ["MONID_API_KEY"],
        "where": "https://app.monid.ai/access/api-keys（只显示一次，形如 monid_live_...）",
        "note": "Monid 免费社媒 / 找人 API 的 Bearer key（两个技能共用同一份）",
    }
}


def key_file(profile):
    return KEYS_DIR / f"{profile}.env"


def mask(value):
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}…{value[-4:]}（{len(value)} 位）"


def parse_env(path):
    data = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def write_env(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "# 由 keys.py 写入，勿提交到任何仓库\n" + "".join(f"{k}={v}\n" for k, v in data.items())
    path.write_text(body, encoding="utf-8")
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)


def cmd_set(args):
    profile = args.profile
    if profile not in PROFILES:
        sys.exit(f"未知 profile：{profile}（可选：{', '.join(PROFILES)}）")
    spec = PROFILES[profile]
    path = key_file(profile)
    current = parse_env(path)
    new = dict(current)

    if args.stdin:
        for raw in sys.stdin:
            raw = raw.strip()
            if not raw or raw.startswith("#"):
                continue
            if "=" not in raw:
                sys.exit("每行需要 NAME=VALUE 形式")
            k, v = raw.split("=", 1)
            k = k.strip()
            if k not in spec["vars"]:
                sys.exit(f"{k} 不属于 profile {profile}（应为 {', '.join(spec['vars'])}）")
            new[k] = v.strip()
    else:
        print(f"profile: {profile} —— {spec['note']}")
        print(f"获取地址：{spec['where']}")
        for name in spec["vars"]:
            hint = f"（已存 {mask(current[name])}，回车保留）" if name in current else ""
            value = getpass.getpass(f"{name}{hint}: ").strip()
            if value:
                new[name] = value
            elif name not in new:
                sys.exit(f"{name} 为空，未写入")

    write_env(path, new)
    print(f"已保存到 {path}（权限 0600）")
    for name in spec["vars"]:
        print(f"  {name} = {mask(new[name])}")
    print(f"导出：set -a; . {path}; set +a")


def cmd_check(args):
    profile = args.profile
    if profile not in PROFILES:
        sys.exit(f"未知 profile：{profile}")
    path = key_file(profile)
    data = parse_env(path)
    spec = PROFILES[profile]
    ok = True
    if not path.exists():
        print(f"未配置：{path} 不存在")
        ok = False
    for name in spec["vars"]:
        if data.get(name):
            print(f"{name}：已配置（{mask(data[name])}）")
        else:
            print(f"{name}：缺失")
            ok = False
    print(f"文件：{path}")
    if not ok:
        print("下一步：python3 scripts/keys.py set monid")
        sys.exit(1)


def cmd_path(args):
    print(key_file(args.profile))


def cmd_profiles(_args):
    for name, spec in PROFILES.items():
        path = key_file(name)
        state = "已配置" if all(parse_env(path).get(v) for v in spec["vars"]) else "未配置"
        print(f"{name:8} {state}  {path}")


def main():
    parser = argparse.ArgumentParser(description="Monid 免费社媒 API 的本地密钥工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("set", help="写入密钥")
    p.add_argument("profile")
    p.add_argument("--stdin", action="store_true", help="从标准输入读 NAME=VALUE")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("check", help="检查密钥是否齐全")
    p.add_argument("profile")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("path", help="打印密钥文件路径")
    p.add_argument("profile")
    p.set_defaults(func=cmd_path)

    p = sub.add_parser("profiles", help="列出全部 profile")
    p.set_defaults(func=cmd_profiles)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()