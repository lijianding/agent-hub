# Agent Hub Index

- Agent Hub root: `/Users/mac/agent-hub`
- Skills count: `42`
- MCP count: `10`
- This file is generated for other agents to browse, search, and select the right skill or MCP quickly.

## MCP Servers

| Name | Transport | Command / URL | Notes |
| --- | --- | --- | --- |
| `5xChat2SQL` | `stdio` | `python3 ${AGENT_HUB_HOME}/mcp/5xChat2SQL/mcp-wrapper/mcp_server.py` | `default` |
| `context7` | `stdio` | `npx -y @upstash/context7-mcp@4.0.1` | `default` |
| `filesystem` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/packages/server-filesystem/node_modules/@modelcontextprotoco...` | `default` |
| `open-websearch` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/open-websearch/node_modules/open-websearch/build/index.js` | `env:ALLOWED_SEARCH_ENGINES,DEFAULT_SEARCH_ENGINE,MODE` |
| `playwright` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/packages/playwright-mcp/node_modules/@playwright/mcp/cli.js...` | `default` |
| `PMIS-MCP` | `stdio` | `python3 ${AGENT_HUB_HOME}/mcp/pmis/pmis_mcp_remote.py` | `disabled` |
| `tfs2018` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/tfs2018/dist/index.js` | `env:TFS_DEFAULT_COLLECTION,TFS_PAT` |
| `wiki-mcp` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/wiki-mcp/dist/index.js` | `env:CONFLUENCE_TOKEN,CONFLUENCE_URL` |
| `wincode-api` | `stdio` | `node ${AGENT_HUB_HOME}/mcp/wincode-api/mcp-server.js` | `env:WINCODE_API_KEY` |
| `winmatrix` | `streamable-http` | `https://winmatrix.winning.com.cn/winmatrix/mcp` | `default` |

## Skills

### agent-hub-admin

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/agent-hub-admin`
- Description: manage the local agent-hub on macOS, including MCP source-of-truth manifests, generated agent configs, global instructions, shared skills, browser automation profiles, validation, rollback, and synchronization across Codex, Claude Desktop, Claude Code, Cline, Cursor, Continue, and other MCP-capable agents.
- Sections: Agent Hub Admin

### agents-sdk

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/agents-sdk`
- Description: Build AI agents on Cloudflare Workers using the Agents SDK. Load when creating stateful agents, durable workflows, real-time WebSocket apps, scheduled tasks, MCP servers, chat applications, voice agents, or browser automation. Covers Agent class, state management, callable RPC, Workflows, durable execution, queues, retries, observability, and React hooks. Biases towards retrieval from Cloudflare docs over pre-trained knowledge.
- Sections: Cloudflare Agents SDK, Retrieval Sources, Capabilities, FIRST: Verify Installation, Wrangler Configuration, Agent Class, Routing, Core APIs

### auto-work-papers

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/auto-work-papers`
- Description: 自动化实施工作底稿登记技能。用于从文字、会议纪要、微信收集记录、截图 OCR、录音转写、Word、Excel、PDF、CSV/TSV 等材料中提取问题项，按真实工作底稿表头、下拉项、日期列、样式和历史记录，优化系统模块、问题描述、影响度、紧急度、优先级别、底稿类型和状态，并默认写入项目配置中的金山云文档。支持配置金山文档或腾讯文档地址，并根据链接自动识别文档类型。工作台/Web 录入功能已移除，仅保留 Skill/CLI 能力。
- Sections: Auto Work Papers, 用途说明, 前置条件, 项目配置, 字段规范说明, 使用方法, 资源说明, 注意事项

### browser-automation

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/browser-automation`
- Description: automate browser-based workflows using Playwright MCP as the default local browser automation server, with optional browser-use for higher-level multi-step web tasks. Use for lawful web navigation, form filling, extraction, screenshots, QA, and repetitive browser operations.
- Sections: Browser Automation

