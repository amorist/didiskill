#!/usr/bin/env python3
"""Monid 免费找人 API 客户端（provider=sft 的 /free/ 人物端点）。

四个端点：
  /free/people/search-by-description   自然语言描述找人（约 1 分钟）
  /free/linkedin/search                按 title / company / location / keywords 找人
  /free/linkedin/enrich                给 LinkedIn 链接，取完整领英资料
  /free/people/enrich                  给 LinkedIn 链接，取工作邮箱

每个端点各 30 次/天，people 两个还有 3 次/分钟；全部 sft 端点合计 300 次/天。
所有请求带 maxCost=0。

用法：
  python3 monid.py whoami
  python3 monid.py list
  python3 monid.py inspect /free/linkedin/search
  python3 monid.py run /free/linkedin/search --data '{"title":"Head of Growth","location":"San Francisco","limit":5}'
  python3 monid.py run /free/people/enrich --data '{"url":"https://www.linkedin.com/in/xxx"}'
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

LIMITS = {"tool_day": 30, "people_min": 3, "sft_day": 300}

CATALOG = [
    ("/free/people/search-by-description", "自然语言描述找人（职位 + 公司类型 + 地点），最多 10 人，约 1 分钟"),
    ("/free/linkedin/search", "领英找人：title / company / location / keywords 组合过滤，最多 10 人"),
    ("/free/linkedin/enrich", "领英资料：头条、简介、粉丝、全部履历、教育、技能"),
    ("/free/people/enrich", "找工作邮箱：给领英链接（或姓名 + 公司域名），返回邮箱与是否验证"),
]

SLOW = ("/free/people/search-by-description", "/free/instagram/posts")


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
        print("这个端点的免费额度用完了（30 次/天）：等 UTC 零点重置（北京 08:00）", file=sys.stderr)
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
        print(f"{ep:36} {desc}")
    print(f"\n共 {len(CATALOG)} 个免费找人端点，provider 固定为 {PROVIDER}，单价 $0。")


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

    slow = args.slow or args.endpoint in SLOW
    code, res = request("POST", "/v1/run", body, timeout=180 if slow else 120,
                        idempotency_key=uuid.uuid4().hex)
    if res.get("status") in ("READY", "RUNNING", "STOPPING") or (code == 202 and res.get("runId")):
        res = poll_run(res["runId"])
    http_status = (res.get("providerResponse") or {}).get("httpStatus")
    is_run = bool(res.get("runId"))

    if code not in (200, 202):
        if is_run and http_status == 404:
            print("404：没找到。找人搜索放宽条件；邮箱没找到也算一次额度（端点规则如此）。")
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
        print("404：没找到。找人搜索放宽条件；邮箱没找到也算一次额度（端点规则如此）。")
        return
    if http_status == 503:
        print("503：来源暂时无响应，等一分钟再发同一条（不算成功调用）。", file=sys.stderr)
        sys.exit(1)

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

    per_endpoint, sft_day = {}, 0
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
        if ep in CATALOG_ENDPOINTS:
            per_endpoint[ep] = per_endpoint.get(ep, 0) + 1

    rows = []
    for ep, _desc in CATALOG:
        used = per_endpoint.get(ep, 0)
        rows.append({
            "endpoint": ep,
            "used_day": used,
            "left_day": max(LIMITS["tool_day"] - used, 0),
            "limit_day": LIMITS["tool_day"],
        })

    result = {
        "now_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "resets_at_utc": (day_start + timedelta(days=1)).strftime("%Y-%m-%d %H:%MZ"),
        "endpoints": rows,
        "sft_all": {
            "used_day": sft_day, "left_day": max(LIMITS["sft_day"] - sft_day, 0),
            "limit_day": LIMITS["sft_day"],
        },
        "people_rate_limit_per_min": LIMITS["people_min"],
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"时间：{result['now_utc']}（UTC）｜重置：{result['resets_at_utc']}，北京时间次日 08:00")
    print("每个端点各 30 次/天：")
    for row in rows:
        print(f"  {row['endpoint']:36} 已用 {row['used_day']:>2} / 30   剩余 {row['left_day']}")
    print(f"people 两个端点另有 3 次/分钟限制")
    print(f"全部 sft 免费端点今日：已用 {result['sft_all']['used_day']} / {result['sft_all']['limit_day']}，剩余 {result['sft_all']['left_day']}")
    print("说明：空白结果（404 / 无匹配）按端点规则多数不计额度，邮箱端点没找到也会计一次；统计基于工作区运行记录。")


CATALOG_ENDPOINTS = {ep for ep, _ in CATALOG}


def main():
    parser = argparse.ArgumentParser(description="Monid 免费找人 API 客户端")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("whoami", help="确认 key 与工作区").set_defaults(func=cmd_whoami)
    sub.add_parser("list", help="列出免费找人端点").set_defaults(func=cmd_list)

    p = sub.add_parser("quota", help="查看各端点免费额度剩余")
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
    p.add_argument("--slow", action="store_true", help="慢端点，超时放宽到 180 秒")
    p.set_defaults(func=cmd_run)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()