---
name: wincode-mgr
version: 1.0.0
description: "用于访问和管理 WinCode 平台。当用户提到 wincode.winning.com.cn、WinCode，或需要查询、下载 skills、mcp、projects、knowledge、reports、docs，调用 open-api 接口，或执行基于 TFS Git 的 Skill 上传流程时使用。"
---

# WinCode管理

版本：1.2.1

## 适用范围

用于访问 WinCode：
- `https://wincode.winning.com.cn`
- 查询 `skills / mcp / projects / knowledge / reports / docs`
- 调用需要 `Authorization: Bearer <token>` 的 `open-api`
- 下载 Skill 包、MCP 文件、知识库附件、本地保存响应
- 处理 Skill 上传（注意：当前已确认 Skill 上传走 TFS Git 仓库，不是 WinCode 文件上传接口）

## 认证方式

优先顺序：
1. `--token`
2. 环境变量 `WINCODE_TOKEN`
3. 本地私有配置文件 `~/.config/wincode/config.json`

推荐私有配置文件：

```json
{
  "base_url": "https://wincode.winning.com.cn",
  "token": "你的令牌"
}
```

说明：
- 令牌不要写进公开文档或提交进仓库。
- `scripts/wincode_api.py` 已支持自动读取该配置文件。

## 已确认页面入口

- `/skills`
- `/mcp`
- `/projects`
- `/knowledge`
- `/reports`
- `/rca`
- `/docs`

这些页面大多是前端壳；真正数据接口主要在 `/open-api/...`。

## 已确认真实接口

### Skills

- 列表查询：`/open-api/skills?sortBy=...&sortOrder=...&search=...&page=...&pageSize=...`
- 下载：`/open-api/skills/{repo_name}/download`
- 浏览目录/读取文件：
  - `/open-api/skills/{repo_name}/items?path=...`
  - `/open-api/skills/{repo_name}/items?itemPath=...`
- 点赞：`POST /open-api/skills/{repo_name}/like`
- 收藏：`POST /open-api/skills/{repo_name}/favorite`
- 评论：`/open-api/skills/{repo_name}/comments`
- 类型：`/open-api/skill-types`
- 需求池：`/open-api/skill-requests`

已验证行为：
- Bearer Token 可正常访问 Skills 列表。
- Bearer Token 可通过 `items?itemPath=` 读取 `SKILL.md` 等文件。
- `/details` 在当前令牌方式下返回 `401 Unauthorized`，不要把它当成首选详情接口；优先改用 `items?itemPath=/SKILL.md`。
- `GET /open-api/skills/{repo_name}/download` **并不稳定**：有时会返回 `500 {"error":"Failed to download repository"}`，即使该 Skill 列表与仓库本身都正常存在。遇到这种情况，**不要重试同一路径硬耗时间**，应直接回退到该 Skill 对应的 TFS Git 仓库执行 `git clone`。
- 查询“下载量前 N 的技能”时，`sortBy=download_count&sortOrder=desc` 的服务端排序结果可能不可靠；需要时应分页拉取全量（如每页 100）后在本地按 `download_count` 再排序，避免误把接口第一页当成真实 Top N。

### MCP

- 列表查询：`/open-api/mcp?sortBy=...&search=...&page=...&pageSize=...&isLoggedIn=true`
- 详情：`/open-api/mcp/{id}?isLoggedIn=true`
- 下载/文件清单：`POST /open-api/mcp/{id}/download`
- 点赞：`POST /open-api/mcp/{id}/like`
- 收藏：`POST /open-api/mcp/{id}/favorite`
- 分类：`/open-api/categories?module=mcp`

已验证行为：
- Bearer Token 可正常访问 MCP 列表与分类。
- MCP 详情接口使用数值 `id` 可访问；直接用名称时会返回 `500 Failed to fetch MCP`。
- `POST /download` 在当前 Bearer Token 方式下返回 `401 Unauthorized`；推测还需要浏览器登录态或额外鉴权，不应在 CLI 中盲目假定可用。

