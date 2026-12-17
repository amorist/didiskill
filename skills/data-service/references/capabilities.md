# 能力速查

三条使用规则：

1. **id 以目录现值为准，别按字面拼。** 同一平台有多个动作落到同一个动词时，id 会带动作段（`social.xiaohongshu.note.detail`、`social.douyin.user_posts.list`）；只有一种动作时省略（`social.douyin.trending.list`、`social.bilibili.comments`）。老库里可能还留着省略动作段的写法（如 `social.<平台>.detail`），第一次调用前用 `data_list_capabilities` 搜 `profile` / `detail`，**以返回的 id 为准**，搜不到就说明这一族没开，不要凭印象补。 同平台里多个动作归到同一个动词时，id 会带动作段（`social.xiaohongshu.note.detail`、`social.douyin.video.detail`），所以不要拿「平台 + 动词」直拼。下表是常用起点，调用前用 `data_list_capabilities` / `data_describe_capability` 核一遍。
2. **价格只是量级**（人民币，单次），随汇率与上游调价变动；`per_row` 的能力会随 `limit` 放大，报价以目录里的 `pricing` 为准。
3. **只列常用**。社交目录本身有八百多条（含快手、Instagram、TikTok、YouTube、Twitter、Reddit、点评、电商、招聘等），要哪个平台按 `family` / `search` 现查。

## 社媒 · 内容

