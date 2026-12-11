---
name: data-product-selection
description: 按平台选品 —— 先问在哪个平台卖，再按那个平台真实拿得到的读数（销量、已售、佣金率、评价、起订量、复购率、搜索量）判断需求、竞争、供给与可拍性，输出候选品与毛利估算。用户说"选品""带什么货""这个品能不能做""帮我找几个能卖的"时使用。进入技能第一步永远是让用户选平台。取数前先读 data-service 的授权与计价规则。
metadata:
  didiskill-handoff:
    - "接到：平台与品类目标，想定这季卖什么"
    - "交出：候选品清单与毛利估算，按需求 / 竞争 / 供给 / 可拍性四格判断"
    - "不交出：没有平台读数支撑的推荐；跨平台套用同一个选品结论"
---

# 选品

选品要同时回答四件事：**有人买（需求）、有人抢（竞争）、拿得到（供给）、拍得出（内容）**。四个格子里，每个平台能给的数据完全不同 —— 同一个词在抖音能看近 30 天销量，在京东连销量都不给。所以先定平台，再谈方法。

> 能力 id 分两个域：内容平台（抖音、小红书、快手、TikTok、B 站…）是 `social.*`，货架电商（淘宝、京东、1688、Amazon、Shopee、eBay、闲鱼…）是 `commerce.*`。TikTok Shop 虽属电商，id 仍在 `social.tiktok.shop_*` 下。不确定时用 `data_list_capabilities` 搜动词再照回报的 id 调，不要直拼。

## 第一步永远是选平台

**每次进入都先问，不替用户默认。**固定问法：

> 在哪个平台选品？抖音 / 小红书 / 快手 / TikTok Shop / 淘宝·天猫 / 京东 / 1688（找货源）/ 闲鱼 / Amazon / Shopee / eBay / 其它（Walmart、Etsy、Temu、AliExpress、得物）。

- 用户已点名平台：一行确认（「按抖音选品跑，换平台说一声」）再开始。
- 用户说"都要"：先定**卖场**（在哪卖），再定**货源**（1688）；不要把所有平台的结果混进一张表。
- 除平台外同一轮最多再问一个（类目 / 预算 / 客单价区间），其余用默认值并写明。

## 平台能力矩阵（先看能拿到什么）

| 平台 | 关键词搜商品 | 销量 | 佣金 | 榜单 | 一句话 |
| --- | --- | --- | --- | --- | --- |
| 抖音 | 有（**只第 1 页**，30 条） | **近 30 天销量** | 有（公开带货佣金率） | 无商品榜 | 内容电商首选，字段最全 |
| 小红书 | 有 | 已售件数 | 无 | 无 | 能看店铺粉丝与评分，判断是品牌店还是小卖家 |
| 快手 | **没有商品搜索** | 无 | 无 | 带货榜（可切热销商品） | 只能看榜，不能按词选 |
| TikTok Shop | 有（按国家） | 销量 | 无 | 商城热销榜 / 类目 | 跨境，国家参数必须写 |
| 淘宝 / 天猫 | 有 | 有（部分行没有） | 无 | 无 | 最贵一档，且带筛选条件就不能翻页 |
| 京东 | 有 | **基本没有** | 无 | 无 | 用评价数 + 好评率代替销量 |
| 1688 | 有 | 订单数、复购率 | 无 | 无 | 找货源：起订量、代发、复购率 |
| 闲鱼 | 有（二手） | 无 | 无 | 无 | 验"有没有人接盘" |
| Amazon | 有 + 类目畅销榜 + 搜索量 | 无精确销量 | 无 | 类目畅销榜 | 关键词工具最全，个别接口很贵 |
| Shopee | 有 | 销量 | 无 | 热搜词 / 联想词 | 默认印尼站，别的站要显式传 |
| eBay | 有 + **已售** | 已售列表 | 无 | 无 | 需求验证最硬：真的成交过多少条 |
| Walmart / Etsy / Temu / AliExpress | 有 | 多数不回 | 无 | 无 | 只做参考，不要造 GMV |
| 得物 | 无（只按链接查价） | 无 | 无 | 无 | 只能查某个款的价格带 |

