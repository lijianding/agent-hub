# 5xHIS Chat SQL

用于根据 `references/` 下的数据字典/业务说明和 `sql/` 下的历史 SQL 示例，分析 5xHIS/卫宁 SQL Server 后台表结构及表关联逻辑，再按中文医院统计、医保飞检、运营分析需求生成 T-SQL，并在有连接配置时校验脚本。

## 文件结构

```text
5xhis-chat-SQL/
├── SKILL.md                  # 技能入口，给 Codex/Agent 读取
├── README.md                 # 人类维护说明
├── agents/openai.yaml        # 技能 UI 元信息
├── scripts/
│   ├── validate_sqlserver.py # SQL Server 语法/编译/抽样校验
│   └── convert_sources_to_md.py # 按需把原始资料生成 Markdown 索引
├── references/
│   ├── business/             # 已整理的业务表、视图关系、场景分析
│   ├── raw/                  # 原始 CSV/TXT/XLSX/DOC 数据字典和导出资料
│   ├── source-files.md       # 数据字典、业务资料、SQL 示例的选择说明
│   ├── nl-to-sql-workflow.md # 先分析表结构/关联，再生成 SQL 的工作流
│   └── sqlserver-validation.md # SQL Server 校验说明
└── sql/                      # 用于反推关联逻辑的历史 SQL 查询和存储过程示例
```

## 核心使用方式

1. 先从 `references/business/` 和 `references/raw/` 查找表、字段、视图和业务含义。
2. 再从 `sql/` 查找相似 SQL，归纳连接键、过滤条件、日期字段和统计口径。
3. 根据用户需求生成 SQL Server/T-SQL。
4. 如已配置连接信息，用 `scripts/validate_sqlserver.py` 做 `parse`、`noexec` 或 `sample` 校验。

## SQL Server 连接配置

`validate_sqlserver.py` 使用环境变量读取连接信息。推荐使用以下三种方式之一。

### 方式一：完整 ODBC 连接串

```bash
export SQLSERVER_CONN_STR="DRIVER={ODBC Driver 18 for SQL Server};SERVER=127.0.0.1,1433;DATABASE=HIS;UID=sa;PWD=你的密码;Encrypt=yes;TrustServerCertificate=yes"
```

### 方式二：DSN

```bash
export SQLSERVER_DSN="his_dsn"
export SQLSERVER_DATABASE="HIS"
export SQLSERVER_USER="sa"
export SQLSERVER_PASSWORD="你的密码"
```

### 方式三：拆分配置

```bash
export SQLSERVER_HOST="127.0.0.1"
export SQLSERVER_PORT="1433"
export SQLSERVER_DATABASE="HIS"
export SQLSERVER_USER="sa"
export SQLSERVER_PASSWORD="你的密码"
export SQLSERVER_DRIVER="ODBC Driver 18 for SQL Server"
export SQLSERVER_ENCRYPT="yes"
export SQLSERVER_TRUST_CERT="yes"
```

优先级：`SQLSERVER_CONN_STR` > `SQLSERVER_DSN` > 拆分配置。

## 校验 SQL

```bash
python3 scripts/validate_sqlserver.py --sql /path/query.sql --mode parse
python3 scripts/validate_sqlserver.py --sql /path/query.sql --mode noexec
python3 scripts/validate_sqlserver.py --sql /path/query.sql --mode sample --max-rows 20
```

模式说明：

- `parse`: 只做 SQL Server 语法解析。
- `noexec`: 编译 SQL 但不执行，默认推荐。
- `sample`: 实际执行只读查询并限制返回行数。

`sample` 会拒绝明显包含写入、DDL、存储过程执行等关键词的 SQL。生产库上建议先用 `parse` 或 `noexec`。

## 依赖

需要 Python 3。连 SQL Server 时还需要：

```bash
python3 -m pip install pyodbc
```

本机还需要安装 Microsoft ODBC Driver for SQL Server，驱动名通常是 `ODBC Driver 18 for SQL Server`。

## 原始资料转 Markdown

默认不保留生成文件。需要临时查看 CSV/TXT/XLSX 的可读索引时执行：

```bash
python3 scripts/convert_sources_to_md.py
```

生成结果在 `references/generated/`，用完可删除。
