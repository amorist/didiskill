---
name: data-competitor-discovery
description: 按赛道找对标账号、并把不值得跟的号筛掉 —— 抖音达人搜索 / 星图榜单、小红书用户搜索先圈候选，再用同类对标、涨粉趋势、粉丝画像打分排序，输出一份可跟进的对标清单。用户说"找几个对标账号""这个赛道谁做得最好""帮我看看这几个号值不值得跟"时使用。取数前先读 data-service 的授权与计价规则。
metadata:
  didiskill-handoff:
    - "接到：一个赛道，或一批待筛选的候选账号"
    - "交出：打分排序的对标清单，加共性 / 差异 / 不建议跟三行说明"
    - "不交出：代写对标账号的内容；缺粉丝与互动数据的号下结论"
---

# 对标账号

目标不是"列一堆号"，而是回答一个问题：**接下来三个月，我该盯着谁、学他哪一块。** 所以候选池可以宽，深查必须窄。

## 先问清三件事

1. **赛道词**：一个品类词（「露营装备」「宠物烘焙」），不是一句需求。
2. **平台与量级**：抖音 / 小红书（默认这两个），粉丝量级（新手对标 1k–10k，成长期 10k–100k，头部 100k+）。
3. **对标目的**：学内容（选题与结构）还是找投放对象（看商业指数与报价）。两者筛法不同。

缺哪一项就先问，不要用「全平台全量级」硬跑 —— 那是几十次付费调用换一张没法用的表。

## 怎么跑

### 1. 圈候选（10–20 个，一次到位）

抖音：

- `social.douyin.creator_search.search`，`params: { keyword, follower_range, user_type }`。`follower_range` 取 `under_1k` / `1k_to_10k` / `10k_to_100k` / `100k_to_1m` / `over_1m`；`user_type` 取 `general` / `business` / `verified_individual`。一次最多回 20 个。
- `social.douyin.xingtu_creator_search.search`（`keyword`）：带商业指数与三档报价，适合"找投放对象"。**它不回 `douyin_id`**，所以报价要另走 `social.douyin.xingtu_rate_card.detail`（参数 `douyin_id`，从普通达人搜索拿）。
- 榜单补漏：`social.douyin.xingtu_creator_rankings.list`，参数 `industry`（如 `food_beverage` / `mother_baby_pet` / `beauty`）+ `ranking_type`（`top_creators` / `rising_stars` / `sales_champions` / `viral_drivers` …）+ `time_window`（`latest_weekly` / `latest_monthly`）。

小红书：

- `social.xiaohongshu.search_users.search`，`params: { keyword, follower_range, user_type }`。注意它的粉丝档与抖音不同：`under_100` / `100_to_1k` / `1k_to_10k` / `10k_to_100k` / `over_100k`。

内容反查（两个平台都适用，常常比账号搜索更准）：

- 先用 `social.douyin.search`（`sort: most_liked`）或 `social.xiaohongshu.search`（`sort: most_liked`，`date_range: last_30_days`）拉一页高互动内容，再按 `author` 聚合，出现两次以上的作者就是这一轮的强候选。

### 2. 先粗筛，再深查

粗筛只看搜索结果这一页里已有的字段：作者名、粉丝数、认证、这条内容的互动量、发布时间。**不要对 20 个候选各打三次深查** —— 那是 60 次调用。

粗筛留 3–5 个，再逐个深查（抖音都需要 `user_id`，即搜索结果里的 `author.id`，`MS4w` 开头的 secUid）：

- `social.douyin.creator_benchmark.detail`（`user_id`）：同类达人对比，看他在同赛道里的位置。
- `social.douyin.creator_trend.list`（`user_id`）：涨粉趋势，判断是稳涨还是一次性爆。
- `social.douyin.creator_audience.detail`（`user_id`，`dimension` 可选 `device_price_band` / `gender` / `age` / `province`）：粉丝画像，看人群与你的目标是否重合。
- 小红书：`social.xiaohongshu.user_posts.list`（`user_id`）+ `social.xiaohongshu.note.detail`（挑 2 条代表作看正文与话题）。

### 3. 打分

| 维度 | 权重 | 怎么算 |
| --- | --- | --- |
| 内容相关 | 30 | 近 20 条里 ≥12 条落在目标赛道 |
| 活跃度 | 20 | 近 30 天 ≥4 条（周更为及格线） |
| 互动率 | 25 | (赞 + 藏 + 评) ÷ 粉丝；抖音 ≥3% 良、≥6% 优；小红书 ≥5% 良 |
| 增长 | 15 | 近 30 天粉丝净增为正，且不是单条爆款带来的一次性跳涨 |
| 可借鉴 | 10 | 选题、结构、封面能复述成方法，而不是"感觉好" |

≥70 值得跟；50–69 放观察位；<50 放弃。字段缺失（`metrics` 为 `null`、粉丝数未公开）就写「未公开」，**不要补 0**，也不要硬算率。

## 输出

先给一句结论（「这个赛道值得跟的是这 3 个，分别学选题 / 结构 / 投流」），再给表：

| 账号 | 平台 | 粉丝 | 近 30 天更新 | 中位互动（赞/藏/评） | 互动率 | 涨粉 | 分数 | 跟他什么 / 不跟他什么 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

表后补三行：

- **共性**：这 3 个号共同的选题结构或封面套路（一句能复述的话）。
- **差异**：各自的位置（谁吃流量、谁吃转化）。
- **不建议跟的**：候选里被筛掉的号，一句话说为什么（避免下次重复查）。

## 花费与边界

- 10 个候选 ≈ 10–20 次调用（约 ¥0.05–0.6）；深查每个 3 次左右。
- 只用公开数据：不私信、不关注、不抓粉丝名单。
- 画像维度只用于判断"人群是否重合"，不用来给具体个人贴标签。
- 报价与商业指数是平台口径，不等于实际成交价，引用时写明来源与抓取日期。