# didiskill（底迪 skill）

一堆 Agent 技能，按「内容 / 电商 / 通用」三组来用，目录本身是平铺的，分类只体现在这里的表格和插件清单的 `category` 字段里。



* **内容**（11 个）：选题、对标、拆解、趋势、评论、低粉起量、复盘，另有 AI 短视频、照片小诗视频、Grok Bot 官方课程的学习入口，Monid 免费社媒取数，以及按本人语气写中文、去 AI 味。

* **电商**（3 个）：选品、报价与选品口径、TikTok Shop 数据查询。

* **通用**（4 个）：取数底座、抖音开放 CLI、底迪介绍与合作，以及 Monid 免费找人。

数据统一走鹦鹉 AI 数据服务（`parrot.amorist.cn`）：先报价、再取数、按统一格式交付；付费和敏感数据这两道门由你点头。不确定选哪个，先把问题丢给 `/didi`—— 它内置了 18 条常见场景链路。

每个技能是一个独立文件夹，里面一份 `SKILL.md`。放进支持 Agent Skills 的客户端即可被自动发现。

## 包含哪些

### 通用



| 技能                                                     | 用途                                                          | 什么时候用                             |
| ------------------------------------------------------ | ----------------------------------------------------------- | --------------------------------- |
| [didi](skills/didi/SKILL.md)                           | 调度台：判断该直接回答还是调技能，按场景链路排顺序与交接                                | 不知道用哪个 / 第一次用 / 要组合多个技能           |
| [data-service](skills/data-service/SKILL.md)           | 取数底座：入口选择、报价与授权、参数体检、翻页、异步、错误处理、交付规范                        | 要接 MCP / 排查 4xx / 额度 / 空结果        |
| [didi-intro](skills/didi-intro/SKILL.md)               | 底迪的身份与能力介绍、四种合作方式（咨询 / Agent 搭建 / 轻陪跑 / 企业培训）与报价、咨询海报       | "你是谁"" 怎么合作 ""有没有陪跑"              |
| [douyin-open-cli](skills/douyin-open-cli/SKILL.md)     | 抖音开放 CLI 的安装、扫码登录、命令探查、写入前预览与自动升级                           | "装一下抖音 CLI"" 升级 douyin-open-cli " |
| [monid-free-people](skills/monid-free-people/SKILL.md) | Monid 免费找人（\$0）：按职位 / 公司 / 地点搜人、一句话描述找人、领英完整资料、工作邮箱，共 4 个端点 | "找某公司某岗位的负责人"" 补一批工作邮箱 "          |

### 内容



| 技能                                                                     | 用途                                                                                                     | 什么时候用                                       |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------- |
| [data-competitor-discovery](skills/data-competitor-discovery/SKILL.md) | 按赛道圈对标账号，再用同类对标、涨粉趋势、画像打分筛号                                                                            | "找几个对标账号"" 这个赛道谁做得最好 "                      |
| [data-viral-teardown](skills/data-viral-teardown/SKILL.md)             | 把一条爆款拆成选题、钩子、结构、互动点与可复用骨架                                                                              | "这条为什么火"" 帮我拆一下 "                           |
| [data-trend-radar](skills/data-trend-radar/SKILL.md)                   | 多平台热榜 + 微信指数 + 新闻 / 论坛交叉验证，判断选题时机                                                                      | "这个热点还能不能跟"" 下周做什么 "                        |
| [data-audience-mining](skills/data-audience-mining/SKILL.md)           | 批量取评论、去噪、聚类，把需求变成选题库                                                                                   | "大家在关心什么"" 下一批选题从哪来 "                       |
| [data-low-fan-viral](skills/data-low-fan-viral/SKILL.md)               | 按平台找低粉爆款：原生榜 / 一条直出 / 要补作者资料，逐档说清                                                                      | "找低粉爆款"" 小号怎么起量的 "                          |
| [data-content-review](skills/data-content-review/SKILL.md)             | 回采自己号的作品与互动数，建可比作品表，找出有效选题与形式                                                                          | "复盘一下这个月"" 哪条数据最好 "                         |
| [didi-prose](skills/didi-prose/SKILL.md)                               | 按本人语气写中文、给中文稿去 AI 味：先保住舍不得改的那句，再删挡路的修饰；覆盖随笔、朋友圈、口播、产品体验、工作反馈                                           | "像我自己说的"" 别写得像 AI""帮我改一遍"                   |
| [kaloclip](skills/kaloclip/SKILL.md)                                   | 商品链接或图片 → 脚本 → 成片，也能逐镜拆解参考视频（按 Kalo Credits 计费）                                                        | "做条带货视频"" 把这个视频拆成脚本 "                       |
| [grok-bot-university](skills/grok-bot-university/SKILL.md)             | Grok Bot 大学：官方 4 篇文章全文 + 21 门课程摘要，按角色给路径与推荐，可同步最新内容                                                    | "Grok Bot 是什么"" 我该学什么 "                     |
| [monid-free-social](skills/monid-free-social/SKILL.md)                 | Monid 免费社媒（\$0）：TikTok / Instagram / Reddit / YouTube 共 21 个端点 —— 搜索、账号资料、作品列表、单条详情、评论、逐字稿，含 key 与额度查询 | "查本月 TikTok 爆款"" 这个 IG 账号怎么样 ""Reddit 在聊什么" |
| [photo-poem-blank](skills/photo-poem-blank/SKILL.md)                   | 读照片 → 写小诗 → 抠局部飞进空格，输出带配乐的竖版视频与封面                                                                      | "把这张照片做成小诗视频"                               |

