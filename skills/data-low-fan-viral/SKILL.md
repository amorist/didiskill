---
name: data-low-fan-viral
description: 找"粉丝不多、单条却爆了"的作品 —— 按平台讲清哪家是原生低粉爆款榜、哪家一条接口就直出（带作者粉丝数与互动）、哪家必须再补一次作者资料、哪家根本没有，并给统一的判据与交付表。用户说"找低粉爆款""小号爆了""粉丝少但播放高""看看谁在低成本起量"时使用。进入技能第一步永远是让用户选平台。取数前先读 data-service 的授权与计价规则。
metadata:
  didiskill-handoff:
    - "接到：平台与赛道，想找粉丝少但单条爆了的作品"
    - "交出：分口径的低粉作品表（原生榜 / 一条直出 / 需补作者资料 / 无接口），加可复用点与局限"
    - "不交出：把「无接口」包装成能查；把热门榜说成低粉爆款"
---

# 低粉爆款

只有一种情况算"直接有接口"：**一次调用回来的行里，同时有作者粉丝数和这条作品的互动数**。其余都是二手口径，必须说清是哪一种，不能把"热门榜"说成"低粉爆款"。

## 第一步永远是选平台

**每次进入都先问，不替用户默认。**固定问法：

> 想找哪个平台的低粉爆款？抖音（有原生低粉榜）／快手 · 知乎 · Instagram · 小红书蒲公英（一条接口直出）／B 站 · YouTube · TikTok · 微博（要补一次作者资料）／公众号、X（没有这个数据）。

- 用户在同一条消息里已经点名平台：给一行确认（「按抖音的低粉爆款榜跑，换平台说一声」）再开始，不要重复追问。
- 用户说"都要"：先跑原生榜，再跑直出档；C 档按预算挑一个，D 档直接说明没有。
- 除平台之外的问题（赛道、时间窗、低粉门槛）**同一轮最多再问一个**，其余用默认值并在输出里写明。

## 覆盖档位（本技能的核心事实）

| 档位 | 含义 | 平台 |
| --- | --- | --- |
| A 原生榜 | 平台自己做的「低粉爆款」榜 | 抖音（热点宝） |
| B 一条直出 | 一次调用的行里就带作者粉丝数 + 互动 | 抖音搜索、快手搜索、知乎搜索、Instagram 发现页、小红书蒲公英广场 |
| C 补一次 | 列表不带粉丝数，要按作者再查一次主页 | B 站、YouTube、TikTok、微博 |
| D 没有 | 只有话题热榜或阅读数，没有作品级粉丝维度 | 公众号、视频号、X / Twitter |

## A. 抖音：原生低粉榜

`social.douyin.billboard_low_fan_explosion.list`，≈¥0.005/次。

| 参数 | 取值 | 说明 |
| --- | --- | --- |
| `keyword` | 可选 | 只看与这个词相关的作品，如「咖啡」；不传是全站榜 |
| `time_window` | `1h` / `1d`（默认）/ `3d` / `7d` | 统计窗，**输出时必须写明用的是哪一档** |
| `page_token` | 上一页的 `next_page_token` | 24 小时内有效，其余参数保持不变 |

行里直接给：`author_follower_count`、`play_count`、`like_count`、`like_rate`、`new_follower_count`、`follower_growth_rate`、`hot_value`、`posted_at`、`url`。

读法有三条：

- **`play_count` 在热点宝这类榜上是真实播放**；抖音其它能力上它多为 0，不能当"没播放"。
- **`like_rate` 与 `follower_growth_rate` 是平台算好的比率**，直接引用，不要拿赞数自己再除一遍。
- **一页常常不到 50 条**（抖音会滤掉部分作品），`next_page_token` 才是"还有没有"的判据，不是行数。

同族的补充证据（同价，按需加打）：`billboard_video_hot.list`（`board`：`all` / `follower_growth` 高涨粉率 / `like_rate` 高点赞率）、`billboard_high_completion.list`（高完播）、`billboard_rise_list.list`（上升热点，判断这东西是不是还在涨）。

榜上看到一条想核实：`social.douyin.video.detail`（`url`）拿文案、时长、话题；`social.douyin.profile.detail`（`user_id` 传 secUid）看这个号的作品数与总获赞，判断是"垂类小号"还是"矩阵小号"。

## B. 一条接口直出

这一档回来就能算"赞粉比"，不用再查作者。

| 平台 | 能力 | 关键参数 | 粉丝字段 | 量级 |
| --- | --- | --- | --- | --- |
| 抖音 | `social.douyin.search` | `keyword` + `sort=most_liked` + `publish_time=one_week` | `author_follower_count` | ≈¥0.056/10 条 |
| 快手 | `social.kuaishou.search` | `keyword` | `follower_count` | ≈¥0.053/20 条 |
| 知乎 | `social.zhihu.search` | `keyword` + `sort=upvote_count_descending` | `author_follower_count` | ≈¥0.005/20 条 |
| Instagram | `social.instagram.explore.list` | 无关键词，发现页推荐 | `author_follower_count` | ≈¥0.004/12 条 |
| 小红书 | `social.xiaohongshu.pgy_content_square.list` | `keyword` | `author_follower_count` | ≈¥0.107/20 条 |