### Projects

- 列表：`/open-api/projects?sortBy=...&sortOrder=...&search=...`
- 详情：`/open-api/projects/{name}`
- 目录/文件：
  - `/open-api/projects/{name}/items?path=...`
  - `/open-api/projects/{name}/items?itemPath=...`
- PR：`/open-api/projects/{name}/pulls`
- 点赞/收藏：`POST /open-api/projects/{name}/like|favorite`

### Knowledge / Reports / Files

- Knowledge 列表：`/open-api/knowledge?...`
- Knowledge 详情：`/open-api/knowledge/{id}`
- 文件内容：`/open-api/files/{id}/content`
- Reports 列表：`/open-api/reports?...`
- Reports 详情：`/open-api/reports/{id}?action=detail`

## 上传规则

### 1. Skill 上传

**命名规范 (Naming Convention)**:
- **本地文件夹**：使用中文（如 `163邮箱`），方便用户本地查找。
- **SKILL.md 名称**：`name` 字段必须为**英文小写**（如 `163-email`），以符合 WinCode 平台及 Hermes 系统对 Skill ID 的要求。
- **WinCode 显示名**：平台读取 `SKILL.md` 的 `name` 字段作为显示名称。
- **仓库名**：TFS Git 仓库名应与 `SKILL.md` 的 `name` 保持一致（英文小写）。**禁止直接重命名 TFS 仓库**（会导致 WinCode 同步断连），应通过修改 `SKILL.md` 并推送来更新显示名。

已确认：Skill 上传不是 `multipart /open-api/skills/upload` 这一类接口，而是通过 TFS Git 仓库完成：
1. 在 TFS `http://tfs2018-web.winning.com.cn:8080/tfs/WinCode/Skill` 创建仓库；
2. 仓库名必须等于 `SKILL.md` 中的 `name`；
3. 主分支必须为 `master`；
4. 将本地 Skill 文件提交到该仓库并推送。

实测可用的创建仓库接口：

```bash
source ~/.zshrc
curl -s -u ":${TFS_PAT}" \
  -H "Content-Type: application/json" \
  -X POST \
  -d '{"name":"winwiki","project":{"id":"a764974e-20f2-4a5a-b483-6ef9c2d8ba30"}}' \
  "http://tfs2018-web.winning.com.cn:8080/tfs/WinCode/_apis/git/repositories?api-version=4.1"
```

关键点：
- **不能只传 `project.name`**。实测会报：`URL 或请求正文中需要团队项目 ID。参数名: ProjectReference`
- WinCode Skill 库项目 `Skill` 的 `project.id` 已验证为：`a764974e-20f2-4a5a-b483-6ef9c2d8ba30`
- `remoteUrl` 形如：`http://tfs2018-web.winning.com.cn:8080/tfs/WinCode/Skill/_git/<repo_name>`

向空仓库首次上传时，优先使用下面的稳定流程，而不是依赖 `git clone` 空仓库后继续操作：

```bash
source ~/.zshrc
WORKDIR="$HOME/Downloads/wincode_upload_<repo_name>"
REMOTE="http://tfs2018-web.winning.com.cn:8080/tfs/WinCode/Skill/_git/<repo_name>"
AUTH=$(printf ':%s' "$TFS_PAT" | base64)

rm -rf "$WORKDIR"
mkdir -p "$WORKDIR"
rsync -a --delete ~/.hermes/skills/<local_skill_dir>/ "$WORKDIR/"
cd "$WORKDIR"
git init
git checkout -b master
git remote add origin "$REMOTE"
git add .
git commit -m "feat: upload <repo_name> skill"
git -c http.extraheader="Authorization: Basic $AUTH" push -u origin master
```

