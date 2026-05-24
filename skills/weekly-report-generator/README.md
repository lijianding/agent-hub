# weekly-report-generator 使用说明

`weekly-report-generator` 用于根据腾讯文档、金山在线文档、TFS MCP、其他 MCP、导出文件或手动粘贴内容生成每周周报，并同时输出 Markdown 和 HTML 文件。

## 一、适用场景

- 生成个人周报、项目周报、团队周报、研发周报、项目同步周报。
- 汇总一周内的任务、需求、Bug、工单、会议纪要、项目记录和协作信息。
- 从腾讯文档、金山文档、TFS MCP 或其他 MCP 获取工作内容。
- 输出适合复制到飞书、钉钉、企业微信、邮件、Notion 或周报系统的 `weekly_report.md`。
- 输出可直接浏览、截图、打印和分享的 `weekly_report.html`。

## 二、推荐目录结构

```text
weekly-report-generator/
├── SKILL.md
├── README.md
├── config/
│   └── weekly-report-generator.json
├── references/
│   ├── weekly-report-template.md
│   ├── data-normalization.md
│   ├── status-rules.md
│   └── html-style-guide.md
└── scripts/
    └── generate_weekly_report.py
```

`config/weekly-report-generator.json` 是可选配置文件，用于设置默认数据源。

## 三、配置方法

创建配置文件：

```bash
mkdir -p skills/weekly-report-generator/config
```

示例配置：

```json
{
  "tencent_doc_urls": [
    "https://docs.qq.com/sheet/DVk9xSHJhRHhudFFL?tab=000001"
  ],
  "kingsoft_doc_urls": [],
  "mcp_sources": ["TFS MCP"],
  "default_person": "",
  "default_team": "",
  "default_project": ""
}
```

配置优先级：

1. 优先读取配置中的腾讯文档地址。
2. 其次读取配置中的金山文档地址。
3. 然后尝试使用配置或环境中可用的 MCP，例如 TFS MCP。
4. 最后使用用户粘贴内容、上传文件或导出数据。

如果腾讯文档或金山文档无法直接访问，通常是权限、登录态或分享设置导致。此时可以将文档导出为 Excel、CSV、Markdown、文本，或直接粘贴内容给 ChatGPT。

## 四、输入数据要求

建议数据中尽量包含以下字段：

- 任务名称
- 任务描述
- 完成状态
- 负责人
- 协作人
- 项目名称
- 医院客户名称
- 模块
- 优先级
- 本周进展
- 本周产出
- 问题或风险
- 下周计划
- TFS 编号、MCP 任务 ID 或链接

字段不完整也可以生成周报。Skill 会根据上下文归类任务状态，但不会虚构具体事实。

## 五、项目名称识别规则

周报会优先根据以下信息确定项目名称：

1. 用户明确指定的项目名。
2. MCP 或任务数据中的 `project` 字段。
3. 文档或任务中的医院客户名称，例如 `hospital`、`customer`、`医院`、`客户`、`项目名称`。
4. 文档标题、表格页签名、任务描述中反复出现的项目或客户名称。
5. 配置文件中的 `default_project`。

如果存在多个项目或医院客户，周报会使用“多项目工作周报”的表达，并增加“按项目汇总”章节。

## 六、生成周报

当已经整理出统一 JSON 数据后，可以直接运行脚本：

```bash
python3 skills/weekly-report-generator/scripts/generate_weekly_report.py input.json --out-dir output
```

输出文件：

```text
output/weekly_report.md
output/weekly_report.html
```

最小输入示例：

```json
{
  "title": "工作周报",
  "period": "2026-05-18 至 2026-05-22",
  "sources": [
    {"name": "腾讯文档", "status": "成功", "note": "读取配置文档"}
  ],
  "tasks": [
    {
      "source": "腾讯文档",
      "name": "完成项目周报生成规则优化",
      "status": "已完成",
      "project": "工作底稿管理系统",
      "hospital": "",
      "priority": "高",
      "progress": "补充数据源优先级、项目识别和按项目汇总规则",
      "result": "形成可复用周报生成能力",
      "risk": "",
      "next_plan": "结合真实工作数据继续验证"
    }
  ]
}
```

## 七、常见问题处理

### 1. 腾讯文档无法读取

可能原因：

- 文档未开启分享访问。
- 当前环境没有登录态。
- 文档需要企业权限或二次验证。
- 当前没有可用腾讯文档 MCP 或连接器。

处理方式：

- 确认文档分享权限。
- 导出为 Excel、CSV 或复制表格内容。
- 将文档内容粘贴给 ChatGPT。
- 如果有 MCP，确认 MCP 已配置并有读取权限。

### 2. 金山文档无法读取

可能原因：

- 链接权限不足。
- 当前环境没有 WPS/KDocs 登录态。
- MCP 或连接器未启用。

处理方式：

- 调整文档分享权限。
- 导出为 Excel、CSV、Markdown 或文本。
- 粘贴文档内容。
- 检查 KDocs/WPS MCP 配置。

### 3. MCP 没有返回数据

可能原因：

- 时间范围不匹配。
- 当前用户、项目或迭代筛选条件过窄。
- MCP 权限不足。
- 系统中本周没有状态变化或更新记录。

处理方式：

- 明确指定周报周期、项目名、负责人或迭代。
- 放宽筛选范围后重新查询。
- 使用系统导出数据补充。

### 4. 周报项目名称不准确

处理方式：

- 在输入 JSON 顶层设置 `project`。
- 在每条任务中补充 `project` 或 `hospital`。
- 在配置文件中设置 `default_project`。
- 如果是多项目周报，保留每条任务的项目字段，让脚本自动生成按项目汇总。

### 5. HTML 打开样式不完整

HTML 使用 Tailwind CDN：

```html
<script src="https://cdn.tailwindcss.com"></script>
```

如果离线环境无法访问 CDN，页面内容仍可查看，但样式会变弱。可以在联网环境打开，或按需改造为内联 CSS。
