# 日报生成器 (Daily Report Generator)

`daily-report-generator` 用于从腾讯文档、金山文档或手动输入整理工作日报，并输出 Markdown 与 HTML 文件。

## 功能特性

- 自动读取多个腾讯文档/金山文档表格的表头信息，按字段映射解析任务数据
- 默认按"实际解决日期"查询当日已处理数据
- 底稿状态为"已完成"或"已关闭"的任务归类为已完成
- 根据"计划解决日期"自动生成明日计划
- 自动识别重点任务（优先级别 A/S 或影响度为"高"）
- 只查询配置文件中指定的数据源，不查询其他信息来源
- 支持 Markdown 和 HTML 双格式输出
- 文件名格式：`汇报人_日期_日报`

## 输出内容

- `{汇报人}_{日期}_日报.md`：适合粘贴到飞书、钉钉、企业微信、Notion 或日报系统
- `{汇报人}_{日期}_日报.html`：独立 HTML 文件，适合浏览器查看

## 配置说明

### 汇报人配置

| 配置项 | 说明 | 默认值 |
| --- | --- | --- |
| `reporter.name` | 汇报人姓名，显示在日报中 | 丁立建 |
| `reporter.department` | 汇报人部门（可选） | （可选） |
| `reporter.email` | 汇报人邮箱（可选） | （可选） |

### 输出配置

| 配置项 | 说明 | 默认值 |
| --- | --- | --- |
| `output.directory` | 日报输出目录 | `/Users/mac/WinCode/output` |
| `output.path` | 日报输出路径（优先于 `directory`） | `/Users/mac/WinCode/output` |
| `output.formats` | 输出格式 | `["md", "html"]` |

### 腾讯文档配置

| 配置项 | 说明 | 默认值 |
| --- | --- | --- |
| `tencent_docs[]` | 腾讯文档数据源列表，可配置多个 | 列表 |
| `tencent_docs[].enabled` | 是否读取当前文档 | `true/false` |
| `tencent_docs[].url` | 腾讯文档表格地址 | `https://docs.qq.com/sheet/...` |
| `tencent_docs[].sheet` | 工作表名称 | （可选，默认读取 URL tab） |
| `tencent_docs[].range` | 读取范围 | （可选，如 `A1:P100`） |
| `tencent_docs[].date_field` | 查询日期字段，默认按实际解决日期 | `actual_date` |
| `tencent_docs[].page_size` | 腾讯文档分页起始步长 | `60` |
| `tencent_docs[].max_rows` | 腾讯文档最大扫描行数 | `600` |
| `tencent_docs[].local_path` | 本地导出文件路径 | （可选，用于导入已导出的文件） |

### 金山文档配置

| 配置项 | 说明 | 默认值 |
| --- | --- | --- |
| `kingsoft_docs[]` | 金山文档数据源列表，可配置多个 | 列表 |
| `kingsoft_docs[].enabled` | 是否读取当前文档 | `true/false` |
| `kingsoft_docs[].url` | 金山文档/WPS 表格地址 | （需手动配置） |
| `kingsoft_docs[].file_id` | 文件 ID | （需手动配置） |
| `kingsoft_docs[].sheet_id` | 工作表 ID | （需手动配置） |
| `kingsoft_docs[].range` | 读取范围 | （可选） |
| `kingsoft_docs[].date_field` | 查询日期字段，默认按实际解决日期 | `actual_date` |
| `kingsoft_docs[].local_path` | 本地导出文件路径 | （可选） |

### 事件单 MCP 配置

| 配置项 | 说明 | 默认值 |
| --- | --- | --- |
| `ticket_mcp.enabled` | 是否启用事件单 MCP 数据源 | `false` |
| `ticket_mcp.server` | MCP 服务名 | （需手动配置） |
| `ticket_mcp.tool` | MCP 工具名 | （需手动配置） |
| `ticket_mcp.query` | 查询条件 | 需要指定负责人、项目、状态等 |

## 快速调用

### 使用腾讯文档（默认）

```
生成今日日报
```

技能会自动从配置的腾讯文档地址读取任务数据，按实际解决日期筛选当日已处理任务。
腾讯文档会先解析页面 `opendoc`，再使用文档运行态中的 `globalPadId` 调用 `/dop-api/get/sheet` 补齐表格分页块，避免只读取首屏数据。

### 手动输入任务

```
生成今日日报，任务如下：
1. 完成 XX 功能开发
2. 修复 XX 问题
3. 跟进 XX 需求
```

### 使用配置文件

准备配置文件 `config.json`：

```json
{
  "reporter": {
    "name": "丁立建"
  },
  "output": {
    "path": "/Users/mac/WinCode/output",
    "directory": "/Users/mac/WinCode/output"
  },
  "tencent_docs": [
    {
      "enabled": true,
      "name": "腾讯文档-工作底稿",
      "url": "https://docs.qq.com/sheet/xxxxx",
      "date_field": "actual_date"
    }
  ],
  "kingsoft_docs": [
    {
      "enabled": false,
      "name": "金山文档-工作底稿",
      "url": "https://www.kdocs.cn/l/xxxxx",
      "file_id": "",
      "sheet_id": "",
      "date_field": "actual_date"
    }
  ]
}
```

