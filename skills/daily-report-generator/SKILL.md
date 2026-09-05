---
name: daily-report-generator
description: 从工作日志、任务列表、腾讯文档、金山文档、TFS MCP 等数据源生成专业工作日报。当用户需要创建日报、项目状态报告、个人工作总结或团队更新（包含任务完成情况、重点任务、风险项和明日计划）时使用，同时支持 Markdown 和 Tailwind CSS HTML 双格式输出。
---

# 日报生成器

当用户需要从工作日志、任务列表、文档、电子表格、TFS 数据、MCP 数据或粘贴的笔记中生成工作日报、项目状态报告、个人工作总结、团队更新、主管汇报或同步项目更新时使用此技能。默认语言为中文，除非用户另有要求。

## 核心工作流程

1. **确定范围**：日期、人员、团队、项目、报告受众、数据来源和输出目录。日期缺失则使用今天。人员缺失则优先关注当前用户相关任务。
2. **加载配置**：
   - 默认配置文件：`references/config.example.json`
   - 配置项包括：汇报人信息、输出目录、腾讯文档列表、金山文档列表、事件单 MCP 元数据
   - 禁止在配置文件中存放 token、cookie、密码或私有端点密钥
3. **采集数据**（仅从配置的数据源采集，不查询其他来源）：
   - **腾讯文档**：遍历 `tencent_docs[]` 中 `enabled=true` 的文档，通过 opendoc 解析表格数据，并用 `globalPadId` 调用 `/dop-api/get/sheet` 补齐分页块。读取表头信息，默认按"实际解决日期"字段筛选当日数据
   - **金山文档/WPS**：遍历 `kingsoft_docs[]` 中 `enabled=true` 的文档，使用配置的文档地址和 kdocs-cli 读取数据
   - **事件单 MCP / TFS MCP**：使用配置的 MCP 服务/工具/查询元数据
   - **手动输入**：解析粘贴的工作记录、会议笔记、Markdown 表格等
   - **命令行脚本**：使用 `scripts/source_fetcher.py` 或 `generate_daily_report.py --fetch-sources` 读取配置的数据源
4. **数据归一化**：将所有来源数据归一化为标准任务模型（参见 `references/data-normalization.md`）
5. **任务分类**：
   - **已完成**：底稿状态为"已完成"或"已关闭"
   - **进行中**：底稿状态为"开发处理中"或"处理中"
   - **待跟进**：底稿状态为"新建"或"待定"
   - **阻塞/延期**：影响度识别风险
6. **重点任务识别**：
   - 优先级别为 A 级或 S 级的任务
   - 影响度为"高"的任务
7. **明日计划生成**：根据"计划解决日期"字段生成明日计划，已完成/已关闭任务不列入计划
8. **生成报告**（参见 `references/report-template.md`）：
   - 今日概览和统计数据
   - 按项目汇总
   - 任务完成情况（按状态分组）
   - 2-5 个重点任务
   - 问题与风险
   - 明日计划
   - 总结
9. **输出文件**（不产生中间 JSON 文件）：
   - 输出基础路径从 config 的 `output.path` 读取（默认 `/Users/mac/WinCode/output`）
   - 实际输出路径层级：`{output.path}/{汇报人}_工作日报/{日期}/`
   - 例如：`/Users/mac/WinCode/output/丁立建_工作日报/2026-05-15/丁立建_20260515_日报.md`
   - 推荐使用管道模式：MCP 获取数据 → 管道传入脚本 → 直接输出日报

## 数据源处理规则

- 只查询 skills 配置中启用的数据源（`tencent_docs[]`、`kingsoft_docs[]`、`ticket_mcp`），不查询其他信息；腾讯文档与金山文档不区分主要/备用，均按配置顺序读取
- 不要编造任务事实、产出、ID、链接、负责人或完成结果
- 如果某个数据源不可用、无法访问或权限受限，在报告中说明限制并继续使用可用数据
- 不要在报告文件中写入密钥、token、cookie、内部端点详情或凭证
- MCP 结果较大时，优先处理：今日更新、状态变更、分配给/涉及当前用户、高优先级、阻塞、风险、延期或项目相关的记录
- 保留重要 ID 和链接以保持可追溯性（如 TFS ID、MCP 任务 ID、文档链接、需求 ID、Bug ID、提交引用）

## 输出要求

**Markdown 输出**：标准 Markdown 格式，适用于飞书、钉钉、企业微信、Notion 或日报系统。使用标题、表格和简洁的列表。

