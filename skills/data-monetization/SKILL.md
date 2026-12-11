---
name: data-monetization
description: 定报价与选品的可比口径 —— 用星图达人搜索 / 榜单 / 报价 / 分析、抖音商品与直播选品、TikTok 带货达人与 Shop 商品，算出同量级的中位报价、可带货的候选品和内容角度。用户问"我该报多少钱""这个达人报价值不值""带什么货""选品怎么选"时使用。取数前先读 data-service 的授权规则。
metadata:
  didiskill-handoff:
    - "接到：账号量级或达人（报价），或品类与带货目标（选品）"
    - "交出：同量级报价区间与可比口径，可带货候选品与内容角度"
    - "不交出：成交与收益承诺；替用户议价或签约"
---

# 商业变现

变现问题只有三类，先分清是哪一类，否则会拿选品的数据去回答报价的问题：

1. **给自己定价**：我这个粉丝量、这个互动，应该报多少。
2. **评估别人**：这个达人报的价，值不值。
3. **选品**：带什么、拍什么、卖给谁。

三类都用星图与商品数据，但看的格子不同。**比价之前先有"同量级是谁"** —— 圈池与筛号交给 `data-competitor-discovery`，这里只做口径与算法。

## A. 报价

### 找可比对象

- `social.douyin.xingtu_creator_search.search`，`params: { keyword }` —— 星图达人广场，一次最多 20 个，回商业指数、粉丝区间与**三档报价**（图文 / 视频 / 直播）。
- 补榜单：`social.douyin.xingtu_creator_rankings.list`，`params: { industry, ranking_type, time_window }`。`industry` 取 `beauty` / `electronics` / `food_beverage` / `apparel_accessories` / `automotive` / `mother_baby_pets` / `household_goods`；`ranking_type` 取 `top_creators` / `rising_stars` / `sales_champions` / `viral_drivers` / `paid_ad_performers` / `head_tier` / `all_top`；`time_window` 取 `latest_weekly` / `latest_monthly` / `all_history_weekly` / `all_history_monthly`。这三个参数都是**枚举**，拼错会被网关直接拒，别自造行业名。
  **每次只回 5 条**，要更多就换 `ranking_type` 或 `time_window` 再打，不要以为榜单只有 5 个人。

### 单达人明细

星图搜索**不回 `douyin_id`**，所以明细要两步：

1. 先拿到这个人的 `douyin_id`（主页展示的抖音号，不是 secUid、不是昵称）：手上有 secUid 或主页链接时，账号资料里就带 `douyin_id`；只有昵称时用普通 `social.douyin.creator_search.search`（`keyword`）搜一次。
2. 再用 `social.douyin.xingtu_rate_card.detail`（`{ douyin_id }`）看三档报价，用 `social.douyin.xingtu_creator_analytics.detail`（`{ douyin_id }`）看星图侧的分析读数。
   判断"贵不贵"再补两条：`social.douyin.xingtu_conversion_ability.list`（转化能力）与 `social.douyin.xingtu_video_performance.list`（视频表现）—— 同价位里这两条低的，才是真正虚高的。

### 算口径

- **每万粉报价** = 报价 ÷ (粉丝数 ÷ 10000)。同粉丝区间横着比，才叫可比。
- 三档分开算：把图文价和直播价放一张表里取中位数，是自欺欺人。
- 取 **P25 / P50 / P75**，不取平均：报价分布长尾，一个头部达人能把平均值拉高一个档。
- 粉丝区间至少同档（如 10k–100k），跨档只做趋势参考。

### 输出

| 达人 | 粉丝 | 图文 | 视频 | 直播 | 每万粉（视频） | 相对中位 |
| --- | --- | --- | --- | --- | --- | --- |

表后一句结论：「同档 P50 是 X，你现在报 Y，偏低 / 合理 / 偏高；高的部分靠的是 Z（互动率 / 商业指数 / 垂类稀缺）。」

## B. 选品

> 选品的完整打法（13 个平台的能力矩阵、四格判据、毛利估算、跨平台不混算）见 `data-product-selection`，进入时先问平台。这一节只留做报价时顺手要用的两条。

### 抖音

- `social.douyin.product_search.search`，`params: { keyword }` —— 抖音商城商品，≈¥0.05/次，一页最多 30 条。**目前只出第 1 页**：第 2–17 页会回 503（`later_pages_unavailable`，不扣费，重发也一样），所以关键词要一次选准，靠换词而不是靠翻页。
- `social.douyin.product_detail.detail`，`params: { product_id }` —— 单个商品详情；`product_id` 只能从搜索结果取，不要拿标题或 SKU 拼。
- `social.douyin.live_product_search.search`，`params: { keyword }` —— 只看**采集时带直播标记**的商品（一次最多 3 条），用来判断"这个品现在有没有人在卖"；它不代表某个达人的历史带货记录。

### TikTok（跨境）

- `social.tiktok.shop_search.search`，`params: { keyword }`（`country` / `page` 可选，一页 10 条）—— TikTok Shop 商品；不给 `country` 就是跨市场的混合结果，报价时要把 `country` 说清。
- `social.tiktok.shop_creator.detail`，`params: { username }`（`country` 选填）—— 某市场的带货达人（`username` 是 TikTok 短名，不是抖音 secUid）。

### 判据

四个格子，缺两个以上就别推：

| 维度 | 看什么 | 数据从哪来 |
| --- | --- | --- |
| 需求 | 有没有人在搜、在问 | `search.product` / `search.web` 的搜索结果量与讨论 |
| 竞争 | 同款多少、价格带集中在哪 | `product_search` 结果里同关键词的条数与价格分布 |
| 供给 | 销量、佣金、评价 | `product_detail` 的字段；返回 `null` 就是没公开 |
| 可拍 | 能不能用一条 30 秒视频讲清卖点 | 你自己看详情页，不靠接口 |

价格带用**分位**描述（「集中在 ¥39–69，P50 是 ¥49」），不要只报一个最低价。

### 输出

| 商品 | 价格 | 同款数 | 销量/评价 | 佣金 | 适合的内容角度 | 风险 |
| --- | --- | --- | --- | --- | --- | --- |

后接三条内容角度（各一句开头），以及一条"不建议带"的理由（季节、退货率、合规、同质化）。

## 纪律

- 星图报价是**刊例价**，不是成交价；写结论时带上"刊例"两个字。
- 销量、佣金、评价数缺失时写「未公开」，**不要把 null 当 0**，也不要据此算 GMV。
- 不做收益承诺（"带这个能赚 X"）；只给可比口径与风险。
- 榜单、搜索都是快照，标注抓取时间；跨境数据要写清 `country`。
- 花费：一轮 20 个达人 = 搜索 1 次 + 报价 20 次，约 ¥0.08；榜单每次约 ¥0.004；商品搜索每次约 ¥0.05，先搜一页定关键词，再决定要不要看详情。

## 别答错的三件事

- **报价是"这个号值多少"，不是"这条视频能卖多少"**：星图给的是刊例，成交价与 ROI 只能靠自己的历史数据估，不要替用户承诺。
- **选品先看"能不能拍"，再看"卖得好不好"**：卖得爆但你没有对应的场景与人物，拍出来也不转化。
- **跨市场不要混算**：TikTok 的 `country` 之间货币、客单价、佣金结构都不同，一张表里混着算中位数是错的。