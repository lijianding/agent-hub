# 5xChat2SQL MCP 安装完成

## ✅ 已完成的工作

### 1. MCP 包装器已创建

位置: `D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper\`

已创建文件:
- `mcp_server.py` - MCP 服务器包装器脚本
- `requirements.txt` - MCP SDK 依赖
- `start_mcp.bat` - Windows 启动脚本
- `start_mcp.sh` - Linux/macOS 启动脚本
- `README.md` - 配置指南

### 2. MCP 配置文件已创建

- `C:\Users\Admin\.mcp.json` - Claude Code 全局配置
- `D:\agent-hub\.mcp.json` - 项目目录配置

---

## 📋 接下来需要完成的步骤

### 步骤 1: 安装 MCP SDK 依赖

```bash
cd D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper
python -m pip install mcp httpx
```

### 步骤 2: 配置数据库连接

编辑 FastAPI 服务配置文件:

```bash
cd D:\agent-hub\mcp\5xChat2SQL\mcp-server
copy .env.example .env
```

编辑 `.env` 文件，设置:
- `DB_SERVER` - 数据库服务器地址
- `DB_PORT` - 数据库端口
- `DB_NAME` - 数据库名称
- `DB_USER` - 数据库用户
- `DB_PASSWORD` - 数据库密码
- `OPENAI_API_KEY` - OpenAI API 密钥（可选）

### 步骤 3: 安装 FastAPI 服务依赖

```bash
cd D:\agent-hub\mcp\5xChat2SQL\mcp-server
pip install -r requirements.txt
```

### 步骤 4: 启动 FastAPI 服务

```bash
cd D:\agent-hub\mcp\5xChat2SQL\mcp-server
python main.py
```

服务将在 `http://localhost:8000` 运行。

验证服务启动:
- 浏览器访问: `http://localhost:8000/docs`
- API 文档: `http://localhost:8000`

### 步骤 5: 在 Claude Code 中启用 MCP

重启 Claude Code 后，MCP 服务器会自动加载。

或在 Claude Code 中运行:
```
/mcp list
```

查看 MCP 服务器状态。

---

## 🔧 Codebuddy 配置

Codebuddy 的 MCP 配置方式取决于具体版本:

### 方法 A: 通过配置文件

找到 Codebuddy 的配置目录（通常在用户目录），添加:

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

### 方法 B: 通过界面配置

如果 Codebuddy 有 MCP 设置界面:
1. 打开设置
2. 找到 MCP 或插件配置
3. 添加新服务器
4. 名称: `5xChat2SQL`
5. 命令: `python`
6. 参数: `D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper\mcp_server.py`

---

## 🎯 可用的 MCP 工具

配置完成后，以下工具将在 Claude 中可用:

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

## ⚠️ 重要提示

### 1. 必须先启动 FastAPI 服务

MCP 包装器只是一个代理，实际功能由 FastAPI 服务提供。
**如果 FastAPI 服务未启动，MCP 工具将无法正常工作。**

### 2. 数据脱敏

所有数据库查询请遵循项目全局配置中的脱敏规则:
- 姓名: 张某/李某
- 身份证: 保留前6位+****
- 住院号: P0001
- 门诊号: M0001

### 3. 启动顺序

```
正确的启动顺序:
1. 安装依赖 (MCP SDK + FastAPI 依赖)
2. 配置数据库连接
3. 启动 FastAPI 服务 (端口 8000)
4. 启动 Claude Code / Codebuddy
5. MCP 自动加载并连接到 FastAPI
```

---

## 🔍 故障排查

### 问题: MCP 工具返回连接错误

**症状**: 工具调用返回 "无法连接到 FastAPI 服务"

**解决方案**:
1. 确保 FastAPI 服务已启动
2. 检查端口 8000 是否被占用
3. 验证 `http://localhost:8000` 是否可访问

### 问题: MCP SDK 安装失败

**解决方案**:
```bash
# 尝试不同的安装方式
pip install mcp
pip install anthropic-mcp
pip install httpx
```

### 问题: 数据库连接失败

**解决方案**:
1. 检查 `.env` 文件配置
2. 确保 SQL Server 服务已启动
3. 检查防火墙是否允许端口 1433

---

## 📁 文件位置总结

```
配置文件:
- C:\Users\Admin\.mcp.json (Claude Code 全局)
- D:\agent-hub\.mcp.json (项目级)

MCP 包装器:
- D:\agent-hub\mcp\5xChat2SQL\mcp-wrapper\mcp_server.py

FastAPI 服务:
- D:\agent-hub\mcp\5xChat2SQL\mcp-server\main.py
- D:\agent-hub\mcp\5xChat2SQL\mcp-server\.env
```

---

**更新日期**: 2026-06-25
**配置状态**: ✅ MCP 配置已完成，等待依赖安装和服务启动