三处必须提前说清：

- **小红书这条是蒲公英内容广场**，不是全站笔记：池子偏品牌合作侧，按热度排、最多 100 条（5 页）；返回的链接不带访问令牌，要给人点开得用 `social.xiaohongshu.note.detail` 换一次（另计费）。
- **快手这条没有排序参数**，只按关键词取，贵（≈¥0.053/页）；先拿一页看有没有值得看的，别直接翻五页。
- **快手没有原生低粉榜**，B 档就是它的上限。固定三步：① `social.kuaishou.search` 打一页（≈¥0.054/20 条）；② 行内按「赞 ÷ 粉丝」排序，只留 ≥5% 的 2–3 条；③ 对这 2–3 条补 `social.kuaishou.detail`（¥0.005）确认播放与文案，必要时补作者 `social.kuaishou.user_posts.list`（¥0.004）。输出时写明"搜索抽样"，不要说成"快手低粉榜"。
- **Instagram 发现页没有关键词**，只能取"推荐流"，赛道不明确时要先说明这是泛推荐。

## C. 要补一次作者资料

列表里没有粉丝数，按作者逐个补主页。**先按播放 / 点赞粗筛出前 10 条再补**，否则一次筛选要几十次调用。

| 平台 | 列表（拿作品） | 补粉丝（按作者） |
| --- | --- | --- |
| B 站 | `social.bilibili.popular.list`（无关键词，20/页）或 `social.bilibili.search`（`sort=most_viewed`） | `social.bilibili.profile.detail`（`user_id`=mid）→ `follower_count` |
| YouTube | `social.youtube.video_search.search` 或 `social.youtube.shorts_search.search` | `social.youtube.profile.detail`（`url`=频道 URL）→ `subscriber_count` |
| TikTok | `social.tiktok.search`（`content_type=video`） | `social.tiktok.profile.detail`（`username`）→ `follower_count` |
| 微博 | `social.weibo.search` 或 `social.weibo.popular_posts.list` | `social.weibo.profile.detail`（`user_id`）→ `follower_count` |

补一次 ≈¥0.004/个。微博的 `author_follower_count` **部分请求不返回**，缺了就补，不要拿 0 顶。

账号资料这条能力的 id 在新老库里叫法不一致（新库多为 `social.<平台>.profile.detail`，旧库可能是 `social.<平台>.detail`）；第一次调用前用 `data_list_capabilities` 搜一下 `profile`，按它回报的 id 走，不要凭拼写猜。

## D. 没有这一档

公众号只有阅读 / 在看 / 点赞，没有作品级的粉丝维度；X / Twitter 只有趋势榜。**视频号不是没有能力，是太贵**：视频详情 ¥0.046、作品列表 ¥0.31、搜索 ¥0.40，而且没有低粉榜 —— 做低粉验证通常不划算，除非用户明确要做视频号，才用 `social.wechat_channels.list`（`username`）取一批作品自己算。碰到就直说"这个平台没有低粉爆款数据"，并给两个替代：改用 B 档里同赛道的平台，或走 `data-viral-teardown` 单条拆解。

## 判据（跨平台同一把尺）

- **低粉门槛自己定并写明**：≤1 万 / ≤5 万；这是本报告的口径，不是平台定义。抖音榜给的是"低粉"这一栏，不给门槛数字，别替它编。
- **爆用比值，不用绝对量**：赞粉比 = 赞 ÷ 粉丝；有播放才算播粉比。粉丝为 0 或缺粉丝数时，只报原始互动量，不给比值。
- **同平台、同门槛、同时间窗**才横比；抖音榜的名次不能和快手搜索的结果排在一张表里比。
- 同平台同门槛下**至少 5 条**才算"一类现象"，1–2 条只能叫"看到一条"。

## 输出

先一句结论（哪个平台、哪一类内容在用小号起量、量级多少），再给表：

| 平台 | 作品 | 作者 | 粉丝 | 播放 | 赞 | 赞粉比 | 发布 | 备注 |

表后三块：

- **可复用的点**：选题角度、开头句式、形式（图集 / 口播 / 混剪）各一条，能直接照着做。
- **不建议跟的**：蹭明星、纯搬运、靠投流堆起来的（有 `hot_value` 但赞粉比很低的）。
- **局限**：榜单口径（平台榜 / 自筛）、时间窗、缺了哪些字段、哪几条没补到粉丝数。

## 纪律

- 只读公开数据；不登录、不私信、不碰达人后台。
- `null` 不等于 0；抖音以外多数平台不公开播放量，缺就写「未公开」。
- 榜单与搜索结果都是快照，标注抓取时间与 `time_window`（1d 和 7d 的榜差异很大）。
- 低粉 ≠ 新号：可能是垂类老号、矩阵小号、或刚被限流的大号；结论写"这个号现在粉丝少"，不写"这个号值得投"。
- 花费：A 档 ¥0.005/页；B 档从 ¥0.005（知乎）到 ¥0.107（小红书蒲公英）/页；C 档 = 列表费 + ¥0.004 × 补查人数。开跑前把上限报给用户。