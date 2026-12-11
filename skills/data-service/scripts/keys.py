#!/usr/bin/env python3
"""didiskill 的 key 保存工具：把 API key 存到本机，不进仓库、不进对话。

用法：
    python3 keys.py check <profile>          # 是否已配置（不打印明文）
    python3 keys.py set <profile>            # 交互式录入（隐藏输入）
    python3 keys.py set <profile> --stdin    # 从标准输入读（脚本化用）
    python3 keys.py path <profile>           # 打印保存位置
    python3 keys.py clear <profile>          # 删除本机保存的 key

保存位置：~/.didiskill/keys/<profile>.env，文件权限 0600，目录 0700。
调用前在同一个 shell 里导出（不会把明文回显到终端）：

    set -a; . ~/.didiskill/keys/kalodata.env; set +a
"""

import argparse
import getpass
import os
import stat
import sys
from pathlib import Path

PROFILES = {
    # profile -> (变量名, 去哪里生成, 说明)
    "kalodata": (
        "KALODATA_API_KEY",
        "https://www.kalodata.com/open-center/account",
        "KaloData 开放平台账号页生成；kalodata 与 kaloclip 共用同一把 key",
    ),
    "parrot": (
        "PARROT_DATA_TOKEN",
        "https://parrot.amorist.cn → 接入与凭证",
        "鹦鹉 AI 数据服务的接入凭证（Bearer），按家族授权",
    ),
}


def keys_dir() -> Path:
    root = Path(os.environ.get("DIDISKILL_HOME", Path.home() / ".didiskill"))
    d = root / "keys"
    d.mkdir(parents=True, exist_ok=True)
    try:
        d.chmod(0o700)
    except OSError:
        pass
    return d


def env_path(profile: str) -> Path:
    return keys_dir() / f"{profile}.env"


def var_name(profile: str, override: str | None) -> str:
    if override:
        return override
    if profile in PROFILES:
        return PROFILES[profile][0]
    return profile.upper().replace("-", "_") + "_API_KEY"


def mask(value: str) -> str:
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}…{value[-4:]}（{len(value)} 位）"


def read_saved(profile: str) -> dict:
    p = env_path(profile)
    out = {}
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        out[k.strip()] = v.strip()
    return out


def cmd_check(profile: str, var: str | None) -> int:
    name = var_name(profile, var)
    envval = os.environ.get(name, "").strip()
    if envval:
        print(f"{name}：已通过环境变量提供（{mask(envval)}）")
        return 0
    saved = read_saved(profile)
    value = saved.get(name, "").strip()
    if value:
        p = env_path(profile)
        mode = oct(stat.S_IMODE(p.stat().st_mode))
        print(f"{name}：已保存到 {p}（权限 {mode}，{mask(value)}）")
        print(f"调用前导出：set -a; . {p}; set +a")
        return 0
    where = PROFILES.get(profile, ("", "见该技能的说明", ""))
    print(f"{name}：未配置")
    print(f"生成位置：{where[1]}")
    if where[2]:
        print(f"说明：{where[2]}")
    print(f"保存：python3 {Path(__file__).name} set {profile}")
    return 1


def cmd_set(profile: str, var: str | None, use_stdin: bool) -> int:
    name = var_name(profile, var)
    if use_stdin:
        value = sys.stdin.read().strip()
    else:
        value = getpass.getpass(f"粘贴 {name}（输入不回显）：").strip()
    if not value:
        print("没有读到内容，未保存。", file=sys.stderr)
        return 1
    if any(c.isspace() for c in value):
        print("key 里不应含空白字符，请检查后重来。", file=sys.stderr)
        return 1
    p = env_path(profile)
    p.write_text(f"# didiskill key profile: {profile}\n{name}={value}\n", encoding="utf-8")
    p.chmod(0o600)
    print(f"已保存到 {p}（权限 0600，{mask(value)}）")
    print(f"下一步：set -a; . {p}; set +a 之后再跑命令")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="didiskill key 保存工具")
    ap.add_argument("action", choices=["check", "set", "path", "clear"])
    ap.add_argument("profile")
    ap.add_argument("--var", help="覆盖默认的变量名，例如 --var KALODATA_API_KEY")
    ap.add_argument("--stdin", action="store_true", help="从标准输入读 key，不交互")
    args = ap.parse_args()

    if args.action == "path":
        print(env_path(args.profile))
        return 0
    if args.action == "clear":
        p = env_path(args.profile)
        if p.exists():
            p.unlink()
            print(f"已删除 {p}")
        else:
            print(f"{p} 不存在")
        return 0
    if args.action == "check":
        return cmd_check(args.profile, args.var)
    return cmd_set(args.profile, args.var, args.stdin)


if __name__ == "__main__":
    raise SystemExit(main())