---
name: course-monitor
description: 网课/公需课自动学习监控工具。通过 Chrome DevTools Protocol (CDP) 自动播放在线课程视频，支持会话过期自动重登录（含验证码 OCR 识别）、按课件分组播放、99%卡顿视频补播、动态检查间隔和 macOS 通知提醒。当用户提到公需课、网课自动学习、在线课程播放、课程进度监控、CDP视频监控、自动刷课、视频课程自动完成、course monitor 等关键词时，务必使用此 skill，即使用户只是想查看课程进度或修复卡在99%的视频。
---

# 网课自动学习监控 (course-monitor)

通过 CDP 控制 Chrome 浏览器，自动播放网课视频直到真正完成。

## 适用场景

- 公需课/在线课程需要自动播放完成
- 查看当前课程学习进度
- 修复"卡在99%但视频未真正播完"的问题
- 启动 Chrome Debug 实例用于 CDP 连接
- 循环运行监控直到所有课程完成

## 前置条件检查

运行任何脚本前，先确认以下条件已满足，缺失的引导用户安装：

1. **Chrome 浏览器** — 运行 `ls /Applications/Google\ Chrome.app` 检查
2. **Python 3.8+** — 运行 `python3 --version` 检查
3. **Python 依赖** — 运行 `python3 -c "import websockets,ddddocr; from PIL import Image"` 检查，缺失则执行：
   ```bash
   pip install websockets ddddocr Pillow
   ```
4. **端口 9229 未被占用** — 运行 `lsof -i :9229` 检查

## 核心操作流程

根据用户意图，按以下流程执行：

### 场景 A：首次部署 + 运行（最常见）

1. **部署脚本** — 将 `scripts/` 目录下所有文件复制到用户指定的工作目录（默认为 `~/course-monitor/scripts/`）：
   ```bash
   mkdir -p ~/course-monitor/scripts
   cp <skill-path>/scripts/* ~/course-monitor/scripts/
   chmod +x ~/course-monitor/scripts/*.sh
   ```

2. **修改 run-loop.sh 中的路径** — 将 `PROJ` 变量改为实际部署路径：
   ```bash
   PROJ="$HOME/course-monitor"
   ```

3. **启动 Chrome Debug** — 执行启动脚本，然后提醒用户在 Chrome 窗口中手动登录课程网站：
   ```bash
   bash ~/course-monitor/scripts/start-chrome-debug.sh
   ```

4. **等待用户确认已登录** — 登录完成后，运行主脚本：
   ```bash
   python3 ~/course-monitor/scripts/cdp-monitor-v8.py
   ```

### 场景 B：仅查看进度

```bash
python3 ~/course-monitor/scripts/check-progress.py
```

输出示例：
```
📊 课程学习进度
  总课程: 70
  已完成: 65
  未完成: 5
  完成率: 92.9%
```

### 场景 C：修复卡在99%的视频

**单门课程补播：**
```bash
python3 ~/course-monitor/scripts/finish-course.py <vid> <title>
```

**全量扫描补播：**
```bash
python3 ~/course-monitor/scripts/finish-all-99.py
```

### 场景 D：循环运行（守护模式）

反复运行主脚本直到所有课程完成，最多 30 轮：
```bash
bash ~/course-monitor/scripts/run-loop.sh
# 查看日志
tail -f ~/course-monitor/scripts/loop.log
```

## 脚本详细说明

| 文件 | 用途 | 关键参数 |
|------|------|----------|
| `cdp-monitor-v8.py` | 主脚本：自动登录 + 验证码识别 + 课件分组 + 播放 + 99%补播 | 无需参数，配置在脚本顶部 |
| `check-progress.py` | 快速查看学习进度 | 无需参数 |
| `finish-course.py` | 补播单门卡顿视频 | 参数：`<vid> <title>` |
| `finish-all-99.py` | 全量扫描补播99%卡顿视频 | 无需参数，日志写入 `finish-all-99.log` |
| `start-chrome-debug.sh` | macOS Chrome Debug 启动器 | 无需参数，端口 9229 |
| `run-loop.sh` | 循环包装器 | 修改脚本内 `PROJ` 和 `MAX_ATTEMPTS` |

## 主脚本运行流程

`cdp-monitor-v8.py` 启动后自动执行：