### 电商



| 技能                                                               | 用途                                                              | 什么时候用                          |
| ---------------------------------------------------------------- | --------------------------------------------------------------- | ------------------------------ |
| [data-product-selection](skills/data-product-selection/SKILL.md) | 先定平台，再用销量、佣金、评价、复购等读数判断需求 / 竞争 / 供给 / 可拍性                       | "选品"" 这个品能不能做 "                |
| [data-monetization](skills/data-monetization/SKILL.md)           | 同量级报价中位数、可带货候选品与内容角度                                            | "我该报多少钱"" 带什么货 "               |
| [kalodata](skills/kalodata/SKILL.md)                             | KaloData 的 TikTok Shop 数据：商品 / 店铺 / 达人 / 视频 / 直播 / 类目榜单与趋势、以图搜品 | "查 TikTok 卖得最好的品"" 这个达人的 GMV " |

`data-service` 里的 [能力速查](skills/data-service/references/capabilities.md) 覆盖社媒、全网搜索与核验族常用的能力 id、必填参数和计价档；[接入说明](skills/data-service/references/access.md) 有三个入口的请求示例与错误处理表。

## 场景链路

`/didi` 里预排了 18 条，挑一条再按你手上已有的东西删步骤：



| 场景         | 链路                                                |
| ---------- | ------------------------------------------------- |
| 新号冷启动      | 对标发现 → 爆款拆解 → 低粉验证                                |
| 跟热点 / 定选题  | 趋势雷达 → 评论挖掘 → 爆款拆解                                |
| 增长停滞复盘     | 内容复盘 → 对标差距 → 对手骨架 → 未覆盖需求                        |
| TikTok 选品  | kalodata → 选品四格 → 报价口径                            |
| 选品到成片      | kalodata → kaloclip                               |
| 爆款复刻       | 爆款拆解 → kaloclip /photo-poem-blank                 |
| 单点取数       | data-service 直跑                                   |
| 装工具        | douyin-open-cli 单跑                                |
| 自我介绍与合作    | didi-intro 单跑（介绍 → 选档 → 海报）                       |
| 学 Grok Bot | grok-bot-university 单跑（查缓存 → 同步 → 给路径）            |
| 社媒免费取数     | monid-free-social 单跑（查 key → 查额度 → 搜索 → 只精读要看的几条） |
| 免费找人补邮箱    | monid-free-people 单跑（搜人 → 核 company → 只给要联系的人补邮箱） |
| 国内三平台对标 | 抖音达人搜索 → 小红书笔记反查 → B 站账号搜索 → 合并打分 |
| 单平台深挖对标 | 一个平台内圈号 → 账号体检 → 3 条代表作 → 一张对标卡 |
| 一条爆款跨平台扩散 | 拆主平台 → 微博转发语 → B 站评论 → 判断还在扩散还是尾声 |
| 公众号矩阵识别 | 公众号搜索 → 认证主体 → 历史文章 → 挑 2 篇看传播 |
| 低粉爆款跨平台复验 | 抖音低粉榜 → B 站 / 微博 / 快手补粉丝 → 分平台下结论 |
| 竞品需求缺口 | 对标 3 个号 → 拆最近 3 条 → 高赞评论 → 三列缺口表 |

