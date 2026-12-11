#!/usr/bin/env python3
"""grok bot 大学的本地知识库：从 learn.grok.com 同步内容，供检索与问答使用。

用法：
    python3 scripts/kb.py list                  # 线上有哪些资源（读 sitemap）
    python3 scripts/kb.py check                 # 线上 vs 本地缓存：新增 / 下架 / 上次同步时间
    python3 scripts/kb.py sync                  # 只补缺失或新增的页面
    python3 scripts/kb.py sync --all             # 全量重拉（内容可能已更新）
    python3 scripts/kb.py sync --only grok-bot-best-practices
    python3 scripts/kb.py search "routine"       # 本地全文搜索
    python3 scripts/kb.py show article-grok-bot-best-practices
    python3 scripts/kb.py stats                 # 缓存概况

缓存位置：~/.didiskill/grok-kb/（可用 DIDISKILL_HOME 改根目录），正文不写进仓库。
站点是全 JS 渲染的 SPA，直接请求只能拿到空壳，所以正文走 r.jina.ai 取渲染后的 Markdown；
sitemap 与 r.jina.ai 都走环境变量里的代理（HTTPS_PROXY / HTTP_PROXY / ALL_PROXY）。
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

SITE = "https://learn.grok.com"
SITEMAP = f"{SITE}/sitemap.xml"
RENDER = "https://r.jina.ai/"
TIMEOUT = 45
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def cache_dir() -> Path:
    root = Path(os.environ.get("DIDISKILL_HOME", Path.home() / ".didiskill"))
    d = root / "grok-kb"
    d.mkdir(parents=True, exist_ok=True)
    return d


def manifest_path() -> Path:
    return cache_dir() / "manifest.json"


def load_manifest() -> dict:
    p = manifest_path()
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_manifest(m: dict) -> None:
    manifest_path().write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def opener() -> urllib.request.OpenerDirector:
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") \
        or os.environ.get("ALL_PROXY") or os.environ.get("all_proxy")
    if proxy:
        return urllib.request.build_opener(
            urllib.request.ProxyHandler({"http": proxy, "https": proxy})
        )
    return urllib.request.build_opener()


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/plain,text/markdown,text/html"})
    with opener().open(req, timeout=TIMEOUT) as r:
        return r.read().decode("utf-8", "replace")


def slug_for(url: str) -> str:
    path = url.rstrip("/")
    tail = path.split("/")[-1] if path.count("/") > 2 else "index"
    if "/learn/article/" in url:
        return "article-" + tail
    if "/courses/" in url:
        return "course-" + tail
    if "/pages/" in url:
        return "page-" + tail
    return tail or "index"


def sitemap_urls() -> list[str]:
    xml = get(SITEMAP)
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    return [u.strip() for u in urls if u.strip()]


def clean(text: str) -> str:
    """去掉 r.jina.ai 的外壳与站点导航，只留正文。"""
    if "Markdown Content:" in text:
        text = text.split("Markdown Content:", 1)[1]
    lines = text.split("\n")
    # 去掉头部导航：提到 Browse all resources 的那几行到第一个一级标题之间
    start = 0
    for i, line in enumerate(lines[:200]):
        if line.startswith("# ") and not line.startswith("## "):
            start = i
            break
    body = lines[start:]
    # 去掉尾部页脚
    end = len(body)
    for i, line in enumerate(body):
        if re.match(r"^\s*©\s*\d{4}\s+SpaceX", line):
            end = i
            break
    body = body[:end]
    out = "\n".join(body).strip()
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out


def fetch_page(url: str) -> str:
    raw = get(RENDER + url)
    return clean(raw)


def cmd_list(_args) -> int:
    urls = sitemap_urls()
    print(f"# learn.grok.com 线上资源 · {len(urls)} 个页面\n")
    for u in urls:
        print(f"{slug_for(u):58s} {u}")
    return 0


def cmd_check(_args) -> int:
    urls = sitemap_urls()
    remote = {slug_for(u): u for u in urls}
    local = load_manifest()
    added = sorted(set(remote) - set(local))
    removed = sorted(set(local) - set(remote))
    times = [v.get("fetched_at", "") for v in local.values() if v.get("fetched_at")]
    last = max(times) if times else "从未同步"
    print(f"线上 {len(remote)} 个页面｜本地缓存 {len(local)} 个｜上次同步：{last}")
    print(f"新增 {len(added)}：" + ("、".join(added) if added else "无"))
    print(f"下架 {len(removed)}：" + ("、".join(removed) if removed else "无"))
    if added or removed:
        print("\n建议执行：python3 scripts/kb.py sync")
    else:
        print("\n建议：结构已对齐；要确认正文有没有改动，用 sync --all")
    return 0


def cmd_sync(args) -> int:
    urls = sitemap_urls()
    remote = {slug_for(u): u for u in urls}
    local = load_manifest()
    if args.only:
        targets = {s: remote[s] for s in args.only if s in remote}
        missing = [s for s in args.only if s not in remote]
        if missing:
            print("线上没有这些 slug：" + "、".join(missing), file=sys.stderr)
            return 1
    elif args.all:
        targets = remote
    else:
        targets = {s: u for s, u in remote.items() if s not in local}
        if not targets:
            print("本地已齐，无需同步；要重拉全部用 sync --all")
            return 0

    ok, fail = 0, []
    for i, (slug, url) in enumerate(sorted(targets.items()), 1):
        print(f"[{i}/{len(targets)}] {slug} …", end=" ", flush=True)
        try:
            body = fetch_page(url)
        except Exception as e:  # noqa: BLE001
            print(f"失败：{type(e).__name__}: {e}")
            fail.append(slug)
            continue
        if len(body) < 200:
            print(f"内容过短（{len(body)} 字），跳过")
            fail.append(slug)
            continue
        (cache_dir() / f"{slug}.md").write_text(body + "\n", encoding="utf-8")
        local[slug] = {
            "url": url,
            "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "chars": len(body),
            "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest()[:16],
        }
        save_manifest(local)
        print(f"{len(body)} 字")
        if i < len(targets):
            time.sleep(0.6)

    print(f"\n完成：成功 {ok + len(targets) - len(fail)}，失败 {len(fail)}")
    if fail:
        print("失败清单：" + "、".join(fail))
        print("常见原因：站点慢或代理没开（HTTPS_PROXY）。可单独重试：sync --only <slug>")
        return 1
    return 0


def cmd_search(args) -> int:
    words = [w.lower() for w in args.words if w.strip()]
    if not words:
        print("用法：kb.py search <关键词> [关键词...]", file=sys.stderr)
        return 1
    hits = 0
    for f in sorted(cache_dir().glob("*.md")):
        text = f.read_text(encoding="utf-8")
        lines = text.split("\n")
        matched = []
        for n, line in enumerate(lines, 1):
            low = line.lower()
            if all(w in low for w in words):
                matched.append((n, line.strip()))
        if not matched:
            continue
        hits += 1
        title = next((l.lstrip("# ").strip() for l in lines if l.startswith("# ")), f.stem)
        print(f"\n## {title}  （{f.stem}）")
        for n, line in matched[:6]:
            print(f"  {n}: {line[:200]}")
    if not hits:
        print(f"本地没有命中「{' '.join(args.words)}」。先同步：python3 scripts/kb.py sync")
        return 1
    print(f"\n命中 {hits} 个页面")
    return 0


def cmd_show(args) -> int:
    p = cache_dir() / f"{args.slug}.md"
    if not p.exists():
        print(f"本地没有 {args.slug}。先同步：python3 scripts/kb.py sync --only {args.slug}", file=sys.stderr)
        return 1
    print(p.read_text(encoding="utf-8"))
    return 0


def cmd_stats(_args) -> int:
    files = sorted(cache_dir().glob("*.md"))
    if not files:
        print(f"缓存为空：{cache_dir()}\n先执行 python3 scripts/kb.py sync")
        return 0
    total = sum(len(f.read_text(encoding="utf-8")) for f in files)
    m = load_manifest()
    times = [v.get("fetched_at", "") for v in m.values() if v.get("fetched_at")]
    print(f"缓存目录：{cache_dir()}")
    print(f"页面 {len(files)} 个｜正文 {total // 1000} 千字｜上次同步：{max(times) if times else '未知'}")
    for f in files:
        print(f"  {f.stem:56s} {f.stat().st_size // 1000} KB")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="grok bot 大学知识库")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(func=cmd_list)
    sub.add_parser("check").set_defaults(func=cmd_check)
    p_sync = sub.add_parser("sync")
    p_sync.add_argument("--all", action="store_true", help="全量重拉")
    p_sync.add_argument("--only", nargs="+", metavar="SLUG", help="只拉指定页面")
    p_sync.set_defaults(func=cmd_sync)
    p_search = sub.add_parser("search")
    p_search.add_argument("words", nargs="+")
    p_search.set_defaults(func=cmd_search)
    p_show = sub.add_parser("show")
    p_show.add_argument("slug")
    p_show.set_defaults(func=cmd_show)
    sub.add_parser("stats").set_defaults(func=cmd_stats)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())