| 能力 id | 用途 | 必填参数 | 量级 |
| --- | --- | --- | --- |
| `social.xiaohongshu.search` | 关键词搜笔记 | `keyword`（`sort` / `date_range` / `content_type` / `page_token`） | ≈¥0.037/次 |
| `social.xiaohongshu.note.detail` | 笔记全文、图集、话题 | `url`（保留 `xsec_token`） | ≈¥0.037/次 |
| `social.xiaohongshu.comments` | 一级评论 | `url`（`sort` / `page_token`） | ≈¥0.037/页 |
| `social.xiaohongshu.sub_comments.comments` | 楼中楼 | `url` + `comment_id` | ≈¥0.037/页 |
| `social.xiaohongshu.comments_batch.comments` | 多链接评论一次取 | `urls`（1–20 条） | 按目标数 |
| `social.xiaohongshu.user_posts.list` | 账号笔记列表 | `user_id` | ≈¥0.037/页 |
| `social.xiaohongshu.hashtag.list` | 话题页内容 | `topic_id` | ≈¥0.037/页 |
| `social.douyin.search` | 关键词搜视频（行带 `author_follower_count`） | `keyword`（`sort` / `publish_time`） | ≈¥0.056/10 条 |
| `social.douyin.video.detail` | 单条视频详情 | `url` | ≈¥0.004/次 |
| `social.douyin.transcript` | 口播文稿 | `url` | ≈¥0.004/次 |
| `social.douyin.comments` | 评论（每页约 20 条） | `url` | ≈¥0.004/页 |
| `social.douyin.danmaku.list` | 弹幕 | `url` | ≈¥0.004/页 |
| `social.douyin.user_posts.list` | 作品列表 | `user_id`（secUid，`MS4w` 开头） | ≈¥0.004/页 |
| `social.bilibili.search` | 搜视频 | `keyword` | ≈¥0.004/20 条 |
| `social.bilibili.video.detail` | 视频详情 | `url` | ≈¥0.004/次 |
| `social.bilibili.transcript` | 字幕文稿 | `url` | ≈¥0.004/次 |
| `social.bilibili.danmaku.list` | 第一分 P 弹幕 | `url` | ≈¥0.004/次 |
| `social.bilibili.comments` | B 站评论（热评在前） | `url` | ≈¥0.004/页 |
| `social.bilibili.comment_replies.comments` | B 站楼中楼 | `url` + `comment_id` | ≈¥0.004/页 |
| `social.bilibili.video_parts.list` | 视频分 P 列表 | `url` | ≈¥0.004/次 |
| `social.xiaohongshu.video.detail` | 小红书视频笔记详情 | `url` | ≈¥0.037/次 |
| `social.kuaishou.search` | 快手搜索（**贵档**） | `keyword` | ≈¥0.054/次 |
| `social.kuaishou.detail` | 快手视频详情 | `url` | ≈¥0.005/次 |
| `social.kuaishou.comments` | 快手评论 | `url` | ≈¥0.011/页 |
| `social.wechat_channels.search` | 视频号搜索（**超贵**，¥0.40/次） | `keyword` | ≈¥0.40/次 |
| `social.wechat_channels.video.detail` | 视频号视频详情 | `object_id` | ≈¥0.046/次 |
| `social.wechat_channels.comments` | 视频号评论 | `object_id` | ≈¥0.054/页 |
| `social.douban.search` | 豆瓣搜索 | `keyword` | ≈¥0.009/次 |
| `social.douban.comments` | 豆瓣短评 / 讨论 | `url` | ≈¥0.009/页 |
| `social.douban.reviews.comments` | 豆瓣长评（**最贵一档**） | `url` | ≈¥0.16/次 |
| `social.weibo.search` | 微博搜索 | `keyword` | ≈¥0.005/11 条 |
| `social.weibo.post_detail.detail` | 微博正文 / 转发链 | `url` | ≈¥0.005/次 |
| `social.weibo.video.detail` | 微博视频详情 | `url` | ≈¥0.005/次 |
| `social.weibo.comments` | 微博评论 | `url` | ≈¥0.004/页 |
| `social.weibo.comment_replies.comments` | 微博楼中楼 | `comment_id` | ≈¥0.005/页 |
| `social.weibo.reposts.list` | 转发列表（看二次传播怎么说） | `url` | ≈¥0.005/页 |
| `social.zhihu.search` | 知乎搜索 | `keyword` | ≈¥0.005/20 条 |
| `social.zhihu.content_detail.detail` | 回答 / 文章正文 | `url` | ≈¥0.004/次 |
| `social.zhihu.question_answers.list` | 问题下的回答 | `url` | ≈¥0.005/页 |
| `social.zhihu.content_comments.comments` | 回答 / 文章评论 | `url` | ≈¥0.004/页 |
| `social.zhihu.comment_replies.comments` | 知乎评论回复 | `url` + `comment_id` | ≈¥0.004/页 |
| `social.wechat_oa.article_search.search` | 公众号文章搜索 | `keyword` | ≈¥0.037/次 |
| `social.wechat_oa.account_articles.list` | 公众号历史文章 | `account`（微信号 / `gh_` ID） | ≈¥0.037/页 |
| `social.wechat_oa.article_metrics.detail` | 单篇传播数据 | `url` | ≈¥0.037/次 |
| `social.wechat_oa.article_detail.detail` | 公众号正文（详情取不全时补一次） | `url` | ≈¥0.037/次 |
| `social.wechat_oa.article_comments.comments` | 公众号文章评论 | `url` | ≈¥0.045/页 |
| `social.wechat_oa.comment_replies.comments` | 公众号评论回复 | `url` + `comment_id` | ≈¥0.045/页 |

> 公众号与小红书是「贵档」（≈¥0.037/次），抖音 / B 站 / 微博 / 知乎 / YouTube 是「便宜档」。同一个结论优先用便宜档交叉验证，只有必须时才打贵档。

## 社媒 · 账号与自有作品（复盘用）

