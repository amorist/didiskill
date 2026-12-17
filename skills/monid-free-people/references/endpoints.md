# 4 个免费找人端点明细

`provider` = `sft`，`price = $0`，方法 `POST`，统一入口：

```
POST https://api.monid.ai/v1/run
{"provider":"sft","endpoint":"/free/…","maxCost":0,"input":{…}}
```

额度：每个端点 30 次/天；`people/*` 另有 3 次/分钟；全部 sft 端点合计 300 次/天；UTC 零点重置。

## `/free/linkedin/search` — 领英找人

入参（至少给一个）：

- `title`：当前职位，如 `Head of Growth`
- `company`：当前雇主，**要写全名**
- `location`：所在地，如 `San Francisco`、`Berlin`
- `keywords`：资料里要出现的话，**每个词都要命中**，词越多结果越少
- `limit`：1–10，默认 10

返回：`people[]`，每人 `name`、`headline`、`title`、`company`、`location`、`linkedinUrl`（缺失为 null）。

注意：无匹配 404（不计额度）；同名不同公司会混入，按 `company` 自己核；不含邮箱和电话。

## `/free/linkedin/enrich` — 领英资料

入参：`url`（必填，个人主页链接，如 `https://www.linkedin.com/in/username`）。

返回：`name`、`headline`、`title`、`company`、`location`、`bio`、`followers`、`avatarUrl`、`linkedinUrl`，以及 `experience`（含起止时间）、`education`、`skills` 三个列表。

注意：不存在或私密 404；不含邮箱和电话；`experience` 的首条通常就是当前职位，可用来判断是否在职。

## `/free/people/enrich` — 找工作邮箱

入参二选一：

- 推荐：`url`（领英主页链接）
- 备选：`firstName` + `lastName` + `companyDomain`（如 `acme.com`）

返回：`email`、`verified`（来源是否校验过该地址）、`employer`（`name` + `domain`）。

注意：
- `employer.name` 可能为 null，它**不代表**此人已离职；
- 只有工作邮箱，没有个人邮箱和手机号；
- 找到时几秒返回，找不到要等约 1 分钟；
- **没有邮箱返回 404 也计一次额度**；
- 503 表示来源暂时不可用，等一分钟再发同一条。

## `/free/people/search-by-description` — 一句话找人

入参：

- `description`（必填）：职位 + 公司类型 + 地点，用自然语言，如 `HR directors at manufacturing companies in Shenzhen`
- `limit`：1–10，默认 10

返回：`people[]`，字段同 `linkedin/search`（name / title / company / location / linkedinUrl）。

注意：**一次约 1 分钟**，脚本已把超时放宽到 180 秒；不适合"查某个已知姓名的人"；无邮箱电话。

## 组合建议与坑

1. 先 `search` 拿 10 人，再对少数人 `enrich`，比反过来省额度。
2. `company` 全名 + `title` 是最稳的组合；`keywords` 容易把结果压到 0。
3. `people/enrich` 的 404 会扣额度，别对同一个人连点三次。
4. 三个"找人"端点都不返回邮箱，邮箱只能靠 `people/enrich`。
5. 结果里的 null 是"来源没给"，不是"这个人没这项"，写报告时别当否定结论。