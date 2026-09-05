# 5xChat2SQL MCP 配置指南

## 目录结构

```
5xChat2SQL/
├── mcp-server/          # FastAPI 原始服务
│   ├── main.py          # FastAPI 入口
│   ├── requirements.txt
│   └── ...
└── mcp-wrapper/         # MCP 包装器（新增）
    ├── mcp_server.py    # MCP 服务器脚本
    ├── requirements.txt # MCP SDK 依赖
    ├── start_mcp.bat    # Windows 启动脚本
    ├── start_mcp.sh     # Linux/macOS 启动脚本
    └── README.md        # 本文档
```

---

## 步骤 1：安装 MCP SDK 依赖

```bash
cd D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper
pip install -r requirements.txt
```

---

## 步骤 2：启动 FastAPI 服务（必须先启动）

MCP 包装器依赖 FastAPI 服务，必须先启动：

```bash
cd D:\agent-hub\mcp\5xChat2SQL\mcp-server

# 1. 配置数据库连接
copy .env.example .env
# 编辑 .env 文件，设置数据库连接信息

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
python main.py
```

服务将在 `http://localhost:8000` 运行。

---

## 步骤 3：配置 Claude Code MCP

### 方法 A：通过配置文件添加

找到 Claude Code 的配置文件：
- **Windows**: `C:\Users\<用户名>\.claude\settings.json`
- **macOS/Linux**: `~/.claude/settings.json`

添加以下配置：

```json
{
  "mcpServers": {
    "5xChat2SQL": {
      "command": "python",
      "args": ["D:\\agent-hub\\mcp\\5xChat2SQL\\mcp-wrapper\\mcp_server.py"],
      "env": {}
    }
  }
}
```

### 方法 B：通过 Claude Code CLI 添加

在 Claude Code 中运行：

```bash
/mcp add 5xChat2SQL python D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper\mcp_server.py
```

---

## 步骤 4：配置 Codebuddy MCP

### 方法 A：通过配置文件添加

找到 Codebuddy 的 MCP 配置文件（通常在用户配置目录），添加：

```json
{
  "mcpServers": {
    "5xChat2SQL": {
      "command": "python",
      "args": ["D:\\agent-hub\\mcp\\5xChat2SQL\\mcp-wrapper\\mcp_server.py"],
      "env": {}
    }
  }
}
```

### 方法 B：通过 Codebuddy 界面添加

如果 Codebuddy 有 MCP 配置界面：
1. 打开 MCP 设置
2. 添加新服务器
3. 名称: `5xChat2SQL`
4. 命令: `python`
5. 参数: `D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper\mcp_server.py`

---

## 可用工具列表

配置完成后，你将获得以下 MCP 工具：

| 工具名称 | 功能描述 |
|---------|---------|
| `generate_sql_view` | 生成 SQL Server 视图 |
| `execute_sql_view` | 执行视图并获取数据 |
| `list_views` | 列出所有视图 |
| `generate_stored_procedure` | 生成存储过程 |
| `list_stored_procedures` | 列出所有存储过程 |
| `validate_data` | 验证数据准确性 |
| `upload_document` | 上传接口文档 |
| `check_server_status` | 检查服务状态 |

---

## 使用示例

在 Claude Code 中使用：

```
请使用 generate_sql_view 工具生成一个名为 vw_user_orders 的视图，
基于 users 和 orders 表。
```

---

## 故障排查

### 问题 1：无法连接到 FastAPI 服务

**症状**: MCP 工具调用返回连接错误

**解决方案**:
1. 确保 FastAPI 服务已启动: `http://localhost:8000`
2. 检查端口是否被占用
3. 查看 FastAPI 日志是否有错误

### 问题 2：MCP SDK 安装失败

**症状**: pip install mcp 失败

**解决方案**:
```bash
# 使用官方 MCP SDK
pip install mcp --upgrade

# 或使用 Anthropic MCP SDK
pip install anthropic-mcp
```

### 问题 3：数据库连接失败

**症状**: FastAPI 服务无法连接 SQL Server

**解决方案**:
1. 检查 `.env` 文件中的数据库配置
2. 确保 SQL Server 服务已启动
3. 检查防火墙是否允许端口 1433

---

## 注意事项

⚠️ **重要提醒**:

1. **必须先启动 FastAPI 服务**: MCP 包装器只是一个代理，实际功能由 FastAPI 服务提供
2. **数据脱敏**: 所有数据库查询请遵循项目全局配置中的脱敏规则
3. **安全配置**: 生产环境请配置 API Key 认证

---

## 更新日期

**2026-06-25**