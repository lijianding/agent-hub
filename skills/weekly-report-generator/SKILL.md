---
name: weekly-report-generator
description: generate professional weekly work reports from work logs, task lists, Tencent Cloud Docs, Kingsoft online documents, configured TFS MCP data, or other MCP sources. Use when the user asks to create a weekly report, project weekly status report, personal weekly summary, team weekly update, or management-facing weekly report with weekly accomplishments, key progress, risks, and next-week plans, especially when both Markdown and Tailwind CSS HTML outputs are required.
---

# Weekly Report Generator

Use this skill when the user wants a weekly work report from pasted notes, exported files, Tencent Cloud Docs, Kingsoft online documents, TFS MCP data, or other MCP sources. Default output language is Chinese unless the user asks otherwise.

## Core Workflow

1. Confirm or infer the report scope: report type, person/team/project, date range, and requested sources.
2. **Auto-fetch data from configured sources** — 使用 `source_fetcher.py` 从腾讯文档/金山文档等配置数据源自动抓取周范围内任务数据。
3. Read and understand table field meanings from configured sources, then normalize all records into a unified weekly task model.
4. Deduplicate, merge same-week progress, resolve source conflicts, and classify task status.
5. Identify weekly accomplishments, key work, risks, and next-week plans.
6. Generate output files with naming convention: `{汇报人}_{项目名称}_周报_{开始日期}-{结束日期}.md` and `.html`.

## Quick Start (推荐方式)

### 方式一：自动抓取数据源并生成周报

```bash
cd /Users/mac/agent-hub/skills/weekly-report-generator
python scripts/generate_weekly_report.py --fetch-sources --config config/weekly-report-generator.json --out-dir output
```

可选参数：
- `--start 2026-05-19` / `--end 2026-05-25`：指定周范围（默认本周一至本周日）
- `--person 丁立建` / `--team 实施部` / `--project 兰陵县中医医院`：覆盖默认值

### 方式二：手动输入 JSON 数据

```bash
python scripts/generate_weekly_report.py input.json --out-dir output --config config/weekly-report-generator.json
```

### 方式三：仅获取数据（不生成报告）

```bash
python scripts/source_fetcher.py config/weekly-report-generator.json --start 2026-05-19 --end 2026-05-25 --out data.json
```

## Configuration (配置文件)

配置文件位于 `config/weekly-report-generator.json`，结构与日报生成器保持一致：

```json
{
  "reporter": {"name": "丁立建", "department": "", "email": ""},
  "output": {"path": "/Users/mac/WinCode/output", "formats": ["md", "html"]},
  "tencent_docs": {
    "enabled": true,
    "url": "https://docs.qq.com/sheet/DVk9xSHJhRHhudFFL?tab=000001",
    "date_field": "actual_date",
    "page_size": 60,
    "max_rows": 600
  },
  "kingsoft_docs": {"enabled": false, ...},
  "ticket_mcp": {"enabled": false, ...}
}
```

数据源处理优先级：
1. **腾讯文档** (`tencent_docs.enabled = true`) — 通过 HTTP + opendoc API 解析表格数据
2. **金山文档** (`kingsoft_docs.enabled = true`) — 通过 kdocs-cli 读取
3. **用户提供内容** — 当所有数据源都不可用时作为兜底

## Data Fetching Architecture (数据抓取架构)

### source_fetcher.py 核心能力

- 从腾讯文档在线表格自动解析任务数据（利用 opendoc JSONP + dop-api/get/sheet 分页）
- 智能表头识别：16 个标准字段 + 别名映射 + 内容特征推断
- 周范围筛选：按实际解决日期、更新日期等多字段匹配
- 任务归一化：统一转为周报标准任务模型
- 项目名称自动推断：从文档标题、Sheet 页名、配置字段等推断

### 周范围筛选规则

周报获取的是该周范围内**所有相关任务**（不限于当日完成）：
- 实际解决日期在周范围内 → 纳入
- 计划解决日期在周范围内 → 纳入
- 更新日期在周范围内 → 纳入

### 腾讯文档解析流程

```
_fetch_tencent(url, start_date, end_date)
  ├── 优先读取本地导出文件 (JSON/CSV/TSV/Excel/MD)
  ├── 否则通过网络访问：
  │   ├── _http_get(url) → HTML 页面
  │   ├── _extract_tencent_doc_meta() → 标题、padId
  │   ├── _fetch_tencent_opendoc() → opendoc JSONP
  │   ├── _fetch_tencent_sheet_pages() → 分页拉取
  │   ├── _extract_tencent_text_chunks() → 解压文本
  │   └── _extract_tencent_tasks_week() → 周范围结构化解析
  └── _dedupe_tasks() → 去重
```

## Smart Field Recognition (智能字段识别)

读取表格数据时，需智能识别字段含义，而非仅依赖固定字段名。识别规则：

