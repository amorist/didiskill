# 21 个免费社媒端点明细

`provider` = `sft`，`price = $0`，方法 `POST`，统一入口：

```
POST https://api.monid.ai/v1/run
{"provider":"sft","endpoint":"/free/…","maxCost":0,"input":{…}}
```

额度：四平台共用 50 次/小时、200 次/天；全部 sft 端点共用 300 次/天；UTC 零点重置；空结果不计。

字段名以 `python3 scripts/monid.py inspect <endpoint>` 为准。异步端点（IG 帖子）先返回 RUNNING，脚本会自动轮询。

## TikTok（6）

### `/free/tiktok/search`
- 入参：`query`（必填，≤200 字）、`limit`（1–20，默认 10）、`postedWithin`（`yesterday` / `this-week` / `this-month` / `last-3-months` / `last-6-months`，滚动窗）、`sortBy`（`relevance` / `most-liked` / `date-posted`）。
- 返回：最多 20 条，id、url、author（handle + displayName）、text、likes、comments、shares、views、durationSeconds、postedAt、thumbnailUrl。
- 注意：窗口是"从此刻往回数"，要自然月得拿 30d 结果再按 `postedAt` 过滤；无匹配 404，不计额度。

### `/free/tiktok/profile`
- 入参：`handle`（用户名、@用户名或主页链接）。
- 返回：handle、displayName、bio、followers、following、posts、likes、verified、private、avatarUrl、url。
- 注意：不存在 404；作品列表另调 `videos`。

### `/free/tiktok/videos`
- 入参：`handle`。
- 返回：最近作品最多 10 条，字段同 search。
- 注意：私密或不存在 404。

### `/free/tiktok/video`
- 入参：视频 id（或 URL）。
- 返回：id、url、author、text、hashtags、likes、comments、shares、views、durationSeconds、postedAt、thumbnailUrl。
- 注意：**不提供下载地址**；已删除 404。

### `/free/tiktok/comments`
- 入参：视频 id。
- 返回：一级评论最多 20 条：id、author、text、likes、replies、postedAt。
- 注意：一次一页；无评论 404。

### `/free/tiktok/transcript`
- 入参：视频 id。
- 返回：videoId、整段文本、时间分段（startMs / durationMs / text），language 为 null。
- 注意：无口播 404。

## Instagram（4）

### `/free/instagram/profile`
- 入参：`handle`（用户名、@用户名或主页链接）。
- 返回：handle、displayName、bio、followers、following、posts、verified、private、avatarUrl、url、externalUrl。
- 注意：不存在或私密 404；`posts` 有时为 0（来源没给），别当"没发过帖"。

### `/free/instagram/posts`
- 入参：`handle`、`limit`（1–36，默认 12）。
- 返回：`handle` + `posts[]`：id、url、author、text、mediaType、likes、comments、views、postedAt、thumbnailUrl。
- 注意：**异步，约 1 分钟**；私密或不存在 404；`views` 对图片帖常为 null。

### `/free/instagram/reels`
- 入参：`handle`、`limit`（1–12，默认 12）、`cursor`（上一页返回的 `nextCursor`）。
- 返回：`handle` + `reels[]`（id、url、author、text、likes、comments、views、durationSeconds、postedAt、thumbnailUrl）+ `nextCursor`。
- 注意：一页可能少于 limit，甚至为空，只要 `nextCursor` 非 null 就还有下一页；**每页各计一次额度**。

### `/free/instagram/comments`
- 入参：`post`（帖子或 Reel 的 URL 或 shortcode）、`limit`（1–50，默认 20）。
- 返回：`postId` + `comments[]`：id、author、text、likes、replies、postedAt。
- 注意：只取一级评论，无嵌套回复；无评论或帖子不可见 404。

## Reddit（5）

### `/free/reddit/search`
- 入参：关键词、`postedWithin`（省略默认近一个月）。
- 返回：最多 10 条：id、url、title、subreddit、author、text、likes、comments、postedAt、thumbnailUrl。
- 注意：**全词匹配**，每个词都要命中，`OR` 无效；`text` 常为 null，`likes/comments/postedAt` 也可能 null——要精确就对该帖调 `post`（同样耗额度）。

### `/free/reddit/subreddit-posts`
- 入参：版块名、`sort`（top 默认覆盖全时段，配 `postedWithin` 才限窗口）、`limit`（≤25）。
- 返回：id、url、title、subreddit、author、text（截到 1000 字，超出以 … 结尾；链接/图片帖为 null）、likes、comments、postedAt。
- 注意：未知或私密版块 404。

### `/free/reddit/post`
- 入参：帖子 id。
- 返回：id、url、title、subreddit、author、text、likes、upvoteRatio、comments、postedAt、thumbnailUrl。

### `/free/reddit/comments`
- 入参：帖子 id。
- 返回：最多 25 条，按楼层顺序（仅第一页）：id、author、text、likes、replies、postedAt、parentId、depth。
- 注意：无评论 404。

### `/free/reddit/user`
- 入参：用户名。
- 返回：handle、displayName、bio、followers（总 karma）、postKarma、commentKarma、posts、verified、avatarUrl、url、joinedAt。

## YouTube（6）

### `/free/youtube/search`
- 入参：关键词。
- 返回：最多 10 条，相关度排序：id、url、title、channel、author、views、durationSeconds、thumbnailUrl。
- 注意：部分结果 `postedAt/likes/comments` 为 null，`text` 可能是截断摘要；要完整一行调 `video`（同样耗额度，只挑需要的）。

### `/free/youtube/video`
- 入参：视频 id。
- 返回：id、url、title、text（简介）、channel、author、views、likes、comments、durationSeconds、postedAt、thumbnailUrl。

### `/free/youtube/transcript`
- 入参：视频 id、`language`（字幕语言）。
- 返回：videoId、language、整段文本、时间分段。
- 注意：无字幕 404；额度比同组其他端点更紧，按需取。

### `/free/youtube/comments`
- 入参：视频 id。
- 返回：一级评论最多 20 条：id、author、text、likes、replies、postedAt。
- 注意：关闭评论或无评论 404。

### `/free/youtube/channel`
- 入参：频道 handle 或 id。
- 返回：handle、displayName、bio、followers（订阅数）、posts（视频数）、verified、avatarUrl、url、channelId。

### `/free/youtube/channel-videos`
- 入参：频道 handle 或 id。
- 返回：最近视频最多 10 条，字段同 search + likes/comments。

## 三条硬规矩

1. `maxCost` 保持 0；调大就是给自己开口子。
2. 一次 `search` 已能拿 10–20 条，别为"更全"在同一关键词上连刷——按小时和按天都有限。
3. 404 是"没有"，不是"出错"；不要拿空数据当结论，换关键词或放宽窗口再试。