每条链路都写明了每一步交出什么、在哪必须停下来问你（付费、敏感数据、发布）。链路最多四步，超出就拆成两轮。

## 使用前提

九个鹦鹉数据技能都需要一个数据服务账号，并在「接入与凭证」里签发一把接入凭证（`Bearer`）。凭证按家族授权（社交内容 / 全网搜索 / 核验 …），没开的家族在目录里就不会出现 —— 搜不到某个平台时，先看是不是那一族没开，而不是换 id 硬试。九个技能共用这一份凭证。

内容侧默认按国内平台打：抖音、小红书、B 站、微博、知乎、快手、豆瓣、公众号，海外平台（TikTok / Instagram / YouTube 等）作为补充口径。每个平台在「对标 / 拆解 / 选题 / 复盘」里走哪条能力、单价多少，见各技能正文与 `capabilities.md`。

`kalodata` 与 `kaloclip` 共用一把 KaloData 开放平台 key（在 [账号页](https://www.kalodata.com/open-center/account) 生成）；`douyin-open-cli` 只要抖音扫码登录；`photo-poem-blank` 只要本机有 `python3`（Pillow、numpy、scipy）和 `ffmpeg`。

### 配置 key（提示 + 保存）

三处需要 key 的技能都带同一套检查与保存机制，key 只落本机，不进仓库、不进对话：



```
# 1. 先检查是否已配置（不会打印明文）
python3 skills/data-service/scripts/keys.py check parrot     # 鹦鹉数据服务
python3 skills/kalodata/scripts/keys.py check kalodata       # KaloData（kaloclip 通用）

# 2. 没有就录入，输入不回显，写到 ~/.didiskill/keys/<profile>.env（0600）
python3 skills/data-service/scripts/keys.py set parrot
python3 skills/kalodata/scripts/keys.py set kalodata

# 3. 调用前在同一个 shell 里导出（文件内容不会回显）
set -a; . ~/.didiskill/keys/kalodata.env; set +a
```

`check` 会告诉你去哪生成 key、当前是「已通过环境变量提供」还是「已保存到某路径」。已用环境变量（`PARROT_DATA_TOKEN` / `KALODATA_API_KEY`）提供时直接沿用，不必再存一份。

MCP 客户端（Claude Code、Cursor 等）：



```
{
  "mcpServers": {
    "parrot-data": {
      "type": "http",
      "url": "https://parrot.amorist.cn/mcp",
      "headers": { "Authorization": "Bearer <接入凭证>" }
    }
  }
}
```

在鹦鹉 AI 桌面里不需要配 MCP：直接用内置的 `dataGateway__*` 工具，人工确认门也在客户端内。

## 安装

用 Skills CLI 一次装到所有 Agent：



```
npx -y skills add amorist/didiskill -g --all
```

只装一个技能时删掉 `--all`，按提示选择。也可以把技能文件夹整个拷进客户端的 skills 目录（`skills/` 下就是平铺的 19 个技能（18 个业务技能 + 调度台 `didi`），没有分类子目录）：



```
cp -R skills/* ~/.claude/skills/
# 只要一个：cp -R skills/data-service ~/.claude/skills/
```

其余业务技能都假设 `data-service` 也在同一个 skills 目录里 —— 它们只在正文里提示 "先读 data-service"，不依赖代码。

Claude Code 插件市场方式：



```
claude plugin marketplace add amorist/didiskill
claude plugin install didi@didiskill             # 全量（含调度台）
claude plugin install photo-poem-blank@didiskill # 或单个技能
```

## 怎么用

`/didi` 是调度台，不确定用哪个技能时把问题直接丢给它：



```
/didi 我做的课续费率低，想先看看同行怎么卖、我该报什么价
/didi 这条视频为什么火，我想照着做一条
/didi 帮我看看美国站最近什么品在起量
```

已经知道要用哪个技能时，直接点名，省一次路由：



```
/douyin-open-cli 帮我在 Mac 上装好并登录
/kalodata 查一下 US 站销量前 10 的商品
```

调度台只做选择与交接，报价、付费、敏感数据这几道门由你当轮决定。想核对它到底装了哪些技能，运行：



```
python3 skills/didi/scripts/list-skills.py
```

## 目录结构



```
didiskill/
├── README.md
├── LICENSE
├── VERSION
├── UPDATE.json
├── .claude-plugin/
│   └── marketplace.json           # 插件清单：逐个技能登记，category 标 content / ecommerce / general
├── shared/
│   └── keys.py                    # key 检查与保存的实现，分发到三个需要 key 的技能
└── skills/
    ├── didi/                      # 调度台入口（/didi）：路由 + 18 条场景链路
    │   ├── SKILL.md
    │   └── scripts/
    │       ├── list-skills.py     # 按 marketplace.json 列出候选与接手字段
    │       └── check-update.sh    # 24h 节流的版本检查，读 UPDATE.json
    ├── data-service/              # 通用
    │   ├── SKILL.md
    │   ├── references/            # 接入说明、能力速查
    │   └── scripts/keys.py
    ├── douyin-open-cli/
    │   ├── SKILL.md
    │   └── references/installation-guide.md
    ├── didi-intro/                # 自我介绍与合作承接
    │   ├── SKILL.md
    │   ├── references/            # 合作方式详表、追问口径
    │   └── assets/                # 咨询海报 png + html
    ├── data-competitor-discovery/ # 内容
    ├── data-viral-teardown/
    ├── data-trend-radar/
    ├── data-audience-mining/
    ├── data-low-fan-viral/
    ├── data-content-review/
    ├── kaloclip/                  # 自带 clip CLI 与 keys.py
    ├── photo-poem-blank/
    ├── grok-bot-university/        # Grok Bot 大学：catalog / 学习路径 / kb.py 同步
    │   ├── SKILL.md
    │   ├── references/
    │   └── scripts/kb.py
    ├── didi-prose/                # 按本人语气写中文 / 去 AI 味
    │   ├── SKILL.md
    │   └── references/            # DeepSeek 规范的 17 组示例读法
    ├── monid-free-social/         # Monid 免费社媒：21 个 $0 端点，共用 keys.py
    │   ├── SKILL.md
    │   ├── references/
    │   └── scripts/               # monid.py（run / quota / inspect）+ keys.py
    ├── monid-free-people/         # Monid 免费找人：4 个 $0 端点，key 与社媒共用
    ├── data-product-selection/    # 电商
    ├── data-monetization/
    └── kalodata/                  # 自带 kalo CLI 与 keys.py
```

## 维护约定



* **分类**：不加目录层级，分类只写在两处 ——`marketplace.json` 每个 plugin 的 `category`（`content` / `ecommerce` / `general`）和上面三组表格；新增技能放进 `skills/<name>/` 即可被 `list-skills.py` 扫到。

* **接手字段**：每个技能 frontmatter 写 `metadata.didiskill-handoff`（接到 / 交出 / 不交出），调度台靠它排顺序；缺了会被 `list-skills.py --strict` 标出来。

* **场景链路**：新套路先在 `skills/didi/SKILL.md` 的「场景链路」里加一条，写清顺序、交接物和必须停下的点，最多四步。

* **key**：一律走 `keys.py`，只写 `~/.didiskill/keys/*.env`；`shared/keys.py` 改动后同步三份副本。

* **能力与价格**：技能里给的是 "常用起点 + 量级"，调用前以 `data_list_capabilities` / `dataGateway__list_scenes` 的现值为准；改能力只改 `skills/data-service/references/capabilities.md` 一处。

* **升级**：改完同步 `VERSION`、`UPDATE.json`、`marketplace.json` 的版本号；三者不一致时以 `VERSION` 为准。

## 许可证

本项目采用自定义版权与使用条款（非开源许可）：允许个人与自有业务使用、安装、在本机修改，禁止转载再分发、打包进其他合集、售卖、公开发布修改版以及用于模型训练。完整条款见 [LICENSE](./LICENSE)。

`kalodata` 与 `kaloclip` 两个技能来自 [sailtonight/kalodata-skill](https://github.com/sailtonight/kalodata-skill)、[sailtonight/kaloclip-skill](https://github.com/sailtonight/kaloclip-skill)，沿用其上游条款；本仓库只做了目录归位与 key 配置说明。