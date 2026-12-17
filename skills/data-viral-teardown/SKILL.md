---
name: data-viral-teardown
description: 把抖音 / 小红书 / B 站 / 微博 / 知乎 / 公众号 / 快手 / 豆瓣的一条爆款内容拆成可复用的零件 —— 取正文 / 图集 / 话题、口播文稿、弹幕、评论反馈与封面同族，输出选题角度、钩子、结构骨架和可复写建议。用户丢来一条链接说"这条为什么火""帮我拆一下""照着写一条"时使用。取数前先读 data-service 的授权规则。
metadata:
  didiskill-handoff:
    - "接到：一条具体作品链接；只给关键词时先取候选让用户挑一条"
    - "交出：拆解卡（选题、钩子、结构、互动点）与可复用骨架"
    - "不交出：直接写成片脚本；一次拆多条链接"
---

# 爆款拆解

拆解不是复述内容，是回答三个问题：**它靠什么让人停下来、靠什么让人看完、靠什么让人互动。** 三问各有一组证据，缺一组就只是读后感。

## 输入

优先要**一条具体链接**：

- 小红书：`https://www.xiaohongshu.com/explore/<笔记ID>?xsec_token=...`，**保留查询参数**，缺了 `xsec_token` 详情会取不到。
- 抖音：`https://www.douyin.com/video/<视频ID>`；分享口令、短链也能用，但完整链接最稳。
- B 站：`https://www.bilibili.com/video/<BV号>`。

用户只给关键词时，先用 `social.xiaohongshu.search` / `social.douyin.search`（`sort: most_liked`）取前 5 条，让他挑一条再拆 —— 不要一次拆五条。

## 怎么跑

### 1. 正文与素材

- 小红书：`social.xiaohongshu.note.detail`，`params: { url }`。拿标题、正文、图集、话题、互动数。
- 抖音：`social.douyin.video.detail`，`params: { url }`。拿文案、时长、音乐、互动数。
- B 站：`social.bilibili.video.detail`，`params: { url }`。
- 微博：`social.weibo.post_detail.detail`（`{ url }`，正文 + 转发链）；视频另走 `social.weibo.video.detail`。
- 知乎：`social.zhihu.content_detail.detail`（`{ url }`）；如果是"一个问题下的高赞回答"，先用 `social.zhihu.question_answers.list`（`{ url: 问题链接 }`）定位那一条。
- 公众号：`social.wechat_oa.article_detail.detail`（`{ url }`）；传播数据另走 `social.wechat_oa.article_metrics.detail`。
- 快手：`social.kuaishou.detail`（`{ url }`）；小红书视频笔记用 `social.xiaohongshu.video.detail`，不要用 `note.detail` 硬取。
- 豆瓣：`social.douban.comments`（短评 / 讨论，≈¥0.009）或 `social.douban.reviews.comments`（长评，≈¥0.16，只有真要读全文才打）。
- 视频号：`social.wechat_channels.video.detail`（`{ object_id }`，≈¥0.046），评论走 `social.wechat_channels.comments`（≈¥0.054/页）。视频号没有文稿能力，口播要自己听。

详情缺字段（长文被截、图集只给部分）时，用 `search.read`（`params: { url }`）抓原页正文补一次。

### 2. 口播 / 字幕

- `social.douyin.transcript`（`{ url }`）或 `social.bilibili.transcript`（`{ url }`）。
- 返回 `empty_reason: no_speech` 是「这条视频没人说话」，不是失败；纯音乐、字幕卡、画面流就跳过这一步，改看画面节奏。

### 3. 反馈面

- 评论：`social.xiaohongshu.comments` / `social.douyin.comments`（`{ url }`，可带 `sort: most_liked`）。取 1 页就够，看**高赞前 10 条**：他们在补充什么、反驳什么、问什么。
- 弹幕：`social.bilibili.danmaku.list`（`{ url }`）。弹幕看的是"哪一秒观众有反应"，比评论更贴节奏。
- B 站：`social.bilibili.comments`（`{ url }`）+ `social.bilibili.comment_replies.comments`（`{ url, comment_id }`）；弹幕照旧走 `danmaku.list`，看"第几秒有反应"。
- 微博：`social.weibo.comments`（`{ url }`）+ `social.weibo.reposts.list`（`{ url }`）—— **转发语常常比评论更像真实态度**，带情绪的二创多在这一层。
- 知乎：`social.zhihu.content_comments.comments`（`{ url }`）+ `social.zhihu.comment_replies.comments`（`{ url, comment_id }`）。
- 公众号：`social.wechat_oa.article_comments.comments`（`{ url }`，≈¥0.045/页）；留言偏长，取一页就够。
- 快手：`social.kuaishou.comments`（`{ url }`，≈¥0.011/页）。
- 楼中楼只在某条高赞评论明显是争议中心时展开一次（`social.xiaohongshu.sub_comments.comments`，`{ url, comment_id }`）。

### 4. 视觉与同族

- 封面反查：`search.reverse_image`（`{ url: 封面图URL }`），看这套视觉被谁用过、是不是模板。
- 同族内容：`search.similar`（`{ url }`）找语义相近的页面，判断这个角度是孤例还是已被写透。

## 拆解卡（输出主体）

一条内容一张卡，八格都要有，没证据的格子写「未取到」，不要编：

1. **选题**：它承诺给观众什么（一句「看完你会得到 X」）。
2. **人群**：正文与评论里反复出现的人是谁、在什么场景下看。
3. **钩子（0–3 秒 / 首图）**：第一句、第一帧、标题三件事里，哪一件在制造信息缺口或冲突。
4. **结构**：按时间或段落切 3–6 段，每段一句「这一段在做什么」（立问题 / 给反例 / 上证据 / 收结论）。
5. **信息增量**：观众看完多知道了哪一件事；如果没有，它靠什么替代（情绪、审美、身份认同）。
6. **情绪与立场**：站在谁那边、反对谁；用词的温度。
7. **互动点**：评论区在争什么、问什么 —— 这是下一条的选题库。
8. **可复制性**：哪些零件能直接搬（结构、句式、封面版式），哪些搬不动（人物、资源、时效）。

## 骨架模板

拆完给一条能直接写的骨架，不要只给评价：

```
0–3s   钩子：<一句冲突 / 一个反常识结论 / 一个具体数字>
3–15s  立问题：<观众此刻的默认认知是什么>
中段   3 个信息点：<证据 1> / <证据 2> / <证据 3>，每点配一个具体例子
收尾   立场句 + 一个可执行动作（收藏 / 评论回答 / 试一次）
封面   <主体 + 一行不超过 12 字的字>
```

## 花费与边界

- 一条完整拆解 ≈ 4–7 次调用（详情 + 文稿 + 评论 + 1–2 次图搜 / 相似），小红书类目约 ¥0.15，抖音 / B 站约 ¥0.02。
- 只分析公开内容；引用原话要标出处，长引用不超过两句。
- 不评价创作者本人，不判断内容真假（除非用户明确要求核查，那时另走 `search.crosscheck`）。
- 拆出来的结构可以学，图、文、音频不能直接搬 —— 提醒用户这一点，不要生成"洗稿版"。