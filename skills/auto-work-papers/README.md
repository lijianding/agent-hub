# auto-work-papers 工作底稿自动录入技能

## 简介

`auto-work-papers` 用于把实施过程中的零散材料整理成标准化“实施工作底稿”，并写入本地 Excel 或金山云文档。它会读取真实 `实施底稿.xlsx` 模板中的表头、下拉项、日期列、样式和历史记录，再对输入内容做解析、降噪、字段补全、校验和写入。

适用材料包括：

- 手工文本、会议纪要、需求记录。
- 微信单聊、群聊记录。
- Word、Excel、CSV、TSV、PDF。
- 截图 OCR、录音转写。
- 已整理好的 JSON 数据。

默认安装路径：

```bash
/Users/mac/.codex/skills/auto-work-papers
```

如果部署到其他电脑，可放在任意目录。后续命令只需要先进入该目录：

```bash
cd /path/to/auto-work-papers
```

Windows PowerShell 示例：

```powershell
cd C:\Users\你的用户名\.codex\skills\auto-work-papers
```

## 目录说明

- `SKILL.md`：Codex 使用的技能说明。
- `README.md`：人类使用说明和部署手册。
- `requirements.txt`：基础 Python 依赖。
- `scripts/cli.py`：统一命令行入口。
- `scripts/wx_work_paper.py`：微信聊天记录读取、降噪、会话筛选和底稿候选拆分。
- `scripts/kdocs_bridge.py`：金山云文档写入桥接。
- `scripts/multimedia.py`：图片 OCR 和语音识别。
- `scripts/workbook_format.py`：读取 Excel 模板格式。
- `scripts/excel_handler.py`：写入 Excel 并保留样式。
- `web/server.py`：本地网页录入台。
- `assets/需求说明规范.md`：问题描述和分类规范。
- `output/实施底稿.xlsx`：默认模板和默认写入目标。
- `vendor/wx-cli/`：已下载的 `jackwener/wx-cli` 仓库。
- `references/`：云文档、集成方式等补充参考。

## 部署总览

建议按下面顺序部署：

1. 安装基础环境：Python、pip、Node.js。
2. 安装基础 Python 依赖。
3. 准备 `output/实施底稿.xlsx` 或指定自己的 Excel 路径。
4. 按需安装 OCR、语音、PDF、金山文档、微信读取能力。
5. 先使用 `--dry-run` 预览，再真实写入。

## 基础环境

### macOS

推荐安装：

```bash
xcode-select --install
brew install python node ffmpeg tesseract tesseract-lang
```

安装 Python 依赖：

```bash
cd /path/to/auto-work-papers
python3 -m pip install -r requirements.txt
```

### Windows

推荐安装：

- Python 3.10 或更高版本。
- Node.js LTS。
- Git for Windows。
- 可选：Tesseract OCR、FFmpeg。

检查命令：

```powershell
python --version
pip --version
node --version
npm --version
```

安装 Python 依赖：

```powershell
cd C:\Users\你的用户名\.codex\skills\auto-work-papers
python -m pip install -r requirements.txt
```

如果 `python` 不可用，可尝试：

```powershell
py -m pip install -r requirements.txt
```

### Linux

示例：

```bash
sudo apt update
sudo apt install -y python3 python3-pip nodejs npm ffmpeg tesseract-ocr
cd /path/to/auto-work-papers
python3 -m pip install -r requirements.txt
```

## 可选能力安装

### 图片 OCR 识别

支持 `.png`、`.jpg`、`.jpeg`、`.bmp`、`.tif`、`.tiff`、`.webp`。

Python 依赖：

```bash
python3 -m pip install Pillow pytesseract
```

Windows：

1. 安装 Tesseract OCR。
2. 将安装目录加入系统 `PATH`，例如 `C:\Program Files\Tesseract-OCR`。
3. 重新打开终端，执行 `tesseract --version` 检查。

macOS：

```bash
brew install tesseract tesseract-lang
```

增强 OCR 可选：

```bash
python3 -m pip install paddleocr
```

### 语音识别和录音转写

支持 `.mp3`、`.wav`、`.m4a`、`.aac`、`.flac`、`.ogg`、`.amr`、`.mp4`。

安装：

```bash
python3 -m pip install openai-whisper
```

需要 FFmpeg：

```bash
ffmpeg -version
```

macOS：

```bash
brew install ffmpeg
```

Windows 可从 FFmpeg 官网下载安装，并把 `bin` 目录加入 `PATH`。

可选更快模型：

```bash
python3 -m pip install faster-whisper
```

指定模型大小：

```bash
export AUTO_WORK_PAPERS_WHISPER_MODEL=small
```

Windows PowerShell：

