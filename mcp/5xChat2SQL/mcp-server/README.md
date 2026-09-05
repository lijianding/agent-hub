# MCP Server for SQL Server View Generator

## 项目概述

MCP (Management Control Plane) Server 是一个基于 FastAPI 的后端服务，用于：
- 自动生成 SQL Server 视图和存储过程
- 提供通用 SQL 查询 API（仅 SELECT）
- 连接本地 SQL Server 数据库执行查询
- 作为技能（skills）的数据库连接网关

## 技术栈

- **后端框架**: FastAPI
- **数据库**: SQL Server (pyodbc)
- **AI 集成**: OpenAI API
- **数据处理**: pandas
- **配置管理**: Pydantic Settings
- **测试**: pytest

## 项目结构

```
mcp-server/
├── src/             # 源代码
│   ├── api/         # API 端点
│   │   └── endpoints/
│   │       ├── query.py          # 通用 SQL 查询 API
│   │       ├── views.py          # 视图生成
│   │       ├── stored_procedures.py  # 存储过程
│   │       ├── validation.py     # 数据验证
│   │       └── upload.py         # 文档上传
│   ├── services/    # 业务逻辑
│   │   ├── query_service.py      # 查询服务（安全校验）
│   │   ├── db_service.py         # 数据库服务
│   │   └── ...
│   └── config/      # 配置
│       └── settings.py
├── .env             # 环境配置（包含数据库密码）
├── main.py          # 主入口
└── README.md        # 项目文档
```

## 可移植知识档案

SQL 生成所需的表结构、字段说明、关联关系、查询模板和历史 SQL 资产统一沉淀在 `knowledge/`：

```text
knowledge/
├── common/                 # 跨客户复用的 HIS/CIS/医保字典及查询规则
├── customer-current/       # 当前客户数据库快照
│   ├── metadata/           # dict_* 元数据 JSON
│   ├── objects/            # 存储过程、视图、函数、触发器及历史版本
│   └── query-assets/       # 上传/整理的历史 SQL 资产
├── customer-template/      # 新客户适配层模板
├── import/                 # 元数据导入说明
└── security/               # 独立连接配置模板和脱敏规则
```

导出当前客户知识快照：

```bash
python scripts/export_knowledge_archive.py --output knowledge/customer-current
```

导出脚本在运行时读取 `DB_SERVER`、`DB_PORT`、`DB_NAME`、`DB_USER`、`DB_PASSWORD`，连接信息不会写入档案；档案只包含数据库对象定义和元数据，不包含患者或业务明细数据。`objects/` 中的 `_bak_` 和日期版本用于审计与回滚，必须保留。

迁移到其他客户时，先执行 `scripts/init_schema.sql`，再导入通用字典和目标客户元数据；客户专属对象必须经过审核和验证后再部署。详见 [`knowledge/README.md`](knowledge/README.md) 和 [`knowledge/import/README.md`](knowledge/import/README.md)。

## 外部 AI 数据脱敏

所有发送到外部 AI 的提示词统一经过 `src/utils/data_sanitizer.py`，并由 `AIService.generate_sql()` 作为唯一外发边界强制调用。当前规则包括：

- 姓名替换为“张某/李某”或 `[REDACTED_PERSONAL_DATA]`；身份证号、住院号、病历号不发送原值；
- 手机、固定电话、微信、QQ、联系人账号替换为 `联系方式A`；邮箱替换为 `邮箱A`；
- 家庭住址、现住址、工作地址、户籍地址替换为 `地址A` 或“某省某市某区”，不保留门牌号、楼栋、单元；
- IP/端口替换为 `10.x.x.x`；密码、Token、API Key、数据库凭据替换为 `[REDACTED_SECRET]`；
- 表名、字段名、SQL 结构和业务规则保留，以确保 AI 仍可生成可执行 SQL；
- 脱敏后仍检测到个人标识或凭据时，调用失败并拒绝外发（fail closed）。

脱敏测试：

```bash
pytest -q tests/test_data_sanitizer.py
```

## 功能特性

1. **通用 SQL 查询 API**: 执行 SELECT 查询（强制安全限制）
2. **SQL 视图生成**: 根据接口文档和数据字典自动生成 SQL Server 视图
3. **存储过程生成**: 支持生成复杂的存储过程
4. **数据库连接**: 连接本地 SQL Server 数据库执行查询
5. **数据验证**: 验证生成的视图和存储过程的数据准确性
6. **AI 辅助**: 使用 OpenAI API 优化 SQL 生成
7. **RESTful API**: 提供标准的 RESTful 接口

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境

1. 复制 `.env.example` 文件为 `.env`
2. 配置数据库连接信息：

```env
# Database settings
DB_SERVER=172.16.102.43
DB_PORT=1433
DB_NAME=THIS4
DB_USER=hlsa
DB_PASSWORD=your_password
DB_ENCRYPT=yes
DB_TRUST_SERVER_CERTIFICATE=yes
```

3. 配置服务端口（默认 8001）：

```env
HOST=0.0.0.0
PORT=8001
```

### 启动服务

```bash
python main.py
```

服务将在 `http://localhost:8001` 运行，API 文档可通过 `http://localhost:8001/docs` 访问。

## API 端点

### 通用查询 API（新增）

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/query/execute` | POST | 执行 SQL 查询（仅 SELECT） |
| `/api/query/schema` | GET | 获取表结构信息 |
| `/api/query/object-definition` | GET | 获取对象定义 |
| `/api/query/search` | GET | 搜索数据库对象 |

### 查询 API 请求示例

```bash
# 执行查询
curl -X POST http://localhost:8001/api/query/execute \
  -H "Content-Type: application/json" \
  -d '{"sql":"SELECT TOP 10 * FROM SF_BRJSK","top":500,"timeout":30}'

