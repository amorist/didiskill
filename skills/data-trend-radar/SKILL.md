---
name: data-trend-radar
description: 判断一个选题"现在做是不是时候"（抖音 / 小红书 / 微博 / 知乎 / B 站 / 快手热榜 + 微信指数） —— 多平台热榜、话题页、微信指数与搜索联想、全网新闻与真人讨论交叉验证，给出做 / 等 / 不做的结论、时间窗和切入角度。用户问"这个热点还能不能跟""这个词最近火不火""下周该做什么选题"时使用。取数前先读 data-service 的授权规则。
metadata:
  didiskill-handoff:
    - "接到：一个选题、关键词或热点"
    - "交出：做 / 等 / 不做的结论、时间窗、切入角度、风险"
    - "不交出：流量承诺；只有单一来源就下结论"
---

# 趋势雷达

热榜回答"平台现在在推什么"，指数回答"有人在找什么"，论坛回答"真实的人怎么说"。**只有一个答案不算答案** —— 三层对上才叫趋势，对不上就是噪音。

## 先定决策问题

把模糊的"最近什么火"收成一个可回答的问题：

- 「X 这个话题，这周做短视频还有没有量？」
- 「X 和 Y 两个方向，下周先做哪个？」
- 「这个词是长期需求还是三天的热闹？」

带上**时间窗**（这周 / 这个月）和**平台**（抖音 / 小红书 / 公众号）。没有时间窗就没有"时机"可言。

## 怎么跑

### 1. 平台内：现在在热什么

- `social.douyin.trending.list`，`params: { boards: ["hotspot", "seeding"] }`（`hotspot` 热点榜、`seeding` 种草榜，也可加 `entertainment` / `social` / `challenge`）。
- `social.xiaohongshu.trending.list`（无必填参数）。
- `social.weibo.trending.list`（微博热搜，看公共议题是否已进入大众视野）；要多榜切换用 `social.weibo.trending_boards.list`，看"大家都在转什么"用 `social.weibo.popular_posts.list`。
- `social.zhihu.hot_list.list`（知乎热榜：同一个话题在"讲道理"的平台有没有起来）。
- `social.bilibili.popular.list`（B 站热门：中长视频侧的风向，通常比抖音晚 1–3 天）。
- `social.kuaishou.trending.list` / `social.kuaishou.hot_boards.list`（快手热榜 / 热点榜，下沉市场与直播侧的信号）。
- 想看这条热点爬了多久：`social.douyin.trending_history.list`，`params: { board: "hotspot", hours: 72 }`。**上升期还是尾声，看的是曲线不是排名。**
- 判断"是刚起量还是已经铺满"：`social.douyin.billboard_rise_list.list`（上升热点榜）比热榜更早；`social.douyin.billboard_search_hot.search`（`keyword`）看这个词有没有进入搜索侧。还有 `billboard_topic_hot.list` / `billboard_challenge_hot.list` 分别看话题与挑战赛。

### 2. 需求侧：有没有人在主动找

- `social.wechat_oa.wechat_index.list`，`params: { keyword }`。这是**相对指数**，只能比同一关键词的前后变化，不能跨词比大小。
- `social.wechat_oa.search_suggestions.search`（`{ keyword }`）+ `search.related`（`{ q: keyword }`）：联想词是用户真实输入习惯，能看出他们是搜"怎么"还是搜"是什么"。
- 知乎联想词 `social.zhihu.search_suggest.search`（≈¥0.004）是最便宜的需求侧读数；抖音联想词 `social.douyin.search_suggest.search` 是贵档（≈¥0.054），只有在抖音侧已经确认要做时才打。
- 小红书话题页：`social.xiaohongshu.hashtag.list`，`params: { topic_id, sort: "popular" }`。`topic_id` 从热榜或搜索结果里拿，不要自己拼。

### 3. 外部：媒体与真人在说什么

- `search.news`（`{ q }`）：媒体口径、报道密度、有没有负面。
- `search.forum`（`{ q }`）：真人讨论。官方说"支持"而论坛说"有坑"时，以后者的具体场景为准。
- `search.web`（`{ q, after, before }`）：补时间窗内的长尾页面。
- 需要判断"这个说法靠不靠得住"时用 `search.crosscheck`（≈¥0.02，按机制数分层），不要用普通搜索硬凑。

### 4. 交叉判断

| 平台流量 | 搜索需求 | 外部讨论 | 判断 |
| --- | --- | --- | --- |
| 高 | 高 | 高 | **现在做**，窗口通常 3–7 天；先发短内容抢量，再补深度 |
| 高 | 低 | 中 | 平台在推、用户在刷但不主动找 —— 适合蹭流量，不适合做长内容或课程 |
| 低 | 高 | 中 | 需求在、供给少 —— 做深度内容，不急着追热点 |
| 低 | 低 | 低 | **不做**，或换角度等下一波 |
| 高 | 高 | 负面为主 | 能做但要避坑：先写"风险 / 怎么选"，别写"推荐" |

## 输出

先给结论句（「这周可以做，但只剩 4 天窗口，角度要从 A 切，不要从 B 切」），再给证据表：

| 层 | 读数 | 来源 | 时间 |
| --- | --- | --- | --- |
| 平台热度 | 抖音热点榜第 N（过去 72h 从第 M 升上来） | 热榜 | 今天 10:00 |
| 搜索需求 | 微信指数 7 日上行 / 联想词出现「怎么做」 | 指数+联想 | 今天 |
| 外部讨论 | 近 7 天新闻 12 条，论坛 3 个高赞帖在问价格 | news/forum | 近 7 天 |

最后三行：**时间窗**（还能做几天）、**切入角度**（3 个具体标题方向）、**风险**（政策 / 负面 / 平台限流）。

## 纪律

- 热榜是**分钟级快照**，写清抓取时间；过两小时再看可能就变了。
- 微信指数是相对值，不换算绝对搜索量，不跨词比较。
- 单个平台的热不等于趋势；至少两层对上再下结论。
- 区分「平台在推」（运营位、挑战赛）与「用户在找」（搜索、联想、论坛提问）—— 前者是流量，后者是需求。
- 不为了凑结论多翻页：热榜一页、指数一次、新闻一页，够判断了。