### cloudflare

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/cloudflare`
- Description: Comprehensive Cloudflare platform skill covering Workers, Pages, storage (KV, D1, R2), AI (Workers AI, Vectorize, Agents SDK), feature flags (Flagship), networking (Tunnel, Spectrum), security (WAF, DDoS), and infrastructure-as-code (Terraform, Pulumi). Use for any Cloudflare development task. Biases towards retrieval from Cloudflare docs over pre-trained knowledge.
- Sections: Cloudflare Platform Skill, Retrieval Sources, Quick Decision Trees, "I need feature flags", "I need to run code", "I need to store data", "I need AI/ML", "I need networking/connectivity"

### cloudflare-one

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/cloudflare-one`
- Description: Guides Cloudflare One Zero Trust and SASE work across Access, Gateway, WARP, Tunnel, Cloudflare WAN, DLP, CASB, device posture, and identity. Use when designing, configuring, troubleshooting, or reviewing Cloudflare One deployments. Retrieval-first: use current Cloudflare docs/API schemas instead of embedded product docs.
- Sections: Cloudflare One, Workflow, Assessment Prompts, Architecture and Current State, Access and SaaS Federation, Tunnel and Private Networking, Gateway, TLS, and DLP, CASB, Device Posture, and Risk

### course-monitor

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/course-monitor`
- Description: 网课/公需课自动学习监控工具。通过 Chrome DevTools Protocol (CDP) 自动播放在线课程视频，支持会话过期自动重登录（含验证码 OCR 识别）、按课件分组播放、99%卡顿视频补播、动态检查间隔和 macOS 通知提醒。当用户提到公需课、网课自动学习、在线课程播放、课程进度监控、CDP视频监控、自动刷课、视频课程自动完成、course monitor 等关键词时，务必使用此 skill，即使用户只是想查看课程进度或修复卡在99%的视频。
- Sections: 网课自动学习监控 (course-monitor), 适用场景, 前置条件检查, 核心操作流程, 场景 A：首次部署 + 运行（最常见）, 场景 B：仅查看进度, 场景 C：修复卡在99%的视频, 场景 D：循环运行（守护模式）

### durable-objects

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/durable-objects`
- Description: Create and review Cloudflare Durable Objects. Use when building stateful coordination (chat rooms, multiplayer games, booking systems), implementing RPC methods, SQLite storage, alarms, WebSockets, or reviewing DO code for best practices. Covers Workers integration, wrangler config, and testing with Vitest. Biases towards retrieval from Cloudflare docs over pre-trained knowledge.
- Sections: Durable Objects, Retrieval Sources, When to Use, Reference Documentation, Core Principles, Use Durable Objects For, Do NOT Use For, Quick Reference

### kdocs

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/kdocs-skill`
- Description: 操作金山文档（WPS 云文档 / Kdocs / 365.kdocs.cn / www.kdocs.cn）云文档的官方 Skill。核心能力覆盖云端新建、读取、编辑、搜索、分享、整理在线文档（智能文档、Word、Excel、PDF、PPT、演示文稿、智能表格、多维表格）及个人知识库。当用户的任务涉及云文档操作时使用，包括但不限于：写周报/日报/工作汇报、处理合同/发票、创建报名表/登记表、网页剪藏、接龙转表格、信息收集、文档总结与内容生成、改写仿写、翻译、AI PPT生成、PDF拆分导出、标签分类归档、收藏管理、碎片笔记整理、表格美化、回收站还原、知识库管理。
- Sections: 金山文档 CLI Skill 使用指南, 严格规则, 禁止（NEVER）, 必须（MUST）, 保持最新版本, 工具安装与认证, 调用格式, 参数传递

### polyclaw

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/polyclaw`
- Description: Trade on Polymarket via split + CLOB execution. Browse markets, track positions with P&L, discover hedges via LLM. Polygon/Web3.
- Sections: PolyClaw, Features, Quick Start, First-Time Setup (Required for Trading), Browse Markets, Trending markets by volume, Search markets, Market details (returns full JSON with all fields)

