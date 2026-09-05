# auto-work-papers 使用说明

把实施过程中的问题收集材料（文本、会议纪要、微信记录、截图、录音、Word/Excel/PDF）整理成标准「实施工作底稿」，并登记到项目配置中的金山文档或腾讯文档。

## 环境准备

本 skill 依赖 `openpyxl` 和 `requests`，已装在托管 venv 中。**不要直接用系统 `python3`**，否则会报 `ModuleNotFoundError: No module named 'openpyxl'`。

```bash
PY="$HOME/.workbuddy/binaries/python/envs/default/bin/python3"
"$PY" -c "import openpyxl, requests; print('deps ok')"
```

若 venv 缺失或缺依赖，重建一次（安装落在隔离目录，禁止全局）：

```bash
"$HOME/.workbuddy/binaries/python/versions/3.13.12/bin/python3" -m venv "$HOME/.workbuddy/binaries/python/envs/default"
"$HOME/.workbuddy/binaries/python/envs/default/bin/pip" install -r requirements.txt
```

金山文档登录态检查：

```bash
kdocs-cli auth status
```

## 使用说明

以下命令都在 skill 根目录执行，且已按上文设置好 `PY`。

默认登记到 `config/projects.json` 的 `default_project`：

```bash
"$PY" scripts/cli.py memo --text "重症系统：床位卡病危显示错误" --yes
```

登记到指定项目：

```bash
"$PY" scripts/cli.py memo --project "任城区人民" --text "重症系统：床位卡病危显示错误" --yes
```

同一项目有多个工作底稿地址时，指定文档键：

```bash
"$PY" scripts/cli.py memo --project "任城区人民" --document-key tencent --text "重症系统：床位卡病危显示错误" --dry-run
```

临时指定云文档地址，自动识别金山文档或腾讯文档：

```bash
"$PY" scripts/cli.py memo --doc-url "https://www.kdocs.cn/l/xxxx" --text "手麻系统：局部麻醉去掉手术护士必填" --yes
```

指定工作表页签（页签名不是默认的「工作底稿」时必须加）：

```bash
"$PY" scripts/cli.py memo --doc-url "https://www.kdocs.cn/l/xxxx" --sheet-name "上线底稿" --text "..." --yes
```

页签名匹配不稳定时，用 sheetId 兜底（优先级最高）：

```bash
kdocs-cli sheet get-sheets-info '{"url":"https://www.kdocs.cn/l/xxxx"}'   # 先查 sheetId
"$PY" scripts/cli.py memo --doc-url "https://www.kdocs.cn/l/xxxx" --kdocs-sheet-id 8 --text "..." --yes
```

批量识别文件：

```bash
"$PY" scripts/cli.py ingest --input /absolute/path/工作底稿收集.txt --yes
```

结构化 JSON 登记：

```bash
"$PY" scripts/cli.py add --data '[{"系统/模块":"重症系统","问题描述":"气囊压力改为数值"}]' --yes
```

本地 Excel 备用模式：

```bash
"$PY" scripts/cli.py memo --local-excel --excel /absolute/path/实施底稿.xlsx --text "重症系统：床位卡病危显示错误" --yes
```

写入前预览（不落库）：

```bash
"$PY" scripts/cli.py memo --text "待登记内容" --dry-run
```

## 配置说明

配置文件：`config/projects.json`

当前配置示例：

```json
{
  "default_project": "任城区人民",
  "default_assignee": "丁立建",
  "projects": {
    "任城区人民": {
      "document_url": "https://www.kdocs.cn/l/csAuKPdzV9nr",
      "provider": "kdocs",
      "sheet_name": "上线底稿",
      "default_assignee": "丁立建",
      "default_document": "kdocs",
      "documents": {
        "kdocs": {
          "document_url": "https://www.kdocs.cn/l/csAuKPdzV9nr",
          "provider": "kdocs",
          "sheet_name": "上线底稿"
        }
      }
    }
  }
}
```

配置规则：

- `default_project`：未指定项目时使用的项目名。
- `default_assignee`：默认责任人，当前默认 `丁立建`；可写在全局、项目或具体文档节点，越靠近文档优先级越高。
- `default_document`：同一项目多地址时默认使用的文档键。
- `documents`：项目下的多个工作底稿地址，键名可自定义，如 `kdocs`、`tencent`、`prod`。
- `document_url`：金山文档或腾讯文档地址。
- `provider`：可省略；程序会根据地址自动识别。
- `sheet_name`：工作表页签名，默认 `工作底稿`。
- 提出日期：不需要配置；登记时默认使用当天，输入内容或 JSON 中显式提供 `提出日期` 时以输入为准。
- 命令行覆盖：`--assignee` 可临时覆盖配置中的默认责任人。

地址识别：

- `kdocs.cn`、`wps.cn`、`wps365.cn`：金山文档。
- `docs.qq.com`、`doc.weixin.qq.com`：腾讯文档。

新增项目时，在 `projects` 下复制一个项目节点即可。新增同项目地址时，在该项目的 `documents` 下增加一个键；金山文档和腾讯文档地址可以同时配置在同一个项目下，通过 `default_document` 指定默认写入地址。

## 测试

字段语义推断规则（影响度、紧急度、优先级、底稿类型、日期归一）由单元测试覆盖。改了 `scripts/schema.py` 的关键词表后务必跑一遍：

```bash
cd /Users/mac/agent-hub/skills/auto-work-papers
"$PY" -m unittest discover -s tests -v
```

## 问题处理

金山文档无法写入：

```bash
kdocs-cli auth status
kdocs-cli auth login
```

项目找不到：检查 `config/projects.json` 中项目名是否与 `--project` 完全一致。

文档类型无法识别：确认链接域名属于金山文档或腾讯文档，或在配置中显式写 `provider`。

腾讯文档：当前 CLI 只负责识别和生成登记流程，实际写入需使用腾讯文档连接器。

报 `未找到工作表: XXX`：页签名不匹配。用 `kdocs-cli sheet get-sheets-info` 查真实页签名或 sheetId，再用 `--sheet-name` / `--kdocs-sheet-id` 指定。

报 `rangeData length XXX exceeds limit 100`：单批单元格操作超限，按行分批写入（19 列时每批不超过 5 行）。

OCR / 录音转写无结果：属可选能力，依赖未装时自动降级，降级原因输出到 stderr（`[auto-work-papers][warn] ...`）。需要完整堆栈时设 `AUTO_WORK_PAPERS_DEBUG=1`。

日期显示成 `2026年9月3日` 而不是 `2026-09-03`：金山单元格显示由列数字格式决定，需要对日期列下发 `numfmt: yyyy-mm-dd;@` 的格式 op，参见 `scripts/kdocs_bridge.py` 的 `_data_cell_xf()`。

不要把金山、腾讯、微信等凭据写入配置文件、README、命令输出或聊天记录。
