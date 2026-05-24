# Agent Hub Index

- Agent Hub root: `/Users/mac/agent-hub`
- Skills count: `111`
- MCP count: `13`
- This file is generated for other agents to browse, search, and select the right skill or MCP quickly.

## MCP Servers

| Name | Transport | Command / URL | Notes |
| --- | --- | --- | --- |
| `context7` | `stdio` | `npx -y @upstash/context7-mcp` | `default` |
| `filesystem` | `stdio` | `npx -y @modelcontextprotocol/server-filesystem` | `default` |
| `node_repl` | `stdio` | `/Applications/Codex.app/Contents/Resources/node_repl` | `env:BROWSER_USE_AVAILABLE_BACKENDS,BROWSER_USE_MARKETPLACE_NAME,CODEX_CLI_PATH,CODEX_HOME,NODE_REPL_NATIVE_PIPE_CONNECT_TIMEOUT_MS,NODE_REPL_NODE_MODULE_DIRS,NODE_REPL_NODE_PATH,NODE_REPL_TRUSTED_BROWSER_CLIENT_SHA256S,NODE_REPL_TRUSTED_CODE_PATHS,NODE_REPL_UNTRUSTED_ENV_ALLOWLIST` |
| `open-websearch` | `stdio` | `/usr/local/bin/node /Applications/WinCode.app/Contents/Resources/claude-config/mcp-plug...` | `env:ALLOWED_SEARCH_ENGINES,DEFAULT_SEARCH_ENGINE,MODE` |
| `playwright` | `stdio` | `npx -y @playwright/mcp@latest` | `default` |
| `tfs2018` | `stdio` | `/usr/local/bin/node /Applications/WinCode.app/Contents/Resources/claude-config/mcp-plug...` | `env:TFS_DEFAULT_COLLECTION,TFS_PAT` |
| `wincode-chrome-devtools` | `stdio` | `/usr/local/bin/node /Applications/WinCode.app/Contents/Resources/claude-config/mcp-plug...` | `default` |
| `wincode-event-detail` | `http` | `https://weberp.winning.com.cn/mcp-http/mcp` | `token:WINCODE_MCP_EVENT_DETAIL_TOKEN` |
| `wincode-filesystem` | `stdio` | `/Applications/WinCode.app/Contents/Resources/node/bin/node /Applications/WinCode.app/Co...` | `default` |
| `wincode-online-docs-reader` | `stdio` | `/usr/local/bin/node /Users/mac/agent-hub/mcp/wincode/online-docs-reader/mcp-server.js` | `env:ONLINE_DOCS_DOWNLOAD_DIR` |
| `wincode-open-websearch` | `stdio` | `/Applications/WinCode.app/Contents/Resources/node/bin/node /Applications/WinCode.app/Co...` | `env:ALLOWED_SEARCH_ENGINES,DEFAULT_SEARCH_ENGINE,MODE` |
| `wincode-tfs2018` | `stdio` | `/Applications/WinCode.app/Contents/Resources/node/bin/node /Users/mac/Documents/Codex/2...` | `env:TFS_DEFAULT_COLLECTION,TFS_PAT` |
| `wincode-workpaper-info` | `http` | `https://weberp.winning.com.cn/mcp-http/mcp` | `token:WINCODE_MCP_EVENT_DETAIL_TOKEN; disabled` |

## Skills

### 1password

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/1password-1.0.1`
- Description: Set up and use 1Password CLI (op). Use when installing the CLI, enabling desktop app integration, signing in (single or multi-account), or reading/injecting/running secrets via op.
- Sections: 1Password CLI, References, Workflow, REQUIRED tmux session (T-Max), Guardrails

### agent-mail-automation

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/agent-mail-automation`
- Description: Automate Agent Mail tasks via Rube MCP (Composio). Always search tools first for current schemas.
- Sections: Agent Mail Automation via Rube MCP, Prerequisites, Setup, Tool Discovery, Core Workflow Pattern, Step 1: Discover Available Tools, Step 2: Check Connection, Step 3: Execute Tools