```powershell
$env:AUTO_WORK_PAPERS_WHISPER_MODEL="small"
```

### PDF 识别

可复制文本的 PDF 推荐安装：

```bash
python3 -m pip install PyMuPDF pypdf
```

说明：

- 普通 PDF 会优先直接提取文本。
- 扫描版 PDF 需要先转成图片，再走 OCR。

### Office 文档识别

支持 `.docx`、`.xlsx`、`.xlsm`。

- `.docx`：读取文档 XML。
- `.xlsx` / `.xlsm`：通过 `openpyxl` 读取。

## 金山云文档部署

推荐使用 `kdocs-cli`，避免在命令行和页面中暴露 token。

macOS 当前环境示例：

```bash
bash /Users/mac/Downloads/kdocs/scripts/setup.sh
/Users/mac/.local/bin/kdocs-cli version
/Users/mac/.local/bin/kdocs-cli auth login
/Users/mac/.local/bin/kdocs-cli auth status
```

如果命令不在 `PATH`：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Windows 部署时，请优先使用金山文档官方 CLI 或随包提供的安装脚本。安装完成后确认：

```powershell
kdocs-cli version
kdocs-cli auth login
kdocs-cli auth status
```

网页录入台中选择：

```text
云端共享文档 -> 金山文档 -> KDocs CLI（推荐）
```

常用参数：

- `file_id`：金山云表格文件 ID。
- `sheet_id`：工作表 ID，优先级最高。
- `sheet_name`：工作表名称。
- `sheet_idx`：工作表索引，0 表示第一个工作表。
- `start_row`：0 基行号，默认 `1` 表示从第二行开始写入。
- `start_col`：0 基列号，默认 `0` 表示从第一列开始写入。

## 微信聊天记录读取部署

本 skill 封装了 `jackwener/wx-cli`，用于读取本机微信数据库。微信数据只在本机读取，不会由本 skill 主动上传。

### 安装 wx-cli

macOS/Linux：

```bash
npm install -g @jackwener/wx-cli --prefix "$HOME/.local"
export PATH="$HOME/.local/bin:$PATH"
wx --version
```

Windows PowerShell：

```powershell
npm install -g @jackwener/wx-cli
wx --version
```

如果安装在自定义位置，可设置：

macOS/Linux：

```bash
export WX_CLI_PATH="/absolute/path/to/wx"
```

Windows PowerShell：

```powershell
$env:WX_CLI_PATH="C:\path\to\wx.exe"
```

### 初始化 wx-cli

macOS/Linux：

```bash
sudo wx init
```

Windows 请使用“以管理员身份运行”的 PowerShell 或 CMD：

```powershell
wx init
```

如果微信更新、重新签名、数据库分片变化，执行：

macOS/Linux：

```bash
sudo wx init --force
```

Windows：

```powershell
wx init --force
```

检查状态：

```bash
python3 scripts/cli.py wx --check
```

Windows：

```powershell
python scripts\cli.py wx --check
```

### macOS task_for_pid 失败处理

如果 `wx init` 报：

```text
task_for_pid 失败 (kr=5)
```

通常说明微信官方签名的运行时权限阻止了内存密钥扫描。处理顺序：

```bash
codesign --force --deep --sign - /Applications/WeChat.app
killall WeChat && open /Applications/WeChat.app
sudo wx init
```

如果 `codesign` 报 `signature in use`，先处理报错中提到的 dylib，再重签：

```bash
codesign --remove-signature "/Applications/WeChat.app/Contents/Frameworks/vlc_plugins/librtp_mpeg4_plugin.dylib"
codesign --force --deep --sign - /Applications/WeChat.app
killall WeChat && open /Applications/WeChat.app
sudo wx init
```

微信升级后可能需要重新执行以上步骤。

### 未知消息分片处理

如果 `wx --check` 或读取聊天时提示：

```text
possibly_stale_unknown_shards
unknown_shards: message/message_*.db
```

说明本地微信出现了 wx-cli 尚未识别的新消息数据库分片，结果可能不完整。处理：

```bash
sudo wx init --force
```

Windows：

```powershell
wx init --force
```

### 本次实战沉淀的处理规则

读取“兰陵”聊天时遇到过这些情况，skill 已做兼容：

- `wx sessions --json` 返回的会话名称字段可能叫 `chat`，不是 `name`。脚本现在会同时识别 `name`、`chat`、`display`、`nickname`、`contact_display`。
- 最近会话里可能只有群聊，单聊只出现在通讯录搜索里。脚本现在会在指定 `--chat` 时额外执行 `wx contacts --query`，把匹配联系人纳入候选。
- 通讯录匹配到的人不一定有本地消息记录。脚本现在会跳过“找不到消息记录”的联系人，并在 `--preview-sources` 摘要里显示。
- 文件消息、短追问、寒暄、纯表情、红包转账等不适合直接登记为底稿。读取后建议先 `--dry-run --preview-sources` 看候选，再真实写入。
- 如果自动解析后出现“系统/模块为空”，说明候选消息上下文不足。建议人工合并上下文，或用 `scripts/cli.py add --data` 写入整理后的记录。

