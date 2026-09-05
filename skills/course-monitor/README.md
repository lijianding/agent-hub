# course-monitor — 网课/公需课自动学习监控 Skill

通过 Chrome DevTools Protocol (CDP) 自动播放在线课程视频，支持会话过期自动重登录、验证码 OCR 识别、按课件分组播放、99% 卡顿视频补播、动态检查间隔和 macOS 通知提醒。

## 功能一览

| 功能 | 说明 |
|------|------|
| CDP 自动播放 | 通过 WebSocket 连接 Chrome Debug 实例，控制视频播放 |
| 自动登录 | 会话过期自动导航到登录页，最多 8 次重试 |
| 验证码识别 | 集成 ddddocr，自动识别并填入验证码（3-4 位） |
| 课件分组播放 | 完成一个课件所有视频再开下一个 |
| 优先级排序 | 最接近完成的课件优先，同课件内进度高的视频优先 |
| 动态检查间隔 | 剩余 5 分钟内改为 30 秒检查一次 |
| 严格完成判定 | 视频真正 ended 或进度≥99.5% 且剩余≤10 秒 |
| 99% 卡顿补播 | 课程卡显示 100% 但视频暂停在 99.x% 时自动补播 |
| macOS 通知 | 关键节点发送系统通知（登录成功、验证码填入、完成提醒） |
| 自动重连 | WebSocket 断开自动重连，不影响播放 |
| 新课程发现 | 自动扫描分类页面，发现并 enroll 新课程 |

## 依赖

- Chrome 浏览器（已安装）
- Python 3.8+
- Python 包：`websockets`、`ddddocr`、`Pillow`

安装依赖：
```bash
pip install websockets ddddocr Pillow
```

## 脚本清单

| 文件 | 用途 |
|------|------|
| `cdp-monitor-v8.py` | **主脚本** — 自动登录 + 验证码识别 + 课件分组 + 自动播放 + 99% 卡顿补播 |
| `check-progress.py` | 快速查看学习进度 |
| `finish-course.py` | 补播单门卡顿视频：`python3 finish-course.py <vid> <title>` |
| `finish-all-99.py` | 全量扫描所有课程，补播卡在 99% 未真正播完的视频 |
| `start-chrome-debug.sh` | macOS Chrome Debug 启动器 |
| `run-loop.sh` | 循环包装器 — 反复运行 v8 直到全部完成 |

## 快速开始

1. 启动 Chrome Debug 实例：`bash scripts/start-chrome-debug.sh`
2. 在 Chrome 窗口中手动登录课程网站
3. 运行主脚本：`python3 scripts/cdp-monitor-v8.py`

## 适配其他课程网站

修改 `cdp-monitor-v8.py` 中以下配置即可适配新网站：

| 修改项 | 变量/位置 | 说明 |
|--------|-----------|------|
| 网站域名 | `SITE_BASE` | 替换为目标网站 URL |
| 课程分类 | `course_categories` 列表 | 改为目标网站的分类路径 |
| 进度提取 | `get_profile_courses()` 中 JS | 改为目标网站 DOM 结构 |
| 播放触发 | `ensure_playing()` 中 CSS 选择器 | `.prism-big-play-btn` 改为播放器选择器 |
| CDP 端口 | `CDP_PORT` | 默认 9229，可改为其他端口 |

部分播放器（如阿里 PrismPlayer）不响应 JS `.click()`，脚本已封装 `click_element_cdp()` 用 CDP `Input.dispatchMouseEvent` 发送真实鼠标事件。

## 已知限制

- ddddocr 对彩色干扰验证码识别率约 30-50%，可能需要手动干预
- 目前仅支持 macOS 系统通知
- `run-loop.sh` 中路径硬编码为原始项目路径，部署后需修改 `PROJ` 变量

## 版本历史

| 版本 | 日期 | 主要变更 |
|------|------|----------|
| v6 | 2026-07-19 | 基础 CDP 连接 + 已注册课程播放 |
| v7 | 2026-07-19 | 新课程自动发现 + 分类扫描 |
| v8 | 2026-07-21~24 | 自动登录 + OCR + 课件分组 + 动态间隔 + 99% 卡顿补播 |

## 来源项目

原始代码来自 `/Users/mac/Claude/20260719-公需课自动学习监控`，提取最终版本 v8 及辅助脚本打包为 Claude Code Skill。