**HTML 输出**：独立 HTML5 文件，通过以下方式引入 Tailwind CSS：

```html
<script src="https://cdn.tailwindcss.com"></script>
```

HTML 采用左侧固定索引导航栏 + 右侧内容区的双栏布局。左侧导航栏（224px 宽）提供 11 个分类索引按钮（今日概览、按项目汇总、已完成、进行中、待跟进、阻塞/延期、重点任务、问题与风险、明日计划、总结），点击平滑滚动到对应章节，通过 Intersection Observer 自动高亮当前所在章节。移动端（<1024px）侧边栏自动收起，通过左上角汉堡菜单按钮展开。支持打印时隐藏侧边栏。不依赖本地 CSS 文件或前端框架。

**重要说明**：
- 日报**不显示**数据来源概览信息
- 日报**不显示**来源地址和腾讯文档地址
- 日报**显示**汇报人信息（默认：丁立建）

## 命令行用法

### 生成配置模板

```bash
python3 scripts/generate_daily_report.py --init-config ./daily-report.config.json
```

### 管道输入（推荐，不产生中间文件）

通过 stdin 传入 MCP 获取的 JSON 数据，输出路径自动从 config 读取：

```bash
echo '{"meta":{...},"tasks":[...]}' | python3 scripts/generate_daily_report.py - --config ./daily-report.config.json
```

### 从 JSON 文件输入

```bash
python3 scripts/generate_daily_report.py input.json --config ./daily-report.config.json
```

### 从配置文件自动抓取数据源并生成

```bash
python3 scripts/generate_daily_report.py --config ./daily-report.config.json --fetch-sources --report-date 2026-05-24
```

> **输出路径优先级**：config.output.path > --out-dir > 默认值 `/Users/mac/WinCode/output`。在此基础路径下自动创建 `{汇报人}_工作日报/{日期}/` 子目录。管道模式和文件输入模式均不产生中间 JSON 文件。

## 配置说明

| 配置项 | 说明 | 默认值 |
| --- | --- | --- |
| `reporter.name` | 汇报人姓名，显示在日报标题下方 | `丁立建` |
| `reporter.department` | 汇报人部门（可选） | 空 |
| `reporter.email` | 汇报人邮箱（可选） | 空 |
| `output.directory` | 日报输出目录 | `/Users/mac/WinCode/output` |
| `output.path` | 日报输出路径（优先于 `output.directory`） | `/Users/mac/WinCode/output` |
| `output.formats` | 输出文件格式 | `["md", "html"]` |
| `tencent_docs[]` | 腾讯文档数据源列表，可配置多个 | 列表 |
| `tencent_docs[].enabled` | 是否读取当前腾讯文档 | `true/false` |
| `tencent_docs[].url` | 腾讯文档表格地址 | 工作日志表格 |
| `tencent_docs[].date_field` | 查询日期字段，默认按实际解决日期 | `actual_date` |
| `tencent_docs[].page_size` | 腾讯文档分页起始步长 | `60` |
| `tencent_docs[].max_rows` | 腾讯文档最大扫描行数 | `600` |
| `kingsoft_docs[]` | 金山文档数据源列表，可配置多个 | 列表 |
| `kingsoft_docs[].enabled` | 是否读取当前金山文档 | `true/false` |
| `ticket_mcp.enabled` | 是否启用事件单 MCP 数据源 | `false` |

## 数据查询规则

- **默认查询字段**：按"实际解决日期"（`actual_date`）查询当日数据
- **已完成判定**：底稿状态为"已完成"或"已关闭"
- **明日计划**：根据"计划解决日期"（`plan_date`）生成，已完成任务不列入计划
- **重点任务**：优先级别为 A 或 S，或影响度为"高"
- **数据源**：只查询 skills 配置中启用的数据源（`tencent_docs[]`、`kingsoft_docs[]`、`ticket_mcp`），腾讯文档和金山文档同时读取，不区分主要/备用
- **腾讯文档排查**：如果浏览器可见行数大于脚本读取结果，检查 `tab` 是否指向正确 sheet、行是否被筛选/隐藏、是否需要登录态、日期是否为公式或序列值；脚本不会读取配置 URL 之外的数据。

## 输出文件路径结构

```
{output.path}/{汇报人姓名}_工作日报/{日期}/
```

示例：
```
/Users/mac/WinCode/output/丁立建_工作日报/2026-05-15/丁立建_20260515_日报.md
/Users/mac/WinCode/output/丁立建_工作日报/2026-05-15/丁立建_20260515_日报.html
```