| 识别特征 | 推断含义 | 标准字段映射 |
| --- | --- | --- |
| 包含"任务"/"事项"/"工作"/"内容" | 任务名称 | `name` |
| 包含"说明"/"描述"/"详情" | 任务描述 | `description` |
| 包含"状态"/"进度"/"完成"/"情况" | 完成状态 | `status` |
| 包含"负责人"/"执行人"/"人员" | 负责人 | `owner` |
| 包含"协作"/"配合"/"参与" | 协作人 | `collaborators` |
| 包含"项目"/"医院"/"客户" | 项目/客户 | `project` / `hospital` |
| 包含"模块"/"功能"/"系统" | 模块 | `module` |
| 包含"优先"/"紧急"/"重要" | 优先级 | `priority` |
| 包含"开始"/"启动"/"起" | 开始日期 | `start_date` |
| 包含"结束"/"完成"/"截止"/"至" | 结束日期 | `due_date` |
| 包含"更新"/"修改"/"变更" | 更新时间 | `updated_at` |
| 包含"进展"/"进度描述"/"本周" | 本周进展 | `progress` |
| 包含"产出"/"结果"/"成果"/"交付" | 产出结果 | `result` |
| 包含"问题"/"风险"/"阻塞"/"困难" | 问题风险 | `risk` |
| 包含"下周"/"后续"/"计划"/"待办" | 下周计划 | `next_plan` |
| 包含"编号"/"ID"/"TFS"/"工单" | 任务编号 | `ref` |
| 包含"链接"/"URL"/"地址" | 任务链接 | `link` |
| 包含"备注"/"说明"/"补充" | 备注 | `note` |

### 状态分类规则

| 原始状态 | 周报展示标签 |
| --- | --- |
| 已完成/已关闭/已解决 | 已完成 |
| 处理中/进行中/开发中/测试中 | 推进中 |
| 待跟进/待确认/新建/待定 | 下周待跟进 |
| 阻塞/延期/挂起 | 阻塞/延期 |

## Report Structure (周报结构 — 9 章节)

1. **数据来源概览** — 各数据源状态和说明
2. **本周概览** — 任务统计 + 概括描述
3. **按项目汇总** — 按项目维度的统计表格
4. **本周工作完成情况** — 所有任务明细表
5. **本周重点工作** — 3-6 个关键任务详细卡片
6. **本周成果与产出** — 具象化产出列表
7. **问题与风险** — 风险项及建议动作
8. **下周计划** — 高优先级/持续推进/风险跟进
9. **周总结** — 整体评价

## Output File Naming Convention

### 层级路径结构

```
{out_dir}/
  {汇报人}_工作周报/          # 第一层：汇报人文件夹
    YYYY-MM/                  # 第二层：周开始日期所在月份
      {汇报人}_{项目}_周报_{YYYYMMDD}-{YYYYMMDD}.md
      {汇报人}_{项目}_周报_{YYYYMMDD}-{YYYYMMDD}.html
```

### 文件名格式

`{汇报人}_{项目名称}_周报_{开始日期}-{结束日期}.{md/html}`

### 完整路径示例

```
/Users/mac/WinCode/output/
  丁立建_工作周报/
    2026-04/
      丁立建__周报_20260427-20260503.md
      丁立建__周报_20260427-20260503.html
    2026-05/
      丁立建_桓台县中医院_周报_20260504-20260510.md
      丁立建_桓台县中医院_周报_20260504-20260510.html
      丁立建_桓台县中医院_周报_20260511-20260517.md
      丁立建_桓台县中医院_周报_20260511-20260517.html
      丁立建_桓台县中医院_周报_20260518-20260524.md
      丁立建_桓台县中医院_周报_20260518-20260524.html
```

## JSON Input Format (手动输入时)

```json
{
  "title": "实施周报",
  "period": "2026-05-19 至 2026-05-25",
  "person": "丁立建",
  "team": "实施部",
  "project": "兰陵县中医医院",
  "tencent_doc_urls": ["https://docs.qq.com/sheet/DVk9xSHJhRHhudFFL?tab=000001"],
  "kingsoft_doc_urls": [],
  "mcp_sources": [],
  "sources": [{"name": "腾讯文档", "status": "成功", "note": "读取配置文档数据"}],
  "tasks": [
    {
      "source": "腾讯文档",
      "name": "任务名称",
      "status": "已完成",
      "owner": "丁立建",
      "project": "兰陵县中医医院",
      "priority": "高",
      "actual_date": "2026-05-24",
      "update_at": "2026-05-24",
      "progress": "本周关键进展",
      "result": "本周产出结果",
      "risk": "",
      "next_plan": "下周计划",
      "ref": "TFS#12345",
      "link": "https://example.com/item/12345"
    }
  ]
}
```

## Writing Standards

- Write in professional, concise Chinese by default.
- Convert raw task records into management-facing weekly report language.
- Emphasize accomplishments, key progress, risks, and next steps without exaggeration.
- Use cautious wording for uncertain facts.
- Do not expose internal analysis or raw cleaning steps in the final report.

## Changelog

### 2026-05-24 (v2) — 输出路径层级化
- 输出路径增加两级目录：`{汇报人}_工作周报/YYYY-MM/`
- 第一层按汇报人分组，第二层按月归档，方便长期管理和回溯

### 2026-05-24 — Major Optimization
- 新增 `source_fetcher.py`：从日报生成器移植完整的腾讯文档解析引擎，支持自动抓取数据源
- `generate_weekly_report.py` 新增 `--fetch-sources` 模式，一键从配置数据源生成周报
- 配置文件升级为与日报一致的富格式结构（tencent_docs/kingsoft_docs/ticket_mcp + reporter/output）
- 周范围筛选替代原单日筛选：按实际/计划/更新日期多字段匹配
- 状态分类对齐：已完成/推进中/下周待跟进/阻塞延期