执行生成：

```bash
python3 /Users/mac/agent-hub/skills/daily-report-generator/scripts/generate_daily_report.py \
  --config ./config.json \
  --fetch-sources \
  --report-date 2026-05-24
```

### 使用输入文件

准备输入文件 `input.json`：

```json
{
  "meta": {
    "date": "2026-05-24"
  },
  "tasks": [
    {
      "title": "处理接口超时事件",
      "status": "completed",
      "project": "重症系统",
      "priority": "A",
      "impact": "高",
      "owner": "丁立建",
      "ref": "#12345"
    }
  ]
}
```

执行生成：

```bash
python3 /Users/mac/agent-hub/skills/daily-report-generator/scripts/generate_daily_report.py input.json
```

## 日报结构

1. **今日概览** - 任务统计数据和整体进展
2. **按项目汇总** - 按项目维度分组统计
3. **今日任务完成情况** - 已完成/进行中/待跟进/阻塞任务列表
4. **重点任务** - 2-5 个关键任务（优先级 A/S 或影响度高）
5. **问题与风险** - 当前阻塞和风险项
6. **明日计划** - 基于计划解决日期生成
7. **总结** - 简洁工作成果总结

> 注意：日报**不显示**数据来源概览信息、来源地址信息和腾讯文档地址信息。

## 数据查询规则

### 查询日期

默认按"实际解决日期"字段查询当日已处理任务数据。如果当日无数据，不扩大到配置外来源，也不返回非查询日期数据。

### 任务状态分类

| 数据源状态 | 系统状态 | 说明 |
| --- | --- | --- |
| 已完成、已关闭 | `completed` | 处理完毕的任务，不列入明日计划 |
| 开发处理中、处理中 | `in_progress` | 正在处理的任务 |
| 新建、待定 | `pending_followup` | 待跟进的任务 |
| （影响度为高） | `blocked` 或 `delayed` | 需关注的风险任务 |

### 重点任务识别

满足以下任一条件的任务被标记为重点任务：
1. 优先级别为 **A 级**或 **S 级**
2. 影响度为 **"高"**

### 明日计划生成

- 根据"计划解决日期"字段生成
- 已完成/已关闭的任务不列入计划
- 明日到期的任务优先排列
- 按计划日期升序排列

## 输出文件名格式

```
{汇报人}_{日期}_日报
```

示例：
- `丁立建_20260524_日报.md`
- `丁立建_20260524_日报.html`

## 数据源说明

- 只查询 skills 配置中指定的数据源（`tencent_docs`、`kingsoft_docs`、`ticket_mcp`），不查询其他来源信息

## 常见问题

| 问题 | 解决方案 |
| --- | --- |
| 腾讯文档读取失败 | 检查 URL 是否正确，或使用 `local_path` 导入导出文件 |
| 金山文档配置错误 | 检查 `file_id` 和 `url` 是否匹配 |
| 生成失败 | 检查输入 JSON/CSV 格式是否正确 |
| 输出目录不存在 | 脚本会自动创建 |
| 任务状态不正确 | 检查数据源中"底稿状态"字段的值是否匹配规则 |
| 当日无数据 | 检查 `date_field` 配置和表格日期字段；脚本不会返回非查询日期数据 |
| 腾讯文档行数不准确 | 检查 URL `tab` 是否为目标 sheet、浏览器是否有筛选/隐藏行、该文档是否需要登录态、实际解决日期是否为公式或序列值；脚本只读取配置 URL 暴露的数据 |
| 重点任务为空 | 检查数据源中"优先级别"和"影响度"字段的值 |

## 变更日志

### 2026-05-24

- **重大优化**：重构数据源解析逻辑，读取表头信息并智能匹配字段
- 默认按"实际解决日期"查询当日数据
- 明确任务状态分类规则：已完成 = 底稿状态为"已完成"或"已关闭"
- 明日计划根据"计划解决日期"字段生成
- 重点任务识别：优先级别为 A/S 级，或影响度为"高"
- 增加汇报人配置，默认"丁立建"，显示在日报中
- 去除日报中的数据来源概览、来源地址和腾讯文档地址信息
- 增加输出目录配置，默认 `/Users/mac/WinCode/output`
- 输出文件名格式改为：`汇报人_日期_日报`
- 只查询 skills 配置中指定的数据源
- SKILL.md 改为中文
- README 全面更新为中文配置说明

## 文件结构

```
daily-report-generator/
├── SKILL.md                          # 技能入口（中文）
├── README.md                         # 本文件
├── scripts/
│   ├── generate_daily_report.py      # 日报生成主脚本
│   └── source_fetcher.py             # 数据源读取与归一化
└── references/
    ├── config.example.json           # 配置示例
    ├── report-template.md            # 报告模板
    ├── status-rules.md               # 状态分类规则
    ├── data-normalization.md         # 数据归一化规范
    └── html-template.html            # HTML 模板参考
```
