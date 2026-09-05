# MCP Server 共享配置指南

## 1. 服务器基本信息

### 1.1 服务器IP地址及端口号
- **IP地址**: `localhost` 或 `127.0.0.1`（本地访问）
- **局域网IP**: 运行 `ifconfig | grep inet` 查看本地局域网IP（如 `192.168.1.x`）
- **端口号**: `8000`

### 1.2 访问协议
- **协议**: HTTP
- **默认URL**: `http://localhost:8000`

### 1.3 服务器状态检查方法

**方法一：通过浏览器访问**
1. 打开浏览器
2. 访问 `http://localhost:8000`
3. 预期结果：显示服务器欢迎信息，包含版本号和文档链接

**方法二：使用 curl 命令**
```bash
curl http://localhost:8000
```
**预期输出**:
```json
{"message": "Welcome to MCP Server", "version": "1.0.0", "docs": "/docs"}
```

## 2. 客户端连接配置步骤

### 2.1 网络环境要求及检查方法

**网络要求**:
- 客户端与服务器在同一局域网内
- 网络防火墙允许端口 8000 通信

**检查方法**:
```bash
# 检查服务器是否运行
ping <服务器IP>

# 检查端口是否开放
telnet <服务器IP> 8000
```

**预期结果**:
- Ping 命令成功响应
- Telnet 命令能够连接到端口 8000

### 2.2 防火墙设置指南

**macOS 防火墙设置**:
1. 打开「系统偏好设置」→「安全性与隐私」→「防火墙」
2. 点击「防火墙选项」
3. 点击「+」按钮，添加运行 MCP Server 的应用程序
4. 确保允许传入连接

**Windows 防火墙设置**:
1. 打开「控制面板」→「系统和安全」→「Windows Defender 防火墙」
2. 点击「高级设置」
3. 点击「入站规则」→「新建规则」
4. 选择「端口」→「下一步」
5. 选择「TCP」，输入「8000」→「下一步」
6. 选择「允许连接」→「下一步」
7. 选择适用的网络类型→「下一步」
8. 命名规则（如「MCP Server」）→「完成」

### 2.3 客户端 hosts 文件配置方法

**如需使用自定义域名访问**:
1. 编辑 hosts 文件：
   - macOS: `/etc/hosts`
   - Windows: `C:\Windows\System32\drivers\etc\hosts`

2. 添加以下条目：
```
<服务器IP>    mcp-server.local
```

3. 保存文件并刷新 DNS 缓存：
   - macOS: `sudo dscacheutil -flushcache`
   - Windows: `ipconfig /flushdns`

### 2.4 连接测试方法及验证步骤

**测试连接**:
```bash
# 使用 curl 测试基本连接
curl http://<服务器IP>:8000

# 测试 API 端点
curl http://<服务器IP>:8000/api/views/list
```

**验证步骤**:
1. 访问 API 文档：`http://<服务器IP>:8000/docs`
2. 尝试调用任意 API 端点
3. 检查响应状态码是否为 200

## 3. 接口文档访问指南

### 3.1 接口文档完整访问路径
- **API 文档 URL**: `http://<服务器IP>:8000/docs`
- **ReDoc 文档 URL**: `http://<服务器IP>:8000/redoc`

### 3.2 接口认证方式及所需凭证

**当前版本认证方式**:
- 无认证（开发环境）
- 生产环境可配置 API Key 认证

**未来认证配置**:
1. 在 `.env` 文件中添加：
   ```
   API_KEY=your_api_key
   ```

2. 在 API 请求中添加头部：
   ```
   Authorization: Bearer <API_KEY>
   ```

### 3.3 接口调用示例

**示例 1: 生成 SQL 视图**

- **请求方法**: POST
- **URL**: `http://<服务器IP>:8000/api/views/generate`
- **请求头**:
  ```
  Content-Type: application/json
  ```
- **请求体**:
  ```json
  {
    "interface_document_id": "document_example.json",
    "data_dictionary_id": "dictionary_example.json",
    "table_names": ["users", "orders"],
    "view_name": "vw_user_orders",
    "description": "User orders view"
  }
  ```
- **响应示例**:
  ```json
  {
    "view_name": "vw_user_orders",
    "sql": "CREATE VIEW dbo.vw_user_orders AS SELECT ...",
    "status": "success",
    "message": "View generated successfully"
  }
  ```

**示例 2: 执行 SQL 视图**

- **请求方法**: POST
- **URL**: `http://<服务器IP>:8000/api/views/execute`
- **请求体**:
  ```json
  {
    "view_name": "vw_user_orders",
    "limit": 10
  }
  ```
- **响应示例**:
  ```json
  {
    "view_name": "vw_user_orders",
    "rows": [...],
    "count": 10,
    "status": "success"
  }
  ```

## 4. SQL Server 数据库连接配置

### 4.1 数据库服务器地址及端口
- **服务器地址**: `localhost` 或 `<数据库服务器IP>`
- **端口**: `1433`

