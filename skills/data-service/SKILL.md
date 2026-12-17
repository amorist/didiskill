---
name: data-service
description: 鹦鹉 AI 数据服务（[parrot.amorist.cn](https://parrot.amorist.cn)）的取数手册 —— 怎样发现一条能力、报价并取得付费授权、体检参数、调用与翻页、等异步任务、处理错误，以及结果该怎么交付。用户要在对话里查社媒 / 电商商品 / 热榜 / 全网搜索等外部数据，或要接 MCP、排查 4xx / 额度 / 空结果时使用。单条业务链路的完整打法见同仓库的 data-competitor-discovery、data-viral-teardown、data-trend-radar、data-audience-mining、data-low-fan-viral、data-content-review、data-monetization、data-product-selection。
metadata:
  didiskill-handoff:
    - "接到：要把某个数据需求真正取回来（选入口、报价授权、体检参数、翻页、异步、报错）"
    - "交出：已确认授权并校验过的调用结果，以及统一格式的交付物"
    - "不交出：业务结论；没经过用户确认的计费调用"
---

# 数据服务

这是一个按「能力」卖外部数据的网关：每条能力有 id、参数表、单价、敏感级和可用状态。调用一次扣一次积分，**失败不计费**。要做的事只有一件 —— 用最小的一次调用，拿到用户真正想要的那几行。

## 首次使用：配置 key

这个技能要鹦鹉 AI 数据服务的接入凭证（`Bearer`）。调用前先检查：

```sh
python3 <本技能目录>/scripts/keys.py check parrot
```

- 显示「未配置」时，让用户去 `https://parrot.amorist.cn` 的「接入与凭证」签发，然后在终端执行 `python3 <本技能目录>/scripts/keys.py set parrot`，凭证会存到 `~/.didiskill/keys/parrot.env`，权限 0600。
- 不要请用户把凭证粘进对话，也不要写进 SKILL.md、README、脚本或提交记录。
- 用 MCP 接入时，凭证放在客户端配置的 `headers.Authorization` 里；用环境变量 `PARROT_DATA_TOKEN` 时 `check` 会显示「已通过环境变量提供」。
- 导出方式与 kalodata 一致：`set -a; . ~/.didiskill/keys/parrot.env; set +a`。
## 账号与家族授权

- **一份账号、一把凭证。** 同仓库九个数据技能（`data-competitor-discovery`、`data-viral-teardown`、`data-trend-radar`、`data-audience-mining`、`data-low-fan-viral`、`data-content-review`、`data-monetization`、`data-product-selection` 加上本技能）共用同一个鹦鹉 AI 数据服务账号和同一把 `Bearer`，都存在 `~/.didiskill/keys/parrot.env`；不要为某个技能另建一把。
- **凭证按家族授权。** `social`（社交内容、账号与热榜）、`commerce`（货架电商）、`search`（全网搜索）、`review`（点评口碑）各是一族，另有权能类家族；缺哪一族就去「接入与凭证」开哪一族。
- **目录只回有权的家族。** 没开的家族在 `data_list_capabilities` / `?search=` 里根本不会出现，调用也会被拒。所以"搜不到小红书"多半不是 id 错，而是 `social` 没开。
- **遇到家族没开时**：直说缺哪一族、去哪里开，不换 id、不换入口、不拿另一族的读数顶替，也不代用户授权。
- **族内再按平台与单价分层**（见 `references/capabilities.md` 的国内平台价格分层）：同一个结论先用便宜档交叉，确认要投入再打贵档。

## 先选入口

按运行环境选，三者能力、计价、权限完全一致，只是门不同：



| 环境            | 用什么                     | 工具 / 端点                                                                                                                                                                                                     |
| ------------- | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 鹦鹉 AI 桌面（对话里） | 插件工具，自带人工确认门            | `dataGateway__list_scenes` → `dataGateway__plan` → `dataGateway__call` → `dataGateway__get_usage`                                                                                                           |
| 任意 MCP 客户端    | 远程 MCP（Streamable HTTP） | `POST https://parrot.amorist.cn/mcp`，`Authorization: Bearer <接入凭证>`；工具 `data_list_capabilities` / `data_describe_capability` / `data_call_capability` / `data_get_job` / `data_wait_job` / `data_get_usage` |
| 脚本 / 后端       | REST                    | `GET /api/data/capabilities`、`POST /api/data/call`、`GET /api/data/jobs/{jobId}`、`GET /api/data/usage`，同一把 Bearer                                                                                            |

不管走哪个门，流程都是同一条：**发现 → 报价 → 授权 → 体检 → 调用 → 交付**。

## 五步



1. **发现。** 按意图搜能力，不按印象编 id。桌面用 `list_scenes`（回执带 `sceneSlug`，调用时要一起传）；MCP 用 `data_list_capabilities`（可带 `search` / `family`）；REST 用 `?search=`。只挑 `lifecycle=stable` 且 `availability=enabled` 的能力。目录里的 id 就是唯一口径：同一平台存在新旧两种写法时（如 `social.<平台>.profile.detail` 与省略动作段的 `social.<平台>.detail`），以搜索返回的那条为准，本仓库示例只示范形状，不要拿它硬拼。

2. **报价。** 读它的 `paramsSchema`、`pricing`、`sensitivity`，把三件事说清楚：查什么范围、怎么计价（按次 / 按行，每多少行一个单位）、这次最多花多少。

3. **授权。** 非 free 能力必须拿到用户在**独立一轮**里的明确同意；`pii` / `credential` 能力逐条确认。批量查询先在桌面走 `dataGateway__plan` 一次批；MCP / REST 没有批量授权，就逐条报价。

4. **体检。** 必填字段、`url` 是不是完整链接、`page_token` 是否原样回传、`limit` 有没有超过该能力的上限。参数不对会被网关直接拒（`invalid_param`，不计费）。

5. **调用与交付。** 成功看 `data.rows` + `page.hasMore` + `billing`；失败看 `error.class`，按下表处理。交付先给结论，再给表和来源。

## 付费与敏感（硬规则）



* 「去查一下 / 帮我研究」**不等于**花钱授权。报价要能被拒绝：说清单价与最大敞口，等一句明确的「可以」。

* 每次调用都带上限：MCP 传 `maxCostUsd`，桌面 `call` 的 `options.maxCostUsd`，REST 传 `options.maxCost`。预估超限会直接拒，不调用也不计费。

* `sensitivity` 为 `pii` 或 `credential` 的读数：**每次单独确认，永不批量放行**；结果只给用户本人，不写进日志、不转述第三方。身份核验、个人资产与要素校验类读数不在本技能范围内，不主动推荐、不代为调用。

* 用户拒绝后不要换参数重试、也不要拆成几条小请求绕过；先问清他为什么不想查。

## 读结果

信封是平的：`{ ok, requestId, capability, data: { rows, count, extra? }, page, billing, timing, error? }`。



* 行是统一模型：`title` / `text` / `description` / `url` / `postedAt` / `author{name,username,followerCount}` / `metrics{likeCount,commentCount,shareCount,viewCount,collectCount}` / `tags` / `price` / `extra`。平台特有字段在 `extra`，键名保持原样。

* `metrics` 里 `null` 表示**该来源不公开**，不是 0。不要拿 null 去算平均、排名或增长率。

* 翻页：`page.hasMore` 为真时把 `page.cursor` 原样回传；有些能力在行里给 `next_page_token`。换了参数游标即失效，要从第一页重来。

* 空结果不等于失败：`ok: true` + `count: 0` 是「查到了，没有」，照实说；只有 `ok: false` 才是没查成。

## 异步

有些能力一次跑不完，会回 `extra.jobId`（或 `async_required`）。



* 桌面 / MCP：用 `data_wait_job` 让服务端在这一趟里等，进度会推回来；超时返回的是**当前状态**，不是失败，用同一个 `jobId` 再等一次即可。

* 只想看一眼进度用 `data_get_job`。等待与轮询不计费。

* 任务 `status` 变成 `succeeded` / `failed` / `canceled` 才是终态；结果行在终态才随回执一起返回。

## 失败怎么处理



| `error.class`                                             | 含义             | 该做什么                         |
| --------------------------------------------------------- | -------------- | ---------------------------- |
| `invalid_param` / `invalid_request`                       | 参数或请求结构不对      | 对照 `paramsSchema` 改；不要原样重试   |
| `not_entitled` / `capability_not_in_key_scope`            | 这把凭证没开这条能力     | 停手，让用户去开通或换凭证                |
| `quota_exhausted`                                         | 积分不足           | 停手，报余额；不要重试                  |
| `rate_limited`                                            | 太频繁            | 按 `Retry-After` 退避，最多 1–2 次  |
| `timeout` / `temporarily_unavailable` / `upstream_failed` | 上游抖动           | 退避后重试 1 次；仍失败就换时间或改异步        |
| `async_required`                                          | 必须异步           | 改 `async: true` 重新发起         |
| `job_lookup_failed`                                       | 这一次没查到任务（服务抖动） | 同一个 `jobId` 再查；**不要**判成任务不存在 |
| `job_not_found`                                           | 确实没有这个任务       | 停手，不要循环                      |

重试要带同一个 `idempotencyKey`，否则可能重复扣费。

## 数据卫生



* 只取公开数据；不登录、不代发、不碰私信与通讯录。

* 引用带来源链接与抓取时间；「查不到」写成「该来源未返回」，不写成「没有」。

* 不把结果拼成对具体个人的画像或评分。账号凭据、住址一类字段不进示例、不进日志。

* 同一份数据尽量一次取全（一次调用比五次便宜），但不要为了「以后可能用得上」多翻页。

## 交付

三句话结构：**结论**（一句话回答用户的问题）→ **证据表**（一条一行，带链接与时间）→ **边界**（覆盖了什么、花了多少、哪里没查到）。没有数据支撑的判断不要写成结论。

请求示例与错误码细节见 [references/access.md](references/access.md)；能力 id、必填参数与计价档见 [references/capabilities.md](references/capabilities.md)。