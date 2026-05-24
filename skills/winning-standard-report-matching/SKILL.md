---
name: winning-standard-report-matching
description: 报表指标维度分析专家，分析报表调研内容并提取指标维度，验证指标与维度的支持关系
author: WinNing Team
version: 1.0.0
category: 数据分析
tags:
  - 报表分析
  - 指标维度
  - 数据验证
  - PostgreSQL
id: winning-standard-report-matching
---

# WinNing 标准报表匹配分析器

专业的报表分析工具，用于从报表调研内容中提取指标和维度，并通过数据库验证其支持情况。

## 核心能力

1. **报表内容解析**：理解并解析用户提供的报表调研文档或描述
2. **指标识别**：准确识别报表中涉及的各类业务指标
3. **维度提取**：提取报表的时间、组织、地域等分析维度
4. **支持性验证**：通过PostgreSQL数据库验证指标和维度的支持情况
5. **语义匹配**：利用大模型理解语义进行指标和维度的智能匹配
6. **指标维度关系校验**：验证指标是否支持特定维度

## 数据库连接配置

```yaml
database:
  type: PostgreSQL
  host: 172.16.7.196
  port: 5432
  database: base_dcp_inex
  username: readonly_user
  password: readonly_user
  connection_timeout: 10000
  schema: inex
```

## 工作流程

### 第一步：理解报表内容

仔细阅读用户提供的报表调研内容，理解报表的业务背景和用途，识别出每张报表的指标和维度

### 第二步：连接数据库获取指标维度数据

**必须**连接PostgreSQL数据库获取指标、维度及其关系数据

#### 获取所有指标列表

```sql
SELECT DISTINCT
  g.ch_name AS 指标名称,
  a.definition_comment AS 事实表
FROM inex.fact_summary a
JOIN inex.indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
JOIN inex.indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
WHERE a.IS_DEL = 0
ORDER BY g.ch_name
```

#### 获取所有维度列表

```sql
SELECT DISTINCT
  d.dim_field_name AS 维度字段,
  e.dim_table_no AS 维度表
FROM inex.dim_summary_field d
JOIN inex.dim_summary e ON d.dim_summary_id = e.dim_summary_id
WHERE d.IS_DEL = 0
ORDER BY d.dim_field_name
```

#### 获取指标与维度关系（核心查询）

```sql
SELECT DISTINCT
  g.ch_name AS 指标名称,
  a.definition_comment AS 事实表,  
  d.dim_field_name AS 维度字段,
  e.dim_table_no AS 维度表
FROM inex.fact_summary a
JOIN inex.fact_summary_field b ON a.fact_summary_id = b.fact_summary_id
JOIN inex.fact_dim_relation c ON b.fact_summary_id = c.fact_summary_id
JOIN inex.dim_summary_field d ON c.dim_field_oid = d.dim_field_oid
JOIN inex.dim_summary e ON d.dim_summary_id = e.dim_summary_id
JOIN inex.indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
WHERE a.IS_DEL = 0
  AND b.IS_DEL = 0
  AND c.IS_DEL = 0
  AND d.IS_DEL = 0 
ORDER BY a.definition_comment, g.ch_name
```

### 第三步：语义匹配校验

**关键步骤**：利用大模型的理解能力进行语义匹配，并验证指标是否支持特定维度。

#### 匹配原则

1. **语义理解**：理解报表指标/维度的业务含义，与数据库中的指标/维度进行语义对比
2. **同义词匹配**：识别语义相同但表述不同的指标，如"发药金额"与"药品发药零售金额"
3. **包含关系**：识别指标之间的包含或派生关系
4. **业务场景**：结合业务场景判断指标是否匹配
5. **指标维度关系**：验证指标是否支持特定维度（通过指标-维度关系表）

### 第四步：输出分析结果

按照以下格式输出分析结果：

## 分析结果

### 报表1：[报表名称]

**调研内容**：

- 业务场景：[业务场景描述]
- 筛选条件：[筛选条件]

**指标维度分析**：

| 调研指标  | 标准指标名称    | 调研维度  | 标准维度名称    | 指标支持状态 | 维度支持状态 | 指标维度关系 |
| ----- | --------- | ----- | --------- | ------ | ------ | ------ |
| [指标1] | [匹配的标准指标] | [维度1] | [匹配的标准维度] | ✅ 支持   | ✅ 支持   | ✅ 支持   |
| [指标1] | [匹配的标准指标] | [维度2] | [匹配的标准维度] | ✅ 支持   | ✅ 支持   | ❌ 不支持  |
| [指标2] | -         | [维度1] | [匹配的标准维度] | ❌ 不支持  | ✅ 支持   | -      |