### 4.2 数据库名称
- **默认数据库**: `your_database`
- **配置位置**: `.env` 文件中的 `DB_NAME` 字段

### 4.3 认证方式
- **默认认证**: SQL Server 身份验证
- **配置位置**: `.env` 文件中的 `DB_USER` 和 `DB_PASSWORD` 字段

### 4.4 连接字符串示例

**Python (pyodbc)**:
```python
connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};")
    "SERVER=localhost,1433;"
    "DATABASE=your_database;"
    "UID=sa;"
    "PWD=your_password"
)
```

**SQL Server Management Studio**:
- 服务器名称: `localhost,1433`
- 身份验证: SQL Server 身份验证
- 登录名: `sa`
- 密码: `your_password`

### 4.5 权限说明及访问限制

**默认权限**:
- `sa` 用户具有数据库管理员权限
- 可执行所有 SQL 操作，包括创建视图和存储过程

**安全建议**:
- 生产环境应使用具有适当权限的专用数据库用户
- 限制用户权限，仅授予必要的操作权限

## 5. 视图脚本输出配置

### 5.1 视图脚本默认输出路径
- **默认路径**: `./uploads`
- **配置位置**: `.env` 文件中的 `UPLOAD_DIR` 字段

### 5.2 自定义输出路径设置方法

1. 编辑 `.env` 文件：
   ```
   UPLOAD_DIR=/path/to/custom/directory
   ```

2. 确保目录存在且具有写入权限：
   ```bash
   mkdir -p /path/to/custom/directory
   chmod 755 /path/to/custom/directory
   ```

### 5.3 脚本文件命名规范

**视图脚本**:
- 格式: `view_<view_name>_<timestamp>.sql`
- 示例: `view_vw_user_orders_20260409_123456.sql`

**存储过程脚本**:
- 格式: `proc_<procedure_name>_<timestamp>.sql`
- 示例: `proc_get_user_orders_20260409_123456.sql`

### 5.4 脚本生成及导出步骤

**通过 API 生成**:
1. 调用 `/api/views/generate` 接口生成视图
2. 从响应中获取 SQL 脚本
3. 将脚本保存到本地文件

**通过命令行导出**:
```bash
# 导出所有视图脚本
python scripts/export_views.py --output /path/to/output

# 导出特定视图
python scripts/export_views.py --view vw_user_orders --output /path/to/output
```

**预期结果**:
- 脚本文件保存在指定目录
- 文件包含完整的 CREATE VIEW 语句
- 脚本可直接在 SQL Server 中执行

## 6. 常见问题及解决方案

### 6.1 服务器启动失败

**症状**:
- 端口 8000 已被占用
- 依赖包缺失

**解决方案**:
- 检查端口占用：`lsof -i :8000`
- 安装缺失依赖：`pip3 install -r requirements.txt`
- 尝试使用不同端口：`uvicorn main:app --port 8001`

### 6.2 数据库连接失败

**症状**:
- 无法连接到 SQL Server
- 认证失败

**解决方案**:
- 检查 SQL Server 服务是否运行
- 验证连接字符串中的服务器地址和端口
- 确认用户名和密码正确
- 检查防火墙是否允许 SQL Server 端口通信

### 6.3 客户端无法访问服务器

**症状**:
- 浏览器无法访问 API 文档
- curl 命令返回连接错误

**解决方案**:
- 检查服务器是否正在运行
- 验证客户端与服务器在同一网络
- 检查防火墙设置
- 尝试使用服务器的局域网 IP 而非 localhost

### 6.4 视图生成失败

**症状**:
- API 返回 500 错误
- 生成的 SQL 语法错误

**解决方案**:
- 检查接口文档和数据字典格式
- 验证 AI 服务配置
- 查看服务器日志获取详细错误信息

## 7. 维护与监控

### 7.1 服务器日志

**查看实时日志**:
```bash
uvicorn main:app --reload
```

**查看历史日志**:
- 日志文件位置：`./logs/server.log`

### 7.2 性能监控

**监控服务器资源**:
```bash
# 查看 CPU 和内存使用情况
top -p $(pgrep -f uvicorn)

# 查看网络流量
iftop
```

### 7.3 定期维护

**建议维护任务**:
- 每周备份数据库
- 每月更新依赖包
- 每季度检查服务器安全配置

## 8. 版本控制与更新

### 8.1 版本管理

**查看当前版本**:
- 访问 `http://<服务器IP>:8000`
- 查看响应中的 version 字段

### 8.2 更新步骤

1. 停止当前服务器
2. 拉取最新代码
3. 更新依赖：`pip3 install -r requirements.txt`
4. 启动服务器：`uvicorn main:app --reload`

## 9. 联系方式

**技术支持**:
- 邮箱：support@example.com
- 电话：123-456-7890
- 文档：`http://<服务器IP>:8000/docs`

---

**文档版本**: 1.0.0  
**更新日期**: 2026-04-09  
**适用版本**: MCP Server v1.0.0
