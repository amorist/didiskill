---
name: monid-free-social
description: Monid 免费社媒数据 API（$0）的调用技能：用一条 Monid key 读 TikTok、Instagram、Reddit、YouTube 的搜索、账号资料、帖子/作品列表、单条详情、评论和逐字稿，共 21 个 /free/ 端点，provider 固定 sft。用户要查某话题最近的爆款视频、看 Reddit 讨论、扒创作者资料或要视频逐字稿，又不想付平台 API 费用时使用；含 key 配置引导与免费额度余量查询。找人、领英资料、工作邮箱走同套 key 的 monid-free-people。
metadata:
  didiskill-handoff:
    - 接到：要 TikTok / Instagram / Reddit / YouTube 的公开数据（搜话题、看账号、扒作品、取评论、要逐字稿），或不想付平台 API 费用的社媒取数
    - 交出：搜索/资料/作品/评论/逐字稿的结果表与原链接、创作者画像、免费额度余量
    - 不交出：LinkedIn 找人（走 monid-free-people）、付费端点、绕过每日额度上限、承诺流量或涨粉结果
---

# Monid 免费社媒 API

只做一件事：用 **$0 端点**读 TikTok、Instagram、Reddit、YouTube 的公开数据。底层是 `POST https://api.monid.ai/v1/run`，`provider` 固定 `sft`，端点形如 `/free/tiktok/search`。价格是 $0，不是"免费试用"，但有每日调用上限。

不归这个技能管的：LinkedIn 找人 / 领英资料 / 工作邮箱（用 `monid-free-people`）、付费端点、钱包、图片视频生成、其他数据商。

## 第一步：让用户配 key

```bash
python3 scripts/keys.py check monid
```

没配置就明确告诉用户这一步，不要自己猜 key、不要跳过：

1. 打开 https://app.monid.ai/access/api-keys 建 key（形如 `monid_live_...`，**只显示一次**，关掉就看不到）；
2. 回到这里执行 `python3 scripts/keys.py set monid`，粘贴进去（不回显）；
3. `python3 scripts/monid.py whoami` 验证。

key 存在 `~/.didiskill/keys/monid.env`（0600），与 `monid-free-people` 共用同一份。不进仓库、不进对话、不回显明文。

## 第二步：先看还剩多少额度

```bash
python3 scripts/monid.py quota
```

- 四个平台的端点共用 **50 次/小时、200 次/天**；
- 全部 sft 免费端点共用 **300 次/天**；
- 每天 **UTC 00:00 重置**（北京时间次日 08:00）；
- **空结果不计**（404 / 无匹配），有返回才算一次。

额度紧时按这个顺序省：先 `search` 拿列表 → 只对真要看的那几条调 `video` / `profile` / `transcript`。快到上限先告诉用户剩余多少，再问要不要继续。

## 怎么调

```bash
python3 scripts/monid.py list
python3 scripts/monid.py inspect /free/tiktok/search
python3 scripts/monid.py run /free/tiktok/search \
  --data '{"query":"claude code","limit":20,"postedWithin":"this-month","sortBy":"most-liked"}'
```

- `run` 默认 `maxCost: 0`，付费端点会被网关直接拒——这是护栏，别为了"试试"调大。
- **异步端点会自动轮询**（如 `instagram/posts`，通常 1 分钟）：终端会打 `… RUNNING，已等 Ns`，属于正常等待，不要重复发。
- 参数以 `inspect` 为准；别照抄示例里的字段名硬猜。
- `--out 文件` 落盘，`--raw` 看完整运行记录。
- 直连不稳时加代理：`HTTPS_PROXY=http://127.0.0.1:7890`；脚本带幂等键重试，不会重复计费。

## 能查什么（21 个）

**TikTok（6）**