## 使用方法

### 启动网页录入台

macOS/Linux：

```bash
python3 web/server.py
```

Windows：

```powershell
python web\server.py
```

浏览器打开：

```text
http://127.0.0.1:8765
```

推荐流程：

1. 上传文件或粘贴文本。
2. 生成待确认底稿。
3. 核对并修正字段。
4. 勾选人工确认。
5. 选择写入本地 Excel 或云端共享文档。
6. 第一次云端写入建议保留“仅生成请求预览”。
7. 确认无误后取消预览并真实导入。

### 从文本生成底稿

```bash
python3 scripts/cli.py memo --text "手麻系统：麻醉记录主刀医师无法录入多条" --dry-run
python3 scripts/cli.py memo --text "手麻系统：麻醉记录主刀医师无法录入多条" --yes
```

Windows：

```powershell
python scripts\cli.py memo --text "手麻系统：麻醉记录主刀医师无法录入多条" --dry-run
```

### 从文件批量识别

```bash
python3 scripts/cli.py ingest --input /absolute/path/工作底稿收集.txt --input /absolute/path/截图.png --dry-run
```

Windows：

```powershell
python scripts\cli.py ingest --input C:\path\工作底稿收集.txt --dry-run
```

### 从微信聊天记录识别底稿

先检查：

```bash
python3 scripts/cli.py wx --check
```

按群聊或联系人名称读取：

```bash
python3 scripts/cli.py wx --chat "兰陵" --since 2026-05-14 --until 2026-05-21 --history-limit 500 --preview-sources --dry-run
```

确认后写入：

```bash
python3 scripts/cli.py wx --chat "兰陵" --since 2026-05-14 --until 2026-05-21 --history-limit 500 --preview-sources --yes
```

常用参数：

- `--chat`：指定群聊或联系人名称，可重复传入。
- `--since` / `--until`：日期范围。
- `--session-limit`：最多扫描多少个候选会话。
- `--history-limit`：每个会话最多读取多少条消息。
- `--min-message-score`：降噪阈值，越高越严格。
- `--preview-sources`：输出命中的会话摘要。
- `--dry-run`：只预览，不写入。
- `--yes`：跳过确认，真实写入。

### 从图片 OCR 新增

```bash
python3 scripts/cli.py image --image /absolute/path/截图.png --install-deps --dry-run
```

### 从录音转写新增

```bash
python3 scripts/cli.py audio --audio /absolute/path/访谈.m4a --install-deps --dry-run
```

### 从 JSON 新增

```bash
python3 scripts/cli.py add --data '[{"系统/模块":"手麻系统","问题描述":"麻醉记录主刀医师无法录入多条"}]' --dry-run
```

如果自动解析不稳定，可以把微信候选消息人工整理成 JSON 后写入，这是最稳的方式。

### 验证实施底稿

```bash
python3 scripts/cli.py validate
python3 scripts/cli.py validate --excel /absolute/path/实施底稿.xlsx
```

Windows：

```powershell
python scripts\cli.py validate --excel C:\path\实施底稿.xlsx
```

## 工作底稿写入规则

- 默认写入 `output/实施底稿.xlsx`。
- 如果目标文件不在 skill 目录，必须显式传入 `--excel`。
- 写入前会读取真实表头和下拉项，不硬编码列号。
- 写入时会保留模板行样式、编号、日期格式和数据验证。
- 必填字段包括：`问题描述`、`系统/模块`、`底稿类型`、`底稿状态`。

示例：

```bash
python3 scripts/cli.py add --excel /absolute/path/实施底稿.xlsx --data '[{"系统/模块":"接口","问题描述":"接口无法返回检查检验结果","底稿类型":"系统BUG类","底稿状态":"1.新收集"}]' --dry-run
```

## 降噪和拆分逻辑

会话层：

- 优先保留群聊和私聊。
- 忽略公众号、订阅号、系统通知、折叠入口。
- 指定 `--chat` 时，同时搜索最近会话和通讯录联系人。

名称层：

- 优先保留包含项目、实施、需求、测试、上线、接口、报错、门诊、住院、药房、护士站、手麻、重症等词的会话。

消息层：