| 能力 id | 用途 | 必填参数 | 量级 |
| --- | --- | --- | --- |
| `social.douyin.creator_search.search` | 达人搜索（账号发现） | `keyword`（`follower_range` / `user_type`） | ≈¥0.004/20 个 |
| `social.douyin.profile.detail` | 账号资料 | `user_id` | ≈¥0.004/次 |
| `social.douyin.creator_benchmark.detail` | 同类达人对比 | `user_id`（secUid） | ≈¥0.004/次 |
| `social.douyin.creator_trend.list` | 涨粉趋势 | `user_id`（secUid） | ≈¥0.004/次 |
| `social.douyin.creator_audience.detail` | 粉丝画像 | `user_id`（`dimension`：设备价带 / 性别 / 年龄 / 省份） | ≈¥0.004/次 |
| `social.douyin.xingtu_creator_search.search` | 星图达人搜索（带商业指数与三档报价） | `keyword` | ≈¥0.004/20 个 |
| `social.douyin.xingtu_creator_rankings.list` | 星图榜单 | `industry` + `ranking_type` + `time_window` | ≈¥0.004/次 |
| `social.douyin.xingtu_rate_card.detail` | 星图报价明细 | `douyin_id`（抖音号，不是 secUid） | ≈¥0.004/次 |
| `social.douyin.xingtu_creator_analytics.detail` | 星图达人分析 | `douyin_id` | ≈¥0.004/次 |
| `social.douyin.xingtu_conversion_ability.list` | 星图转化能力 | `douyin_id` | ≈¥0.004/次 |
| `social.douyin.xingtu_video_performance.list` | 星图视频表现 | `douyin_id` | ≈¥0.004/次 |
| `social.xiaohongshu.search_users.search` | 用户搜索（找博主） | `keyword`（`follower_range` / `user_type`） | ≈¥0.037/页 |
| `social.xiaohongshu.profile.detail` | 小红书账号资料 | `user_id` | ≈¥0.037/次 |
| `social.xiaohongshu.user_posts.list` | 账号笔记列表 | `user_id` | ≈¥0.037/页 |
| `social.douyin.user_posts.list` | 账号作品列表 | `user_id`（`since` / `until` 可选，翻页不按 `since` 过滤） | ≈¥0.004/页 |
| `social.douyin.posts_batch.list` | 多作品一次补数 | `urls`（最多 20 条，按个计费） | ≈¥0.004/条 |
| `social.douyin.post_history.list` | 单条作品的赞 / 评 / 享历史快照 | `url`（视频 ID 或链接，不收短链） | ≈¥0.005/次 |
| `social.bilibili.user_search.search` | B 站账号搜索（按昵称 / 关键词） | `keyword` | ≈¥0.004/次 |
| `social.bilibili.profile.detail` | UP 主资料 | `user_id`（数字 mid） | ≈¥0.004/次 |
| `social.bilibili.followers.list` | B 站粉丝数（精确值） | `user_id` | ≈¥0.004/次 |
| `social.bilibili.user_posts.list` | UP 主作品列表 | `user_id` | ≈¥0.004/页 |
| `social.kuaishou.user_posts.list` | 快手作品列表 | `user_id` | ≈¥0.004/页 |
| `social.youtube.profile.detail` | 频道资料 | `url`（频道 URL） | ≈¥0.004/次 |
| `social.youtube.user_posts.list` | 频道视频列表（不翻页，单次最多 50） | `url`（频道 URL，`since` / `sort` 可选） | ≈¥0.004/10 条 |
| `social.youtube.shorts.list` | 频道 Shorts | `username`（handle，可带 @） | ≈¥0.004/10 条 |
| `social.instagram.profile.detail` | IG 账号资料 | `username` | ≈¥0.004/次 |
| `social.instagram.user_posts.list` | IG 帖子列表（异步） | `username` | ≈¥0.004/30 条 |
| `social.weibo.user_search.search` | 微博账号搜索 | `keyword` | ≈¥0.005/次 |
| `social.weibo.user_about.list` | 微博详细资料（认证 / 简介 / 关注数） | `user_id` | ≈¥0.005/次 |
| `social.weibo.user_post_search.search` | 在某人的微博里搜关键词 | `user_id` + `keyword` | ≈¥0.005/次 |
| `social.zhihu.user_search.search` | 知乎账号搜索 | `keyword` | ≈¥0.005/次 |
| `social.zhihu.user_articles.list` | 知乎用户文章 / 回答列表 | `url` | ≈¥0.004/页 |
| `social.kuaishou.user_search.search` | 快手账号搜索（**贵档**） | `keyword` | ≈¥0.054/次 |
| `social.douyin.profile_by_id.detail` | 按数字 UID 查主页（只有抖音号、没有 secUid 时） | `uid` | ≈¥0.004/次 |
| `social.douyin.user_overview.list` | 作者一览（粉丝 / 作品 / 近期表现汇总） | `user_id` | ≈¥0.011/次 |
| `social.douyin.billboard_account_search.search` | 热点宝账号搜索（按赛道找号） | `keyword` | ≈¥0.005/次 |
| `social.wechat_oa.account_principal.detail` | 公众号认证主体（判断矩阵号同属一家） | `account` | ≈¥0.037/次 |
| `social.wechat_channels.profile.detail` | 视频号主页（**贵**） | `username` | ≈¥0.054/次 |
| `social.wechat_channels.list` | 视频号作品列表（**超贵**，¥0.31/次，按号取） | `username` | ≈¥0.31/次 |
| `social.wechat_oa.account_search.search` | 公众号搜索 | `keyword` | ≈¥0.1/20 个 |
| `social.wechat_oa.account_profile.detail` | 公众号资料 | `account`（微信号 / `gh_` ID） | ≈¥0.05/次 |
| `social.wechat_oa.account_articles.list` | 公众号历史文章 | `account` | ≈¥0.05/30 篇 |
| `social.wechat_oa.account_today_articles.list` | 公众号当日文章 | `account` | ≈¥0.05/次 |
| `social.wechat_oa.article_metrics.detail` | 单篇传播数据（阅读/在看/点赞） | `url` | ≈¥0.037/次 |