### sandbox-sdk

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/sandbox-sdk`
- Description: Build sandboxed applications for secure code execution. Load when building AI code execution, code interpreters, CI/CD systems, interactive dev environments, or executing untrusted code. Covers Sandbox SDK lifecycle, commands, files, code interpreter, and preview URLs. Biases towards retrieval from Cloudflare docs over pre-trained knowledge.
- Sections: Cloudflare Sandbox SDK, FIRST: Verify Installation, Retrieval Sources, Required Configuration, Quick Reference, Core Patterns, Execute Commands, Code Interpreter (Recommended for AI)

### web-perf

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/web-perf`
- Description: Analyzes web performance using Chrome DevTools MCP. Measures Core Web Vitals (LCP, INP, CLS) and supplementary metrics (FCP, TBT, Speed Index), identifies render-blocking resources, network dependency chains, layout shifts, caching issues, and accessibility gaps. Use when asked to audit, profile, debug, or optimize page load performance, Lighthouse scores, or site speed. Biases towards retrieval from current documentation over pre-trained knowledge.
- Sections: Web Performance Audit, Retrieval Sources, FIRST: Verify MCP Tools Available, Key Guidelines, Quick Reference, Workflow, Phase 1: Performance Trace, Phase 2: Core Web Vitals Analysis

### weekly-report-generator

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/weekly-report-generator`
- Description: generate professional weekly work reports from work logs, task lists, Tencent Cloud Docs, Kingsoft online documents, configured TFS MCP data, or other MCP sources. Use when the user asks to create a weekly report, project weekly status report, personal weekly summary, team weekly update, or management-facing weekly report with weekly accomplishments, key progress, risks, and next-week plans, especially when both Markdown and Tailwind CSS HTML outputs are required.
- Sections: Weekly Report Generator, Core Workflow, Quick Start (推荐方式), 方式一：自动抓取数据源并生成周报, 方式二：手动输入 JSON 数据, 方式三：仅获取数据（不生成报告）, Configuration (配置文件), Data Fetching Architecture (数据抓取架构)

### workers-best-practices

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/workers-best-practices`
- Description: Reviews and authors Cloudflare Workers code against production best practices. Load when writing new Workers, reviewing Worker code, configuring wrangler.jsonc, or checking for common Workers anti-patterns (streaming, floating promises, global state, secrets, bindings, observability). Biases towards retrieval from Cloudflare docs over pre-trained knowledge.
- Sections: Retrieval Sources, FIRST: Fetch Latest References, Fetch latest workers types, Types at /tmp/workers-types-latest/package/index.d.ts, Reference Documentation, Rules Quick Reference, Configuration, Request & Response Handling

### wrangler

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/wrangler`
- Description: Cloudflare Workers CLI for deploying, developing, and managing Workers, KV, R2, D1, Vectorize, Hyperdrive, Workers AI, Containers, Queues, Workflows, Pipelines, and Secrets Store. Load before running wrangler commands to ensure correct syntax and best practices. Biases towards retrieval from Cloudflare docs over pre-trained knowledge.
- Sections: Wrangler CLI, Retrieval Sources, FIRST: Check if Wrangler is installed, and if not, install it, Key Guidelines, Quick Start: New Worker, Initialize new project, Or with a framework, Quick Reference: Core Commands

### 5xhis-amount-check

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/5xhis-amount-check`
- Description: HIS 财务数据对账分析，支持数据库连接、存储过程交叉比对、数据集关联比对、差异原因定位。
- Sections: 5xHIS Amount Check, 目标, 输入参数, 主逻辑, 步骤一：连接数据库, 步骤二：选择比对方式, 步骤三：执行查询分析, 执行勾稽校验

### cloudflare-email-service

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/cloudflare-email-service`
- Description: Send and receive transactional emails with Cloudflare Email Service (Email Sending + Email Routing). Use when building email sending (Workers binding or REST API), email routing, Agents SDK email handling, or integrating email into any app — Workers, Node.js, Python, Go, etc. Also use for email deliverability, SPF/DKIM/DMARC, wrangler email setup, MCP email tools, or when a coding agent needs to send emails. Even for simple requests like "add email to my Worker" — this skill has critical config details.
- Sections: Cloudflare Email Service, Retrieval Sources, FIRST: Check Prerequisites, What Do You Need?, Quick Start — Workers Binding, Quick Start — REST API, Common Mistakes, References

### find-skills

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/find-skills`
- Description: Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express interest in extending capabilities. This skill should be used when the user is looking for functionality that might exist as an installable skill.
- Sections: Find Skills, When to Use This Skill, What is the Skills CLI?, How to Help Users Find Skills, Step 1: Understand What They Need, Step 2: Check the Leaderboard First, Step 3: Search for Skills, Step 4: Verify Quality Before Recommending

