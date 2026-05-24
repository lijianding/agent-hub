# 企业微信培训视频分析与笔记生成工具 (WinAi Skill)

> 从企业微信培训视频中提取关键内容，自动生成结构化的培训笔记

---

## 功能特性

### 核心功能

| 功能 | 说明 | 技术 |
|------|------|------|
| **企业微信登录** | 支持通过企业微信账号安全登录培训平台 | Playwright |
| **链接地址解析** | 识别并分析企业微信培训视频链接地址 | 正则解析 |
| **视频内容提取** | 从视频中提取关键培训内容、主题和核心知识点 | Whisper + OCR |
| **笔记自动生成** | 将提取的视频内容自动整理成结构化培训笔记 | OpenAI API |
| **多格式导出** | 支持 Markdown、PDF、Word 格式导出 | python-docx + pdfkit |
| **批量处理** | 支持批量处理多个培训视频 | 异步处理 |

### 输出信息

生成的培训笔记包含：

- ✅ 视频登录地址
- ✅ 视频下载地址（如提供）
- ✅ 培训主题与内容概要
- ✅ 重要注意事项
- ✅ 关键知识点与时间节点
- ✅ 附加学习资源链接

---

## 安装指南

### 1. 系统要求

| 依赖 | 版本要求 | 安装命令 |
|------|----------|----------|
| Python | 3.10+ | 已预装 |
| ffmpeg | 最新版 | `brew install ffmpeg` |
| Tesseract OCR | 最新版 | `brew install tesseract tesseract-lang` |
| wkhtmltopdf | 最新版 | `brew install wkhtmltopdf` |

### 2. 安装步骤

```bash
# 步骤 1: 安装系统依赖 (macOS)
brew install ffmpeg tesseract tesseract-lang wkhtmltopdf

# 步骤 2: 安装 Python 依赖
pip install playwright python-docx markdown pdfkit beautifulsoup4 lxml requests openai pydantic rich ffmpeg-python whisper pytesseract opencv-python pillow pyyaml aiohttp

# 步骤 3: 安装 Playwright 浏览器
playwright install chromium

# 步骤 4: 验证安装
python3 -c "import playwright; import whisper; print('安装成功')"
```

### 3. Skill 安装位置

```
/Users/mac/Library/Application Support/wincode/custom-skills/wework-training-analyzer/
├── SKILL.md              # Skill 定义文件
├── README.md             # 使用文档
├── scripts/              # 核心代码
│   ├── main.py           # 主程序入口
│   ├── config.py         # 配置管理
│   ├── core/
│   │   └── browser.py    # 浏览器自动化
│   ├── extractors/
│   │   ├── link_parser.py      # 链接解析
│   │   └ content_extractor.py  # 内容提取
│   └── generators/
│   │   ├── note_generator.py   # 笔记生成
│   │   └ exporter.py           # 导出功能
│   └── requirements.txt  # 依赖列表
└── templates/            # 笔记模板
```

---

## 使用方法

### 方式一：命令行调用

```bash
# 进入脚本目录
cd /Users/mac/Library/Application\ Support/wincode/custom-skills/wework-training-analyzer/scripts

# 分析单个视频
python3 main.py "https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991651..."

# 批量分析（从文件读取链接）
python3 main.py -f videos.txt

# 交互式模式
python3 main.py -i

# 不下载视频文件（仅提取页面信息）
python3 main.py "URL" --no-download

# 指定输出目录
python3 main.py "URL" -o ./my_notes

# 指定导出格式
python3 main.py "URL" --formats markdown,pdf

# 无头浏览器模式（后台运行）
python3 main.py "URL" --headless
```

### 方式二：Python API

```python
import asyncio
import sys
sys.path.insert(0, '/Users/mac/Library/Application Support/wincode/custom-skills/wework-training-analyzer/scripts')

from main import WeworkTrainingAnalyzer
from config import WeworkConfig

async def analyze_training():
    # 创建配置
    config = WeworkConfig(
        browser_headless=False,
        video_download_enabled=True,
        export_formats=["markdown", "pdf", "word"],
        ai_api_key="your-api-key"  # 配置 OpenAI API Key
    )

    # 创建分析器
    analyzer = WeworkTrainingAnalyzer(config)

    # 分析单个视频
    note = await analyzer.analyze_single(
        "https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991651..."
    )

    print(f"笔记已生成: {note.video_info.title}")

asyncio.run(analyze_training())
```

### 方式三：在 Claude Code 中调用

在 Claude Code 对话中直接提供视频链接：

```
请帮我分析这个企业微信培训视频：
https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991651...
```

---

## 配置说明

### 可配置参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `login_timeout` | int | 120 | 登录超时时间（秒） |
| `video_download_enabled` | bool | True | 是否下载视频文件 |
| `video_download_dir` | Path | ./output/videos | 视频下载目录 |
| `extract_audio` | bool | True | 是否提取音频 |
| `whisper_model` | str | base | Whisper 模型 (tiny/base/small/medium/large) |
| `extract_ocr` | bool | True | 是否启用 OCR 文字识别 |
| `ocr_language` | str | chi_sim+eng | OCR 语言设置 |
| `ai_model` | str | gpt-4 | AI 分析模型 |
| `ai_api_key` | str | None | OpenAI API Key |
| `ai_api_base` | str | None | API Base URL（可配置其他兼容服务） |
| `export_formats` | list | [md,pdf,docx] | 导出格式列表 |
| `output_dir` | Path | ./output/notes | 笔记输出目录 |
| `browser_headless` | bool | False | 是否使用无头浏览器 |
| `browser_timeout` | int | 30000 | 浏览器超时时间（毫秒） |