国内平台的价差比海外大，同一条结论先挑便宜档验证：

- **便宜档（≈¥0.004–0.011）**：抖音、B 站、知乎、微博、豆瓣短评、快手视频详情。
- **贵档（≈¥0.037–0.11）**：小红书全部（¥0.037）、公众号（¥0.037–0.107）、快手搜索与账号搜索（¥0.054）、抖音话题搜索（¥0.104）、小红书蒲公英广场（¥0.107）。
- **最贵（¥0.16）**：豆瓣长评 `social.douban.reviews.comments`，只有真要读整篇影评 / 书评时才打。

「账号对标」先打哪一枪，各平台不一样，别一概而论：

- **抖音**：`creator_search`（≈¥0.004/20 个）最便宜，先按赛道词 + 粉丝档圈号；内容搜索（`search`，≈¥0.056/10 条）贵十倍，只用来补漏或按 author 反查。
- **小红书**：账号搜索与笔记搜索同价（¥0.037），要"看内容再定号"就直接搜笔记，省一次调用。
- **公众号**：先用 `article_search`（≈¥0.054）搜文章、顺作者找号，比对 `account_search`（¥0.107）直接搜号便宜一半。
- **快手**：内容搜索与账号搜索都是 ¥0.054，先定准词，一页够用。
- **视频号**：搜索 ¥0.40、作品列表 ¥0.31，除非用户明确要做视频号，否则不建议为对标打这一档。

## 电商与选品