### ftp-download

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/ftp-download`
- Description: 从卫宁 FTP 服务器（wnftp.winning.com.cn）智能下载程序包、安装包、发布包等文件。支持单文件下载、批量下载、目录浏览，自动处理中文编码。当用户提到 ftp 下载、程序包下载、从 ftp 服务器下载等时触发。
- Sections: FTP 智能下载技能, 目标, 触发条件, 技能位置, 配置, 执行步骤, 步骤1: 解析用户需求, 步骤2: 列出目录（如路径不完整）

### on-duty-owner-query

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/on-duty-owner-query`
- Description: 自动化值班负责人查询工具 - 根据当前日期自动从金山共享文档或TFS需求系统查询各条线负责人信息（产品负责人、开发负责人、测试负责人）。触发关键词："查询值班负责人"、"今天谁值班"、"本周负责人"、"当前条线负责人"、"值班表查询"、"负责人查询"、"产品负责人是谁"。
- Sections: 自动化值班负责人查询工具, 概述, 功能特性, 值班表文档清单, 使用方式, 查询今日值班负责人, 查询特定条线负责人, 查询产品负责人（TFS兜底）

### pmis-auth

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/pmis-auth`
- Description: PMIS authentication skill for obtaining access tokens. MUST be called before any other draft-manager skills (like draft-query). Use when (1) User needs to authenticate with PMIS system, (2) Local auth file (~/.draft-manager/auth.json) does not exist or is missing required fields, (3) API returns 401 unauthorized error, (4) User explicitly requests "PMIS login" or "authenticate".
- Sections: PMIS Authentication, Configuration, Quick Start, Authentication Flow, Credential Input Format, API Reference, Scripts, Rate Limiting Note

### tfs2018-integration

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/tfs2018-integration`
- Description: 本技能提供 TFS 2018 集成，支持工作项管理和代码提交检查。
- Sections: TFS 2018 Integration, 🎯 触发条件, 🔧 集合管理（必读）, 默认集合选择规则, 集合管理命令, 查看所有集合, 设置默认集合（用户选择后执行）, 查看当前默认集合

### winning-change-apply-generate

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/winning_change_apply_generate`
- Description: 根据服务支持中心-重大发布的邮件信息，批量生成各家医院的变更文档：变更申请、测试报告、回退方案、实施计划、登记内容，实施服务工程师可在该基础上进行修改，提高多家客户变更时登记效率。
- Sections: 变更申请文档生成工具, 功能特点, 生成的文档类型, 输入要求, 输入文件, 输入格式, 输出结果, 输出目录结构

### draft-query

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/draft-query`
- Description: Query draft issue sheets from the draft management system. Use when user requests to (1) query or view draft sheets, (2) get draft data or list, (3) search drafts. MUST authenticate via pmis-auth skill first. Hospital selection is persisted per user. Automatically fetches ALL drafts via pagination. Backend enforces rate limiting (IP + userCode dimension, 30 requests/60s).
- Sections: Draft Query, Configuration, Prerequisites, Query Flow, Output Format, Hospital List Display (医院列表展示), Draft List Display (底稿列表展示), Excel Export

### git-clone

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/git-clone`
- Description: Git 仓库克隆与管理工具 - 支持 TFS 服务器的仓库拉取、更新、列表和清理操作
- Sections: Git 仓库管理工具, 使用时机, 配置, 配置优先级（从高到低）, 环境变量（推荐）, 设置 TFS 认证凭据（推荐用于 CI/CD 环境）, 可选：自定义仓库存储目录, 全局配置文件（推荐）

### tt-sidebar

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/tt-sidebar`
- Description: Open a live Token Tracker sidebar for only the current Codex session in a right-side terminal split at one-third width. Use when the user explicitly invokes $tt-sidebar or asks to monitor the current Codex session beside its terminal pane.
- Sections: TT Sidebar

