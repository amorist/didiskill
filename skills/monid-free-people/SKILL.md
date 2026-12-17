---
name: monid-free-people
description: Monid 免费找人 API（$0）的调用技能：一条 Monid key 就能按职位/公司/地点找人、用一句话描述目标人群、读完整领英资料、拿到工作邮箱，共 4 个 /free/ 端点（provider 固定 sft）。用户要拉潜在客户名单、找某公司某岗位的负责人、核实某人履历、或要某个人的工作邮箱时使用；含 key 配置引导与每个端点的免费额度余量查询。
metadata:
  didiskill-handoff:
    - 接到：按职位/公司/地点找人、一句话描述目标人群、要某人的领英完整资料、补工作邮箱
    - 交出：候选名单（姓名/职位/公司/地点/链接）、领英资料、工作邮箱与验证状态
    - 不交出：手机号与个人邮箱、整页导出联系方式、绕过每端点每日 30 次上限、代发消息
---

# Monid 免费找人 API

四个端点，都 `$0`，`provider` 固定 `sft`，底层都是 `POST https://api.monid.ai/v1/run`：

| 端点 | 干什么 | 拿到什么 |
| --- | --- | --- |
| `/free/linkedin/search` | 按职位、公司、地点、关键词找 | 最多 10 人：姓名、头条、职位、公司、地点、领英链接 |
| `/free/linkedin/enrich` | 给领英链接 | 一人的完整资料：简介、粉丝、全部履历（带时间）、教育、技能 |
| `/free/people/enrich` | 给领英链接（或姓名 + 公司域名） | 工作邮箱 + 是否已验证 + 所属公司域名 |
| `/free/people/search-by-description` | 一句话描述要谁 | 最多 10 人，同 search 的字段，**约 1 分钟** |

不含手机号、个人邮箱；也不做"按姓名查一个已知的人"——那种情况用 `linkedin/search` 或直接 `enrich` 给链接。

要做的是社媒内容（TikTok / Instagram / Reddit / YouTube，共 21 个端点），用同套 key 的 `monid-free-social`，别在这里硬凑。

## 第一步：配 key

```bash
python3 scripts/keys.py check monid
```

没配就告诉用户：

1. https://app.monid.ai/access/api-keys 建 key（`monid_live_...`，**只显示一次**）；
2. `python3 scripts/keys.py set monid` 粘贴（不回显）；
3. `python3 scripts/monid.py whoami` 验证。

key 落 `~/.didiskill/keys/monid.env`（0600），与 `monid-free-social` 共用同一份，不是两套。不进仓库、不进对话。

## 第二步：看额度

```bash
python3 scripts/monid.py quota
```

- **每个端点各 30 次/天**（不是合起来 30 次）；
- `people/*` 两个端点另有 **3 次/分钟**；
- 全部 sft 免费端点合计 **300 次/天**；
- UTC 零点重置（北京次日 08:00）；
- 找人搜索返回 404 不计额度；**邮箱端点没找到也计一次**，这条要提前跟用户讲。

额度紧时：`search` 一次拿 10 人 → 只给真要联系的人跑 `people/enrich`，别整页刷邮箱。

## 怎么调

```bash
python3 scripts/monid.py list
python3 scripts/monid.py inspect /free/linkedin/search

# 按条件找人
python3 scripts/monid.py run /free/linkedin/search \
  --data '{"title":"Head of Growth","location":"San Francisco","limit":10}'

# 一句话描述
python3 scripts/monid.py run /free/people/search-by-description \
  --data '{"description":"heads of growth at AI infrastructure startups in San Francisco","limit":10}'

# 读完整资料
python3 scripts/monid.py run /free/linkedin/enrich \
  --data '{"url":"https://www.linkedin.com/in/amolavasare"}'

# 拿工作邮箱
python3 scripts/monid.py run /free/people/enrich \
  --data '{"url":"https://www.linkedin.com/in/amolavasare"}'
```

- `run` 默认 `maxCost: 0`，付费端点会被网关拒；别为了"多试一次"把它调大。
- 慢端点（`search-by-description`）脚本自动放宽到 180 秒，不用手动加 `--slow`。
- `--out 文件` 把 `output` 落盘；`--raw` 看完整运行记录。
- 字段名以 `inspect` 为准，别照抄示例硬猜。

## 参数怎么写才有效

- `linkedin/search`：四个过滤条件**互相收紧**，`keywords` 里每个词都要出现在资料里。找不到就先丢掉 `keywords`，再丢 `location`。
- `company` 要写全名（"Linear" 不等于 "Linear Technology"），同名不同公司会被混进来，结果里要自己核对 `company` 字段。
- `people/enrich` 优先给 `url`：只给名字容易命中同名的另一个人。姓名 + `companyDomain` 只在没有链接时用。
- `people/search-by-description` 写"职位 + 公司类型 + 地点"最好用（如 "HR directors at manufacturing companies in Shenzhen"），一次约 1 分钟，别在等待期间重复发。

## 典型打法

**拉一份潜客名单**：`linkedin/search`（title + location）→ 人工看 `company` 是否对得上 → 挑 3–5 个跑 `people/enrich` 拿邮箱 → 表格交付。
**按目标客户找人**：对每个域名/公司各跑一次 `linkedin/search`（`company` + `title`），一个公司只留 1 人，避免同一家堆十几个。
**老名单查变动**：批量 `linkedin/enrich`，比对 `title`/`company` 与旧记录，变了或升职的再补邮箱。
**确认一个人**：`linkedin/enrich` 看履历与在职状态；`people/enrich` 返回的 `employer.name` 可能是 null，别据此断言"还在职"。

## 出错怎么办

| 现象 | 处理 |
| --- | --- |
| 未配置 / 401 | 让用户建 key 再 `keys.py set monid` |
| 429 | 该端点 30 次/天用完：报剩余与重置时间；换另一个端点或改天 |
| 404（搜索） | 条件太窄，去掉 keywords / location 再试，不计额度 |
| 404（邮箱） | 没有公开工作邮箱；已计入额度，别立刻重试同一个人 |
| 503（邮箱） | 来源暂时不可用，等一分钟再发同一条 |
| 结果 `company` 不对 | 同名公司干扰，按 `company` 字段人工筛，别整表照收 |

## 交付

名单给表格：姓名、职位、公司、地点、领英链接、邮箱（有就写，没有写"未找到"）。邮箱标 `verified` 状态，别把未验证的写成已验证。涉及个人联系方式：只给用户明确要的那几个人，不整页导出，不转发第三方。

细则见 [references/endpoints.md](references/endpoints.md)。