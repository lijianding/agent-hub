---
name: win-find-skills
description: 从公司 TFS 仓库查找并安装技能到本地开发环境。默认查询 WinCode/Skill 项目（每个 skill 一个独立仓库，1700+ 个），同时保留 WinAi-Skills 单仓作为次要源。
tags: [skills, installer, workflow]
allowed-tools: Bash, Read, AskUserQuestion
output_format: plain_text
---

# WinAi Skills 安装工具

从公司内部 TFS 仓库查找、搜索并安装技能到本地开发环境。

## 使用时机

用户需要：
- 安装公司内部技能
- 更新已安装的技能
- 搜索可用技能
- 上传新技能到公司仓库
- **通过网页版可视化界面搜索和安装技能**

## 执行流程

### 用户提供技能名称/关键词时

1. 使用 `--search` 搜索匹配的技能
2. 分析结果：
   - **无匹配** → 告知用户
   - **唯一匹配** → 使用 `AskUserQuestion` 确认安装
   - **多个匹配** → 使用 `AskUserQuestion` 让用户选择
3. 确认后执行安装命令

### 用户无参数时（交互模式）

1. 使用 `AskUserQuestion` 显示操作选项：
   - 列出所有技能
   - 搜索技能
   - 安装所有技能
   - 列出可上传的技能
   - 网页访问方式
   - 更新本地缓存
2. 根据选择执行操作
3. 安装前使用 `AskUserQuestion` 确认

### 列出可上传技能

**必须严格遵守以下流程，不得跳过任何步骤：**

1. 执行 `--upload-list` 命令
2. 显示命令输出结果
3. **必须调用 AskUserQuestion 工具**显示复选框让用户选择：
   - 使用 `multiSelect: true` （允许多选）
   - **即使只有 1 个技能，也必须显示复选框**
   - 当只有 1 个技能时，添加"不上传/取消"选项以满足工具要求
   - 每个技能作为独立选项
   - 描述包含技能名称和简介
4. **等待用户做出选择**
5. 根据用户选择的技能执行 `--upload` 命令
6. **禁止**自动执行上传，必须等待用户确认

**关键要求：**
- **必须调用 AskUserQuestion 工具**，不是用文字询问
- ❌ 不要说"只有1个，直接上传"
- ❌ 不要说"工具要求2个选项，无法使用"
- ✅ 必须始终调用 AskUserQuestion 工具显示复选框
- ✅ 当只有1个技能时，添加"不上传/取消"作为第二个选项
- ❌ 不要说"请问您是否要上传"
- ✅ 必须等待用户在复选框中做出选择
- ❌ 不要自动执行 `--upload` 命令
- ✅ 必须等待用户选择后再执行

### 列出可上传技能 - 正确示例（多个技能）

```
# AI 执行
$ python3 main.py --upload-list
找到 2 个可上传的本地技能:
  - jvm-deep-diagnostic
  - prometheus-host-monitor

# AI 调用 AskUserQuestion 工具
# 问题: "选择要上传的技能（可多选）"
# multiSelect: true
# 选项:
# - jvm-deep-diagnostic | 诊断 JVM 微服务问题
# - prometheus-host-monitor | Prometheus 主机资源监控

# 等待用户勾选...
```

### 列出可上传技能 - 正确示例（只有1个技能）

```
# AI 执行
$ python3 main.py --upload-list
找到 1 个可上传的本地技能:
  - jvm-deep-diagnostic

# AI 调用 AskUserQuestion 工具
# 问题: "选择要上传的技能（可多选）"
# multiSelect: true
# 选项:
# - jvm-deep-diagnostic | 诊断 JVM 微服务问题
# - 不上传 | 取消上传操作

# 等待用户勾选 jvm-deep-diagnostic...
# 如果用户没勾选任何选项，则不执行上传
```

### 列出可上传技能 - 错误示例

```
❌ "只有1个技能，直接上传了"
❌ "由于只有一个技能，请问您是否要上传？"
❌ "工具要求2个选项，无法使用 AskUserQuestion"
❌ "请回复'是'或'否'"
❌ 跳过 AskUserQuestion 工具调用
❌ 用文字询问而不是调用工具
❌ 自动执行 --upload 命令
```

### 上传技能模式

当用户使用 `--upload SKILL_NAME` 时：

1. 检查 Git 配置（本地存储 > git config > 用户输入）
2. 扫描 ~/.claude/skills/
3. 校验技能（SKILL.md + 文件结构）
4. 检查云端是否已存在
5. **安全检查：严禁在 master/main 分支上传**
   - 上传前检查当前分支
   - 如果是 master/main 分支，拒绝上传并提示切换分支
   - feature 分支创建失败时严禁切换到 master
6. 创建 feature/{skill_name} 分支
7. 复制文件到缓存目录并提交
8. 推送前再次验证分支安全性
9. 推送到远程
10. 提示创建 PR

### 上传安全保护

**禁止操作：**
- ❌ 严禁直接在 master/main 分支上传
- ❌ feature 分支创建失败后切换到 master 上传
- ❌ 推送失败后尝试直接提交到 master

**安全检查时机：**
- 上传开始前：检查当前分支
- feature 分支创建失败时：终止流程
- 推送前：再次验证当前分支

**错误示例：**
```
[X] 安全检查失败
  当前分支: master
  严禁直接上传到 master/main 分支
  请切换到其他分支后重试
```

## 网页版访问方式

除命令行工具外，还提供 Web UI 用于可视化搜索和安装技能：

```bash
# 启动 Web 服务
win-find-skills --web
```

服务启动后，访问 **http://localhost:5678** 即可在浏览器中使用图形界面：
- 🔍 搜索技能
- 📦 浏览技能详情
- ⬇️ 一键安装技能到项目目录
- 📊 查看安装状态

**重要：** 技能将安装到当前项目目录的 `.claude/skills/` 下（项目级安装），而非全局目录。

---

## 命令参考

```bash
# 搜索
python3 .claude/skills/win-find-skills/scripts/main.py --search KEYWORD

# 安装
python3 .claude/skills/win-find-skills/scripts/main.py SKILL_NAME

# 列出
python3 .claude/skills/win-find-skills/scripts/main.py --list

# 启动 Web 服务
python3 .claude/skills/win-find-skills/scripts/main.py --web

# 上传
python3 .claude/skills/win-find-skills/scripts/main.py --upload SKILL_NAME

# 列出可上传的技能
python3 .claude/skills/win-find-skills/scripts/main.py --upload-list
```

## 安装逻辑

```
TFS 仓库 → ~/.cache/WinAi-Skills/skills/ (缓存)
         → <当前项目>/.claude/skills/ (项目级副本)
```

**重要：** 技能安装到当前项目目录下，每个项目维护独立的技能集。
