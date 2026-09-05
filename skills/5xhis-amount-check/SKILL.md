---
name: "5xhis-amount-check"
description: "HIS 财务数据对账分析，支持数据库连接、存储过程交叉比对、数据集关联比对、差异原因定位。"
---

# 5xHIS Amount Check

## 目标

端到端 HIS 财务对账：连接数据库 → 核对金额差异 → 定位原因 → 输出可追溯报告。

## 输入参数

| 参数 | 说明 | 示例 |
|------|------|------|
| 比对对象 | 报表/存储过程名称 | 报表A vs 报表B |
| 时间范围 | 开始/结束日期 | 2026-01-01 至 2026-01-31 |
| 机构科室 | 涉及范围 | 全院/指定科室 |
| 金额类型 | 核对金额种类 | 总金额/自费/医保/账户/现金 |
| 数据来源 | 查询环境 | 生产库/报表库/医保平台 |

缺少参数时先询问，不跳过确认直接生成 SQL。

## 主逻辑

### 步骤一：连接数据库

**配置文件**: `config/database.yaml`

加载配置 → 建立连接池 → 验证连接状态 → 检测只读权限

**连接管理脚本**: `scripts/db_connection.py`
- 连接池管理（min/max/idle_timeout）
- 自动重连（retry_count/retry_delay）
- 连接状态检测（心跳验证）
- 线程安全锁机制

**使用方式**:
```python
from scripts.db_connection import get_manager, test_connection

manager = get_manager('config/database.local.yaml')
result = test_connection()  # 测试连接
```

### 步骤二：选择比对方式

| 场景 | 比对方式 | 勾稽公式 |
|------|----------|----------|
| 不同报表差异 | 存储过程交叉比对 | 结果集关联 |
| 结算明细差异 | 主明细勾稽 | `主表.zje = SUM(明细.xmje)` |
| HIS医保差异 | 跨系统勾稽 | `hiszje = medfee_sumamt` |
| 支付分解差异 | 支付类型勾稽 | `SUM(分解.je) = fund_pay_sumamt` |
| 预交金差异 | 预交金收支勾稽 | `收入 - 退款 = 冲抵 + 余额` |

### 步骤三：执行查询分析

**查询分析脚本**: `scripts/query_analyzer.py`

**能力**:
- 数据筛选：按日期范围、字段条件
- 聚合统计：GROUP BY + SUM/COUNT/AVG
- 字段关联：JOIN 多表查询
- 勾稽校验：预设校验 SQL 模板

**使用方式**:
```python
from scripts.query_analyzer import QueryAnalyzer, format_result

analyzer = QueryAnalyzer(manager)

# 执行勾稽校验
result = analyzer.check_master_detail_mz('2026-01-01', '2026-01-31')
print(format_result(result))

# 按日期筛选
result = analyzer.filter_by_date_range('SF_BRJSK', 'sfrq', '2026-01-01', '2026-01-31')

# 按科室聚合
result = analyzer.aggregate_by_field('SF_BRJSK', 'ksdm', 'zje', ...)
```

### 步骤四：差异原因定位

8 步定位流程：

```
时间口径 → 状态过滤 → JOIN路径 → 字段定义 → 上传标志 → 系数转换 → 优惠舍入 → 医保接口
```

| 分类 | 检查点 | 定位方法 |
|------|--------|----------|
| 时间口径 | sfrq/jsrq/djrq/zxrq | 对比时间字段 |
| 状态过滤 | jlzt/ybjszt/jszt | 对比过滤条件 |
| JOIN路径 | 一对多关联 | 检查重复记录 |
| 字段定义 | zje/zfje/yhje | 对比字段含义 |
| 上传遗漏 | scbz/ybscbz | 检查上传标志 |
| 系数转换 | dwxs/ykxs | 对比单位系数 |
| 优惠舍入 | yhje/srje | 对比优惠处理 |
| 医保接口 | YY_GZXYB_* | 对比接口返回 |

### 步骤五：生成报告

输出结构：

1. 范围确认摘要
2. 比对方式说明
3. 差异分析结果（差异记录清单、金额汇总）
4. 差异原因定位（表/字段/存储过程）
5. 涉及 SQL（SELECT + WHERE + TOP）
6. 表结构依据
7. 风险提示
8. 结论和建议

## 子逻辑

### 安全约束

遵循 `references/production-sqlserver-safety.md`：

- 只读：仅生成 SELECT
- 范围：必须 WHERE + TOP（≤100）
- 禁止：INSERT/UPDATE/DELETE/DDL/DBCC/xp_cmdshell
- 不执行：等待用户确认
- 脱敏：敏感字段掩码处理

### 查询验证

`scripts/query_analyzer.py` 内置验证：

```python
# 禁止操作检测
FORBIDDEN_OPERATIONS = ['INSERT', 'UPDATE', 'DELETE', 'MERGE', 'TRUNCATE', ...]

def validate_query(sql: str) -> Tuple[bool, str]:
    # 检查禁止操作
    # 必须是 SELECT
    # 必须有 TOP 限制
    # 必须有 WHERE 条件
```

### 风险评估

执行前输出风险评估：

| 评估项 | 检测内容 |
|--------|----------|
| 涉及表 | FROM/JOIN 表名 |
| 是否大表 | 配置 large_tables 列表 |
| 是否 JOIN | 关联复杂度 |
| 是否聚合 | GROUP BY/SUM/COUNT |
| 时间范围 | 是否限定日期 |
| 风险等级 | 低/中/高 |

## 参考资源

| 文档 | 用途 |
|------|------|
| config/database.example.yaml | 连接配置模板 |
| scripts/db_connection.py | 连接池管理 |
| scripts/query_analyzer.py | 查询分析执行 |
| references/财务数据勾稽关系文档.md | 勾稽公式、校验SQL |
| references/差异原因定位指南.md | 定位流程、SQL模板 |
| references/HIS总数据字典.md | 表结构、字段定义 |
| references/production-sqlserver-safety.md | 安全约束 |

## 禁忌

- 不自动执行 SQL
- 不生成写操作 SQL
- 不编造表名/字段名
- 不跳过范围确认
- 不忽略定位直接结论
- 不硬编码密码/连接串