- 优先保留无法、报错、异常、不对、失败、新增、优化、修复、排查、对接、测试、验收、统计、打印、接口、数据、流程等消息。
- 尽量过滤收到、好的、谢谢、辛苦、表情、图片、语音、红包、转账、撤回、加入群聊等噪声。

拆分层：

- 长消息会按换行、编号、分号拆分。
- 保留群聊名、联系人名、发送人和时间，写入问题描述来源。
- 上下文不足的短句建议人工合并后写入。

## 常见问题处理

### 1. 找不到 `wx`

macOS/Linux：

```bash
npm install -g @jackwener/wx-cli --prefix "$HOME/.local"
export PATH="$HOME/.local/bin:$PATH"
```

Windows：

```powershell
npm install -g @jackwener/wx-cli
```

或设置：

```powershell
$env:WX_CLI_PATH="C:\path\to\wx.exe"
```

### 2. `config.json` 缺失或 daemon 启动超时

通常是没有初始化。

macOS/Linux：

```bash
sudo wx init
```

Windows 管理员终端：

```powershell
wx init
```

### 3. `task_for_pid 失败`

见上文“macOS task_for_pid 失败处理”。核心是重签 WeChat、重启微信、重新 `sudo wx init`。

### 4. 提示未知消息分片

执行强制初始化：

```bash
sudo wx init --force
```

Windows：

```powershell
wx init --force
```

### 5. 指定 `--chat` 但找不到会话

处理建议：

- 先执行 `wx sessions --json` 看最近会话名称。
- 再执行 `wx contacts --query "关键词" --json` 看联系人名称。
- 用更短的关键词，例如 `"兰陵"`，不要一开始就写完整群名。
- 加大 `--session-limit`。

示例：

```bash
python3 scripts/cli.py wx --chat "兰陵" --session-limit 50 --history-limit 500 --preview-sources --dry-run
```

### 6. 通讯录匹配到联系人但提示找不到消息记录

这通常表示该联系人在通讯录里存在，但本机没有对应聊天记录，或聊天记录不在当前数据库分片中。脚本会自动跳过，并在摘要中显示。

### 7. 自动解析后校验失败

常见原因：

- 消息太短，例如“什么数据库”“这个可以了”。
- 缺少系统模块。
- 只有文件提示，没有正文。
- 多条上下文需要合并。

建议先用：

```bash
python3 scripts/cli.py wx --chat "关键词" --preview-sources --dry-run
```

再把明确事项整理成 JSON，通过 `add --data` 写入。

### 8. 目标 Excel 下拉项校验失败

以模板真实下拉项为准。可先执行：

```bash
python3 scripts/cli.py validate --excel /absolute/path/实施底稿.xlsx
```

常见字段示例：

- `系统/模块`：`接口`、`HIS药房药库`、`HIS财务医保`、`门诊医生站` 等。
- `影响度`：`高`、`中`、`低`。
- `紧急度`：`危急`、`紧急`、`一般`。
- `优先级别`：`A级`、`B级`、`C级`、`D级`。
- `底稿状态`：如 `1.新收集`、`2.待院方确认`。

### 9. Windows 路径包含空格或中文

PowerShell 中建议使用引号：

```powershell
python scripts\cli.py validate --excel "C:\Users\你的用户名\Documents\实施底稿.xlsx"
```

### 10. OCR、语音识别不可用

先检查依赖：

```bash
python3 scripts/cli.py deps
```

Windows 下如果 `ffmpeg` 或 `tesseract` 命令不可用，通常是没有加入 `PATH`。加入后重新打开终端。

## 安全和隐私

- 微信聊天记录读取依赖本机数据库和本机密钥，不要把 `~/.wx-cli/all_keys.json`、`config.json` 发给他人。
- 金山文档登录信息应由 `kdocs-cli` 保存，不要把 token 写进 README、脚本或聊天记录。
- 写入前建议始终先 `--dry-run`。
- 处理客户数据时，尽量只保留工作事项，不保留无关个人聊天内容。

## 推荐日常流程

```bash
cd /path/to/auto-work-papers
python3 scripts/cli.py wx --check
python3 scripts/cli.py wx --chat "项目关键词" --since 2026-05-14 --until 2026-05-21 --history-limit 500 --preview-sources --dry-run
python3 scripts/cli.py wx --chat "项目关键词" --since 2026-05-14 --until 2026-05-21 --history-limit 500 --preview-sources --yes
python3 scripts/cli.py validate
```

Windows：

```powershell
cd C:\Users\你的用户名\.codex\skills\auto-work-papers
python scripts\cli.py wx --check
python scripts\cli.py wx --chat "项目关键词" --since 2026-05-14 --until 2026-05-21 --history-limit 500 --preview-sources --dry-run
python scripts\cli.py validate
```