### turnstile-spin

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/turnstile-spin`
- Description: Set up Cloudflare Turnstile end-to-end in a project. Scan the codebase, create the widget via the Cloudflare API, embed it where user requests need bot verification (form submissions, SPA actions, API endpoints, download links, comment or vote submissions, etc.), wire canonical server-side siteverify in the customer's existing backend, validate, and persist the skill. Load this when a user asks to add Turnstile, set up CAPTCHA, protect a form or endpoint from bots, or fix a Turnstile integration. Mirrors developers.cloudflare.com/turnstile/spin.
- Sections: Turnstile Spin skill, When to load this skill, Choose the flow before responding, Conversation flow, Things you must NOT do, Hard scope boundary: DO NOT ask the user about, Existing-widget flow: retrieve and store the secret without chat, The frontend-edit contract

### win-find-skills

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/win-find-skills`
- Description: 从公司 TFS 仓库查找并安装技能到本地开发环境。默认查询 WinCode/Skill 项目（每个 skill 一个独立仓库，1700+ 个），同时保留 WinAi-Skills 单仓作为次要源。
- Sections: WinAi Skills 安装工具, 使用时机, 执行流程, 用户提供技能名称/关键词时, 用户无参数时（交互模式）, 列出可上传技能, 列出可上传技能 - 正确示例（多个技能）, AI 执行

### 5xhis-proc-report

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/5xhis-proc-report`
- Description: 生成高精度的 5XHIS 报表存储过程（门诊+住院），优先读取 report/ 下样例
- Sections: HIS SP Report, 核心优先级, 目标, 启动前必须读取的文件, report 样例优先分析流程, 需求归一化, 存储过程固定壳, 路由选择规则

### api-doc-to-research

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/api-doc-to-research`
- Description: 根据接口文档自动生成接口调研文档。将第三方提供的接口文档（Word/PDF/Excel/Markdown/在线文档）解析后，按卫宁健康接口调研模板生成标准调研文档（Word格式）。触发词：生成调研文档、接口调研、调研文档、接口询价、接口文档转调研、调研模板。
- Sections: 接口文档 → 调研文档生成器, 支持的输入格式, 工作流程, Phase 1：信息收集, Phase 2：解析接口文档, Phase 3：生成调研文档, Phase 4：输出与确认, 调研文档结构

### cloudflare-one-migrations

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/cloudflare-one-migrations`
- Description: Plans migrations from Zscaler ZIA/ZPA, Palo Alto, legacy VPN, SWG, or SASE stacks to Cloudflare One. Use for migration assessments, policy mapping, rollout plans, and parity/gap analysis.
- Sections: Cloudflare One Migrations, Workflow, Exports To Ask For, Mapping Heuristics, Migration Assessment Prompts, Source-Specific Traps, Zscaler ZIA / SWG, Zscaler ZPA / Private Access

### daily-report-generator

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/daily-report-generator`
- Description: 从工作日志、任务列表、腾讯文档、金山文档、TFS MCP 等数据源生成专业工作日报。当用户需要创建日报、项目状态报告、个人工作总结或团队更新（包含任务完成情况、重点任务、风险项和明日计划）时使用，同时支持 Markdown 和 Tailwind CSS HTML 双格式输出。
- Sections: 日报生成器, 核心工作流程, 数据源处理规则, 输出要求, 命令行用法, 生成配置模板, 管道输入（推荐，不产生中间文件）, 从 JSON 文件输入

### agently-mail

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/agently-mail`
- Description: 通过 agently-cli 命令行工具操作邮件：发送、回复、转发、搜索、读取、下载附件、管理收件箱。当用户需要进行任何邮件相关操作时使用此 skill。
- Sections: Agently Mail, 安装和配置, 命令清单, 邮件正文规范, 两阶段确认（写操作）, 错误处理, 参数速查, +list

### auto-deploy-interface

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/auto-deploy-interface`
- Description: 自动分析、开发、部署、调试和验收数据库驱动的上传类接口。适用于医保、电子病历及其他“业务库抽取—报文组装—网关上传”项目的新建、接续、故障闭环和发布；仅做接口文档解读时不触发完整部署流程。
- Sections: 上传类接口自动实施工作流, 先确定运行模式, 启动与恢复, 必须保持的边界, 执行原则, 按需读取, 完成判定