## 各平台怎么打

只打矩阵里该平台真正有的入口，不要凑数。

### 抖音（内容电商主战场）

`social.douyin.product_search.search`（`keyword`，≈¥0.053/次，一页 30 条）。这一条里最值钱的是四个字段：

- `monthly_sales`：**近 30 天销量**，比"总已售"更能看当下；
- `commission_rate_percent` / `commission_cny`：**公开的达人带货佣金**，是你付给达人的，不是平台扣点；
- `good_review_ratio` + `shop_score`：判断这个品是不是靠低价冲量；
- `sales_trend`：在涨还是在掉。

**只有第 1 页能取**（第 2–17 页回 503 `later_pages_unavailable`，不扣费），所以靠换关键词收窄，不靠翻页。

补三刀：`social.douyin.product_detail.detail`（`product_id`，看规格、保障、运费，`sold_count` 是采集快照）、`social.douyin.live_product_search.search`（`keyword`，最多 3 条，判"现在有没有人在直播卖"）、`social.douyin.shop_products.list`（`shop_id`，顺着一个店看它的产品线）。

内容侧交叉：这个品有没有人靠内容带起来，交给 `data-low-fan-viral`（低粉起量）与 `data-viral-teardown`（单条拆解）。

### 小红书

`social.xiaohongshu.product_search.search`（`keyword`，≈¥0.037）给 `sold_count` 与价格；`social.xiaohongshu.product_detail.detail`（`product_id`，24 位，也可传 `goods-detail` 链接）额外给 `shop_rating`、`shop_sold_count`、`shop_follower_count` —— 用它判断"这是品牌店还是个人小店"，小店爆款才是可复制的。

### 快手

只有榜：`social.kuaishou.shopping_rank.list`（`board`：`hosts` 热门主播 / `products` 热销商品，整榜最多 50 条）与 `social.kuaishou.brand_rank.list`。要按关键词选品就换平台，别把榜单调成"搜索结果"。

### TikTok Shop（跨境）

- `social.tiktok.shop_search.search`（`keyword` + `country`，10/页）：`sold_count`、`rating`、`review_count`；
- `social.tiktok.shop_product_detail.detail`（`id` + `country`）：`rating_distribution`、`sold_count`、类目；
- `social.tiktok.shop_hot_products.list`（`country`）：整张热销榜（≤50），**只有 ID/JP/MX/MY/PH/SG/TH/VN 有榜，US/UK/BR 没有**，传了会在扣费前被拒；
- `social.tiktok.shop_category_products.list`（`category_id` + `country`，默认 US）；
- 评价用 `social.tiktok.shop_product_reviews.comments`，`is_verified_purchase` 能筛掉刷单评价。

### 淘宝 / 京东

- 淘宝：`commerce.taobao.search`（≈¥0.09/20，比抖音贵近 20 倍）。**带价格区间、排序或 `tmall_only` 时不能翻页**（`page>1` 直接拒），要翻页只能用纯关键词；`sold_text` 保留原始约数。
- 淘宝详情走 `commerce.taobao.list`（`url` 或商品 ID，详情 / 评价 / 问大家同一个入口，按 `page` 切）。
- 京东：`commerce.jd.search`（≈¥0.017，每页默认 5 条、最多 30，按 5 条计费）。**销量字段基本为空，不要当 0**；用 `review_count`、`good_rate`、`promotion` 判断。到手价与规格价差看 `commerce.jd.product_price.detail`，问大家看 `commerce.jd.questions.list`。

### 1688（找货源，不是选品）

`commerce.alibaba1688.search`（`keyword`，≈¥0.019/20）。看四样：`min_order_quantity`（起订量，第一门槛）、`supports_dropship`（能不能一件代发）、`repurchase_rate`（复购率，判断供应商最硬的指标）、`supplier_years` / `supplier_type`（厂还是经销）。

