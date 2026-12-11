# grok bot 大学：资源清单

来源：`https://learn.grok.com/`（Grok University）的公开 sitemap，共 26 个页面：3 个功能页 + 4 篇文章 + 21 门课程。
清单只记标题、链接、形式与一句话定位；**正文不抄进仓库**，用 `scripts/kb.py sync` 拉到本地缓存（`~/.didiskill/grok-kb/`）再读。

站点是全 JS 渲染的 SPA，直接 curl 只能拿到空壳，脚本走 `r.jina.ai` 取渲染后的 Markdown。课程详情页公开可见的是「简介 + 学习目标 + 适合谁 + 课时数 + 徽章」，**逐课内容需要登录**（`/learn/course/...`）。

## 文章（全文公开，可直接学）

| 文章 | 讲什么 | 篇幅 |
| --- | --- | --- |
| [Getting Started With Grok Bot in 5 Steps](https://learn.grok.com/learn/article/getting-started-with-grok-bot-in-5-steps) | 五步上手：建主 Bot → 接应用收晨报 → 教它你的语气和规则 → 让它在你离开时继续干活 → 加第二个 Bot 分工 | 长文·教程 |
| [Grok Bot Best Practices](https://learn.grok.com/learn/article/grok-bot-best-practices) | 五组实践：让 Bot 专注、把活交代清楚、积累记忆与可复用流程、保持控制权、多端续做与迭代 | 长文·最佳实践 |
| [AI Durable Skills Framework](https://learn.grok.com/learn/article/ai-durable-skills-framework) | AI 时代的"耐用技能"框架：AI Thinking（怎么想）与 AI Fluency（怎么用），含技能分类与起点建议 | 中长文·框架 |
| [AI Adoption Maturity Model](https://learn.grok.com/learn/article/ai-adoption-maturity-model) | AI 采用成熟度模型：5 个等级、工作类型划分、同一任务在 5 级下的差异、怎么定位自己在哪一级 | 中长文·模型 |

## 课程：入门与通用

| 课程 | 课时 | 适合谁 | 学完能做什么 |
| --- | --- | --- | --- |
| [Meet Grok Bot: Your Team of AI Agents](https://learn.grok.com/courses/meet-grok-bot-your-team-of-ai-agents) | 演示课 | 刚接触 Grok Bot 的所有人 | 理解"一群 agent 分工"的心智模型：派活、加技能、routine、动作权限、工程角色 |
| [Introduction to Grok Bot](https://learn.grok.com/courses/introduction-to-grok-bot) | 17 课 | 跨 Slack / 邮件 / 文档 / 日历办公的知识工作者 | 建第一个专注 Bot、接上工作所在的应用、跑完整任务、存偏好技能与 routine、设允许/禁止规则与审批 |
| [AI Foundations](https://learn.grok.com/courses/ai-foundations) | 7 课 | 刚开始在工作中用 AI 的人 | 模型怎么出答案、怎么选模型、识别幻觉、看 token 成本、管上下文、把活交给 agent |

## 课程：Grok Bot 按职能

| 课程 | 适合谁 | 学完能做什么 |
| --- | --- | --- |
| [Grok Bot for Marketing](https://learn.grok.com/courses/grok-bot-for-marketing) | 产品营销、投放、内容、官网、营销运营（已经会派活给一个 Bot） | 把一次发布拆给多个专职 Bot（16 课） |
| [Grok Bot for GTM](https://learn.grok.com/courses/grok-bot-for-gtm-from-prospecting-to-customer-calls) | 销售与 GTM 团队 | 用 Bot 跑一周销售节奏：收件箱、通话准备、拓客、预测、客户规划，并把流程教给 Bot |
| [Grok Bot for Customer Support](https://learn.grok.com/courses/grok-bot-for-customer-support) | 客服团队 | 让 Bot 接工单：回复与标记、告警 routine、审批退款、修帮助文档 |
| [Grok Bot for Financial Services](https://learn.grok.com/courses/grok-bot-for-financial-services) | 银行 / 财富 / 资管的前中后台、分析师、合规与技术负责人 | 建可治理的分析师工作流：个人研究 Bot 到管理员持有的 Team Bot，覆盖敞口、合规、投委会备忘录 |
| [Grok Bot for Enterprise Teams](https://learn.grok.com/courses/grok-bot-for-enterprise-teams) | 部门负责人、运营、客服、GTM 与技术推广者 | 跨部门铺开 Bot：教浏览器任务、routine、语音支持、修代码 |
| [SpaceXSI for Higher Education](https://learn.grok.com/courses/spacexsi-for-higher-education) | 高校行政、学生服务、校园 IT | 校园场景：学生收件箱分诊、电话接待、ADA 无障碍审计、官网修复 |

## 课程：开发与工程

| 课程 | 课时 | 适合谁 | 学完能做什么 |
| --- | --- | --- | --- |
| [Coding Agents](https://learn.grok.com/courses/coding-agents) | 7 课 | 刚开始用 AI 写代码的开发者 | 建立模型与 agent 的心智模型：token、上下文、读代码库、做功能、修 bug、写测试 |
| [Getting Started With Grok Build](https://learn.grok.com/courses/getting-started-with-grok-build) | 13 课 | 新用 Grok Build 的开发者与技术负责人 | 选模式、用 Auto、审改动、设规则，把真实编码任务交出去 |
| [Directing Agents](https://learn.grok.com/courses/directing-agents) | 13 课 | 每天用 Grok Build 的开发者、技术负责人 | 同时指挥多个 agent：给对上下文、共享规则、接工具、拆任务 |
| [Cloud Agents and Automations](https://learn.grok.com/courses/cloud-agents-and-automations-building-a-self-driving-codebase) | 演示课 | 已在 IDE / Agents Window 用本地 agent 的工程师 | 把 agent 挪到云端并行跑、查看改动、安全 agent 与自动化，做出"自驱动代码库" |
| [Ship Code at Scale with Grok Bot and Cursor](https://learn.grok.com/courses/ship-code-at-scale-with-grok-bot-and-cursor) | 演示课 | 单仓库已用编码 agent 的工程师与平台团队 | 从慢速交接转向多人协作线程、共享复现 Team Bot、云环境、代码定义的 BDK Bot |
| [Rules, Skills, and MCPs](https://learn.grok.com/courses/rules-skills-and-mcps) | 演示课 | 想要更可预测结果的开发者、设团队规则的管理员 | 规则该放哪、怎么写、技能怎么管、MCP server 怎么接 |
| [Model Selection and Token Efficiency](https://learn.grok.com/courses/model-selection-token-efficiency) | 演示课 | 每天用 Cursor、想降本不降速的开发者 | 搞清 token 成本来源，选模型、选 effort、用 Auto、写有依据的提示 |

## 课程：管理员与治理

| 课程 | 适合谁 | 学完能做什么 |
| --- | --- | --- |
| [Grok Bot for Admins](https://learn.grok.com/courses/grok-bot-for-admins) | IT 管理员、安全团队、workspace owner | 安全铺开：MCP 与网络护栏、云 VM 安全、Team Bot、花费上限 |
| [Grok Build for Admins](https://learn.grok.com/courses/grok-build-for-admins) | 管 Cursor / Grok Bot 企业账号的管理员 | 登录与团队、模型与花费上限、agent 权限、用量数据 |

## 功能页

| 页面 | 内容 |
| --- | --- |
| [首页](https://learn.grok.com/) | Grok University 入口 |
| [Catalog](https://learn.grok.com/catalog) | 全部资源目录，按主题/形式筛选 |
| [Support](https://learn.grok.com/support) | 支持与常见问题 |
| [Grok Credentials](https://learn.grok.com/pages/credentials) | 认证与徽章说明，证书在 credential.net  issuer 278811 |

## 站点事实（回答时可直接用）

- 运营方：© 2026 SpaceX Super Intelligence LLC；站内品牌写作 Grok University
- 形式：eLearning（自进度，带测验与徽章）与演示课（demo）
- 账号：看课程内容要注册 / 登录；文章与课程说明页公开
- 更新频率：sitemap 声明首页与目录 daily、文章与课程 weekly
- 抓取入口：`https://learn.grok.com/sitemap.xml`