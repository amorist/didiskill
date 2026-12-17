---
name: data-content-review
description: 发布后复盘 —— 把自己号在各平台的公开作品与互动数一次回采，建一张可比的作品表，找出这一轮真正有效的选题与形式，并给出下轮可执行的调整。用户说"复盘一下这个月""哪条数据最好""为什么这条没起来""下个月怎么做"时使用。只读公开数据，不碰任何后台。取数前先读 data-service 的授权规则。
metadata:
  didiskill-handoff:
    - "接到：自己的账号与复盘窗口"
    - "交出：可比作品表，有效 / 无效判断，下轮三条动作与候选选题，加局限"
    - "不交出：后台数据；替用户改内容本身"
---

# 复盘

复盘不是把后台截图换个排版，而是回答：**这一轮里，哪个变量真的起作用了。** 所以先有一张横向可比的表，再谈结论；没有表就只有感觉。

## 先锁定账号

同名号、矩阵号、改名是复盘最常见的错源。先确认三样：平台、账号唯一标识、复盘窗口。

| 平台 | 需要的标识 | 怎么拿 |
| --- | --- | --- |
| 抖音 | secUid（`MS4w` 开头） | 从自己的作品链接或搜索结果里的 `author.id` 取 |
| 小红书 | `user_id`（主页 `/user/profile/` 后面那串） | 主页链接直接可用 |
| B 站 | 数字 `mid` | `space.bilibili.com/<mid>` |
| 快手 | 用户 ID 或主页链接 | `/profile/{id}`、`@昵称` 两种形式都收 |
| YouTube | 频道 URL（不是视频 URL） | 直接给频道主页 |
| Instagram | handle（不带 @） | 直接给账号名 |
| 公众号 | 微信号 / `gh_` 原始 ID / 可解析的账号链接 | 不知道就用 `social.wechat_oa.account_search.search`（`keyword`）搜，≈¥0.1/20 条，别反复搜 |

窗口也要先说清：近 30 天、上一季度、还是"这次发布之后"。窗口决定 `since` / `until`，也决定"和谁比"。

## 取数

### 0. 基线（别单独为一件事多打一次）

粉丝数、作品数大多**随作品行一起回来**（`author_follower_count`、`follower_count`）。先看行里有没有，够用就别再调账号资料；确实缺，才补一次 profile。基线只用来看"这个体量下多少互动算正常"，不要拿它当结论。

### 1. 作品列表（主表）

- 抖音：`social.douyin.user_posts.list`，`params: { user_id, since, until }`（`YYYY-MM-DD`，北京时间；每页约 20 条，最新优先）。**翻页不按 `since` 过滤** —— 第二页起要自己按 `posted_at` 筛掉窗口外的。
- 小红书：`social.xiaohongshu.user_posts.list`，`params: { user_id }`（每页 20 条）。
- B 站：`social.bilibili.user_posts.list`，`params: { user_id }`（`mid`，每页 20，最多 50）。
- 快手：`social.kuaishou.user_posts.list`，`params: { user_id }`。
- 微博：`social.weibo.user_posts.list`，`params: { user_id }`；只想看某条线的内容用 `social.weibo.user_post_search.search`（`user_id` + `keyword`）。
- 视频号：`social.wechat_channels.list`，`params: { username }`（**≈¥0.31/次**，全平台最贵的一档，只给"必须复盘视频号"的场景）；传播数据补 `social.wechat_channels.video.detail`（`object_id`，≈¥0.046）。
- YouTube：`social.youtube.user_posts.list`，`params: { url }`（频道 URL，`since` / `sort` 可选）。它**不翻页**，单次默认 10、最多 50 条，要看更早的用 `since` 收窗；Shorts 走 `social.youtube.shorts.list`，参数是 `username`（频道 handle，可带 @，**不收** `/channel/UC…` URL）。
- Instagram：`social.instagram.user_posts.list`，`params: { username }` —— **它是异步的**，会回 `jobId`，用 `data_wait_job` 等它跑完再取行。
- 公众号：`social.wechat_oa.account_articles.list`，`params: { account }`（一页 10 次群发，一次群发可能几篇）；只想看今天发了什么用 `social.wechat_oa.account_today_articles.list`。`account` 传全名只认唯一精确匹配，重名会 422 且不扣费 —— 这时先用 `social.wechat_oa.account_search.search` 拿 `gh_` 原始 ID。

