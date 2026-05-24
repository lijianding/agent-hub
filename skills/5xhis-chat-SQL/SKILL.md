---
name: "5xhis-chat-sql"
description: "根据 references 文件夹下的数据字典、业务说明和 sql 文件夹下的 SQL Server 示例，分析 5xHIS/卫宁后台表结构、字段含义、视图来源和表关联逻辑，再按中文业务需求生成 SQL Server/T-SQL 查询或存储过程；可按配置连接 SQL Server 校验脚本。"
---

# 5xHIS Chat SQL

## 目标

先基于 `references/` 下的数据字典、业务说明、原始资料和 `sql/` 下的历史 SQL 示例，推断 SQL Server 后台的表结构、字段含义、视图来源、主外键/业务关联、常用过滤条件和统计口径；再把用户的中文统计、审计、医保飞检、运营分析需求转换为可执行的 T-SQL。当用户提供数据库连接配置时，使用脚本连接 SQL Server 校验 SQL 准确性。

## 工作流

1. **澄清业务口径**
   - 明确业务域：门诊、住院、医保、药品、医嘱、诊断、手术、检查检验、财务收费、科室/医生工作量。
   - 明确统计对象、时间范围、筛选条件、分组维度、排序方式、输出字段。
   - 如果日期字段是 HIS 字符串日期，优先使用 `YYYYMMDD` 或 `YYYYMMDDHH:MI:SS` 的原系统格式，结束日期常用 `YYYYMMDD24`。

2. **选择资料并反推数据模型**
   - 先读 [references/source-files.md](references/source-files.md) 判断该需求该查哪些资料。
   - 常见业务优先读 `references/business/*.md`，字段和表结构不确定时再检索 `references/raw/数据字典.txt`、`references/raw/HIS视图信息.txt` 或 CSV/XLSX/DOC。
   - 查相似需求时检索 `sql/*.sql`，从真实示例中归纳表别名、连接键、状态过滤、日期字段和统计口径。
   - 生成 SQL 前先形成简短的数据模型判断：核心表/视图、关键字段、关联路径、过滤条件、可能的一对多膨胀风险。

3. **基于表结构和关联逻辑生成 SQL Server SQL**
   - 输出标准 T-SQL，使用 SQL Server 函数和语法：`CONVERT`、`ISNULL`、`DATEADD`、`DATEDIFF`、`TOP`、CTE、临时表等。
   - 表别名要稳定、字段别名使用中文业务名；复杂 SQL 分段注释关键步骤。
   - 只读查询默认使用 `(NOLOCK)`，但涉及强一致对账时提醒用户可移除。
   - 默认过滤有效记录：常见为 `jlzt = 0`、医保结算成功为 `ybjszt = 2`，但必须以具体表说明或已有示例为准。
   - 同时给出“表结构/关联依据”“口径说明”和“不确定字段/需现场确认项”，不要把猜测伪装成事实。

4. **校验**
   - 无数据库连接时，做静态检查：表/字段是否来自资料、连接键是否合理、日期范围是否符合 HIS 格式、聚合是否缺少 `GROUP BY`、除法是否防零。
   - 有数据库连接时，使用 [scripts/validate_sqlserver.py](scripts/validate_sqlserver.py) 校验。
   - 校验失败后根据错误信息修正 SQL，再重复校验。

## SQL Server 校验

用户可以通过环境变量配置连接：

```bash
export SQLSERVER_HOST="127.0.0.1"
export SQLSERVER_PORT="1433"
export SQLSERVER_DATABASE="HIS"
export SQLSERVER_USER="sa"
export SQLSERVER_PASSWORD="***"
```

也支持 `SQLSERVER_DSN` 或 `SQLSERVER_CONN_STR`。执行示例：

```bash
python3 /Users/mac/skills/5xhis-chat-SQL/scripts/validate_sqlserver.py --sql /path/query.sql --mode noexec
python3 /Users/mac/skills/5xhis-chat-SQL/scripts/validate_sqlserver.py --sql /path/query.sql --mode sample --max-rows 20
```

校验模式：

- `parse`: 只做 SQL Server 语法解析，速度快，但不充分验证对象。
- `noexec`: 编译 SQL 但不返回数据，适合验证表、字段、函数、连接和语法。
- `sample`: 实际执行并限制返回行数，适合最终抽样验证；仅用于只读查询。

## 资料导航

- [references/source-files.md](references/source-files.md): 文件结构、资料类型、何时读取哪个文件。
- [references/nl-to-sql-workflow.md](references/nl-to-sql-workflow.md): 自然语言转 SQL 的详细步骤、输出格式和自检清单。
- [references/sqlserver-validation.md](references/sqlserver-validation.md): 连接配置、校验模式、常见报错处理。
- `references/business/*.md`: 已整理的业务表、视图关系和场景分析。
- `sql/*.sql`: 已验证或已沉淀的查询/存储过程示例。
- `references/raw/*`: 原始 CSV/TXT/XLSX/DOC 资料。优先按关键词读取片段，不全量加载大文件。

## 输出要求

每次交付 SQL 时，尽量包含：

1. SQL 脚本。
2. 表结构与关联依据：依赖表/视图、关键字段、连接路径、参考的数据字典或 SQL 示例。
3. 口径说明：统计范围、过滤条件、分组维度、金额/人次/次数定义。
4. 校验结果：静态检查或 SQL Server 实测结果。
5. 风险提示：字段名、状态码、归档表、医保口径、跨年数据等不确定项。

## 禁忌

- 不要凭空编造表或字段；不确定时检索资料并标注“需现场确认”。
- 不要在生产库上执行 `UPDATE`、`DELETE`、`INSERT`、`DROP`、`TRUNCATE`、`ALTER` 等写操作，除非用户明确要求且已确认环境。
- 不要把大 CSV/TXT 全量塞进回答；先转成 Markdown 索引或按关键词读取片段。
