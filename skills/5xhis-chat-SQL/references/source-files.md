# Source Files

Use this file to decide which local evidence to load when inferring HIS backend table structure and relationship logic before generating SQL.

## Preferred Reading Order

1. `references/business/*.md`
   - Human-readable business analysis.
   - Best first stop for table meaning, joins, status codes, common filters, and scenario SQL.
2. `sql/*.sql`
   - Existing query and stored-procedure examples.
   - Use to infer real join paths, date handling, status filters, field aliases, and aggregation grain.
3. `references/raw/*`
   - Original CSV/TXT/XLSX/DOC sources.
   - Use only when curated Markdown and SQL examples do not answer the question.

## File Type Policy

### Markdown (`references/business/*.md`, `references/*.md`)

Load directly. These files are the most readable format and should contain distilled business meaning.

### SQL (`sql/*.sql`)

Search with `rg` before opening:

```bash
rg -n "医保|门诊|住院|心电图|挂号|抗菌|药库|手术" /Users/mac/skills/5xhis-chat-SQL/sql
```

Prefer examples that match the same business domain and date grain.

### CSV

Raw CSV files are in `references/raw/`. Most are dictionaries or exported stored procedure metadata. They may not have headers.

- `YY_SFXXMK.csv`:收费项目库，large and wide; search by project code/name first.
- `YY_ZGBMK.csv`:职工编码/医生信息，large; search by工号/姓名 when needed.
- `YY_YBFLK.csv`:医保分类库.
- `YK_YPFLK.csv`:药品分类库.
- `ZY_BQDMK.csv`:病区代码.
- `诊断信息.csv`:诊断信息.
- `医院常用数据统计存储.csv`:常用统计存储过程资料.

Do not load large CSVs in full. Search by keyword first:

```bash
rg -n "项目名|医生名|科室名|诊断名" /Users/mac/skills/5xhis-chat-SQL/references/raw
```

### TXT

- `references/raw/数据字典.txt`: table DDL and comments. Encoding may be mixed or damaged in places; search table names first.
- `references/raw/HIS视图信息.txt`: view definitions and derived fields. Search by view name first.
- `references/raw/获取试图信息.txt`: short helper/query note.

Use `rg -n "TABLE_NAME|VIEW_NAME|字段名"` to read only relevant sections.

### XLSX / DOC

- `references/raw/YY_KSBMK.xlsx`:科室编码.
- `references/raw/卫宁手术管理软件V6.0版本-手术麻醉系统数据字典.xlsx`:手术麻醉系统字典.
- `references/raw/5.5电子病历系统-后台表结构病历发布.doc`:电子病历表结构.

Convert only the needed sheet/pages to Markdown or inspect with a structured parser.

## Business Domain Map

| User asks about | Start with | Useful examples |
|---|---|---|
| 门诊挂号、挂号收入、人次 | `references/business/门诊挂号数据表说明.md` | `sql/query_jan2025_registration.sql`, `sql/query_paid_registration_data.sql` |
| 门诊医保结算、医保飞检 | `references/business/医保结算存储过程示例与分析.md` | `sql/query_mz_medical_insurance_audit_202501.sql`, `sql/usp_wgbb_hz_mz（门诊医保结算主表）.sql` |
| 住院医保结算、住院费用 | `references/business/医保结算存储过程示例与分析.md` | `sql/query_zy_medical_insurance_audit_202501.sql`, `sql/usp_wgbb_hz_ybsb（住院医保结算主表）.sql` |
| 诊断、特殊病种、病历诊断 | `references/business/门诊和住院诊断表说明.md` | `sql/query_fever_patients.sql` |
| 医嘱、护理、长期/临时医嘱 | `references/business/住院医嘱视图说明.md`, `references/business/住院表与医嘱表逻辑关系说明.md` | `sql/query_csection_nursing_orders.sql` |
| 检查检验、心电图 | `references/business/检查检验报告存储位置分析.md`, `references/business/住院心电图检查数据流程分析.md` | `sql/query_2025_inpatient_ecg.sql` |
| 手术、切口、抗菌药物 | `references/business/卫宁手术管理软件数据字典分析报告.md` | `sql/query_iiclass_incision_antibiotic.sql`, `sql/query_patient_surgery_id.sql` |
| 药品发药、药库入出库 | `references/business/门诊药品发药关系表分析.md`, `references/business/住院发药数据表分析.md`, `references/business/药品台账数据流程分析.md` | `sql/query_2026_jan_yk_rk_medicine.sql` |
| 收费项目、项目收入 | `references/business/YY_SFXXMK分析报告.md` | `sql/query_2026_item_0001_income.sql` |
| 科室、人员、医保分类基础资料 | `references/business/YY_ZGBMK分析报告.md`, `references/business/YY_YBFLK分析报告.md` | `references/raw/*.csv`, `references/raw/*.xlsx` |

## Optional Generated Markdown

Generated Markdown is intentionally not kept in the skill by default. If a task needs a readable snapshot of raw files, generate it on demand:

```bash
python3 /Users/mac/skills/5xhis-chat-SQL/scripts/convert_sources_to_md.py --output /Users/mac/skills/5xhis-chat-SQL/references/generated
```

Delete `references/generated/` after use unless the user asks to keep it.