拿到爆款图想反查货源：`commerce.alibaba1688.image_search.search`（`image_url`，5 条/次，≈¥0.037）。

**1688 的阶梯价不是成交价**：报价只能按"该数量档的单价"算，别拿最低档乘一件。

### 海外货架

- Amazon：`commerce.amazon.list` 是**类目畅销榜**（`keyword` 传榜页 URL 或类目短名，≈¥0.009/20）；`commerce.amazon.search` 搜词；`commerce.amazon.bulk_search_volume.search`（`keywords` 1–20 个，**只美国站**，月搜索量）；`commerce.amazon.product_competitors.list`（`asin`）。`commerce.amazon.ranked_keywords.list` 一次 ≈¥1.87，没锁品前不要打。
- Shopee：`commerce.shopee.search`（`keyword` + `country`，**不传默认印尼**）、`commerce.shopee.trending_searches.search`、`commerce.shopee.search_suggest.search`（当地人的说法，比直译准）。
- eBay：`commerce.ebay.list`（`keyword` + `days` 默认 30）是**已售 / 已结束成交**那一支 —— 真的卖掉了多少条，比在售价可信得多；在售走 `commerce.ebay.search`。
- Walmart / Etsy / Temu / AliExpress：只有搜索与详情（`commerce.walmart.search`、`commerce.etsy.search`、`commerce.temu.search`、`commerce.aliexpress.search`），销量多数不回，缺就写「未公开」。

## 判据（四格，缺两格就别推）

| 维度 | 看什么 | 从哪拿 |
| --- | --- | --- |
| 需求 | 近 30 天销量 / 已售件数 / 月搜索量 / 有多少条成交记录 | 抖音 `monthly_sales`、小红书 `sold_count`、`bulk_search_volume`、eBay 已售列表 |
| 竞争 | 同关键词有多少同款、价格带集中在哪、头部评价数多大 | 搜索结果条数 + 价格分位（P25/P50/P75） |
| 供给 | 拿货价、起订量、能不能代发、供应商复购率 | 1688 `price_min/max`、`min_order_quantity`、`supports_dropship`、`repurchase_rate` |
| 可拍 | 30 秒能不能讲清一个卖点、有没有可视化的使用场景 | 详情页 + 你自己看，不靠接口 |

**同款判定**：标题前 8 个字 + 主图 + 规格三样对上才算同款，"看起来差不多"不算。

**毛利粗算**：售价 − 拿货价（按对应起订档）− 运费 − 达人佣金（抖音看 `commission_rate_percent`）− 退货损耗。**不写"预计能赚多少"，只写这个算式与假设。**

## 输出

| 平台 | 商品 | 售价 | 30 天销量 / 已售 | 评价数 / 好评率 | 同款数 | 拿货价 / 起订量 | 毛利估算 | 内容角度 | 风险 |

表后三块：

- **结论一句**：哪个品类、什么价格带、靠什么内容角度能起。
- **三条内容角度**：各一句开头（不要"拍个开箱"这种废话）。
- **一条不建议带的理由**：季节、退货率、合规（食品 / 化妆品 / 医疗器械）、同质化、价格战。

## 纪律

- **挂牌价 ≠ 成交价**：只有 eBay 已售那一支是真实成交记录，其余都是标价；淘宝要写清券前 / 券后。
- **空字段不是 0**：京东销量为空是"没给"，不是"没卖"；`sold_text` 里的「10万+」是下限。
- **约数带 + 是下限**，求和、算增长率时不能拿它当精确基数。
- **跨平台不混算**：币种、含税口径、销量统计窗口都不同，一张表里只放同一平台的结果。
- **不承诺收益**，只给可比口径、毛利算式与风险；涉及食品、化妆品、医疗类先提合规。
- 花费：抖音 ≈¥0.053/次、淘宝 ≈¥0.09/页、1688 ≈¥0.019/页、TikTok ≈¥0.004/页、Amazon ≈¥0.015/页、京东 ≈¥0.017/5 条；开跑前把上限报给用户。定价与达人报价另走 `data-monetization`，时机另走 `data-trend-radar`。