| 能力 id | 用途 | 必填参数 | 量级 |
| --- | --- | --- | --- |
| `social.douyin.product_search.search` | 抖音商品搜索（只出第 1 页，一页 30 条） | `keyword` | ≈¥0.05/次 |
| `social.douyin.product_detail.detail` | 抖音商品详情 | `product_id`（从搜索结果取） | ≈¥0.05/次 |
| `social.douyin.live_product_search.search` | 直播挂车商品（每次最多 3 条） | `keyword` | ≈¥0.004/次 |
| `social.tiktok.shop_search.search` | TikTok Shop 商品 | `keyword`（`country`） | ≈¥0.004/10 条 |
| `social.tiktok.shop_creator.detail` | TikTok 带货达人 | `username`（`country`） | ≈¥0.004/次 |
| `social.tiktok.shop_hot_products.list` | TikTok 商城热销榜（整榜 ≤50；只有 ID/JP/MX/MY/PH/SG/TH/VN 有榜） | `country` | ≈¥0.005/次 |
| `social.tiktok.shop_category_products.list` | TikTok 类目商品 | `category_id`（`country`，默认 US） | ≈¥0.005/页 |
| `social.tiktok.shop_product_detail.detail` | TikTok 商品详情（`sold_count`、评分分布） | `id`（`country`） | ≈¥0.004/次 |
| `social.kuaishou.shopping_rank.list` | 快手带货榜（`board`：`hosts` / `products`，整榜 ≤50） | — | ≈¥0.005/次 |
| `commerce.taobao.search` | 淘宝 / 天猫搜索（**带价格、排序或 `tmall_only` 时不能翻页**） | `keyword` | ≈¥0.09/20 条 |
| `commerce.taobao.list` | 淘宝详情 / 评价 / 问大家（同一入口按 `page` 与模式切） | `url`（商品 ID 或链接） | 按档 |
| `commerce.jd.search` | 京东搜索（**销量基本为空，别当 0**；按 5 条计费） | `keyword` | ≈¥0.017/5 条 |
| `commerce.jd.product_price.detail` | 京东到手价 | `item_id` | ≈¥0.037/次 |
| `commerce.alibaba1688.search` | 1688 找货源（`min_order_quantity`、`repurchase_rate`、`supports_dropship`） | `keyword` | ≈¥0.019/20 条 |
| `commerce.alibaba1688.image_search.search` | 1688 图搜同款 | `image_url` | ≈¥0.037/5 条 |
| `commerce.amazon.list` | Amazon 类目畅销榜（`keyword` 传榜页 URL 或类目短名） | `keyword` | ≈¥0.009/20 条 |
| `commerce.amazon.search` | Amazon 商品搜索 | `keyword` | ≈¥0.015/10 条 |
| `commerce.amazon.bulk_search_volume.search` | Amazon 月搜索量（**只美国站**） | `keywords`（1–20） | ≈¥0.077/次 |
| `commerce.amazon.product_competitors.list` | Amazon 竞品 | `asin` | ≈¥0.077/次 |
| `commerce.amazon.ranked_keywords.list` | Amazon 反查关键词（**最贵一档，锁品后再打**） | `asin` | ≈¥1.87/次 |
| `commerce.shopee.search` | Shopee 商品搜索（**不传 `country` 默认印尼**） | `keyword`（`country`） | ≈¥0.043/20 条 |
| `commerce.shopee.trending_searches.search` / `search_suggest.search` | Shopee 热搜词 / 联想词 | `country` | ≈¥0.04/次 |
| `commerce.ebay.list` | eBay **已售 / 已结束成交**（`days` 默认 30，真实成交侧数据） | `keyword` | ≈¥0.009/20 条 |
| `commerce.ebay.search` | eBay 在售 | `keyword` | ≈¥0.009/20 条 |
| `commerce.xianyu.search` | 闲鱼二手在售 | `keyword` | ≈¥0.05/20 条 |
| `commerce.walmart.search` / `commerce.etsy.search` / `commerce.temu.search` / `commerce.aliexpress.search` | 其余货架搜索（销量多数不回） | `keyword` | ≈¥0.009–0.02 |
| `commerce.dewu.detail` | 得物按链接查价格概要 | `url` | 按档 |

三个口径要点：**内容平台在 `social.*`、货架电商在 `commerce.*`**（TikTok Shop 例外，仍是 `social.tiktok.shop_*`）；京东销量空是没给、不是 0；「10万+」这类约数是下限，不能当精确基数。

## 热榜与词热度