原因：
- 实测某些空仓库场景下，`git clone` 会提示 `You appear to have cloned an empty repository.`，随后工作目录里没有 `.git`；这时应直接改用 `git init + remote add + push`。

上传后的验证方式：
1. 先用 TFS Git Items API 验证仓库内文件是否存在；
2. 再用 WinCode Open API 验证是否能直接读取 `SKILL.md`：

```bash
python scripts/wincode_api.py --path '/open-api/skills/<repo_name>/items?itemPath=/SKILL.md'
```

补充结论：
- 新仓库推送成功后，**WinCode 搜索列表不一定立刻出现**；
- 但通常已经可以通过 `/open-api/skills/<repo_name>/items?itemPath=/SKILL.md` 直接读取，说明内容已生效。

### 1.1 上传前先盘点“本地哪些技能还没上 WinCode”

当用户问“本地还有哪些技能可以上传 WinCode”时，按下面规则检查：
1. 遍历本地技能目录，读取每个 `SKILL.md` frontmatter 中的 `name`；
2. 分页拉取 WinCode Skills 列表：`/open-api/skills?...&page=<n>&pageSize=100`；
3. 用**远端 skill 的 `name`** 与**本地 `SKILL.md` 的 `name`**做精确比对；
4. `name` 不在远端列表中的本地技能，可作为“待上传候选”。

关键注意：
- **不要拿本地目录名做最终比对**。最终以 `SKILL.md` 中的 `name` 为准，因为目录名可能是中文说明目录，而真正上传仓库名/skill 名取决于 `name`。
- `scripts/wincode_api.py` 的标准输出前面会带 `STATUS:`、`URL:`、`CONTENT-TYPE:` 等头信息，stderr 还可能出现 `urllib3` 的 `NotOpenSSLWarning`。如果要在脚本里解析 JSON，优先：
  - 用 `2>/dev/null` 压掉 warning；
  - 再从第一个 `{` 开始截取 JSON 正文后解析。
- 列表接口返回 `pagination.totalPages` / `hasMore`，批量比对时要翻完全部分页，不能只看第一页。
- 若用户只想看“自己更可能需要上传的本地自定义技能”，可在结果中剔除 `.system/` 及明显属于官方分类镜像的目录，再单独列出更像本地私有技能的候选清单。

因此，当用户说“上传 Skill”，默认应理解为：
- 先读取本地 Skill 的 `SKILL.md`，以其中 `name` 作为最终仓库名与 WinCode skill 名；
- 本地目录名、历史英文别名、旧仓库名都不能替代 `SKILL.md` 中的正式名称；
- 创建/进入对应 TFS Git 仓库；
- 提交 Skill 文件；
- 推送到远程；
- 用 `items?itemPath=/SKILL.md` 做最终校验，而不是只盯列表搜索结果。

已验证的命名坑点：
- 本地技能真实名称可能已经中文化，例如当前环境中可用技能名是 `WinCode管理`，而不是旧别名 `wincode-guanli`；
- 调 `skill_view` 或上传前，先以当前技能列表/本地 `SKILL.md` 为准，不要假设旧英文别名仍然存在；
- 仓库名必须与 `SKILL.md` 的 `name` 精确一致（含中文）。

### 2. MCP 上传

本次已确认 MCP 的查询、详情、下载接口；前端已公开的静态资源里暂未发现稳定的 MCP 上传接口说明。若用户要求上传 MCP：
1. 先继续探测页面或文档；
2. 未确认接口前，不要猜 `multipart` 字段名；
3. 必要时优先走页面操作或让用户提供既有上传路径。

## 推荐工作流

### 1. 先探测，再调用

如果用户只说“查 WinCode 的 skills / mcp”，但没给明确 API：
1. 先访问页面；
2. 若返回 HTML，继续从前端资源定位 `/open-api/...`；
3. 先做只读验证；
4. 写操作前确认方法、路径、参数。

### 2. 优先用通用脚本

使用：`scripts/wincode_api.py`

