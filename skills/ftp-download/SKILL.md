---
name: ftp-download
description: 从卫宁 FTP 服务器（wnftp.winning.com.cn）智能下载程序包、安装包、发布包等文件。支持单文件下载、批量下载、目录浏览，自动处理中文编码。当用户提到 ftp 下载、程序包下载、从 ftp 服务器下载等时触发。
tags: [ftp, download, winning, file-transfer]
allowed-tools: Bash, Read, Write
---

# FTP 智能下载技能

## 目标

从卫宁 FTP 服务器下载文件，支持路径自动补全、批量下载和中文编码处理。

## 触发条件

当用户的消息涉及以下内容时自动触发：

- `ftp下载`、`ftp 下载`、`从ftp下载`
- `程序包下载`、`安装包下载`、`发布包下载`
- `ftp列目录`、`ftp查看`、`ftp上传`
- `从服务器下载`、`从ftp服务器`
- 提到 `wnftp`、`winning ftp`
- 涉及 `.7z`、`.zip`、`.exe` 等安装包/程序包的 FTP 传输

## 技能位置

```
D:\agent-hub\skills\ftp-download\        # 技能自包含目录（SKILL.md / README.md / 实现脚本 / 配置）
```

实现脚本与配置均在本目录内，无需依赖外部路径。

## 配置

配置文件: `D:\agent-hub\skills\ftp-download\config.json`（仅含非敏感连接信息 host/port）

FTP 凭据（用户名/密码）**必须通过环境变量注入**，不写入任何文件：

- `WINNING_FTP_USER` — FTP 用户名（如 `winning\dlj`）
- `WINNING_FTP_PASS` — FTP 密码
- （可选）`WINNING_FTP_HOST` — 覆盖 config.json 中的 host

设置方式（Git Bash，建议写入 `~/.bashrc` 永久生效）：

```bash
export WINNING_FTP_USER="winning\\dlj"
export WINNING_FTP_PASS="你的密码"
```

未设置时会明确报错：`缺少 FTP 凭据：请先设置环境变量 WINNING_FTP_USER 与 WINNING_FTP_PASS`。

## 执行步骤

### 步骤1: 解析用户需求

从用户消息中提取:

- 远程目录路径（可能不完整，需要补全）
- 要下载的文件名
- 输出目录（可选，默认 `./downloads`）

如果路径不确定，先用 `--list` 探索目录结构。

### 步骤2: 列出目录（如路径不完整）

```bash
cd D:\agent-hub\skills\ftp-download
python download.py --list "<已知的部分路径>"
```

根据列出的内容逐步确认完整路径。

### 步骤3: 下载文件

**单文件下载**:

```bash
cd D:\agent-hub\skills\ftp-download
python download.py --path "<远程目录完整路径>" --file <文件名> --output "<输出目录>"
```

**批量下载** — 先创建 JSON 文件，格式:

```json
{
  "文件名1.7z": ["/远程/路径1", "/备选/路径1"],
  "文件名2.7z": ["/远程/路径2"]
}
```

然后执行:

```bash
python download.py --batch <json文件路径> --output "<输出目录>"
```

### 步骤4: 确认结果

下载完成后:

1. 检查文件大小是否正常（非 0 字节）
2. 向用户报告每个文件的下载状态和大小
3. 大文件（>100MB）下载时设置较长的 timeout

## 注意事项

- 支持中文目录名，自动处理 GBK/UTF-8 混合编码
- 每个文件可提供多个候选路径，工具会按顺序尝试
- 大文件下载可能耗时较长，使用后台任务执行
- 输出目录按会话产出文件规范放在 `D:\claude\YYYYMMDD_会话主题\` 下

## 已知问题与规避

- **Git Bash / MSYS 路径改写**：在 Git Bash 中，`--list "/FTP-测试部"` 里的
  前导 `/` 会被 MSYS 改写成 `C:/Program Files/Git/FTP-测试部`，导致路径首段
  变成 `C:` 而匹配失败。当前实现已在 `normalize_ftp_path` 中自动剥离该盘符/
  MSYS 根前缀恢复为 FTP 绝对路径；若仍异常，可二选一：
  1. 去掉前导斜杠，直接写 `python download.py --list "FTP-测试部/..."`；
  2. 在命令前加 `MSYS_NO_PATHCONV=1`。
- **LIST 偶发中断**：FTP 数据连接偶发返回 `150 Opening...` 后无数据，工具已
  在 `list_dir` 中自动 `abort` 并重试一次；仍失败时可重跑命令。
- **目录名带序号前缀**：FTP 上很多目录名形如 `4、版本发布`，列举时用的是
  完整名（含 `4、`），导航时也要带完整前缀。
- **存储过程位置**：在 THIS4/THIS5 的「升级包」中，存储过程不在 `后台` 根目录，
  而在 `后台/6、存储` 子目录下；增量「补丁包」的 `后台` 为扁平结构，仅含本次
  变更过的文件。