# 获取表结构
curl http://localhost:8001/api/query/schema?table_name=SF_BRJSK

# 搜索对象
curl http://localhost:8001/api/query/search?keyword=SF_
```

### 安全限制

- **仅允许 SELECT 语句**：禁止 INSERT/UPDATE/DELETE/DDL
- **强制 TOP 限制**：默认 500，最大 10000
- **查询超时控制**：默认 30 秒，最大 300 秒
- **参数化查询**：支持防止 SQL 注入

### 查询表锁规则

- 生成只读 SQL 时，真实业务表在 `FROM`/`JOIN` 后默认使用 `WITH (NOLOCK)`，降低读操作阻塞业务写入。
- `NOLOCK` 可能产生脏读、重复读或幻读；财务对账、结算、库存扣减、医保上传等强一致场景禁止自动添加。
- 不对写操作目标表、CTE、临时表、表变量或派生表强行添加表提示。

### 其他 API

- **POST /api/views/generate**: 生成 SQL 视图
- **POST /api/views/execute**: 执行 SQL 视图
- **GET /api/views/list**: 列出所有视图
- **POST /api/stored-procedures/generate**: 生成存储过程
- **POST /api/stored-procedures/execute**: 执行存储过程
- **GET /api/stored-procedures/list**: 列出所有存储过程
- **POST /api/validation/validate**: 验证数据
- **POST /api/upload/document**: 上传接口文档
- **POST /api/upload/dictionary**: 上传数据字典

## 作为技能数据库网关

本服务可作为其他技能（skills）的数据库连接网关，技能通过 HTTP 调用本服务执行查询，无需直接存储数据库密码。

### 集成方式

技能使用共享库 `mcp_client.py`：

```python
from mcp_client import create_client

client = create_client(base_url="http://localhost:8001")

# 执行查询
result = client.execute_query("SELECT TOP 10 * FROM SF_BRJSK")
print(result.rows)
```

### 已集成的技能

- **5xhis-chat-SQL**: HIS SQL 查询生成技能
- **5xhis-amount-check**: HIS 财务对账分析技能

## 测试

运行测试：

```bash
pytest
```

## 部署

### 本地开发

```bash
python main.py
```

### 生产环境

```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

## 许可证

MIT License

## 存储过程管理规范

### 存储过程与查询视图书写规范

- `CREATE/ALTER PROCEDURE`、`CREATE/ALTER VIEW` 的 `AS` 后必须包含统一说明头，逐输出字段必须保留同行接口注释。
- 输出字段注释根据接口文档或需求文档直接写内容，基础格式为 `-- <字段说明或含义>；<数据类型及长度>`。
- 文档明确提供值域时追加 `；<值域名称>`；没有值域时省略，不写“无”。例如：`-- 性别；字符型(3)；7.14 性别（gend）`。
- `CASE WHEN` 生成字典代码或名称时继续直接追加代码内容，例如：`-- 性别；字符型(3)；7.14 性别（gend）；1=男；2=女；9=未说明；代码；必填`。
- 每条字段注释末尾必须追加代码标识和必填状态，例如：`；代码；必填`、`；非代码；非必填`。
- 注释不得出现“字段说明、字段含义、数据类型、字段类型、值域名称、值域字典、值域明细”等标签字样，也不得添加来源或统计口径标签。
- SQL 关键字、数据类型、标准函数和日期部分统一大写；数据库对象名、字段名、参数名和别名保持原始大小写。
- 统一使用 4 个空格缩进，禁止 Tab、行尾空格和连续空行；`BEGIN/END`、查询子句、连接条件及 `CASE WHEN` 按逻辑层级对齐。
- 每个接口输出字段独占一行；`FROM/JOIN/WHERE/GROUP BY/ORDER BY` 等子句分别按层级书写，不把不同层级的多条语句压缩到同一行。
- 在保证字段名称、顺序、数量、类型、长度、值域和业务逻辑不变的前提下，以最少代码、最简洁表达式和最少必要行数实现需求。
- 同功能优先使用直接业务表查询、清晰 JOIN、WHERE 和聚合；尽量不使用无必要的标量子查询、派生表、重复 CTE、`IN (SELECT ...)` 或 `APPLY (SELECT ...)`。
- 聚合、去重、TOP 1、EXISTS 或关联范围确有语义需要时可以保留嵌套查询，但应控制层级并避免重复包装。
- 删除无效注释代码、未使用变量、重复表达式、重复查询和无必要的临时表；禁止为一次查询增加无必要的过程、视图或中间层。
- 接口存储过程默认直接查询业务表，禁止嵌套调用其他存储过程；仅明确要求或保留原逻辑时可按规范注明嵌套依据。
- 生成或修改后的过程、视图 DDL 必须通过服务端格式和文档化校验后才能执行。

### ALTER 前自动备份

**修改（ALTER）存储过程前，必须先备份原版本。**

备份命名规则：
```
原存储过程名 + '_' + 日期时间（YYYYMMDD）
```

示例：
- 原 SP：`usp_his_tcm_GetOrdersInfo`
- 备份 SP：`usp_his_tcm_GetOrdersInfo_20260731`

备份 SQL：
```sql
-- 1. 获取原 SP 定义
EXEC sp_helptext @objname = 'usp_his_tcm_GetOrdersInfo'

-- 2. 创建备份（将 CREATE PROC 改为 CREATE PROC ..._YYYYMMDD）
-- 3. 执行 ALTER PROC 部署新版本
```

备份版本永久保留，不自动删除，用于回滚和审计。