支持：
- GET / POST / PUT / DELETE / PATCH
- Bearer Token 自动读取
- 自定义请求头
- JSON Body
- multipart 文件上传（仅在接口已确认时使用）
- 下载响应到本地文件

## 常用示例

### 一键把本地 Skill 同步到 TFS Git 仓库

如果你的目标是：
- 输入一个本地目录路径，或 `SKILL.md` 文件路径；
- 自动读取其中 `SKILL.md` 的 `name`；
- 自动创建同名 TFS Git 仓库（如果还不存在）；
- 自动把该目录内容推送到 `master`；

可直接用：

```bash
python scripts/sync_skill_to_git.py "H:\K_AI\11_skills\WinCode管理"
```

也支持直接传 `SKILL.md`：

```bash
python scripts/sync_skill_to_git.py "H:\K_AI\11_skills\WinCode管理\SKILL.md"
```

前置条件：
- 已安装 `git`
- 已设置环境变量 `TFS_PAT`

例如：

```bash
set TFS_PAT=你的PAT
python scripts/sync_skill_to_git.py "H:\K_AI\11_skills\WinCode管理"
```

说明：
- 仓库名默认取 `SKILL.md` frontmatter 里的 `name`
- 默认推送到 `master`
- 默认提交信息：`feat: sync <repo_name> skill`
- 为避免污染本地目录，脚本会先复制到临时目录，再执行 `git init / commit / push`

### 查询 skills

```bash
python scripts/wincode_api.py \
  --path '/open-api/skills?sortBy=name&sortOrder=asc&search=&page=1&pageSize=20'
```

### 查询 mcp

```bash
python scripts/wincode_api.py \
  --path '/open-api/mcp?sortBy=name&search=&page=1&pageSize=20&isLoggedIn=true'
```

### 读取某个 Skill 的 SKILL.md

```bash
python scripts/wincode_api.py --path '/open-api/skills/trace-analysis/items?itemPath=/SKILL.md'
```

### 下载 Skill 包

```bash
python scripts/wincode_api.py \
  --path '/open-api/skills/trace-analysis/download' \
  --download ~/Downloads/trace-analysis.zip
```

如果该接口返回 `500 {"error":"Failed to download repository"}`，改用 TFS Git 仓库下载：

```bash
source ~/.zshrc
AUTH=$(printf ':%s' "$TFS_PAT" | base64)
git -c http.extraheader="Authorization: Basic $AUTH" clone \
  'http://tfs2018-web.winning.com.cn:8080/tfs/WinCode/Skill/_git/trace-analysis' \
  ~/Downloads/WinCode技能下载/trace-analysis
```

### 查看某个 MCP 详情

```bash
python scripts/wincode_api.py --path '/open-api/mcp/6?isLoggedIn=true'
```

### 获取 MCP 文件清单

```bash
# 注意：该接口在当前 Bearer Token 方式下会返回 401，需先确认是否需要浏览器登录态
python scripts/wincode_api.py \
  --method POST \
  --path '/open-api/mcp/6/download'
```

## 注意事项

- 若响应是 HTML，通常命中了页面，不是真实 API。
- 若要读取仓库文件内容，优先尝试 `items?itemPath=`；若要遍历目录，尝试 `items?path=`。
- 对 Skills 和 MCP 的点赞/收藏属于写操作，执行前要确认用户意图。
- 下载默认输出到 `~/Downloads/`。
- Skill 上传流程涉及 TFS Git，不要误判成 WinCode Web 文件上传。

## 关联文件

- `scripts/wincode_api.py`：WinCode 通用认证调用脚本
- `references/接口探测说明.md`：WinCode 页面/API 探测方法与已确认接口
- `references/skills-download-and-ranking.md`：Skills 下载失败回退到 TFS Git 的处理方式，以及“按下载量前 N”需要本地二次排序的说明
- `templates/调用示例.sh`：常用命令模板