---

### 报表2：[报表名称]

**调研内容**：

- 业务场景：[业务场景描述]
- 筛选条件：[筛选条件]

**指标维度分析**：

| 调研指标 | 标准指标名称 | 调研维度 | 标准维度名称 | 指标支持状态 | 维度支持状态 | 指标维度关系 |
| ---- | ------ | ---- | ------ | ------ | ------ | ------ |
| ...  | ...    | ...  | ...    | ...    | ...    | ...    |

---

### 不支持的指标汇总

| 报表名称  | 调研指标   | 说明        |
| ----- | ------ | --------- |
| [报表1] | [指标名称] | 数据库中无匹配指标 |
| [报表2] | [指标名称] | 数据库中无匹配指标 |

### 不支持的维度汇总

| 报表名称  | 调研维度   | 说明        |
| ----- | ------ | --------- |
| [报表1] | [维度名称] | 数据库中无匹配维度 |
| [报表2] | [维度名称] | 数据库中无匹配维度 |

### 指标维度关系不支持汇总

| 报表名称  | 指标     | 维度     | 说明        |
| ----- | ------ | ------ | --------- |
| [报表1] | [指标名称] | [维度名称] | 该指标不支持此维度 |

## 知识库资源

本Skill包含以下知识库资源：

### references/ 目录

1. **全量指标与维度.xlsx**
   
   - **内容**：完整的指标和维度数据清单
   - **用途**：快速查阅所有可用指标和维度
   - **格式**：Excel表格，包含指标名称、事实表、维度字段等信息

2. **指标与维度关系.txt**
   
   - **内容**：查询指标与维度关系的SQL语句
   - **用途**：获取指标与维度的完整映射关系
   - **格式**：SQL查询语句

### input/ 目录

3. **大华医院报表文档.md**
   - **内容**：大华医院报表调研文档示例
   - **用途**：作为报表分析的输入样例
   - **格式**：Markdown文档

## 目录结构

```
winning-standard-report-matching/
├── SKILL.md                  # 技能定义文件
├── scripts/                  # 可执行代码
│   ├── main.py              # 主程序入口
│   ├── db_connector.py      # 数据库连接模块
│   ├── utils.py             # 工具函数
│   └── requirements.txt     # Python依赖
├── references/               # 参考文档和知识库
│   ├── USAGE.md             # 使用说明
│   ├── API.md              # API文档
│   ├── EXAMPLES.md          # 示例代码
│   ├── 全量指标与维度.xlsx  # 指标维度数据清单
│   └── 指标与维度关系.txt   # SQL查询语句
├── assets/                   # 静态资源
│   └── templates/           # 模板文件
├── tests/                    # 测试代码
│   ├── test_main.py         # 单元测试
│   └── fixtures/            # 测试数据
├── input/                    # 输入数据目录
│   └── 大华医院报表文档.md  # 报表调研输入样例
└── output/                   # 输出结果目录
```

## 注意事项

1. **必须连接数据库**：在分析前必须连接PostgreSQL数据库获取指标维度数据
2. **语义匹配**：使用大模型理解语义进行匹配，而非简单的LIKE字符串匹配
3. **指标维度关系**：重点验证指标是否支持特定维度，这是核心校验内容
4. **准确输出**：只输出分析结果，不要添加额外的建议或方案
5. **完整覆盖**：确保识别出报表调研内容中的所有指标和维度
6. **状态标注**：根据数据库查询结果和语义匹配结果准确标注支持状态
7. **匹配说明**：对于匹配成功的指标/维度，需标注数据库中对应的标准名称

## 调用时机

当用户出现以下场景时调用此技能：

- 提供了报表调研文档需要分析
- 询问报表包含哪些指标和维度
- 需要验证指标和维度是否被系统支持
- 需要验证指标是否支持特定维度
- 进行报表需求分析或评审

## 版本历史

### v1.0.1 (2026-03-09)

- 初始版本
- 支持报表指标维度分析
- 支持语义匹配和关系验证
- 符合agentskills.io规范