### doc-beautifier

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/doc-beautifier`
- Description: 将粗糙的 .doc/.docx 操作说明文档转化为结构清晰、图文并茂的专业 .docx 文档。
- Sections: 操作文档美化器, 概述, 前置检查, 工作流程, 第一步：提取原始文档内容, 第二步：提取嵌入截图, 查找 PNG 签名, 按位置提取每张图片，保存到 /tmp/doc_images/image_N.png

### grill-me

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/grill-me`
- Description: A relentless interview to sharpen a plan or design.

### grilling

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/grilling`
- Description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.

### merge-to-a5-docx

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/merge-to-a5-docx`
- Description: 把指定目录下的所有 PDF / 图片文件,逐个渲染/处理成图片后插入到一个 Word 文档中,
- Sections: 文件合并为打印 Word/PDF 文档, 概述, 前置条件, 工具脚本, PDF 直出模式(`--format pdf`), 工作流程, 关键设计决策(供改写时参考), 常见坑

### nmr-template-import

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/nmr-template-import`
- Description: 从 Excel/DOC/DOCX 生成卫宁 NIS 护士站可导入的文档式病历模板 XML 文件。当用户提到护理文书、文档式病历、模板生成、Excel 转护理模板、DOC 转护理模板、生成导入 XML、NmrDocTemplet、护理记录导入 NIS、文档式病历导入时触发。生成的 XML 可直接在 NIS「护理病历维护 → 文档式病历 → 导入」中使用。
- Sections: 护理文书文档式病历生成, 什么时候用这个技能, 工具位置, 前置环境, .NET 工具链（Excel → XML 生成/预览）, Python 工具链（DOC 转换）, 文档类型与处理方式, 表格型文档（Excel 数据源）

### prompt-enhancer

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/prompt-enhancer`
- Description: 提示词增强器 - 输入提示词后自动诊断，需要优化则直接输出增强版本，不需要则输出诊断报告
- Sections: 提示词增强器, 功能说明, 诊断维度, 输出规则, 需要优化时（评分 B/C/D）, 增强后的提示词, 变更说明, 不需要优化时（评分 A）

### quarkclouddrive

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/quarkclouddrive`
- Description: 夸克网盘官方(Quark Drive)Skill，用于文件上传/下载（支持断点续传）、文件分享与转存、网盘文件搜索、相册整理、AI助手（文件总结与知识问答，支持万级文件）。当用户需要操作夸克网盘文件或进行身份验证时使用。
- Sections: Quark Drive 官方 Skill, 安装, 升级 / 更新 skill（重要约定，必须遵守）, 安装后欢迎语（引导绑定）, 调用方式, 所有命令公共参数（Agent 必传）, --session-input, --session-id

### reg-api-doc-interpretation

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/reg-api-doc-interpretation`
- Description: 将技术接口文档转化为产品经理友好的解读文档，包含业务场景分析、接口流程梳理、字段说明和对接沟通要点。适用于医疗信息化、企业系统对接等场景的接口文档解读。使用前必须先明确用户的角色定位。
- Sections: 接口文档产品经理解读 Skill, 用途, 使用场景, 关键前提：明确用户角色与解读范围, 工作流程, 第一步：明确业务需求与用户角色, 1.1 确认业务需求, 1.2 确认用户角色与解读范围

## Query Guide

- To find a skill by topic, search this file by domain keywords such as `tfs`, `feishu`, `browser`, `sql`, `medical`, `seo`, `git`.
- To find a callable MCP, check the `MCP Servers` table first and prefer manifest-backed entries over ad hoc local scripts.
- When both a skill and MCP fit a task, use the skill for workflow guidance and the MCP for execution.
