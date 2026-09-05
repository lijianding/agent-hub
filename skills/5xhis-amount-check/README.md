# 5xhis-amount-check

HIS 财务数据对账分析技能，支持 SQL Server 数据库连接与查询执行。

## 功能

| 能力 | 说明 |
|------|------|
| 数据库连接 | 连接池管理、自动重连、状态检测 |
| 存储过程交叉比对 | 调用两个存储过程，关联比对差异 |
| 数据集关联比对 | 主明细勾稽、HIS-医保勾稽、支付分解勾稽 |
| 差异原因定位 | 8步定位流程，定位到表/字段/存储过程 |

## 输入

| 参数 | 说明 |
|------|------|
| 比对对象 | 报表A vs 报表B，或存储过程A vs 存储过程B |
| 时间范围 | 开始日期、结束日期 |
| 机构科室 | 涉及范围 |
| 金额类型 | 总金额/自费/医保/账户/现金 |
| 数据来源 | 生产库/报表库/医保平台 |

## 输出

- 范围确认摘要
- 比对方式说明
- 差异分析结果
- 差异原因定位
- 涉及 SQL
- 表结构依据
- 风险提示
- 结论和建议

## 配置

### 步骤一：创建配置文件

```bash
cp config/database.example.yaml config/database.local.yaml
```

### 步骤二：填写连接信息

```yaml
server:
  host: "sqlserver.example.local"
  port: 1433
  application_intent: "ReadOnly"

database:
  name: "HIS"

auth:
  username: "readonly_user"
  password_env: "SQLSERVER_READONLY_PASSWORD"  # 推荐用环境变量
  # 或直接填写（仅本地私有文件）
  password: ""

pool:
  min_size: 1
  max_size: 5
  retry_count: 3

safety:
  readonly_only: true
  default_top: 500
  query_timeout_seconds: 30
```

### 步骤三：设置环境变量

```bash
export SQLSERVER_READONLY_PASSWORD="实际密码"
```

### 步骤四：安装依赖

```bash
pip install pymssql  # 或 pyodbc
pip install pyyaml pandas
```

## 使用

### Python 调用

```python
from scripts.db_connection import get_manager, test_connection
from scripts.query_analyzer import QueryAnalyzer, format_result

# 测试连接
result = test_connection('config/database.local.yaml')
print(result)

# 获取连接管理器
manager = get_manager('config/database.local.yaml')
analyzer = QueryAnalyzer(manager)

# 执行勾稽校验
result = analyzer.check_master_detail_mz('2026-01-01', '2026-01-31')
print(format_result(result))

# 按日期筛选
result = analyzer.filter_by_date_range(
    'SF_BRJSK', 'sfrq', '2026-01-01', '2026-01-31',
    fields=['sjh', 'hzxm', 'zje', 'sfrq']
)

# 按科室聚合
result = analyzer.aggregate_by_field(
    'SF_BRJSK', 'ksdm', 'zje',
    '2026-01-01', '2026-01-31', 'sfrq'
)
```

### 使用流程

```
配置连接 → 测试连接 → 选择比对方式 → 执行勾稽校验 → 定位差异原因 → 输出报告
```

## 安全约束

- 只读查询，不自动执行
- 必须带 WHERE + TOP（≤100行）
- 禁止写操作/DDL/高权限操作
- 查询前输出风险评估
- 等待用户确认后执行

## 目录结构

```
5xhis-amount -check/
├── SKILL.md              # 技能定义
├── README.md             # 本文档
├── config/
│   ├── database.example.yaml   # 配置模板
│   └── database.local.yaml     # 本地配置（不提交）
├── scripts/
│   ├── db_connection.py        # 连接池管理
│   ├── query_analyzer.py       # 查询分析执行
│   └── README.md               # 脚本说明
├── dict/                 # 数据字典
├── references/           # 参考文档
│   ├── 财务数据勾稽关系文档.md
│   ├── 差异原因定位指南.md
│   ├── HIS总数据字典.md
│   └── production-sqlserver-safety.md
└── agents/
```

## 核心脚本

| 脚本 | 功能 |
|------|------|
| db_connection.py | 配置加载、连接池、自动重连、状态检测 |
| query_analyzer.py | 查询验证、勾稽校验、数据筛选、聚合统计 |

## 核心文档

| 文档 | 用途 |
|------|------|
| 财务数据勾稽关系文档.md | 勾稽公式、校验SQL |
| 差异原因定位指南.md | 定位流程、SQL模板 |
| HIS总数据字典.md | 表结构、字段定义 |
| production-sqlserver-safety.md | 安全约束 |