1. **步骤1** — 获取 profile 页面已注册课程列表及进度
2. **步骤2** — 扫描课程分类页面，发现新课程链接
3. **按课件分组** — 完成一个课件所有视频再开下一个
   - 排序：最接近完成的课件优先
   - 同课件内：进度高的视频优先
4. **逐视频播放** — 导航到播放页 → 等待视频加载 → 点击播放 → 静音 → 轮询进度
   - 动态间隔：剩余 >5 分钟按剩余时长检查，≤5 分钟改为 30 秒
   - 卡顿检测：连续 3 次进度不变则重新触发播放
   - 完成判定：`video.ended === true` 或进度≥99.5% 且剩余≤10 秒
5. **自动登录** — 会话过期时自动导航到登录页 → OCR 识别验证码 → 填入 → 点击登录 → 最多 8 次重试
6. **步骤3（99%卡顿补播）** — 当 profile 层面全部"完成"时，逐门打开播放器校验视频 `ended` 状态，补播未真正播完的视频
7. **macOS 通知** — 登录成功、验证码填入、课程完成等关键节点发送系统通知

## 适配其他课程网站

修改 `cdp-monitor-v8.py` 顶部以下配置即可适配新网站：

| 修改项 | 变量/位置 | 说明 |
|--------|-----------|------|
| 网站域名 | `SITE_BASE` | 替换为目标网站 URL |
| 登录页 | `LOGIN_URL` | 替换为目标登录页 URL |
| CDP 端口 | `CDP_PORT` | 默认 9229，可改为其他端口 |
| 课程分类 | `course_categories` 列表 | 改为目标网站的分类路径 |
| 进度提取 | `get_profile_courses()` 中 JS | 改为目标网站的课程列表 DOM 结构 |
| 播放触发 | `ensure_playing()` 中 CSS 选择器 | `.prism-big-play-btn` 改为播放器选择器 |
| 验证码图片 | `get_captcha_from_page()` 中 JS | 改为目标网站的验证码 DOM |
| 登录按钮 | `auto_submit_login()` 中 JS | 改为目标网站的登录按钮选择器 |

部分播放器（如阿里 PrismPlayer）不响应 JS `.click()`，脚本已封装 `click_element_cdp()` 用 CDP `Input.dispatchMouseEvent` 发送真实鼠标事件。

## 常见问题处理

| 问题 | 原因 | 处理 |
|------|------|------|
| `Connection refused` | Chrome Debug 未启动 | 运行 `start-chrome-debug.sh` |
| 视频不播放 | 播放器选择器不匹配 | 修改 `ensure_playing()` 中的 CSS 选择器 |
| 会话过期 | Cookie 过期 | 脚本自动处理；OCR 失败时需手动登录 |
| 验证码识别错误 | ddddocr 对彩色验证码准确率低 | 脚本自动刷新重试最多 8 次；仍失败需手动登录 |
| 课程显示 100% 但视频未播完 | 平台按"已观看"计为 100%，底层视频可能暂停在 99.x% | 运行 `finish-all-99.py` 或主脚本步骤3 自动处理 |
| `check-progress` 显示完成但实际有未播完视频 | 进度工具只看课程卡百分比 | 运行 `finish-all-99.py` 全量校验 |
| 无法创建标签页 | Chrome 新版要求 PUT 方法 | 脚本已修复（`create_new_tab` 使用 PUT） |
| WebSocket 频繁断开 | 网络不稳定或 Chrome 资源不足 | 脚本自动重连；可降低同时打开的标签页数 |

## 已知限制

- ddddocr 对彩色干扰验证码识别率约 30-50%，可能需要手动干预登录
- 目前仅支持 macOS 系统通知（Windows 需自行替换 `notify()` 实现）
- `run-loop.sh` 中 `PROJ` 路径需根据实际部署位置修改
- 端口固定为 9229，多实例运行需修改 `CDP_PORT`

## 脚本资源

所有脚本已打包在 `scripts/` 目录下。Claude 应直接将这些脚本复制到用户的工作目录中使用，不需要重新编写代码。

脚本读取路径（相对于 skill 根目录）：
- 主脚本：`scripts/cdp-monitor-v8.py`
- 进度查询：`scripts/check-progress.py`
- 单门补播：`scripts/finish-course.py`
- 全量补播：`scripts/finish-all-99.py`
- Chrome 启动器：`scripts/start-chrome-debug.sh`
- 循环包装器：`scripts/run-loop.sh`

详细说明参见 `README.md`。
