# didiskill（底迪 skill）

三类事，一类一组技能：

- **内容决策**（9 个）：用平台公开数据回答"做什么选题、跟谁学、为什么火、下轮改什么、该报多少钱"。取数统一走鹦鹉 AI 数据服务（`parrot.amorist.cn`），先报价、再取数、按统一格式交付。
- **取自己账号的数据**：`douyin-open-cli`，装好、扫码登录，之后用它查。
- **做视觉内容**：`photo-poem-blank`，一张照片 + 一首小诗，输出竖版视频。

每组都不依赖代码，拷进客户端的 skills 目录就能用；不确定选哪个，先问 `/didiskill`。

每个技能是一个独立文件夹，里面一份 `SKILL.md`。放进支持 Agent Skills 的客户端即可被自动发现。

入口是 `didiskill` 这个调度台：不确定该用哪个技能时，直接把问题丢给它，它负责选技能、拆步骤、在技能之间交接材料，并守住"先报价、再取数"这条线。

## 包含哪些



| 技能                                                                             | 用途                                   | 什么时候触发                                  |
| ------------------------------------------------------------------------------ | ------------------------------------ | --------------------------------------- |
| [didiskill](skills/didiskill/SKILL.md)                                       | 调度台：判断该直接回答还是调技能，安排先后与交接，守住报价授权与个人信息边界 | 不知道用哪个 / 第一次用 / 要组合多个技能 / 问"能做什么"       |
| [data-service](skills/data-service/SKILL.md)                                   | 取数底座：入口选择、报价与授权、参数体检、翻页、异步、错误处理、交付规范 | 要接 MCP / 排查 4xx / 额度 / 空结果；其他技能都会先引用它   |
| [data-competitor-discovery](skills/data-competitor-discovery/SKILL.md)         | 按赛道圈对标账号，再用同类对标、涨粉趋势、画像打分筛号          | "找几个对标账号"" 这个赛道谁做得最好 "                  |
| [data-viral-teardown](skills/data-viral-teardown/SKILL.md)                     | 把一条爆款拆成选题、钩子、结构、互动点与可复用骨架            | "这条为什么火"" 帮我拆一下 "                       |
| [data-trend-radar](skills/data-trend-radar/SKILL.md)                           | 多平台热榜 + 微信指数 + 新闻 / 论坛交叉验证，判断选题时机    | "这个热点还能不能跟"" 下周做什么 "                    |
| [data-audience-mining](skills/data-audience-mining/SKILL.md)                   | 批量取评论、去噪、聚类，把需求变成选题库                 | "大家在关心什么"" 下一批选题从哪来 "                   |
| [data-low-fan-viral](skills/data-low-fan-viral/SKILL.md)                       | 按平台找低粉爆款：原生榜 / 一条直出 / 要补作者资料，逐档说清     | "找低粉爆款"" 小号怎么起量的 "                   |
| [data-enterprise-due-diligence](skills/data-enterprise-due-diligence/SKILL.md) | 企业涉诉 / 失信 / 联系人 / 关联四条读数，产出带来源的风险摘要  | "查一下这家公司靠不靠谱"                           |
| [data-content-review](skills/data-content-review/SKILL.md)                     | 回采自己号的作品与互动数，建可比作品表，找出有效选题与形式        | "复盘一下这个月"" 哪条数据最好 "                     |
| [data-monetization](skills/data-monetization/SKILL.md)                         | 同量级报价中位数、可带货候选品与内容角度                 | "我该报多少钱"" 带什么货 ""选品怎么选"                 |
| [douyin-open-cli](skills/douyin-open-cli/SKILL.md)                             | 抖音开放 CLI 的安装、扫码登录、命令探查、写入前预览与自动升级    | "装一下抖音 CLI"" 登录抖音 ""升级 douyin-open-cli" |
| [photo-poem-blank](skills/photo-poem-blank/SKILL.md)                           | 读照片 → 写小诗 → 抠局部飞进空格，输出带配乐的竖版视频与封面    | "把这张照片做成小诗视频"" 照片填空诗 "                  |

