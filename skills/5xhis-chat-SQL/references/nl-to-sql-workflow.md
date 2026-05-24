# HIS Schema Reasoning To SQL Workflow

Use this workflow to infer SQL Server backend table structure and relationship logic from bundled references and SQL examples before writing SQL.

## Intake Checklist

Extract these from the user request:

- Business domain: 门诊, 住院, 医保, 药品, 医嘱, 诊断, 手术, 检查检验, 收费, 科室/医生.
- Time range: exact start/end and whether it is business date, charge date, order date, discharge date, or settlement date.
- Entity grain: patient, visit, settlement, charge detail, order, prescription, item, department, doctor.
- Metrics: 人次, 次数, 金额, 数量, 占比, 去重口径.
- Filters: 医保成功, 有效记录, 在院/出院, 科室, 医生, 项目, 药品, 诊断, 手术类型.
- Output: detail list, summary table, monthly trend, department ranking, stored procedure.

If any of these materially affects the result and is missing, ask a concise question. Otherwise make a conservative assumption and state it.

## Schema And Relationship Inference

Before writing SQL, identify:

- Core table/view: which table or `VW_*` view represents the requested event or entity.
- Field meaning: date field, patient/visit key, department/doctor key, item/drug/order/diagnosis key, amount/quantity fields.
- Relationship path: joins between master/detail tables, patient tables, dictionary tables, settlement tables, order tables, or archive views.
- Cardinality risk: one-to-many joins that may inflate amounts or counts.
- Status filters: valid record flags, settlement success flags, executed order flags, discharged/inpatient flags.
- Evidence: cite the relevant `references/business/*`, `references/raw/*`, or `sql/*` source used for the table/field/join decision.

Prefer relationship logic that appears in existing `sql/*.sql` examples when it matches the same business domain. Use raw dictionary files to verify field names and table existence when examples are insufficient.

## SQL Construction Rules

- Use T-SQL for SQL Server.
- Prefer views (`VW_*`) when existing examples use them and they simplify current + archived data.
- Prefer base tables when the request needs fields not exposed in a view.
- Use explicit joins and keep join predicates close to table aliases.
- Use `COUNT(DISTINCT ...)` for patient/visit counts when one-to-many detail tables are joined.
- Guard ratios with `NULLIF(denominator, 0)`.
- Use CTEs for multi-step logic: cohort, details, aggregate, final output.
- Alias fields in Chinese business terms.
- Add comments for business steps, not for obvious syntax.

## Date Patterns

Common HIS fields store dates as strings.

```sql
-- Whole month, date stored as YYYYMMDD or YYYYMMDDHH...
WHERE a.sfrq BETWEEN '20250101' AND '2025013124'

-- Group by day when date starts with YYYYMMDD
SUBSTRING(a.sfrq, 1, 8) AS 统计日期

-- Convert YYYYMMDD to SQL date for display
CONVERT(date, LEFT(a.sfrq, 8), 112) AS 日期
```

When the field is a real `datetime`, use half-open ranges:

```sql
WHERE a.rq >= '2025-01-01'
  AND a.rq <  '2025-02-01'
```

## Static Self-check

Before returning SQL:

- Are all tables/fields found in `references/business`, raw dictionary, view definitions, or existing examples?
- Is the chosen relationship path supported by the references or SQL examples?
- Are aliases unique and used consistently?
- Does every non-aggregate selected field appear in `GROUP BY`?
- Does one-to-many join inflate counts or amounts?
- Does the date field match the requested event time?
- Are status filters appropriate for this business domain?
- Are archived/year tables or views needed for cross-year data?
- Does SQL Server support every function used?
- If using Chinese CTE/table aliases, are they syntactically valid and readable?

## Response Format

Use this order:

1. SQL
2. 表结构与关联依据
3. 口径说明
4. 校验结果或可执行校验命令
5. 待确认项

Keep the explanation short unless the user asks for deep analysis.