### 配置示例

```python
from config import WeworkConfig

config = WeworkConfig(
    # 登录配置
    login_timeout=180,  # 延长登录等待时间

    # 视频处理配置
    video_download_enabled=True,
    extract_audio=True,
    whisper_model="medium",  # 更准确的语音识别
    extract_ocr=True,

    # AI 配置
    ai_model="gpt-4",
    ai_api_key="sk-xxx",

    # 导出配置
    export_formats=["markdown", "pdf", "word"],
    output_dir=Path("./my_training_notes"),

    # 浏览器配置
    browser_headless=False,
)
```

---

## 输出格式

### Markdown 格式示例

```markdown
# 医疗信息化系统操作培训

> 生成时间: 2026-04-20T10:30:00
> 生成工具: wework-training-analyzer

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 原视频地址 | https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991651 |
| 直播间ID | 700571305603991651 |
| 主讲人 | 张医生 |
| 视频时长 | 1小时30分钟 |
| 视频下载地址 | https://oss.example.com/video.mp4 |

## 内容概要

本次培训主要介绍了医疗信息化系统的核心操作流程，包括患者信息管理、病历录入、处方开具等关键功能模块的使用方法。

## 关键知识点

1. 患者基本信息录入流程
2. 电子病历创建与编辑规范
3. 处方开具与审核流程
4. 医保对接操作要点
5. 系统常见问题排查

## 重要注意事项

- 病历录入必须符合《病历书写规范》要求
- 处方开具前需确认患者过敏史
- 医保结算需核对患者身份信息

## 关键时间节点

| 时间 | 内容 |
| --- | --- |
| 00:00 | 开场介绍与系统概述 |
| 05:30 | 患者信息管理模块演示 |
| 15:00 | 电子病历操作详解 |
| 30:00 | 处方开具流程演示 |
| 45:00 | 医保对接注意事项 |
| 60:00 | 常见问题解答 |

## 附加学习资源

- 医疗信息化系统操作手册.pdf
- 电子病历规范指南.docx
- 医保对接操作流程图.png
```

---

## 执行流程详解

### 流程图

```
┌─────────────────┐
│   用户输入链接   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   解析链接参数   │ ← 提取 roomid、oss_vcode
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   启动浏览器    │ ← Playwright Chromium
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   等待扫码登录   │ ← 最长 120 秒
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   访问视频页面   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   提取页面信息   │ ← 标题、主讲人、时长
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   下载视频文件   │ ← 可选，部分视频可能受限
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   提取音频轨道   │ ← ffmpeg 提取 WAV
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Whisper 转录  │ ← 语音转文字
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   截取关键帧     │ ← 每 30 秒截图
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   OCR 文字识别  │ ← Tesseract OCR
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   AI 内容分析   │ ← OpenAI GPT-4
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   生成结构化笔记 │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   导出多格式文件 │ ← MD / PDF / Word
└─────────────────┘
```

---

## 批量处理

### 批量输入文件格式

创建 `videos.txt` 文件，每行一个视频链接：

```text
# 企业微信培训视频列表
# 格式：每行一个链接，# 开头为注释

https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991651...
https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991652...
https://work.weixin.qq.com/live/liveroom/v2/replay?roomid=700571305603991653...
```

### 执行批量分析

```bash
python3 main.py -f videos.txt
```

### 批量输出结果

```
output/notes/
├── 培训视频1_20260420.md
├── 培训视频1_20260420.pdf
├── 培训视频1_20260420.docx
├── 培训视频2_20260420.md
├── 培训视频2_20260420.pdf
├── 培训视频2_20260420.docx
└── ...
```

---

## 常见问题

### Q1: 无法登录企业微信？

**原因**: 登录超时或浏览器问题

**解决方案**:
1. 确保 `browser_headless=False`（显示浏览器窗口）
2. 延长 `login_timeout=180`
3. 检查网络连接

### Q2: 视频下载失败？

**原因**: 企业微信视频可能有加密保护

**解决方案**:
```bash
# 使用 --no-download 选项，通过截图提取内容
python3 main.py "URL" --no-download
```

### Q3: 语音识别不准确？

**原因**: Whisper 模型太小或音频质量差

**解决方案**:
```python
config = WeworkConfig(whisper_model="medium")  # 使用更大的模型
```

### Q4: PDF 导出失败？

**原因**: 未安装 wkhtmltopdf

**解决方案**:
```bash
brew install wkhtmltopdf
```

### Q5: AI 分析失败？

**原因**: 未配置 OpenAI API Key

**解决方案**:
```python
config = WeworkConfig(ai_api_key="sk-xxx")
```

---

## 技术栈

| 类别 | 技术 | 用途 |
|------|------|------|
| 浏览器自动化 | Playwright | 企业微信登录、页面操作 |
| 语音识别 | OpenAI Whisper | 视频音频转录 |
| 文字识别 | Tesseract OCR | 截图文字提取 |
| AI 分析 | OpenAI GPT-4 | 内容分析、笔记生成 |
| Word 生成 | python-docx | DOCX 格式导出 |
| PDF 生成 | pdfkit | PDF 格式导出 |
| 视频处理 | ffmpeg | 音频提取、视频转换 |
| 图像处理 | OpenCV + Pillow | 关键帧提取、图像处理 |

---

## 版本信息

- **版本**: 1.0.0
- **创建日期**: 2026-04-20
- **维护者**: WinAi Team

---

## 许可证

MIT License