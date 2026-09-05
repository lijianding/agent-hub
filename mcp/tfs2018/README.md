# TFS MCP Server

TFS 2018 MCP Server for Claude - 卫宁健康 WINNING-6.0 团队

## 安装

### 全局安装（推荐）

```bash
# 从本地目录安装
npm install -g E:/develop/mcp/tfs-mcp

# 或者发布到 npm 后
npm install -g @winning/tfs-mcp
```

### 本地开发

```bash
cd E:/develop/mcp/tfs-mcp
npm install
npm run build
```

## 配置

### 获取 PAT

在 TFS 中创建令牌：用户设置 -> 安全 -> 个人访问令牌

## Claude Code 配置

在 `~/.claude.json` 的 `mcpServers` 中添加：

```json
"tfs-mcp": {
  "command": "node",
  "args": ["E:/develop/mcp/tfs-mcp/dist/index.js"],
  "env": {
    "TFS_URL": "http://tfs2018-web.winning.com.cn:8080/tfs",
    "TFS_PAT": "your-personal-access-token",
    "TFS_COLLECTION": "WINNING-6.0"
  }
}
```
## 可用工具

### 工作项查询（5个）

| 工具名称 | 描述 |
|----------|------|
| `tfs_get_workitem` | 获取工作项详情 |
| `tfs_get_my_tasks` | 查询我的任务 |
| `tfs_get_relations` | 获取父子关系 |
| `tfs_get_bugs` | 查询开放 Bug |
| `tfs_get_recent_resolved` | 最近解决的工作项 |

### 工作项更新（5个）

| 工具名称 | 描述 |
|----------|------|
| `tfs_update_workitem` | 更新工作项字段 |
| `tfs_add_tags` | 添加标签 |
| `tfs_change_state` | 更改状态 |
| `tfs_assign` | 指派工作项 |
| `tfs_add_comment` | 添加评论 |

### 附件管理（3个）

| 工具名称 | 描述 |
|----------|------|
| `tfs_list_attachments` | 列出附件 |
| `tfs_download_attachments` | 下载附件 |
| `tfs_upload_attachment` | 上传附件 |

### 集合管理（3个）

| 工具名称 | 描述 |
|----------|------|
| `tfs_list_collections` | 列出集合 |
| `tfs_set_collection` | 设置默认集合 |
| `tfs_get_current_collection` | 获取当前集合 |

### Git 相关（2个）

| 工具名称 | 描述 |
|----------|------|
| `tfs_list_repos` | 列出 Git 仓库 |
| `tfs_get_commits` | 获取提交记录 |

### 配置管理（1个）

| 工具名称 | 描述 |
|----------|------|
| `tfs_update_token` | 更新令牌 |

## 使用示例

### 获取工作项详情

```
用户: 帮我查看工作项 135557 的详情
```

### 查询我的任务

```
用户: 查看分配给我的任务
```

### 下载附件

```
用户: 下载工作项 135557 的附件到 PRD 目录
```

### 更新令牌

```
用户: 我的 TFS 令牌过期了，请更新为新令牌 xxx
```

## 集合列表

- `WINNING-6.0` - 主集合
- `WN_TECH` - 技术平台集合
- `wn_his` - HIS产品集合
- `WN_PH-Platform` - 公共卫生平台集合

## 故障排除

### 令牌无效或权限不足

使用 `tfs_update_token` 工具更新令牌：

```
用户: 使用 tfs_update_token 更新令牌为新的值
```

### 配置文件位置

配置文件位于：`~/.tfs/config.json`

### 调试模式

设置环境变量启用调试日志：

```bash
export TFS_DEBUG=true
```

## 开发

```bash
# 安装依赖
npm install

# 编译
npm run build

# 监听模式
npm run dev

# 运行
npm start
```

## License

MIT