### obsidian-ontology-sync

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/obsidian-ontology-sync-1.0.1`
- Description: Bidirectional sync between Obsidian PKM (human-friendly notes) and structured ontology (machine-queryable graph). Automatically extracts entities and relationships from markdown, maintains ontology graph, and provides feedback to improve note structure. Run sync every few hours via cron.
- Sections: Obsidian-Ontology Sync, Core Concept, When to Use, What Gets Extracted, From Contact Notes (`references/contacts/*.md`), Alice Johnson, Notes, From Client Notes (`references/clients/*.md`)

### prometheus-host-monitor

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/prometheus-host-monitor`
- Description: 通过 Prometheus API 扫描主机、微服务、中间件的资源异常（CPU、内存、磁盘、GC、连接池等）。支持医院名称自动查询租户、wxp-tunnel 自动安装、一键远程监控。
- Sections: Prometheus 主机监控, 使用时机, 核心功能, 使用流程, 步骤 1: 检查 wxp-tunnel 环境, 检查安装, 如果未安装，自动安装, 步骤 2: 解析用户输入

### self-reflection

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/agent-self-reflection-1.0.0`
- Description: Periodic self-reflection on recent sessions. Analyzes what went well, what went wrong, and writes concise, actionable insights to the appropriate workspace files. Designed to run as a cron job.
- Sections: Self-Reflection Skill, Step 1: Gather Recent Sessions, List sessions active in the last 2 hours, Step 2: Read Session History, Read the last ~50 lines of each session file (keep it bounded!), Step 3: Analyze & Extract Insights, What went well?, What went wrong?

### skill-creator

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/skill-creator-0.1.0`
- Description: Guide for creating effective skills. This skill should be used when users want to create a new skill (or update an existing skill) that extends Claude's capabilities with specialized knowledge, workflows, or tool integrations.
- Sections: Skill Creator, About Skills, What Skills Provide, Core Principles, Concise is Key, Set Appropriate Degrees of Freedom, Anatomy of a Skill, SKILL.md (required)

### tmux

- Category: `automation-ops`
- Path: `/Users/mac/agent-hub/skills/tmux-1.0.0`
- Description: Remote-control tmux sessions for interactive CLIs by sending keystrokes and scraping pane output.
- Sections: tmux Skill (Clawdbot), Quickstart (isolated socket, bash tool), Socket convention, Targeting panes and naming, Finding sessions, Sending input safely, Watching output, Spawning processes

### agent-hub-admin

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/agent-hub-admin`
- Description: manage the local agent-hub on macOS, including MCP source-of-truth manifests, generated agent configs, global instructions, shared skills, browser automation profiles, validation, rollback, and synchronization across Codex, Claude Desktop, Claude Code, Cline, Cursor, Continue, and other MCP-capable agents.
- Sections: Agent Hub Admin

### auto-work-papers

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/auto-work-papers`
- Description: 自动化实施工作底稿录入与校验技能。用于从文字、会议纪要、微信收集记录、截图 OCR、录音转写、Word、Excel、PDF、CSV/TSV 等材料中提取问题项，按真实 `output/实施底稿.xlsx` 模板动态读取表头、下拉项、日期列、样式和历史记录，优化系统模块、问题描述、影响度、紧急度、优先级别、底稿类型和状态，并写入本地 Excel 或金山云文档。适用于新增/批量录入工作底稿、验证实施底稿、启动网页录入台、处理图片/语音/PDF/微信聊天记录收集材料、对接 KDocs 云表格。
- Sections: Auto Work Papers, 用途说明, Skill 路径, 前置条件, 使用方法, 金山云文档写入, 资源说明, 注意事项

### autoglm-browser-agent

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/autoglm-browser-agent`
- Description: You are a professional web browser automation agent with advanced AI capabilities.
- Sections: Browser Automation Agent (Subagent Version), Setup Check, macOS 解除安全限制（首次需要，已执行过则自动跳过）, Tool Usage, Available tools, browser_subagent parameters, Session Pool(任务状态 & 历史会话), 信任模式(auto_approve)

### autoglm-websearch

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/autoglm-websearch`
- Description: 调用 AutoGLM Web Search API 进行网络搜索。
- Sections: AutoGLM WebSearch Skill, Token 获取, Search API, 执行脚本, 返回结果处理, 响应结构, 输出要求

### browser-automation

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/browser-automation`
- Description: automate browser-based workflows using Playwright MCP as the default local browser automation server, with optional browser-use for higher-level multi-step web tasks. Use for lawful web navigation, form filling, extraction, screenshots, QA, and repetitive browser operations.
- Sections: Browser Automation

### feishu-chat-history

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-chat-history`
- Description: Fetch message history from a Feishu group chat and summarize or present it to the user.
- Sections: Feishu Chat History, When to Use, How to Fetch Messages, Identifying the chat_id, Presenting Results, Pagination

### feishu-cron-reminder

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-cron-reminder`
- Description: 通过 OpenClaw cron 创建定时任务，稳定投递提醒到飞书会话。
- Sections: Feishu Cron Reminder, ⚠️ 创建前必须确认（重要规则）, 关键约束, 可靠方案, 参数说明, system-event 指令模板, 拼写 openclaw CLI, 管理任务

### feishu-doc

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-doc-1.2.7`
- Description: Fetch content from Feishu (Lark) Wiki, Docs, Sheets, and Bitable. Automatically resolves Wiki URLs to real entities and converts content to Markdown.
- Sections: Feishu Doc Skill, Prerequisites, Capabilities, Long Document Handling (Unlimited Length), Usage, Read, Create, Write (Overwrite)

### feishu-drive

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-drive-1.0.0`
- Description: 飞书云空间文件管理 Skill。上传/下载/移动/搜索文件、创建文件夹、获取元数据等。当需要管理飞书云空间中的文件和文件夹时使用此 Skill。
- Sections: 🚀 快速启动：三步打通云空间 (必读), 飞书云空间文件管理, 一、API 基础信息, 二、文件夹操作, 1. 创建文件夹, 三、文件上传, 2. 上传文件（小文件一次性上传）, 3. 分片上传（大文件）

### feishu-perm

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-perm`
- Description: Single tool `feishu_perm` for managing file/document permissions.
- Sections: Feishu Permission Tool, Actions, List Collaborators, Add Collaborator, Remove Collaborator, Token Types, Member Types, Permission Levels

### feishu-screenshot

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-screenshot`
- Description: Capture macOS screenshots and send to Feishu conversations.
- Sections: Feishu Screenshot, Quick Start, 1. Capture screenshot to temp directory, 2. Send to Feishu, Use message tool with media parameter, Sending Images to Feishu, Important Notes, Full Example

### feishu-send-file

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/feishu-send-file`
- Description: Send files to Feishu chats via REST API (bypasses the built-in message tool limitation for file messages).
- Sections: Feishu Send File, Steps, 1. Get tenant_access_token, 2. Upload the file, 3. Send file message to chat, Notes, References

### frontend-design

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/frontend-design-3-0.1.0`
- Description: Create distinctive, production-grade frontend interfaces with high design quality. Use this skill when building web components, pages, or applications. Generates creative, polished code that avoids generic AI aesthetics.
- Sections: Frontend Design, Design Thinking, Frontend Aesthetics Guidelines, Typography, Color & Theme, Motion, Spatial Composition, Backgrounds & Visual Details

### kdocs

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/kdocs`
- Description: 操作金山文档（WPS 云文档 / Kdocs / 365.kdocs.cn / www.kdocs.cn）云文档的官方 Skill。核心能力覆盖云端新建、读取、编辑、搜索、分享、整理在线文档（智能文档、Word、Excel、PDF、PPT、演示文稿、智能表格、多维表格）及个人知识库。当用户的任务涉及云文档操作时使用，包括但不限于：写周报/日报/工作汇报、处理合同/发票、创建报名表/登记表、网页剪藏、接龙转表格、信息收集、文档总结与内容生成、改写仿写、翻译、AI PPT生成、PDF拆分导出、标签分类归档、收藏管理、碎片笔记整理、表格美化、回收站还原、知识库管理。
- Sections: 金山文档 CLI Skill 使用指南, 严格规则, 禁止（NEVER）, 必须（MUST）, 保持最新版本, 工具安装与认证, 调用格式, 参数传递

### ui-ux-pro-max

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/ui-ux-pro-max`
- Description: UI/UX design intelligence. 50 styles, 21 palettes, 50 font pairings, 20 charts, 8 stacks (React, Next.js, Vue, Svelte, SwiftUI, React Native, Flutter, Tailwind). Actions: plan, build, create, design, implement, review, fix, improve, optimize, enhance, refactor, check UI/UX code. Projects: website, landing page, dashboard, admin panel, e-commerce, SaaS, portfolio, blog, mobile app, .html, .tsx, .vue, .svelte. Elements: button, modal, navbar, sidebar, card, table, form, chart. Styles: glassmorphism, claymorphism, minimalism, brutalism, neumorphism, bento grid, dark mode, responsive, skeuomorphism, flat design. Topics: color palette, accessibility, animation, layout, typography, font pairing, spacing, hover, shadow, gradient.
- Sections: UI/UX Pro Max - Design Intelligence, Prerequisites, How to Use This Skill, Step 1: Analyze User Requirements, Step 2: Search Relevant Domains, Step 3: Stack Guidelines (Default: html-tailwind), Search Reference, Available Domains

### wps-cloud-docs

- Category: `browser-web`
- Path: `/Users/mac/agent-hub/skills/wps-cloud-docs`
- Description: Read, write, inspect, and monitor Kingsoft WPS/KDocs shared cloud documents through official online APIs or discovered online skill/API integrations. Use when the user provides a kdocs.cn/wps.cn document link, asks to connect 金山文档/WPS 云文档, update shared docs, append rows, test API write access, or build WPS document automation. Do not use local browser editing, local WPS plugins, or manual UI automation as an implementation path.
- Sections: WPS Cloud Docs, Workflow, Scripts, Safety Rules, References

### brainstorming

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/brainstorming-0.1.0`
- Description: You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation.
- Sections: Brainstorming Ideas Into Designs, Overview, The Process, After the Design, Key Principles

### find-skills

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/find-skills`
- Description: Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express interest in extending capabilities. This skill should be used when the user is looking for functionality that might exist as an installable skill.
- Sections: Find Skills, When to Use This Skill, What is the Skills CLI?, How to Help Users Find Skills, Step 1: Understand What They Need, Step 2: Check the Leaderboard First, Step 3: Search for Skills, Step 4: Verify Quality Before Recommending

### medical-requirements-suite

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/medical-requirements-suite`
- Description: 医疗需求工程一体化分析专家，整合需求采集、分析、决策、生成全流程。支持多模态输入，自动进行合理性判定、合规性检查、功能差距分析，并生成符合GB/T 8567-2020标准的标准化输出文档。业务流程图、界面原型、系统架构图由Trae在每次收到新需求时动态生成，脚本负责基础分析和文档组装。
- Sections: Medical Requirements Suite, 核心能力, 使用场景, 触发条件, 自动执行模式, 生成策略, Trae生成内容（每次收到新需求时动态生成）, 脚本生成内容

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

### requirement-coverage-analyzer

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/requirement-coverage-analyzer`
- Description: 需求覆盖率分析技能 - 根据 TFS 需求 ID，分析关联代码的实现情况、业务逻辑匹配度和质量风险，支持快速模式和深度模式，自动生成分析报告并上传到TFS。
- Sections: Requirement Coverage Analyzer, 🎯 使用时机, 📋 分析流程, 输入参数, 自动执行步骤, 步骤7: LLM 语义匹配分析, 输出结果, 🔧 首次配置

### std-req-eval

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/std-req-eval`
- Description: 客户需求合理性评估技能（依据《需求管理办法V1.1》），支持单个或多个需求号批量评估（英文逗号分隔）。通过TFS获取客户需求，根据产品名称字段匹配功能清单，采用五维评估框架（需求合理性、需求必要性、现有功能兼容性、新功能完整性、业务相关性）进行5分制量化评估。深度分析需求本质（真实需求/伪需求/设计漏洞），追溯客户需求源头，评估开发必要性和替代方案，支持跨条线需求识别、需求分级（S/A/B/C）、需求状态跟踪、S级快速通道。触发词：需求评估、需求合理性、原始需求评估、S级需求、合规红线、需求分级、跨条线评估、需求本质、伪需求识别。
- Sections: 客户需求合理性评估, 概述, 审慎评估（可选）, 五维评估框架, 工作流程, 0. 需求复杂度预判（含人机交互）, 1. AI 初步分析推荐, 2. 使用 AskUserQuestion 让产品经理确认

### tfs-artifact-downloader

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/tfs-artifact-downloader`
- Description: TFS 制品包下载工具 - 从 TFS 链接页签 Hyperlink 中提取 FTP 制品路径并下载制品包。支持自动集合查找、下载相关需求制品包、主需求无FTP时自动检查相关需求。文件夹命名包含发布时间和相关需求标识。
- Sections: TFS 制品包下载工具, 主要功能, FTP 路径来源, 相关需求识别, 文件夹命名规则, 配置, 使用示例, 执行流程

### tfs-pr-skill

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/tfs-pr-skill`
- Description: 集成 TFS MCP 工具，提供 Pull Request 自动创建和智能代码评审功能。
- Sections: TFS Pull Request 自动化, 依赖要求, 功能概述, 一、创建 Pull Request（含自动评审）, 步骤 1: 识别代码仓库和分支信息, 获取当前分支名称, 获取远程仓库 URL（用于识别 TFS 项目）, 获取最近的提交信息（用于生成 PR 标题）

### tfs-quality-workitem-validator

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/tfs-quality-workitem-validator`
- Description: TFS软质支持单重复项、补单和描述清晰度检查。触发关键词：软质质检预览、软质质检执行
- Sections: 软质支持单自动质检, 触发条件, 功能概述, 质检规则, 补单规则支持格式, 正则说明, 排除关键词, 规则执行顺序

### tfs2018-integration

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/tfs2018-integration`
- Description: 本技能提供 TFS 2018 集成，支持工作项管理和代码提交检查。
- Sections: TFS 2018 Integration, 🎯 触发条件, 🔧 集合管理（必读）, 默认集合选择规则, 集合管理命令, 查看所有集合, 设置默认集合（用户选择后执行）, 查看当前默认集合

### tfswps-query-person

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/tfswps-query-person`
- Description: 查询当前日期、指定日期、本周或本月各业务条线最新负责人信息时使用。优先读取金山文档/WPS 云文档/腾讯文档值班表，支持下钻嵌套文档链接、解析不同表格结构和多种日期格式，输出产品负责人、开发负责人、测试负责人；当共享文档缺失或不可读时，按本周、本月、近三个月逐步扩大范围查询 TFS 需求系统补齐负责人。
- Sections: Tfswps Query Person, Goal, Local KDocs Bridge, Local TFS MCP Bridge, Source Priority, Workflow, Table Interpretation Rules, TFS Fallback

### win-design

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/win-design-vue`
- Description: WinDesign (Vue 2) component library usage guide, covering win-design 2.x series, including basic components, forms, tables, theme customization, and best practices. Make sure to use this skill whenever the user mentions w-button, w-form, w-table, w-dialog, or any WinDesign component, even if they don't explicitly say "WinDesign".
- Sections: WinDesign, S - Scope, Default assumptions (when not explicitly specified), Scope rules (must follow), Complex triggers (must open corresponding `Reference`), P - Process, 1) Identify component hierarchy, 2) Clarify context before making suggestions

### win-design-next-vue

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/win-design-next-vue`
- Description: WinDesign Next Vue 3 component library usage guide for medical/healthcare applications. Covers component installation, basic components, forms, tables, theme customization, dark mode, and best practices. Use whenever working with WinDesign Next components (w- prefix), theming, dark mode, or any Vue 3 project using win-design-next package from internal registry.
- Sections: WinDesign Next, S - Scope, Default assumptions (when not explicitly specified), Scope rules (must follow), Complex triggers (must open corresponding `Reference`), C - Context, 1) When to use WinDesign Next, P - Process

### win-find-skills

- Category: `business-domain`
- Path: `/Users/mac/agent-hub/skills/win-find-skills`
- Description: 从公司 TFS 仓库查找并安装 WinAi 技能到本地开发环境
- Sections: WinAi Skills 安装工具, 使用时机, 执行流程, 用户提供技能名称/关键词时, 用户无参数时（交互模式）, 列出可上传技能, 列出可上传技能 - 正确示例（多个技能）, AI 执行

### architecture-designer

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/architecture-designer-0.1.0`
- Description: Use when designing new system architecture, reviewing existing designs, or making architectural decisions. Invoke for system design, architecture review, design patterns, ADRs, scalability planning.
- Sections: Architecture Designer, Role Definition, When to Use This Skill, Core Workflow, Reference Guide, Constraints, MUST DO, MUST NOT DO

### automation-workflows

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/automation-workflows-0.1.0`
- Description: Design and implement automation workflows to save time and scale operations as a solopreneur. Use when identifying repetitive tasks to automate, building workflows across tools, setting up triggers and actions, or optimizing existing automations. Covers automation opportunity identification, workflow design, tool selection (Zapier, Make, n8n), testing, and maintenance. Trigger on "automate", "automation", "workflow automation", "save time", "reduce manual work", "automate my business", "no-code automation".
- Sections: Automation Workflows, Overview, Step 1: Identify What to Automate, Step 2: Choose Your Automation Tool, Step 3: Design Your Workflow, Step 4: Build and Test Your Workflow, Step 5: Monitor and Maintain Automations, Step 6: Advanced Automation Ideas

### backend-dev

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/backend-dev`
- Description: 此 Skill 为后端工程师提供标准化的 Java/Spring Boot/AKSO 开发流程，确保：
- Sections: Java 后端开发 Skill (backend-dev), 概述, 执行模式说明, 核心流程, 执行步骤, Step 0: 需求获取, 情况A: TFS 工作项（推荐）, 情况B: PRD 文档

### backtest-expert

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/backtest-expert-0.1.0`
- Description: Expert guidance for systematic backtesting of trading strategies. Use when developing, testing, stress-testing, or validating quantitative trading strategies. Covers "beating ideas to death" methodology, parameter robustness testing, slippage modeling, bias prevention, and interpreting backtest results. Applicable when user asks about backtesting, strategy validation, robustness testing, avoiding overfitting, or systematic trading development.
- Sections: Backtest Expert, Core Philosophy, When to Use This Skill, Backtesting Workflow, 1. State the Hypothesis, 2. Codify Rules with Zero Discretion, 3. Run Initial Backtest, 4. Stress Test the Strategy

### blog-writer

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/blog-writer-0.1.0`
- Description: This skill should be used when writing blog posts, articles, or long-form content in the writer's distinctive writing style. It produces authentic, opinionated content that matches the writer's voice—direct, conversational, and grounded in personal experience. The skill handles the complete workflow from research review through Notion publication. Use this skill for drafting blog posts, thought leadership pieces, or any writing meant to reflect the writer's perspective on AI, productivity, sales, marketing, or technology topics.
- Sections: Blog Writer, Overview, When to Use This Skill, Core Responsibilities, Workflow, Phase 1: Gather Information, Phase 2: Draft the Content, Phase 3: Review and Iterate

### Code

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/code-1.0.4`
- Description: Coding workflow with planning, implementation, verification, and testing for clean software development.
- Sections: When to Use, Architecture, Quick Reference, Scope, Core Rules, 1. Check Memory First, 2. User Controls Execution, 3. Plan Before Code

### code-review

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/code-review`
- Description: 代码审查 - 支持首次审核(全量)和增量审核(变更)两种模式
- Sections: Skill名称：code-review, 功能描述, 输入要求, 扫描流程, 标准模式（output_mode=standard）, 流式文件输出模式（output_mode=stream_files）, 获取当前批次的文件, 扫描当前批次

### debug-pro-1.0.0

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/debug-pro-1.0.0`
- Description: Systematic debugging methodology and language-specific debugging commands.
- Sections: debug-pro, The 7-Step Debugging Protocol, Language-Specific Debugging, JavaScript / TypeScript, Node.js debugger, Chrome DevTools: chrome://inspect, Console debugging, Memory leaks

### draft-query

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/draft-query`
- Description: Query draft issue sheets from the draft management system. Use when user requests to (1) query or view draft sheets, (2) get draft data or list, (3) search drafts. MUST authenticate via pmis-auth skill first. Hospital selection is persisted per user. Automatically fetches ALL drafts via pagination. Backend enforces rate limiting (IP + userCode dimension, 30 requests/60s).
- Sections: Draft Query, Configuration, Prerequisites, Query Flow, Output Format, Hospital List Display (医院列表展示), Draft List Display (底稿列表展示), Excel Export

### executing-plans

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/executing-plans-0.1.0`
- Description: Use when you have a written implementation plan to execute in a separate session with review checkpoints
- Sections: Executing Plans, Overview, The Process, Step 1: Load and Review Plan, Step 2: Execute Batch, Step 3: Report, Step 4: Continue, Step 5: Complete Development

### frontend-dev

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/frontend-dev`
- Description: Vue 3 + Spark 框架前端开发 Skill。触发场景：用户说'实现前端功能'、'开发页面'、'写组件'、Vue/前端/页面/组件相关需求、Vue2 迁移 Vue3、前端代码重构。强制在所有 Vue 3 前端开发任务中使用此 Skill。
- Sections: Vue 3 + Spark 前端开发 Skill, 执行模式说明, 核心流程, Step 0: 需求获取, 情况A: TFS 工作项（推荐）, 情况B: PRD 文档, 读取文档, 复制到标准位置

### git-clone

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/git-clone`
- Description: Git 仓库克隆与管理工具 - 支持 TFS 服务器的仓库拉取、更新、列表和清理操作
- Sections: Git 仓库管理工具, 使用时机, 配置, 配置优先级（从高到低）, 环境变量（推荐）, 设置 TFS 认证凭据（推荐用于 CI/CD 环境）, 可选：自定义仓库存储目录, 全局配置文件（推荐）

### git-commit

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/git-commit`
- Description: 智能生成 Git 提交信息 - 分析变更内容并生成符合 Conventional Commits 规范的提交信息
- Sections: Git Commit Skill, 功能描述, ⚠️ 执行流程（必读）, 支持的提交信息规范, Conventional Commits 类型, 可选的作用域 (scope), 工作流程, 步骤 1: 获取变更信息

### git-essentials

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/git-essentials-1.0.0`
- Description: Essential Git commands and workflows for version control, branching, and collaboration.
- Sections: Git Essentials, Initial Setup, Configure user, Initialize repository, Clone repository, Basic Workflow, Staging and committing, Check status

### git-merge

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/git-merge`
- Description: 自动化 Git 分支同步与合并工作流，确保代码同步过程安全、可追溯。
- Sections: Git Merge Skill, ⚠️ 核心原则, Step 0: 检测项目结构, Step 1: 检查工作区状态, Step 2: 提交代码, Step 3: 确定分支信息, Step 4: 获取远端更新, Step 5: 更新主分支

### mdm-code-gen

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/mdm-code-gen`
- Description: 卫宁健康 MDM 系统 Java 后端代码生成 Skill。
- Sections: MDM 代码生成 Skill, ⛔ 禁止事项（22条，违反将导致代码不合格）, 1. 严格按需求范围生成, 2. 分层职责（Service 层禁止 SQL/HQL、内存过滤、冗余分支）, 3. RpcService 与 Endpoint 同步, 4. 代码整洁, 5. 导入规范, 6. Javadoc 注释（Service/Repository 接口必须有）

### opencode-controller

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/opencode-controller-1.0.0`
- Description: Control and operate Opencode via slash commands. Use this skill to manage sessions, select models, switch agents (plan/build), and coordinate coding through Opencode.
- Sections: Opencode Controller, Core rule, Pre-flight, Session management, Agent (mode) control, Model selection, Plan agent behavior, Build agent behavior

### rdf-dev

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/rdf-dev`
- Description: 此 Skill 为前端工程师提供标准化的快开框架（RDF）开发流程，确保：
- Sections: 快开框架（RDF）开发 Skill, 概述, 执行模式说明, 核心流程, 执行步骤, Step 0: 需求获取, 情况A: TFS 工作项（推荐）, 情况B: 设计图/截图

### security-auditor

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/security-auditor-1.0.0`
- Description: Use when reviewing code for security vulnerabilities, implementing authentication flows, auditing OWASP Top 10, configuring CORS/CSP headers, handling secrets, input validation, SQL injection prevention, XSS protection, or any security-related code review.
- Sections: Security Auditor, Role Definition, Audit Process, Core Principles, OWASP Top 10 Checklist, 1. Broken Access Control (A01:2021), 2. Cryptographic Failures (A02:2021), 3. Injection (A03:2021)

### skill-vetter

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/skill-vetter-1.0.0`
- Description: Security-first skill vetting for AI agents. Use before installing any skill from ClawdHub, GitHub, or other sources. Checks for red flags, permission scope, and suspicious patterns.
- Sections: Skill Vetter 🔒, When to Use, Vetting Protocol, Step 1: Source Check, Step 2: Code Review (MANDATORY), Step 3: Permission Scope, Step 4: Risk Classification, Output Format

### std-bug-fixer

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/std-bug-fixer`
- Description: Bug修复分析技能（增强版）- 从TFS获取Bug列表并进行分析，提供代码定位、修复建议和工作量估算。支持AI自动修复功能，完整的Git工作流（分支、提交、推送）。
- Sections: Bug Fixer - Bug修复分析技能（增强版）, 🎯 功能概述, 核心功能, 🔧 使用方式, 方式1: 从TFS查询列表URL获取Bug（基础模式）, 方式2: 分析单个Bug, Bug分析报告, 基本信息

### std-code-merge

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/std-code-merge`
- Description: TFS代码合并技能 - 帮助研发人员解决代码合并问题，支持需求代码查询、分支选择、智能合并和冲突处理。
- Sections: Std Code Merge - TFS 代码合并, 依赖, 工作流程：TFS 任务合并到新分支, 在项目目录中执行（需要在 Git 仓库内）, 示例, 从 tfs2018-integration 目录返回本技能目录, ✅ 使用步骤 1 中获取的父级工作项ID, 成功经验

### supabase-postgres-best-practices

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/supabase-postgres-best-practices`
- Description: Postgres performance optimization and best practices from Supabase. Use this skill when writing, reviewing, or optimizing Postgres queries, schema designs, or database configurations.
- Sections: Supabase Postgres Best Practices, When to Apply, Rule Categories by Priority, How to Use, References

### ui-ux-pro-max

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/ui-ux-pro-max-0.1.0`
- Description: UI/UX design intelligence and implementation guidance for building polished interfaces. Use when the user asks for UI design, UX flows, information architecture, visual style direction, design systems/tokens, component specs, copy/microcopy, accessibility, or to generate/critique/refine frontend UI (HTML/CSS/JS, React, Next.js, Vue, Svelte, Tailwind). Includes workflows for (1) generating new UI layouts and styling, (2) improving existing UI/UX, (3) producing design-system tokens and component guidelines, and (4) turning UX recommendations into concrete code changes.
- Sections: 1) Triage, 2) Produce Deliverables (pick what fits), 3) Use Bundled Assets, 4) Optional Script (Design System Generator), Output Standards

### win-code-scanner

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/win-code-scanner`
- Description: 代码扫描与评审技能，支持前端(Vue/JS/TS)和后端(Java/SQL/YAML)项目的智能代码审查。扫描规则覆盖：前端12条（性能1条、框架2条、工程3条、安全2条、语法4条）、
- Sections: Code Scanner - 代码扫描技能, 外部调用模式, 参数格式, 执行流程, 输出格式, 代码扫描报告, 扫描统计, 问题列表

### writing-plans

- Category: `coding-dev`
- Path: `/Users/mac/agent-hub/skills/writing-plans-0.1.0`
- Description: Use when you have a spec or requirements for a multi-step task, before touching code
- Sections: Writing Plans, Overview, Bite-Sized Task Granularity, Plan Document Header, [Feature Name] Implementation Plan, Task Structure, Task N: [Component Name], Remember

### copywriting

- Category: `content-writing`
- Path: `/Users/mac/agent-hub/skills/copywriting-0.1.0`
- Description: Write persuasive copy for landing pages, emails, ads, sales pages, and marketing materials. Use when you need to write headlines, CTAs, product descriptions, ad copy, email sequences, or any text meant to drive action. Covers copywriting formulas (AIDA, PAS, FAB), headline writing, emotional triggers, objection handling in copy, and A/B testing. Trigger on "write copy", "copywriting", "landing page copy", "headline", "write a sales page", "ad copy", "email copy", "persuasive writing", "how to write [marketing text]".
- Sections: Copywriting, Overview, Step 1: Understand the Core Job of Copy, Step 2: The Anatomy of Persuasive Copy, Framework 1: AIDA (Attention, Interest, Desire, Action), Framework 2: PAS (Problem, Agitate, Solution), Framework 3: FAB (Features, Advantages, Benefits), Step 3: Write Headlines That Hook

### seo-content-writer

- Category: `content-writing`
- Path: `/Users/mac/agent-hub/skills/seo-content-writer-2.0.0`
- Description: Use when the user asks to "write SEO content", "create a blog post", "write an article", "content writing", "draft optimized content", "write me an article", "create a blog post about", "help me write SEO content", or "draft content for". Creates high-quality, SEO-optimized content that ranks in search engines. Applies on-page SEO best practices, keyword optimization, and content structure for maximum visibility and engagement. For AI citation optimization, see geo-content-optimizer. For updating existing content, see content-refresher.
- Sections: SEO Content Writer, When to Use This Skill, What This Skill Does, How to Use, Basic Content Creation, With Specific Requirements, Content Briefs, Data Sources

### Social Media Scheduler

- Category: `content-writing`
- Path: `/Users/mac/agent-hub/skills/social-media-scheduler-1.0.0`
- Description: Plan, draft, and organize social media content across platforms. Create content calendars, write platform-optimized posts, and maintain consistent posting schedules.
- Sections: Social Media Scheduler, Core Capabilities, 1. Content Calendar, 2. Platform-Optimized Drafting, 3. Content Pillars, 4. Repurposing Map, 5. Hashtag Strategy, Output Format

### social-content

- Category: `content-writing`
- Path: `/Users/mac/agent-hub/skills/social-content-generator-0.1.0`
- Description: When the user wants help creating, scheduling, or optimizing social media content for LinkedIn, Twitter/X, Instagram, TikTok, Facebook, or other platforms. Also use when the user mentions 'LinkedIn post,' 'Twitter thread,' 'social media,' 'content calendar,' 'social scheduling,' 'engagement,' or 'viral content.' This skill covers content creation, repurposing, and platform-specific strategies.
- Sections: Social Content, Before Creating Content, 1. Goals, 2. Audience, 3. Brand Voice, 4. Resources, Platform Strategy Guide, LinkedIn

### 5xhis-chat-sql

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/5xhis-chat-SQL`
- Description: 根据 references 文件夹下的数据字典、业务说明和 sql 文件夹下的 SQL Server 示例，分析 5xHIS/卫宁后台表结构、字段含义、视图来源和表关联逻辑，再按中文业务需求生成 SQL Server/T-SQL 查询或存储过程；可按配置连接 SQL Server 校验脚本。
- Sections: 5xHIS Chat SQL, 目标, 工作流, SQL Server 校验, 资料导航, 输出要求, 禁忌

### 5xhis-proc-report

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/5xhis-proc-report`
- Description: 生成高精度的 5XHIS 报表存储过程（门诊+住院），优先读取 report/ 下样例 SQL，复用其统计口径、查询逻辑和临时表性能写法，再结合规则与表结构完成任务。适用于门诊/住院结算、国家医保明细、处方/费用明细、挂号/人次、科室/医生维度等报表。默认使用 VW_* 视图路线，仅在日报表、明细查询、原始数据导出或用户明确要求时使用物理表。
- Sections: HIS SP Report, 核心优先级, 目标, 启动前必须读取的文件, report 样例优先分析流程, 需求归一化, 存储过程固定壳, 路由选择规则

### a-stock-analysis

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/a-stock-analysis-1.0.0`
- Description: A股实时行情与分时量能分析。获取沪深股票实时价格、涨跌、成交量，分析分时量能分布（早盘/尾盘放量）、主力动向（抢筹/出货信号）、涨停封单。支持持仓管理和盈亏分析。Use when: (1) 查询A股实时行情, (2) 分析主力资金动向, (3) 查看分时成交量分布, (4) 管理股票持仓, (5) 分析持仓盈亏。
- Sections: A股实时行情与分时量能分析, 快速开始, 实时行情, 单只股票, 多只股票, 含分时量能分析, JSON输出, 持仓管理

### autoglm-deepresearch

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/autoglm-deepresearch`
- Description: 对用户课题进行少量搜索 + 有限深读，先展示中间结果，再生成结构化调研报告。
- Sections: AutoGLM DeepResearch Skill, 依赖 API, 1. Web Search — 搜索网页, 2. Open Link — 打开页面获取详细内容, 执行脚本, 搜索, 打开页面, 深度研究流程

### clawdefender

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/clawdefender-1`
- Description: Security scanner and input sanitizer for AI agents. Detects prompt injection, command injection, SSRF, credential exfiltration, and path traversal attacks. Use when (1) installing new skills from ClawHub, (2) processing external input like emails, calendar events, Trello cards, or API responses, (3) validating URLs before fetching, (4) running security audits on your workspace. Protects agents from malicious content in untrusted data sources.
- Sections: ClawDefender, Installation, Quick Start, Audit all installed skills, Sanitize external input before processing, Validate a URL before fetching, Check text for prompt injection, Commands

### content-strategy

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/content-strategy-0.1.0`
- Description: Build and execute a content marketing strategy for a solopreneur business. Use when planning what content to create, deciding on content formats and channels, building a content calendar, measuring content performance, or systematizing content production. Covers audience research for content, content pillars, distribution strategy, repurposing workflows, and metrics. Trigger on "content strategy", "content marketing", "what content should I create", "content plan", "content calendar", "content ideas", "content distribution", "grow through content".
- Sections: Content Strategy, Overview, Step 1: Define Your Content Goals, Step 2: Research Your Audience's Content Needs, Step 3: Build Content Pillars, Step 4: Choose Your Content Formats and Channels, Step 5: Build a Content Calendar, Step 6: Distribution and Amplification

### incident-report-generator

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/Incident Report Generator`
- Description: 生成正式的 PDF 重大事件汇报（标题蓝字加粗，正文黑字）。当用户输入 '应急处置' 或想要创建事故报告时调用。
- Sections: 重大事件汇报生成器 (Incident Report Generator), 功能特性, 使用说明

### incident-report-generator

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/incident-report-generator`
- Description: 生成正式的 PDF 重大事件汇报（蓝色字体）。当用户输入 '应急处置' 或想要创建第一份事故报告时调用。
- Sections: 重大事件汇报生成器 (Incident Report Generator), 功能特性, 使用说明

### interface_risk_analysis

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/interface_risk_analysis`
- Description: 医疗信息化项目接口清单风险识别与分析
- Sections: 接口项目风险分析Skill, 适用场景, 文件夹结构, 工作流程, 1. 准备数据, 2. AI读取并分析Excel, 步骤2.1: 读取Excel文件, 步骤2.2: AI智能识别风险

### Market Research

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/market-research-1.0.0`
- Description: Size markets, analyze competitors, and validate opportunities with practical frameworks and free data sources.
- Sections: Core Framework, Market Sizing, Competitor Analysis, Customer Validation, Common Traps, Boundaries

### medical-project-daily-report-generator

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/medical-daily-report`
- Description: 生成医疗软件上线项目日报，分析Excel表格数据并输出Word格式报告。当用户需要基于Excel工作底稿生成医疗软件项目日报时调用。
- Sections: 医疗软件上线项目日报生成器, 功能描述, 使用方法, 核心功能, 报告内容, 技术要求, 示例

### medical-project-daily-report-generator

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/medical-project-daily-report-generator`
- Description: 生成医疗软件上线项目日报，分析Excel表格数据并输出Word格式报告。当用户需要基于Excel工作底稿生成医疗软件项目日报时调用。
- Sections: 医疗软件上线项目日报生成器, 功能描述, 使用方法, 核心功能, 报告内容, 技术要求, 示例

### medical-record-audit

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/medical-record-audit`
- Description: 病历模板规范核查工具。从待核查模板文件夹中提取多种病历模板的数据元素，根据省市规范病历解读.xlsx中的要求进行验证，生成Excel格式的合规性核查报告。适用于用户提及病历核查、模板验证或中国医疗文档合规性检查时。
- Sections: 病历模板规范核查, 工作流程, Excel参考文件结构, 数据元素识别, 运行核查, 报告格式, 依赖包, 技术特点

### requirement-analysis

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/requirement-analysis`
- Description: 最终报告，包含配置清单、需求清单及管理建议
- Sections: 需求分析业务流程, 概述, 触发条件, 工作流程, 主流程, 详细流程, 核心能力, 1. 需求提取与过滤

### research-paper-writer

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/research-paper-writer-0.1.0`
- Description: Creates formal academic research papers following IEEE/ACM formatting standards with proper structure, citations, and scholarly writing style. Use when the user asks to write a research paper, academic paper, or conference paper on any topic.
- Sections: Research Paper Writer, Overview, Workflow, 1. Understanding the Research Topic, 2. Paper Structure, 3. Academic Writing Style, 4. Formatting Guidelines, 5. Citations and References

### SEO (Site Audit + Content Writer + Competitor Analysis)

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/seo-1.0.3`
- Description: SEO specialist agent with site audits, content writing, keyword research, technical fixes, link building, and ranking strategies.
- Sections: Setup, When to Use, Architecture, Quick Reference, Core Rules, 1. Audit Before Action, 2. Search Intent First, 3. Content That Ranks

### std-req-analysis

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/std-req-analysis`
- Description: 产品经理专家，精通产品规划、需求分析、功能设计、文档输出和原型设计，内置开发最佳实践。集成 TFS 2018 工作项管理能力，支持通过 TFS 工作项 ID 自动获取需求。当用户提到"产品经理"、"需求分析"、"需求评估"、"功能需求"、"PRD"、"原型设计"、"客户需求"、"TFS 工作项"、"工作项 ID"、"需求号"等关键词时触发。
- Sections: 产品经理专家, 概述, 六阶段工作流, 参考文档, 阶段1评估标准（五维评估框架）, 前置依赖检查（重要）, 检查清单, 1. TFS 配置检查

### std-req-conscheck

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/std-req-conscheck`
- Description: 需求一致性评估技能，对比原始需求与需求分析结果。通过TFS获取原始需求（System.Description）和需求分析内容（Winning.Demand.Analysis），使用混合模式检查一致性，支持跨条线一致性检查、需求分级验证和跨条线需求关联评估（自动识别并获取相关需求号，对比评估一致性）。触发词：一致性评估、需求对比、一致性检查、需求分析对比。
- Sections: 需求一致性评估, 概述, 工作流程, 当前工作目录说明, 1. 输入解析, 2. TFS 数据获取, 3. 跨条线需求号识别, 5. 加载参考文档

### winning-standard-report-matching

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/winning-standard-report-matching`
- Description: 报表指标维度分析专家，分析报表调研内容并提取指标维度，验证指标与维度的支持关系
- Sections: WinNing 标准报表匹配分析器, 核心能力, 数据库连接配置, 工作流程, 第一步：理解报表内容, 第二步：连接数据库获取指标维度数据, 获取所有指标列表, 获取所有维度列表

### wn_Data Verification

- Category: `data-analysis`
- Path: `/Users/mac/agent-hub/skills/wn_Data Verification`
- Description: 本工具用于连接数据库（支持ORACLE和SQL SERVER），根据本地Excel文件中的数据质量规则执行核查，并生成WORD格式的核查报告。
- Sections: 数据质量核查工具使用说明, 功能介绍, 依赖安装, 必要的依赖库, 安装命令, 注意事项, 使用步骤, 示例

### akso-framework-guide

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/akso-framework-guide`
- Description: AKSO Framework Usage Guide - 工程约定与最佳实践指南
- Sections: akso-framework-guide, CLI Commands, Add user content, Search documentation, Download Context7 docs, Update Context7 docs, List all Context7 projects, Remove Context7 project

### aminer-data-search

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/aminer-open-academic-1.0.5`
- Description: AMiner 是全球领先的学术数据平台，提供学者、论文、机构、期刊、专利等全维度学术数据。
- Sections: AMiner 开放平台学术数据查询, 第一步：获取 Token, 快速使用（Python 脚本）, 学者全景分析, 论文深度挖掘（含引用链）, 机构研究力分析, 期刊论文监控（指定年份）, 学术智能问答（自然语言提问）

### autoglm-generate-image

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/autoglm-generate-image`
- Description: 根据用户输入的文字描述，调用 AutoGLM 文生图 API 生成图片并返回图片链接。
- Sections: AutoGLM Generate Image Skill, API, 执行脚本, 返回结果处理, 响应结构, 输出要求

### autoglm-open-link

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/autoglm-open-link`
- Description: 根据用户提供的网页 URL，调用 AutoGLM Open Link API 获取页面详细正文内容，适合后续做摘要、信息抽取或深度分析。
- Sections: Autoglm Open Link, Overview, API, 执行脚本, 返回结果处理, 响应结构, 输出要求

### autoglm-search-image

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/autoglm-search-image`
- Description: 根据用户输入的关键词，调用 AutoGLM 搜图 API 返回相关图片列表。
- Sections: AutoGLM Search Image Skill, API, 执行脚本, 返回结果处理, 响应结构, 输出要求

### contract-analyzer

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/contract-analyzer`
- Description: 基于公司标准合同和红线条款清单对客户合同进行精细化分析，包括红线条款核查、风险分析和回款风险管控。Invoke when user needs to analyze a client contract against company standards and redline clauses.
- Sections: 企业合同分析专家, 技能概述, 核心功能, 一、红线条款比对核查, 一、红线条款比对核查, 1.1 红线条款存在情况, 1.2 存在的红线条款详情, 二、客户合同风险分析及应对

### customer-complaint-response

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/customer-complaint-response`
- Description: 客户投诉函件快速回函工具，用于自动生成专业的客户投诉回复函件并保存为 TXT、MD 和 PDF 格式。适用于处理各类客户投诉，包括产品质量、服务态度、物流配送、系统升级数据漏传等问题的回函生成。
- Sections: 客户投诉回函技能, 概述, 工作流程, 1. 收集投诉信息, 2. 分析投诉类型, 3. 生成回函, 4. 导出为多格式, 脚本工具

### ddl-std

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/ddl-std`
- Description: 数据库设计规范标准化技能，提供命名规则、字段类型、预置字段、索引约束等标准化检查和自动校验。
- Sections: ddl-std, 技能概述, 触发关键词, 核心规范, 1. 表与字段命名规则, 1.1 表级规则, 1.2 主键与标识字段, 1.3 枚举/状态/标志字段

### FFmpeg Video Editor

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/ffmpeg-video-editor-1.0.0`
- Description: Generate FFmpeg commands from natural language video editing requests - cut, trim, convert, compress, change aspect ratio, extract audio, and more.
- Sections: FFmpeg Video Editor, How to Generate Commands, Command Reference, Cut/Trim Video, Format Conversion, MP4 (most compatible), MKV (lossless container change), WebM (web optimized)

### inspection-summary

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/inspection-summary`
- Description: 根据全国巡检汇总报表生成巡检总结，列出重点有问题的项目，并给予后续处理建议。用于快速分析巡检数据并生成结构化的总结报告。
- Sections: 巡检总结生成器, 功能描述, 使用方法, 步骤1：准备数据, 步骤2：运行脚本, 步骤3：查看结果, 脚本说明, 核心功能

### interview-designer

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/interview-designer-1.0.0`
- Description: Analyze resumes and design interview strategies using evidence-based methodology. Transforms interview prep from "read resume → ask questions" into "define standard → forensic evidence → future simulation". Combines Geoff Smart's Topgrading, Lou Adler's performance-based hiring, and Daniel Kahneman's bias control. Use when preparing for interviews, creating structured interview guides, or designing questions to validate candidate competencies.
- Sections: Interview Designer Skill, 1. Dynamic War Room (Expert Panel), 2. Core Execution Workflow, Step 1: Scorecard Definition - *Smart's Priority*, Step 2: Forensic Resume Scan - *Smart's Forensic*, Step 3: Pressure Test & Future Simulation - *Adler's Prediction*, 3. Question Design Principles, 4. Output Format

### Memory

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/memory-1.0.2`
- Description: Infinite organized memory that complements your agent's built-in memory with unlimited categorized storage.
- Sections: Memory 🧠, How It Works, Setup, When to Use, Architecture, Quick Reference, Core Rules, 1. Separate from Built-In Memory

### pm

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/pm`
- Description: 本技能提供完整的产品管理工作流，支持从需求评估到原型设计的全流程。
- Sections: 产品经理专家, 概述, 七阶段工作流, 内置工具, 阶段0: TFS 需求获取（可选）, 前置条件, 触发条件, 输入格式

### Self-Improving Agent (With Self-Reflection)

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/self-improving-1.1.3`
- Description: Self-reflection + Self-criticism + learning from corrections. Agent evaluates its own work, catches mistakes, and improves permanently.
- Sections: When to Use, Architecture, Quick Reference, Data Storage, Detection Triggers, Self-Reflection, Quick Queries, Memory Stats

### session-logs

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/session-logs-1.0.0`
- Description: Search and analyze your own session logs (older/parent conversations) using jq.
- Sections: session-logs, Trigger, Location, Structure, Common Queries, List all sessions by date and size, Find sessions from a specific day, Extract user messages from a session

### test-runner-1.0.0

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/test-runner-1.0.0`
- Description: Write and run tests across languages and frameworks.
- Sections: test-runner, Framework Selection, Quick Start by Framework, Vitest (TypeScript / JavaScript), Jest, pytest (Python), XCTest (Swift), Playwright (E2E)

### video-frames

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/video-frames-1.0.0`
- Description: Extract frames or short clips from videos using ffmpeg.
- Sections: Video Frames (ffmpeg), Quick start, Notes

### vue-best-practices

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/vue-best-practices`
- Description: MUST be used for Vue.js tasks. Strongly recommends Composition API with `<script setup>` and TypeScript as the standard approach. Covers Vue 3, SSR, Volar, vue-tsc. Load for any Vue, .vue files, Vue Router, Pinia, or Vite with Vue work. ALWAYS use Composition API unless the project explicitly requires Options API.
- Sections: Reactivity, Computed, Watchers, Components, Props & Emits, Templates, Template Refs, Forms & v-model

### wework-training-analyzer

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/wework-training-analyzer`
- Description: 企业微信培训视频分析与笔记生成工具 - 从企业微信培训视频中提取关键内容，自动生成结构化的培训笔记
- Sections: 企业微信培训视频分析与笔记生成工具, 功能特性, 输出信息, 触发条件, 使用流程, 1. 系统环境检查, 检查 Python 版本 (需要 3.10+), 检查 ffmpeg

### wiki-doc-converter

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/wiki-doc-converter`
- Description: 将Confluence Wiki页面内容转换为OpenClaw知识库格式的Markdown文档，支持：
- Sections: Wiki文档转换技能（OpenClaw知识库版）, 依赖服务, tfs-mcp 相关工具, 核心逻辑：问题识别与拆分, 问题识别规则, 核心逻辑：图片处理（重要）, 图片来源, 支持的图片格式

### win-skill-installer

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/win-skill-installer`
- Description: 精简的技能和 MCP 管理工具。
- Sections: WinAi Skill & MCP Installer, 工作原理, 技能, MCP, 使用时机, 执行流程, 通用步骤（必须执行）, 技能操作

### wn_interface_groovy_created

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/wn_interface_groovy_created`
- Description: 基于用户输入的中文描述生成符合wn-mcp规范的groovy脚本，支持参数收集和脚本结构参考
- Sections: Groovy脚本生成器, Role, Context, 环境要求, 依赖, Instructions, 工作流程, 脚本生成要求

### 重大事件分析报告生成

- Category: `general`
- Path: `/Users/mac/agent-hub/skills/重大事件分析报告生成`
- Description: 根据事件概述、处理步骤、原因分析和报告模板生成结构化的分析报告。自动对输入内容进行分析和优化，按照模板格式输出完整报告。
- Sections: 重大事件分析报告生成, 功能说明, 输入参数, 内置报告模板, XXX 医院 XXXXXX 重大事件分析报告, 一、事件描述, 二、处理步骤, 三、原因分析

## Query Guide

- To find a skill by topic, search this file by domain keywords such as `tfs`, `feishu`, `browser`, `sql`, `medical`, `seo`, `git`.
- To find a callable MCP, check the `MCP Servers` table first and prefer manifest-backed entries over ad hoc local scripts.
- When both a skill and MCP fit a task, use the skill for workflow guidance and the MCP for execution.