**只取需要的那一页**：复盘看趋势，30–50 条足够；要拉满一年再考虑逐页翻。

### 2. 单篇补充（只补关键几篇）

列表行的指标常常只有赞 / 评 / 藏。要判断"这条为什么好"，挑 top 3 与 bottom 3 各补一次：

- 抖音 · 批量：`social.douyin.posts_batch.list`，`params: { urls }`（最多 20 条，按个计费）—— top/bottom 六条一次拿完，行里带 `input` 用来对回你传的那条。
- 抖音 · 走势：`social.douyin.post_history.list`，`params: { url }`（只收视频 ID 或视频链接，**不收短链**）—— 赞 / 评 / 享的历史快照，能分清"发布即爆"和"慢慢爬上来"。
- 抖音 · 单条：`social.douyin.video.detail`（`{ url }`）—— 文案、时长、音乐。
- 小红书：`social.xiaohongshu.note.detail`（`{ url }`）—— 正文、话题、收藏。
- 公众号：`social.wechat_oa.article_metrics.detail`，`params: { url }` —— 阅读、在看、点赞分开给。

补的是"解释"，不是"更多数字"：一条视频为什么爆，答案通常在开头三秒和话题，不在第四个指标。

## 建表

一行一条作品，列固定，缺的写「未公开」：

| 日期 | 标题 | 形式 | 曝光（播放/阅读） | 赞 | 藏 | 评 | 转 | 互动率 | 涨粉 | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

- 互动率 = (赞 + 藏 + 评 + 转) ÷ 曝光；曝光缺失时**不要拿粉丝数硬除**，写「不可比」。
- 各平台回的指标并不齐：抖音 / 快手 / B 站 / YouTube 带播放，小红书只有赞藏评转没有曝光，公众号要单篇 `article_metrics` 才有阅读 —— 这正是"跨平台不比绝对值"的原因。
- `metrics` 为 `null` = 该平台不公开这一项，不是 0。
- **涨粉**要两次快照才算得出来：这个窗口开始时存一次粉丝数，结束时再存一次；只查一次时这一列留空，别用"总粉丝"顶替。
- 跨平台不要直接比绝对值：公众号的"阅读"、抖音的"播放"、小红书的"曝光"口径不同。跨平台只比**自己的相对位置**（本条在本平台内排第几）。

## 判断

按这三步，别跳：

1. **和自己的中位数比**，不和别人的爆款比。算出本窗口的中位互动率，标出高于中位 1.5 倍的（有效）和低于 0.5 倍的（无效）。
2. **看变量，不看单条**。把作品按「形式 × 选题类型」交叉排一次：图文 vs 视频、教程 vs 观点、产品 vs 故事。哪一格的中位数明显高，那才是这一轮的结论。
3. **一次只改一个变量**。下轮建议最多三条，每条对应一个可替换的动作（封面换法、开头句式、选题来源），不要写"提升内容质量"。

样本少于 6 条时只做描述（这条是什么、数据多少），不做趋势判断 —— 样本太小，任何"规律"都可能是巧合。

复盘回答的是"我这一轮哪里有效"，再往下走两条路：**下一批写什么**（评论里的真实提问 → `data-audience-mining`）、**为什么别人同题能火**（拆一条对标 → `data-viral-teardown`）。

## 输出

先给一句结论（「这个月有效的是『对比测评』这一类，视频形式比图文高 2.3 倍，问题在开头三秒」），再给表，最后三块：

- **有效的**：2–3 条，带数字（哪一类、中位互动率、相对倍数）。
- **无效的**：1–2 条，说清是选题问题还是形式问题。
- **下轮动作**：3 条具体改法 + 3 个候选选题（附一句为什么现在做）。
- **局限**：哪些指标平台没公开、样本多少条、窗口多长。

## 纪律

- 只读公开数据；不登录创作者后台、不导出后台报表、不碰私信与粉丝名单。
- 不把播放量当唯一标准：涨粉、收藏、评论里的真实提问，往往比播放更能指导下一轮。
- 数据留痕：表里保留抓取日期；同一个窗口两次复盘数字不一致时，先查口径而不是改结论。
- 花费：一个号一页作品约 ¥0.004（抖音 / B 站 / 快手 / YouTube）到 ¥0.05（公众号 / 小红书），补 6 篇单篇再加约 ¥0.02–0.2；`post_history` 约 ¥0.005/条，先只给最想解释的那一两条用。