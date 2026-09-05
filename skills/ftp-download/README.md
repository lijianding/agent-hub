# ftp-download 技能

从卫宁 FTP 服务器（`wnftp.winning.com.cn`）智能下载程序包、安装包、发布包等文件，支持单文件下载、批量下载、目录浏览，自动处理中文目录名与 GBK/UTF-8 混合编码。

## 技能位置

```
D:\agent-hub\skills\ftp-download\        # 技能自包含目录（SKILL.md / README.md / 实现脚本 / 配置）
```

## 实现文件

| 文件 | 作用 |
|------|------|
| `download.py` | 命令行入口（list / 单文件 / 批量） |
| `ftp_downloader.py` | SmartFTP 客户端、路径导航、下载核心 |
| `config.json` | FTP 非敏感连接配置（host/port） |
| `examples.json` | 批量下载示例 |

## 用法

```bash
cd D:\agent-hub\skills\ftp-download

# 首次使用需设置凭据（建议写入 ~/.bashrc 永久生效）
export WINNING_FTP_USER="winning\\dlj"
export WINNING_FTP_PASS="你的密码"

# 列出远程目录
python download.py --list "FTP-测试部/测试部发布目录"

# 单文件下载
python download.py --path "FTP-测试部/.../后台/6、存储" --file usp_yk_tjcl.sql --output "D:\claude\YYYYMMDD_会话主题"

# 批量下载（JSON: {文件名: [候选路径...]}）
python download.py --batch examples.json --output "./downloads"
```

> 凭据（用户名/密码）仅从环境变量 `WINNING_FTP_USER` / `WINNING_FTP_PASS` 读取，
> `config.json` 不含任何明文密码。

## 已知问题

见 `SKILL.md` →「已知问题与规避」：Git Bash 路径改写、LIST 偶发中断、目录序号前缀、存储过程位置等。

## 触发词

`ftp下载`、`程序包下载`、`从ftp服务器`、`wnftp`、`winning ftp`、`.7z/.zip/.exe` 安装包传输等。
