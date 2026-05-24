---
name: auto-work-papers
description: 自动化实施工作底稿录入与校验技能。用于从文字、会议纪要、微信收集记录、截图 OCR、录音转写、Word、Excel、PDF、CSV/TSV 等材料中提取问题项，按真实 `output/实施底稿.xlsx` 模板动态读取表头、下拉项、日期列、样式和历史记录，优化系统模块、问题描述、影响度、紧急度、优先级别、底稿类型和状态，并写入本地 Excel 或金山云文档。适用于新增/批量录入工作底稿、验证实施底稿、启动网页录入台、处理图片/语音/PDF/微信聊天记录收集材料、对接 KDocs 云表格。
---

# Auto Work Papers

## 用途说明

此 skill 用于把实施过程中的零散问题收集材料整理成标准化“实施工作底稿”记录，并写入本地 Excel 或金山云文档。典型输入包括手工粘贴文本、会议纪要、微信聊天记录、截图、录音、Word、Excel、PDF、CSV/TSV。

核心原则：`output/实施底稿.xlsx` 是唯一格式真源。写入前必须通过脚本读取真实工作簿的工作表、表头、下拉选项、日期列、隐藏列、模板行样式、筛选范围和历史记录，不要硬编码列号或枚举值。

## Skill 路径

默认安装路径：

```bash
/Users/mac/.codex/skills/auto-work-papers
```

从该目录执行脚本：

```bash
cd /Users/mac/.codex/skills/auto-work-papers
```

## 前置条件

基础能力必须安装：

```bash
python3 -m pip install -r requirements.txt
```

图片 OCR、语音识别、PDF 解析、微信聊天记录读取和金山云文档写入是可选增强能力。完整安装说明见 `README.md`。

快速检查 OCR/语音依赖：

```bash
python3 scripts/cli.py deps
```

安装金山文档 CLI 并检查登录：

```bash
bash /Users/mac/Downloads/kdocs/scripts/setup.sh
/Users/mac/.local/bin/kdocs-cli auth status
```

安装微信聊天记录 CLI 并检查：

```bash
npm install -g @jackwener/wx-cli --prefix /Users/mac/.local
/Users/mac/.local/bin/wx --version
python3 scripts/cli.py wx --check
```

## 使用方法

启动网页录入台，适合上传文件、预览、人工确认、本地或云端导入：

```bash
python3 web/server.py
```

打开：

```text
http://127.0.0.1:8765
```

从文字段落生成底稿：

```bash
python3 scripts/cli.py memo --text "手麻系统：麻醉记录主刀医师无法录入多条" --dry-run
python3 scripts/cli.py memo --text "手麻系统：麻醉记录主刀医师无法录入多条" --yes
```

从文件批量识别：

```bash
python3 scripts/cli.py ingest --input /absolute/path/工作底稿收集.txt --input /absolute/path/截图.png --dry-run
```

从本地微信聊天记录识别底稿：

```bash
python3 scripts/cli.py wx --check
python3 scripts/cli.py wx --chat "实施工作群" --since 2026-05-01 --history-limit 300 --preview-sources --dry-run
```

从结构化 JSON 写入：

```bash
python3 scripts/cli.py add --data '[{"系统/模块":"手麻系统","问题描述":"麻醉记录主刀医师无法录入多条"}]' --dry-run
```

验证工作底稿：

```bash
python3 scripts/cli.py validate
python3 scripts/cli.py validate --excel /absolute/path/实施底稿.xlsx
```

目标工作簿不在 skill 目录时，所有写入命令都应显式传入：

```bash
--excel /absolute/path/实施底稿.xlsx
```

## 金山云文档写入

优先使用 `kdocs-cli` 方式，不在页面或日志中暴露 token。网页录入台中选择：

```text
云端共享文档 -> 金山文档 -> KDocs CLI（推荐）
```

需要填写：

- `file_id`：金山云表格文件 ID。
- `sheet_id`、`sheet_name` 或 `sheet_idx`：任选一种定位工作表，优先级依次降低。
- `start_row`：0 基行号，默认 `1` 表示从第二行开始写入，适合第一行为表头的表格。
- `start_col`：0 基列号，默认 `0` 表示从第一列开始写入。

桥接脚本会执行：登录检查、读取工作表信息、调用 `sheet.update-range-data` 写入、再调用 `sheet.get-range-data` 回读校验。

## 资源说明

- `README.md`：面向使用者的中文说明，包含前置安装条件和常用命令。
- `requirements.txt`：基础 Python 依赖。
- `scripts/cli.py`：统一命令入口。
- `scripts/wx_work_paper.py`：本地微信聊天记录桥接、降噪、候选会话筛选和底稿候选拆分。
- `scripts/kdocs_bridge.py`：金山文档 `kdocs-cli` 桥接写入与回读校验。
- `scripts/workbook_format.py`：读取真实 Excel 模板结构。
- `scripts/excel_handler.py`：保留样式、编号、下拉和筛选范围写入 Excel。
- `scripts/multimedia.py`：图片 OCR 和录音转写。
- `web/server.py`：本地网页录入台。
- `assets/需求说明规范.md`：问题描述和分类优化规则。
- `output/实施底稿.xlsx`：默认模板和默认写入目标。
- `references/kdocs-cli-integration.md`：KDocs CLI 对接细节。
- `vendor/wx-cli/`：已下载的 `jackwener/wx-cli` 仓库，用于本地微信聊天记录读取能力封装。

## 注意事项

默认先使用 `--dry-run` 或网页“仅生成请求预览”，确认记录无误后再真实写入。不要把 token 写入文件、命令输出或对话；金山文档凭据应由 `kdocs-cli` 保存到系统 keychain。微信聊天记录能力依赖 `wx init` 完成初始化；若微信更新、重签名或 daemon 报错，先执行 `sudo wx init --force`。