| 端点 | 拿到什么 |
| --- | --- |
| `/free/tiktok/search` | 搜索，最多 20 条：作者、文案、点赞/评论/分享/播放、发布日、封面 |
| `/free/tiktok/profile` | 账号：粉丝、关注、作品数、总点赞、是否认证 |
| `/free/tiktok/videos` | 最近作品，最多 10 条 |
| `/free/tiktok/video` | 单条详情，含话题标签；**不含下载地址** |
| `/free/tiktok/comments` | 一级评论，最多 20 条 |
| `/free/tiktok/transcript` | 口播逐字稿 + 时间戳分段 |

**Instagram（4）**

| 端点 | 拿到什么 |
| --- | --- |
| `/free/instagram/profile` | 账号：粉丝、关注、帖子数、外链 |
| `/free/instagram/posts` | 最近帖子，默认 12 条、最多 36 条；**约 1 分钟** |
| `/free/instagram/reels` | Reels 每页最多 12 条，用返回的 `nextCursor` 续页（每页各计一次） |
| `/free/instagram/comments` | 帖子一级评论，最多 50 条（传帖子的 URL 或 shortcode） |

**Reddit（5）**

| 端点 | 拿到什么 |
| --- | --- |
| `/free/reddit/search` | 搜索，最多 10 条（**全词匹配**） |
| `/free/reddit/subreddit-posts` | 版块帖子，最多 25 条，可按 top/new + 时间窗 |
| `/free/reddit/post` | 单帖：分数、赞踩比、评论数 |
| `/free/reddit/comments` | 评论，最多 25 条（仅首页） |
| `/free/reddit/user` | 账号：总 karma、发帖/评论 karma、注册时间 |

**YouTube（6）**

| 端点 | 拿到什么 |
| --- | --- |
| `/free/youtube/search` | 搜索，最多 10 条 |
| `/free/youtube/video` | 单视频：描述、播放、点赞、评论 |
| `/free/youtube/transcript` | 字幕逐字稿（可指定 `language`） |
| `/free/youtube/comments` | 评论，最多 20 条 |
| `/free/youtube/channel` | 频道：订阅数、视频数 |
| `/free/youtube/channel-videos` | 频道最近视频，最多 10 条 |

字段与每条注意事项见 [references/endpoints.md](references/endpoints.md)。

## 几个常用打法

**某话题的爆款**：TikTok `search` 用 `sortBy=most-liked` + `postedWithin=this-month`，一次 20 条；不够就换关键词再搜一轮，**别**对同一关键词反复拉。要看创作者底细，再对 top 3–5 的 handle 调 `profile`。

**判断"是不是真爆"**：播放/点赞只是表层，把粉丝数一起看——小号大播放才叫破圈。

**要"本月"这种自然月**：`postedWithin` 是滚动窗（24h / 7d / 30d / 90d / 180d），不是自然月；拿 30d 的结果再按 `postedAt` 自己过滤到当月。

**Reddit 舆情**：`search` 拿标题和分数 → 值得深读的再 `post` 补赞踩比。`text` 常为 null、`likes/comments` 可能为 null，是端点特性。

**IG 长列表**：`reels` 一页最多 12 条，翻页用 `nextCursor`，**每页都算一次额度**，翻两页就够看趋势了。

**要视频讲了什么**：`transcript` 一次一条，按需取。

## 出错怎么办

| 现象 | 处理 |
| --- | --- |
| 未配置 / 401 | 让用户去 app.monid.ai 建 key，再 `keys.py set monid` |
| 429 | 额度用完：报剩余与重置时间（UTC 零点 / 北京 08:00），问是否改天 |
| 404 | 无匹配或目标不存在，不计额度；放宽关键词或时间窗 |
| 402 | 钱包不足；免费端点不该出现，检查是不是调大了 `--max-cost` |
| 一直 RUNNING | 异步端点在跑（IG 帖子约 1 分钟），别重复发；超过 5 分钟会给出 runId 让你稍后取 |
| 字段是 null | 该端点本身可能不返回（如 Reddit 搜索的 text），换 `post` / `video` 补 |

## 交付

给表格：创作者、文案首句、播放/点赞、发布时间、原链接。链接用返回的 `url`，不要自己拼。数字照抄，缺就写"未返回"，不要估。跨平台对比分开列，别混成一张表。