`data-service` 里的 [能力速查](skills/data-service/references/capabilities.md) 覆盖社媒、全网搜索与核验族常用的能力 id、必填参数和计价档；[接入说明](skills/data-service/references/access.md) 有三个入口的请求示例与错误处理表。

## 使用前提

九个数据技能都需要一个数据服务账号，并在「接入与凭证」里签发一把接入凭证（`Bearer`）。凭证按家族授权（社交内容 / 全网搜索 / 核验 …），没开的家族在目录里就不会出现。`douyin-open-cli` 只需要抖音扫码登录，`photo-poem-blank` 只需要本机有 `python3`（Pillow、numpy、scipy）和 `ffmpeg`。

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

只装一个技能时删掉 `--all`，按提示选择。也可以把技能文件夹整个拷进客户端的 skills 目录：



```
# Claude Code（个人级）
cp -R skills/data-service ~/.claude/skills/

# 或是项目级
cp -R skills/data-* <你的项目>/.claude/skills/
```

其余业务技能都假设 `data-service` 也在同一个 skills 目录里 —— 它们只在正文里提示 "先读 data-service"，不依赖代码。

Claude Code 插件市场方式：



```
claude plugin marketplace add amorist/didiskill
claude plugin install didiskill@didiskill        # 全量
claude plugin install photo-poem-blank@didiskill # 或单个技能
```

## 怎么用

`/didiskill` 是调度台，不确定用哪个技能时把问题直接丢给它：

```text
/didiskill 我做的课续费率低，想先看看同行怎么卖、我该报什么价
/didiskill 这条视频为什么火，我想照着做一条
/didiskill 这张照片帮我做成填空小诗视频
```

已经知道要用哪个技能时，直接点名，省一次路由：

```text
/douyin-open-cli 帮我在 Mac 上装好并登录
/data-enterprise-due-diligence 查一下这家公司有没有官司
```

调度台只做选择与交接，报价、付费、个人信息这几道门由你当轮决定。想核对它到底装了哪些技能，运行：

```bash
python3 skills/didiskill/scripts/list-skills.py
```

## 目录结构



```
didiskill/
├── README.md
├── LICENSE
├── VERSION
├── UPDATE.json
├── .claude-plugin/
│   └── marketplace.json           # 插件市场清单，逐个技能登记
└── skills/
    ├── didiskill/                 # 调度台入口
    │   ├── SKILL.md
    │   └── scripts/
    │       ├── list-skills.py     # 按 marketplace.json 列出候选与接手字段
    │       └── check-update.sh    # 24h 节流的版本检查，读 UPDATE.json
    ├── data-service/
    │   ├── SKILL.md
    │   └── references/
    │       ├── access.md          # 三个入口、信封、错误码、限流
    │       └── capabilities.md    # 能力 id、必填参数、计价量级
    ├── data-competitor-discovery/
    ├── data-viral-teardown/
    ├── data-trend-radar/
    ├── data-audience-mining/
    ├── data-low-fan-viral/
    ├── data-content-review/
    ├── data-monetization/
    ├── data-enterprise-due-diligence/
    ├── douyin-open-cli/
    │   ├── SKILL.md
    │   └── references/
    │       └── installation-guide.md   # 官方安装指南原文
    └── photo-poem-blank/
        ├── SKILL.md
        ├── agents/openai.yaml
        ├── references/            # 读图写诗、版式动效、配乐结构
        └── scripts/               # poem_video / inspect_photo / score / selftest
```

## 维护约定



* 能力 id 与价格会随目录变化：技能里给的是 "常用起点 + 量级"，**调用前以&#x20;**`data_list_capabilities`**&#x20;/&#x20;**`dataGateway__list_scenes`**&#x20;的现值为准**。改能力时只改 `references/capabilities.md` 一处。

* 新增场景技能时，先确认它在数据服务里有对应的能力包，不要把没上架的能力写进流程。

* 涉及个人信息的技能必须写清三件事：单独确认、打码展示、不外传。

## 许可证

本项目采用自定义版权与使用条款（非开源许可）：允许个人与自有业务使用、安装、在本机修改，禁止转载再分发、打包进其他合集、售卖、公开发布修改版以及用于模型训练。完整条款见 [LICENSE](./LICENSE)。