---
name: wework-training-analyzer
description: 企业微信培训视频分析与笔记生成工具 - 从企业微信培训视频中提取关键内容，自动生成结构化的培训笔记
tags: [wework, training, video, note, automation, playwright, whisper, ai]
allowed-tools: Bash, Read, Write, AskUserQuestion
output_format: plain_text
---

# 企业微信培训视频分析与笔记生成工具

从企业微信培训视频中提取关键内容，自动生成结构化的培训笔记。

## 功能特性

- **企业微信登录功能**：支持通过企业微信账号安全登录指定的企业培训平台
- **链接地址解析功能**：能够识别并分析企业微信培训视频链接地址
- **视频内容提取功能**：从解析后的视频中提取关键培训内容、主题和核心知识点
- **笔记自动生成功能**：将提取的视频内容自动整理成结构化的培训笔记
- **信息汇总功能**：完整输出所有关键信息
- **多格式导出**：支持 Markdown、PDF、Word 格式导出
- **批量处理**：支持批量处理多个培训视频

## 输出信息

生成的培训笔记包含：
- 视频登录地址
- 视频下载地址（如提供）
- 培训主题与内容概要
- 重要注意事项
- 关键知识点与时间节点
- 附加学习资源链接

## 触发条件

用户需要：
- 分析企业微信培训视频
- 从培训视频生成笔记
- 批量处理多个培训视频
- 提供企业微信培训视频链接

触发关键词：
- "培训视频" + 分析/笔记/提取
- "企业微信" + 培训/视频
- 提供企业微信直播回放链接

## 使用流程

### 1. 系统环境检查

首先检查系统依赖是否已安装：

```bash
# 检查 Python 版本 (需要 3.10+)
python3 --version

# 检查 ffmpeg
ffmpeg -version

# 检查 Tesseract OCR
tesseract --version
```

### 2. 安装依赖

```bash
# 安装 Python 依赖
pip install playwright python-docx markdown pdfkit beautifulsoup4 lxml requests openai pydantic rich ffmpeg-python whisper pytesseract opencv-python pillow pyyaml aiohttp

# 安装 Playwright 浏览器
playwright install chromium

# macOS 系统依赖
brew install ffmpeg tesseract tesseract-lang wkhtmltopdf
```

### 3. 执行流程

用户提供视频链接时：

1. **解析链接** - 提取 roomid、oss_vcode 等关键参数
2. **启动浏览器** - 使用 Playwright 打开企业微信登录页面
3. **等待登录** - 用户扫码登录（最长等待 120 秒）
4. **访问视频** - 自动打开培训视频页面
5. **提取信息** - 从页面提取标题、主讲人、时长等基本信息
6. **下载视频** - 尝试下载视频文件（可选）
7. **提取内容** - 提取音频 → Whisper 语音识别 → OCR 截图识别
8. **AI 分析** - 使用 OpenAI API 分析内容，生成结构化笔记
9. **导出文件** - 自动导出 Markdown/PDF/Word 格式笔记

### 4. 批量处理

用户提供多个链接时，依次处理每个视频，汇总输出结果。

## 配置说明

工具支持以下配置项：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| login_timeout | 120 | 登录超时时间（秒） |
| video_download_enabled | true | 是否下载视频 |
| extract_audio | true | 是否提取音频 |
| whisper_model | base | Whisper 模型大小 |
| extract_ocr | true | 是否启用 OCR |
| ai_model | gpt-4 | AI 分析模型 |
| export_formats | markdown,pdf,word | 导出格式 |

## 输出目录结构

```
output/
├── videos/           # 下载的视频文件
│   └── {roomid}.mp4
├── notes/            # 生成的笔记文件
│   ├── {title}_20260420.md
│   ├── {title}_20260420.pdf
│   └── {title}_20260420.docx
└── screenshots/      # 截图文件
    └── screenshot_*.png
```

## 笔记格式示例

生成的 Markdown 笔记结构：

```markdown
# {培训标题}

> 生成时间: 2026-04-20T10:30:00
> 生成工具: wework-training-analyzer

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 原视频地址 | https://work.weixin.qq.com/live/... |
| 直播间ID | 700571305603991651 |
| 主讲人 | XXX |
| 视频时长 | 1小时30分钟 |

## 内容概要

本次培训主要介绍了...

## 关键知识点

1. 第一个知识点
2. 第二个知识点
...

## 重要注意事项

- 注意事项一
- 注意事项二

## 关键时间节点

| 时间 | 内容 |
| --- | --- |
| 00:00 | 开场介绍 |
| 05:30 | 第一部分开始 |
...

## 附加学习资源

- 相关文档链接
- 参考资料
```

## 命令参考

```bash
# 分析单个视频
python3 scripts/main.py "视频链接"

# 批量分析
python3 scripts/main.py -f links.txt

# 交互模式
python3 scripts/main.py -i

# 不下载视频
python3 scripts/main.py "链接" --no-download

# 指定输出目录
python3 scripts/main.py "链接" -o ./my_notes

# 指定导出格式
python3 scripts/main.py "链接" --formats markdown,pdf
```

## 注意事项

1. **登录要求**：需要在浏览器中手动扫码登录企业微信
2. **视频下载**：部分视频可能无法直接下载，工具会尝试截取屏幕截图
3. **AI 配置**：需要配置 OpenAI API Key 或其他兼容的 AI 服务
4. **处理时间**：视频较长时，语音识别和内容分析可能需要较长时间

## 故障处理

- **登录超时**：延长 login_timeout 配置值
- **视频无法下载**：使用 --no-download 选项，通过截图提取内容
- **语音识别不准**：使用更大的 Whisper 模型（medium/large）
- **PDF 导出失败**：确保已安装 wkhtmltopdf

## 依赖说明

- Python 3.10+
- Playwright (浏览器自动化)
- ffmpeg (视频/音频处理)
- Whisper (语音识别)
- Tesseract OCR (文字识别)
- OpenAI API (内容分析)
- python-docx (Word 生成)
- pdfkit (PDF 生成)