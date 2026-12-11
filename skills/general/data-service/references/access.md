# 接入与请求形状

三个入口读的是同一份能力目录、同一套计价与权限。下文示例里的 `<KEY>` 是「接入与凭证」页签发的接入凭证。

## 远程 MCP

地址 `https://parrot.amorist.cn/mcp`，只收 `POST`，鉴权是每请求的 `Authorization: Bearer <KEY>`，**没有会话状态**，所以不需要 `initialize` 之后再复用连接；每次请求各自带 Key 即可。

客户端配置（Claude Code / Cursor 一类的 `mcpServers` 形状）：

```json
{
  "mcpServers": {
    "parrot-data": {
      "type": "http",
      "url": "https://parrot.amorist.cn/mcp",
      "headers": { "Authorization": "Bearer <KEY>" }
    }
  }
}
```

手工调一次：

```bash
curl -sS https://parrot.amorist.cn/mcp \
  -H 'Authorization: Bearer <KEY>' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{
        "name":"data_list_capabilities",
        "arguments":{"search":"小红书","limit":20}}}'
```

响应是 SSE 流（`text/event-stream`），结果在 `data:` 行里的 JSON-RPC 回执中；用官方 MCP SDK 的客户端会自动处理。请求里带 `_meta.progressToken`，服务端就会推 `notifications/progress`（异步任务与长同步调用都有进度）。

### 六个工具

| 工具 | 参数 | 说明 |
| --- | --- | --- |
| `data_list_capabilities` | `search?` `family?` `category?` `limit?` | 目录，只回这把 Key 有权调的能力；`family` 取值 `social` / `review` / `commerce` / `search` / `captcha` / `email` / `sms` / `proxy` / `ai` |
| `data_describe_capability` | `capability` | 完整契约：参数表、结果表、分页、异步、定价、敏感级、可用状态 |
| `data_call_capability` | `capability` `params?` `limit?` `async?` `idempotencyKey?` `maxCostUsd?` `timeoutMs?` | 真发起一次调用，回统一信封 |
| `data_get_job` | `jobId` | 看一眼异步任务 |
| `data_wait_job` | `jobId` `timeoutMs?` `pollIntervalMs?` | 让服务端在这一趟里等到终态 |
| `data_get_usage` | — | 今日 / 近 30 天用量 + 这把 Key 的额度（`keyQuota`） |

## REST

```bash
# 目录（带 search 可在能力名、英文名、作用说明里匹配）
curl -sS 'https://parrot.amorist.cn/api/data/capabilities?search=%E5%B0%8F%E7%BA%A2%E4%B9%A6' \
  -H 'Authorization: Bearer <KEY>'

# 调用
curl -sS https://parrot.amorist.cn/api/data/call \
  -H 'Authorization: Bearer <KEY>' \
  -H 'Content-Type: application/json' \
  -d '{
    "capability": "social.xiaohongshu.search",
    "params": { "keyword": "露营", "sort": "most_liked", "date_range": "last_30_days" },
    "options": { "limit": 20, "maxCost": { "amount": 0.1, "currency": "USD" } }
  }'

# 异步任务
curl -sS https://parrot.amorist.cn/api/data/jobs/<jobId> -H 'Authorization: Bearer <KEY>'

# 用量与额度
curl -sS https://parrot.amorist.cn/api/data/usage -H 'Authorization: Bearer <KEY>'
```

除鉴权（401）与请求结构（4xx）之外，**HTTP 恒 200**，业务成败看信封里的 `ok`。参数或能力不在凭证范围内会在进门时就被拒：能力越权是 `403 capability_not_in_key_scope`。

## 信封

成功：

```json
{
  "ok": true,
  "requestId": "req_...",
  "capability": "social.douyin.search",
  "data": { "rows": [{ "id": "...", "title": "...", "url": "...", "author": { "name": "..." }, "metrics": { "likeCount": 1200, "commentCount": 34 } }], "count": 20, "extra": {} },
  "page": { "cursor": "...", "hasMore": true, "stopReason": "end_of_list" },
  "billing": { "charged": true, "amount": { "amount": 0.0556, "currency": "USD" }, "credits": 600, "basis": {} },
  "timing": { "totalMs": 1800 },
  "cache": { "hit": false }
}
```

失败：

```json
{
  "ok": false,
  "requestId": "req_...",
  "capability": "social.douyin.search",
  "error": { "class": "invalid_param", "code": "missing_keyword", "message": "请求参数不合法，请按能力参数清单调整后重试。", "charged": false, "hint": "params.keyword 必填" }
}
```

## 计价

三种模型，目录里的 `pricing.model` 会写明：

- `per_call`：按次。一次请求一次钱，翻一页也算一次。
- `per_row`：按行，`rowsPerUnit` 行一个计价单位；`limit` 会放大花费。
- `free`：不扣费。

`billing.charged` 为假表示这次没扣（失败、空结果、缓存命中）。**别把 `billing.amount` 当余额**，余额与额度看 `data_get_usage` / `/api/data/usage` 的 `keyQuota`。

## 限流

响应头带 `RateLimit-Limit` / `RateLimit-Remaining` / `RateLimit-Reset`；429 另带 `Retry-After`（秒）。按它等，不要盲重试。