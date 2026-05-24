# Data Normalization Rules

Normalize every source record to this model before writing the report:

## Standard Field Model

| Field | Meaning |
| --- | --- |
| source | Tencent Cloud Docs, Kingsoft Docs, TFS MCP, other MCP, pasted content, file upload |
| name | task title or summarized work item name |
| description | task detail |
| status | normalized weekly status |
| owner | responsible person |
| collaborators | participants or reviewers |
| project | project name |
| hospital | hospital/customer name when it is the actual project identity |
| module | feature/module/domain |
| priority | high/medium/low or source priority |
| start_date | known start date |
| due_date | deadline |
| updated_at | latest update during the week |
| progress | key weekly progress |
| result | delivered output or result |
| risk | issue, blocker, dependency, delay, or uncertainty |
| next_plan | next action |
| ref | TFS ID, task ID, ticket number, meeting item number |
| link | source URL |
| note | extra context |

## Smart Field Recognition (智能字段识别)

读取表格数据时，需智能识别字段含义，而非仅依赖固定字段名。识别规则：

### 字段名称特征推断

根据字段名称中的关键词推断字段用途：

| 识别关键词 | 推断字段 | 标准映射 |
| --- | --- | --- |
| 任务、事项、工作、内容、标题 | 任务名称 | `name` |
| 说明、描述、详情、备注 | 任务描述 | `description` |
| 状态、进度、完成、情况 | 完成状态 | `status` |
| 负责人、执行人、人员、归属 | 负责人 | `owner` |
| 协作、配合、参与、协助 | 协作人 | `collaborators` |
| 项目、医院、客户、单位 | 项目/客户 | `project` / `hospital` |
| 模块、功能、系统、领域 | 模块 | `module` |
| 优先、紧急、重要、级别 | 优先级 | `priority` |
| 开始、启动、起、起始 | 开始日期 | `start_date` |
| 结束、完成、截止、至、终止 | 结束日期 | `due_date` |
| 更新、修改、变更、调整 | 更新时间 | `updated_at` |
| 进展、进度描述、本周工作 | 本周进展 | `progress` |
| 产出、结果、成果、交付 | 产出结果 | `result` |
| 问题、风险、阻塞、困难、障碍 | 问题风险 | `risk` |
| 下周、后续、计划、待办、跟进 | 下周计划 | `next_plan` |
| 编号、ID、TFS、工单、序号 | 任务编号 | `ref` |
| 链接、URL、地址、网址 | 任务链接 | `link` |
| 备注、说明、补充、注释 | 备注 | `note` |

### 内容特征推断

当字段名称不明确时，根据内容特征推断：

- **日期字段**：内容匹配日期格式 `YYYY-MM-DD`、`YYYY/MM/DD`、`MM/DD`、`YYYY年MM月DD日`
- **状态字段**：内容包含状态关键词"完成"/"进行"/"待"/"阻塞"/"延期"/"已上线"等
- **人员字段**：内容为中文人名格式（2-4字，无数字符号）
- **优先级字段**：内容为级别标记"高/中/低"或"P0/P1/P2"或"A/B/C"或"1/2/3"
- **链接字段**：内容以 `http://` 或 `https://` 开头
- **编号字段**：内容为数字序列或带前缀编号（如 TFS-12345、#123）

### 多语言字段识别

支持中英双语字段名识别：

| 中文关键词 | 英文关键词 | 标准映射 |
| --- | --- | --- |
| 任务 | Task, Item | `name` |
| 状态 | Status, State | `status` |
| 负责人 | Owner, Assignee, Responsible | `owner` |
| 项目 | Project | `project` |
| 开始日期 | Start Date, Start | `start_date` |
| 结束日期 | End Date, Due, Deadline | `due_date` |
| 进展 | Progress | `progress` |
| 结果 | Result, Output, Deliverable | `result` |

### 位置推断（当字段名缺失时）

若表格首行无明确字段名，根据位置推断：

| 位置（列） | 常见内容 | 推断字段 |
| --- | --- | --- |
| 第1列 | 编号/序号 | `ref` |
| 第2列 | 任务名称/事项 | `name` |
| 第3列 | 状态/进度 | `status` |
| 第4列 | 负责人 | `owner` |
| 第5列 | 项目/医院 | `project` |
| 第6列 | 开始日期 | `start_date` |
| 第7列 | 结束日期 | `due_date` |
| 第8列+ | 进展/备注等 | `progress` / `note` |

### 内容生成策略

根据识别的字段含义生成周报内容：

- **进度描述**：
  - 从 `progress` 字段提取
  - 若为空，从 `description` 或 `note` 中提炼本周关键动作
  - 若仍为空，根据状态推断："已完成"→"已完成交付"，"进行中"→"持续推进"

- **产出结果**：
  - 从 `result` 字段提取
  - 若为空，根据状态判断：已完成→"已完成交付"，进行中→"暂无明确产出"

- **风险分析**：
  - 从 `risk` 字段提取
  - 若为空，从 `description`/`note` 中搜索风险关键词
  - 若无风险信息，标注"暂无明显风险"

- **下周计划**：
  - 从 `next_plan` 字段提取
  - 若为空，根据任务状态推断：进行中/阻塞→"继续推进"，待处理→"启动处理"

## Project Name Inference

Infer project identity from these fields and clues:

1. explicit `project`
2. hospital/customer fields such as `hospital`, `customer`, `医院`, `客户`, `项目名称`
3. MCP project, area path, iteration, repository, or service name
4. document title, sheet tab name, or repeated keywords in records
5. configured default project

When a hospital/customer name is more specific than the system project field, use it as the project display name. For multi-project data, keep each task's project and generate a project summary.

## Deduplication

Treat records as the same task when one or more strong identifiers match:

- same TFS/work item/ticket/MCP ID
- same link
- same task name plus same owner/project/module
- same name with close update dates and overlapping descriptions

When merging:

- Keep the most specific source data.
- Keep the newest status and update time.
- Preserve all useful references and links.
- Merge progress into one weekly narrative.
- Merge risks and next plans without repeating the same sentence.

## Source Priority (数据源优先级与限制)

**重要：只使用配置文件中定义的数据源，不尝试获取未配置的数据源。**

数据源获取规则（严格按配置执行）：

1. **腾讯文档**：仅当配置中 `tencent_doc_urls` 非空时才访问
2. **金山文档**：仅当配置中 `kingsoft_doc_urls` 非空时才访问
3. **MCP 数据源**：仅当配置中 `mcp_sources` 非空时才调用
4. **用户提供**：仅当以上配置都为空或全部失败时才请求

当数据源冲突时的处理优先级：

1. TFS MCP or authoritative system status wins for state, owner, priority, iteration, and timestamps.
2. Document notes win for human context, risks, explanations, and next actions.
3. Newer records usually win unless the older record is from a more authoritative system.
4. If conflict matters, state it briefly: "文档记录与系统状态存在差异".

## Large Source Filtering

When a connector or MCP returns too much data, prioritize:

- updated in the report week
- status changed in the report week
- current user owned or participated
- high priority or high impact
- completed, delivered, verified, released, or closed
- blocked, delayed, risky, or dependent on another team
- relevant to next-week planning