| 能力 id | 用途 | 必填参数 | 量级 |
| --- | --- | --- | --- |
| `social.xiaohongshu.trending.list` | 小红书热榜 | — | ≈¥0.037/次 |
| `social.douyin.trending.list` | 抖音热榜（`boards`：hotspot / seeding / entertainment …） | — | ≈¥0.004/次 |
| `social.douyin.trending_history.list` | 抖音热榜历史（`hours` 1–168） | — | ≈¥0.004/次 |
| `social.douyin.billboard_low_fan_explosion.list` | 热点宝低粉爆款榜（原生低粉榜，行带作者粉丝数 + 真实播放） | `time_window`（`1h` / `1d` / `3d` / `7d`），`keyword` 可选 | ≈¥0.005/页 |
| `social.douyin.billboard_video_hot.list` | 热点宝视频热榜（`board`：`all` / `follower_growth` / `like_rate`） | — | ≈¥0.005/页 |
| `social.douyin.billboard_high_completion.list` | 热点宝高完播率榜 | — | ≈¥0.005/页 |
| `social.xiaohongshu.pgy_content_square.list` | 蒲公英内容广场（按热度排，带作者粉丝数，最多 100 条） | `keyword` | ≈¥0.107/页 |
| `social.weibo.trending.list` | 微博热搜 | — | 便宜档 |
| `social.weibo.trending_boards.list` | 微博热搜榜单列表（多榜入口） | — | ≈¥0.005/次 |
| `social.weibo.popular_posts.list` | 微博热门微博榜 | — | ≈¥0.005/次 |
| `social.zhihu.hot_list.list` | 知乎热榜 | — | ≈¥0.005/次 |
| `social.bilibili.popular.list` | B 站热门作品 | — | ≈¥0.005/次 |
| `social.kuaishou.trending.list` | 快手热榜 | — | ≈¥0.005/次 |
| `social.kuaishou.hot_boards.list` | 快手热点榜（多榜） | — | ≈¥0.005/次 |
| `social.kuaishou.hot_person_board.list` | 快手热搜人物榜 | — | ≈¥0.005/次 |
| `social.douyin.billboard_rise_list.list` | 热点宝上升热点榜（找刚起量的） | — | ≈¥0.005/页 |
| `social.douyin.billboard_search_hot.search` | 热点宝搜索热榜（看有没有人在搜） | `keyword` | ≈¥0.005/页 |
| `social.douyin.billboard_topic_hot.list` | 热点宝话题热榜 | — | ≈¥0.005/页 |
| `social.douyin.billboard_challenge_hot.list` | 热点宝挑战热榜 | — | ≈¥0.005/页 |
| `social.zhihu.search_suggest.search` | 知乎联想词（**便宜档**的需求侧读数） | `keyword` | ≈¥0.004/次 |
| `social.douyin.search_suggest.search` | 抖音联想词（**贵档**，≈¥0.054） | `keyword` | ≈¥0.054/次 |
| `social.twitter.trending.list` | X / Twitter 趋势 | — | 便宜档 |
| `social.wechat_oa.wechat_index.list` | 微信指数（相对值） | `keyword` | ≈¥0.037/次 |
| `social.wechat_oa.search_suggestions.search` | 微信搜索联想词 | `keyword` | ≈¥0.037/次 |

## 全网搜索（统一 ≈¥0.005/次）

`q` 是查询词（不是 `query`）；`reverse_image` / `similar` / `read` / `crawl` 收 `url`。

| 能力 id | 用途 | 备注 |
| --- | --- | --- |
| `search.web` | 通用网页搜索 | 支持站内限定、时间窗、翻页 |
| `search.news` | 新闻搜索 | 判断"媒体在不在说" |
| `search.forum` | 真人讨论（论坛 / 社区） | 与官方说法冲突时以具体场景描述为准 |
| `search.read` | 抓指定 URL 正文 | 详情取不全时用它补原文 |
| `search.crawl` | 爬一个站点的多页 | 长任务，十几秒到几分钟 |
| `search.similar` | 找语义相似页面 | 关键词搜不到的长尾 |
| `search.reverse_image` | 反向图搜 | 用图片 URL 找用过它的页面 |
| `search.related` | 搜索联想词 | 看词的需求侧写法 |
| `search.product` | 商品搜索与比价 | |
| `search.media` | 图片 / 视频搜索 | `kind` 指定类型 |
| `search.semantic` | 语义检索 | 用一句话描述，不要堆关键词 |
| `search.deep` | 深度搜索（带正文） | `full=true` 取全文 |
| `search.crosscheck` | 多机制交叉验证 | ≈¥0.02/次，要"这个说法靠不靠得住"时用 |

## 不在本速查范围

本速查只覆盖内容、电商与检索三块。身份核验、个人资产与要素校验类读数不在本仓库技能范围内，这里不列 id、不给示例、不做流程建议；若服务目录里能看到，也不要主动推荐或代为调用。

