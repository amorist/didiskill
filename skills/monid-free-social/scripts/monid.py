#!/usr/bin/env python3
"""Monid 免费社媒 API 客户端（provider=sft 的 /free/ 社媒端点）。

覆盖 Reddit、TikTok、YouTube、Instagram，共 21 个端点；
LinkedIn 找人、领英资料、邮箱补全在隔壁的 monid-free-people 技能里。

所有请求带 maxCost=0，付费端点会被网关直接拒。

用法：
  python3 monid.py whoami
  python3 monid.py list
  python3 monid.py inspect /free/tiktok/search
  python3 monid.py run /free/tiktok/search --data '{"query":"claude code","postedWithin":"this-month","sortBy":"most-liked"}'
  python3 monid.py quota
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = "https://api.monid.ai"
PROVIDER = "sft"
KEY_PATH = Path(os.environ.get("DIDISKILL_HOME") or (Path.home() / ".didiskill")) / "keys" / "monid.env"

SOCIAL_PREFIXES = ("/free/reddit/", "/free/tiktok/", "/free/youtube/",
                   "/free/instagram/", "/free/x/", "/free/linkedin/")
LIMITS = {"social_hour": 50, "social_day": 200, "sft_day": 300}

CATALOG = [
    ("/free/tiktok/search", "TikTok 搜索：关键词 + 时间窗 + 排序，最多 20 条"),
    ("/free/tiktok/profile", "TikTok 账号资料：粉丝、点赞、作品数、简介"),
    ("/free/tiktok/videos", "TikTok 账号最近作品，最多 10 条"),
    ("/free/tiktok/video", "TikTok 单条视频详情：点赞、评论、分享、播放、话题"),
    ("/free/tiktok/comments", "TikTok 视频一级评论，最多 20 条"),
    ("/free/tiktok/transcript", "TikTok 视频口播逐字稿（带时间戳分段）"),
    ("/free/instagram/profile", "IG 账号资料：粉丝、关注、作品数、外链"),
    ("/free/instagram/posts", "IG 最近帖子：默认 12 条，最多 36 条"),
    ("/free/instagram/reels", "IG Reels：每页最多 12 条，用 nextCursor 翻页"),
    ("/free/instagram/comments", "IG 帖子一级评论，最多 50 条"),
    ("/free/reddit/search", "Reddit 搜索：全词匹配，最多 10 条"),
    ("/free/reddit/subreddit-posts", "版块帖子：可按 top / new / 时间窗，最多 25 条"),
    ("/free/reddit/post", "Reddit 单帖详情：分数、赞踩比、评论数"),
    ("/free/reddit/comments", "Reddit 帖子评论，最多 25 条"),
    ("/free/reddit/user", "Reddit 账号资料：总 karma、发帖/评论 karma"),
    ("/free/youtube/search", "YouTube 搜索：相关度排序，最多 10 条"),
    ("/free/youtube/video", "YouTube 单视频详情：描述、播放、点赞、评论"),
    ("/free/youtube/transcript", "YouTube 字幕逐字稿（可指定语言）"),
    ("/free/youtube/comments", "YouTube 视频评论，最多 20 条"),
    ("/free/youtube/channel", "YouTube 频道资料：订阅数、视频数"),
    ("/free/youtube/channel-videos", "YouTube 频道最近视频，最多 10 条"),
]


def load_key():
    key = os.environ.get("MONID_API_KEY", "").strip()
    if key:
        return key
    if KEY_PATH.exists():
        for line in KEY_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("MONID_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def request(method, path, payload=None, timeout=90, idempotency_key=None, retries=2):
    key = load_key()
    if not key:
        sys.exit(
            "还没有配置 Monid API key。\n"
            "1) 打开 https://app.monid.ai/access/api-keys 创建一个 key（只显示一次）\n"
            "2) python3 scripts/keys.py set monid\n"
            "3) python3 scripts/monid.py whoami 验证"
        )
    url = BASE + path
    data = json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None

    attempt = 0
    while True:
        attempt += 1
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", f"Bearer {key}")
        if data:
            req.add_header("Content-Type", "application/json")
        if idempotency_key:
            req.add_header("idempotency-key", idempotency_key)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8", "replace") or "{}")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            try:
                return e.code, json.loads(body)
            except json.JSONDecodeError:
                return e.code, {"raw": body}
        except (urllib.error.URLError, ConnectionResetError, TimeoutError) as e:
            # 连接被重置或超时：带幂等键重发，网关不会重复计费
            if attempt > retries or not idempotency_key:
                sys.exit(f"网络失败：{e}\n直连不稳时加代理：HTTPS_PROXY=http://127.0.0.1:7890")
            time.sleep(1.5 * attempt)


def poll_run(run_id, deadline_s=300, interval=4):
    """异步端点先返回 READY/RUNNING，轮询到终态为止。"""
    start = time.time()
    while True:
        code, res = request("GET", f"/v1/runs/{run_id}")
        if code != 200:
            die(code, res)
        st = res.get("status")
        if st not in ("READY", "RUNNING", "STOPPING"):
            return res
        waited = int(time.time() - start)
        if waited > deadline_s:
            print(f"仍在运行（{st}），runId={run_id}；稍后用 GET /v1/runs/{run_id} 取结果", file=sys.stderr)
            sys.exit(1)
        print(f"… {st}，已等 {waited}s", file=sys.stderr)
        time.sleep(interval)


def die(code, body):
    msg = body.get("message") or body.get("errorCode") or str(body)[:300]
    extra = body.get("errorCode", "")
    print(f"HTTP {code}｜{extra}｜{msg}", file=sys.stderr)
    if code == 401:
        print("key 无效或已撤销：去 https://app.monid.ai/access/api-keys 重新生成，再跑 keys.py set monid", file=sys.stderr)
    elif code == 429:
        print("免费额度用完了：等 UTC 零点重置（北京时间 08:00），或换成付费端点", file=sys.stderr)
    elif code == 402:
        print("钱包余额不足；免费端点在额度内不该走到这里", file=sys.stderr)
    sys.exit(1)


def cmd_whoami(_args):
    code, body = request("GET", "/v1/auth/whoami")
    if code != 200:
        die(code, body)
    user = body.get("user") or {}
    ws = body.get("workspace") or {}
    print(f"账号：{user.get('email') or user.get('username') or user.get('userId')}")
    print(f"工作区：{ws.get('name') or ws.get('slug') or '（无）'}  {ws.get('workspaceId', '')}")
    scopes = (body.get("credential") or {}).get("scopes") or []
    print(f"key 权限：{', '.join(scopes) if scopes else '（未返回）'}")


def cmd_list(_args):
    for ep, desc in CATALOG:
        print(f"{ep:32} {desc}")
    print(f"\n共 {len(CATALOG)} 个免费社媒端点，provider 固定为 {PROVIDER}，单价 $0。")


def cmd_inspect(args):
    code, body = request("POST", "/v1/inspect", {"provider": PROVIDER, "endpoint": args.endpoint})
    if code != 200:
        die(code, body)
    print(json.dumps(body, ensure_ascii=False, indent=2))


def cmd_run(args):
    raw = args.data
    if raw.startswith("@"):
        raw = Path(raw[1:]).read_text(encoding="utf-8")
    payload_input = json.loads(raw) if raw.strip() else {}
    body = {
        "provider": PROVIDER,
        "endpoint": args.endpoint,
        "maxCost": args.max_cost,
        "input": payload_input,
    }
    if args.tag:
        body["tag"] = args.tag
    if args.dry_run:
        print(json.dumps({"POST": "/v1/run", "body": body}, ensure_ascii=False, indent=2))
        return

    timeout = 180 if args.slow else 120
    code, res = request("POST", "/v1/run", body, timeout=timeout, idempotency_key=uuid.uuid4().hex)
    if res.get("status") in ("READY", "RUNNING", "STOPPING") or (code == 202 and res.get("runId")):
        res = poll_run(res["runId"])
    http_status = (res.get("providerResponse") or {}).get("httpStatus")
    is_run = bool(res.get("runId"))

    if code not in (200, 202):
        if is_run and http_status == 404:
            print("404：目标不存在、已删除或没有匹配结果。这类空结果不计入免费额度。")
            return
        die(code, res)
    if args.raw:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    if res.get("status") == "BLOCKED":
        reason = res.get("reason") or (res.get("hints") or {})
        print(f"被拦下（BLOCKED）：{json.dumps(reason, ensure_ascii=False)}", file=sys.stderr)
        sys.exit(1)
    if http_status == 404:
        print("404：目标不存在、已删除或没有匹配结果。这类空结果不计入免费额度。")
        return

    out = res.get("output")
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已写入 {args.out}（run {res.get('runId','')}，HTTP {http_status}）")
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def list_runs(since, max_pages=6):
    items, cursor = [], None
    for _ in range(max_pages):
        q = "/v1/runs?limit=100"
        if cursor:
            q += "&cursor=" + urllib.parse.quote(cursor)
        code, body = request("GET", q)
        if code != 200:
            die(code, body)
        page = body.get("items") or []
        items.extend(page)
        cursor = body.get("cursor")
        if not cursor or not page:
            break
        if parse_ts(page[-1]["createdAt"]) < since:
            break
    return items


def cmd_quota(args):
    now = datetime.now(timezone.utc)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    hour_start = now - timedelta(hours=1)
    runs = list_runs(day_start)
    social_day = social_hour = sft_day = 0
    per_endpoint = {}
    for r in runs:
        if r.get("provider") != PROVIDER:
            continue
        ep = r.get("endpoint") or ""
        if not ep.startswith("/free/"):
            continue
        created = parse_ts(r["createdAt"])
        if created < day_start or (r.get("resultCount") or 0) <= 0:
            continue
        sft_day += 1
        per_endpoint[ep] = per_endpoint.get(ep, 0) + 1
        if ep.startswith(SOCIAL_PREFIXES):
            social_day += 1
            if created >= hour_start:
                social_hour += 1

    result = {
        "now_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "resets_at_utc": (day_start + timedelta(days=1)).strftime("%Y-%m-%d %H:%MZ"),
        "social": {
            "used_hour": social_hour, "left_hour": max(LIMITS["social_hour"] - social_hour, 0),
            "limit_hour": LIMITS["social_hour"],
            "used_day": social_day, "left_day": max(LIMITS["social_day"] - social_day, 0),
            "limit_day": LIMITS["social_day"],
        },
        "sft_all": {
            "used_day": sft_day, "left_day": max(LIMITS["sft_day"] - sft_day, 0),
            "limit_day": LIMITS["sft_day"],
        },
        "by_endpoint": dict(sorted(per_endpoint.items(), key=lambda kv: -kv[1])),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    s = result["social"]
    print(f"时间：{result['now_utc']}（UTC）｜重置：{result['resets_at_utc']}，北京时间次日 08:00")
    print("社交端点（Reddit / TikTok / YouTube / Instagram 共用）")
    print(f"  本小时  已用 {s['used_hour']:>3} / {s['limit_hour']}    剩余 {s['left_hour']}")
    print(f"  今日    已用 {s['used_day']:>3} / {s['limit_day']}    剩余 {s['left_day']}")
    print(f"全部 sft 免费端点今日：已用 {result['sft_all']['used_day']} / {result['sft_all']['limit_day']}，剩余 {result['sft_all']['left_day']}")
    if per_endpoint:
        print("今日明细：")
        for ep, n in per_endpoint.items():
            print(f"  {ep:32} {n}")
    print("说明：空白结果（404 / 无匹配）不计入额度；统计基于工作区运行记录，跨设备共享。")


def main():
    parser = argparse.ArgumentParser(description="Monid 免费社媒 API 客户端")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("whoami", help="确认 key 与工作区").set_defaults(func=cmd_whoami)
    sub.add_parser("list", help="列出免费社媒端点").set_defaults(func=cmd_list)

    p = sub.add_parser("quota", help="查看免费额度剩余")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_quota)

    p = sub.add_parser("inspect", help="查看端点入参 schema")
    p.add_argument("endpoint")
    p.set_defaults(func=cmd_inspect)

    p = sub.add_parser("run", help="调用端点（maxCost 默认 0）")
    p.add_argument("endpoint")
    p.add_argument("--data", default="{}", help="业务参数 JSON，或 @文件")
    p.add_argument("--max-cost", type=float, default=0.0, help="默认 0，只允许免费")
    p.add_argument("--tag", help="给这次运行打标签")
    p.add_argument("--out", help="把 output 写入文件")
    p.add_argument("--raw", action="store_true", help="打印完整运行记录")
    p.add_argument("--dry-run", action="store_true", help="只打印请求体")
    p.add_argument("--slow", action="store_true", help="慢端点（约 1 分钟），超时放宽到 180 秒")
    p.set_defaults(func=cmd_run)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()