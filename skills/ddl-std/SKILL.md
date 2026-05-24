---
name: |
  ddl-std
description: |
  数据库设计规范标准化技能，提供命名规则、字段类型、预置字段、索引约束等标准化检查
version: |
  1.0.0
author: |
  架构规划部
homepage: |
  内部规范文档
tags: |
  数据库,DDL,规范,SQL,设计规范
---

# ddl-std

数据库设计规范标准化技能，提供命名规则、字段类型、预置字段、索引约束等标准化检查和自动校验。

## 技能概述

`ddl-std` 是一个数据库设计规范标准化技能，旨在确保所有数据表设计满足：

- **命名自解释**：表名和字段名具有明确的业务语义
- **类型可推导**：根据字段名称可推导出数据类型
- **跨数据库可迁移**：支持 SQL Server / MySQL / Oracle

## 触发关键词

当用户提到以下关键词时，本技能应自动激活：

- DDL、建表、CREATE TABLE
- 数据库设计、表设计
- 字段命名、命名规范
- 数据类型、字段类型
- 主键、索引、约束
- 数据库规范、设计规范

## 核心规范

### 1. 表与字段命名规则

#### 1.1 表级规则

- 同一项目中表名不可重复，表中文含义不可重复
- 表名使用 **大写下划线命名法**（如 `PATIENT_INFO`）
- 每个表必须有一个明确的业务语义

#### 1.2 主键与标识字段

- **主键字段必须满足**：
  - 英文名以 `_ID` 结尾（如 `PATIENT_ID`）
  - 类型使用 `BIGINT / NUMBER(19,0)`
  - 表内只能有一个主键
- 非主键标识字段：
  - 仍以 `_ID` 结尾
  - 不允许使用字符串类型

#### 1.3 枚举/状态/标志字段

| 语义   | 命名规则                             | 数据类型           |
| ------ | ------------------------------------ | ------------------ |
| 枚举   | `_CODE / _TYPE / _CATEGORY / _CLASS` | BIGINT             |
| 状态   | `_STATUS`                            | BIGINT             |
| 标志位 | `_FLAG`                              | SMALLINT / CHAR(1) |

**约束**：

- 枚举、状态字段 **禁止使用 varchar**
- 标志位禁止使用 boolean
- 推荐使用 `<ENTITY>_STATUS` 格式

#### 1.4 序号与编号

- 排序字段：`SEQ_NO` (INT)
- 编号类字段：以 `_NO` 结尾 (VARCHAR 或 INT)

### 2. 数据类型规则

#### 2.1 描述类字段

- 描述、备注：`VARCHAR(50)`，允许放宽至 128/256/512
- 超长文本：
  - SQL Server：`VARCHAR(MAX)` / `NVARCHAR(MAX)`
  - MySQL：`TEXT`
  - Oracle：`CLOB / NCLOB`
- URL/JSON/DATA 后缀：统一使用字符串类型，**禁止 JSON 类型**

#### 2.2 金额与数值

- 金额字段：
  - 英文名：`*_AMOUNT / *_PRICE`
  - 类型：
    - SQL Server：`money`
    - MySQL：`decimal(16,6)`
    - Oracle：`number(19,4)`
- 整数优先使用 `INT / BIGINT`

#### 2.3 日期时间

| 语义        | 类型     |
| ----------- | -------- |
| 日期 + 时间 | DATETIME |
| 仅日期      | DATE     |
| 仅时间      | TIME     |

**约束**：

- 禁止使用字符串存储时间
- 默认值使用数据库函数

### 3. 预置字段（强制）

所有业务实体表 **必须且只能**包含以下预置字段：

| 字段名      | 含义         | 数据类型 | 可空 | 备注                  |
| ----------- | ------------ | -------- | ---- | --------------------- |
| IS_DEL      | 逻辑删除标志 | SMALLINT | 否   | 0-未删除，1-已删除    |
| CREATED_AT  | 创建时间     | DATETIME | 否   |                       |
| CREATED_BY  | 创建人       | BIGINT   | 是   | 允许改为 VARCHAR(128) |
| MODIFIED_AT | 修改时间     | DATETIME | 是   |                       |
| MODIFIED_BY | 修改人       | BIGINT   | 是   | 允许改为 VARCHAR(128) |

**严格禁止**：

- ❌ 删除任一预置字段
- ❌ 新增"伪预置字段"（如 CREATE_TIME、UPDATE_AT）
- ❌ 修改 IS_DEL / CREATED_AT / MODIFIED_AT 的类型

### 4. 索引与约束规则

- 一个表只能有一个聚集索引（主键）
- 相同字段组合禁止重复索引
- 枚举/状态字段建议建索引
- 单表索引数量建议 ≤ 8

### 5. 向后兼容规则

已存在字段：

- 禁止修改字段名
- 新长度 ≥ 旧长度
- 新精度 ≥ 旧精度
- NOT NULL 不允许改成 NULL

### 6. 注释规则（强制）

- **表与字段必须包含注释**
- **实现方式**：
  - **MySQL**: 内联 `COMMENT '内容'` 语法
  - **SQL Server**: 使用 `sp_addextendedproperty` 存储过程
  - **Oracle**: 使用 `COMMENT ON TABLE/COLUMN` 独立语句

## DDL 自动校验流程

### 校验触发时机

当完成建表 SQL 生成后，**必须立即进行规则校验**。

### 校验维度

#### （一）字段完整性校验（强制）

- 是否包含所有预置字段：`IS_DEL`, `CREATED_AT`, `CREATED_BY`, `MODIFIED_AT`, `MODIFIED_BY`
- 字段名、类型、可空性是否符合规范

#### （二）命名规范校验（强制）

- 主键字段是否以 `_ID` 结尾
- 枚举字段是否以 `_CODE / _STATUS / _TYPE` 等结尾
- 是否存在语义模糊字段

#### （三）数据类型校验（强制）

- 枚举/状态字段是否使用 BIGINT
- 是否存在 boolean / json 类型
- 日期字段是否使用 DATE / DATETIME

#### （四）主键生成策略校验（强制）

- 主键是否显式自增或明确注明由业务生成

#### （五）索引规则校验（建议级）

- 是否对状态字段建索引
- 索引数量是否超过 8
- 是否存在重复索引字段组合

### 校验输出格式

**禁止"模糊通过"**，必须明确输出校验结果。

**通过示例**：

```
【DDL 规则校验结果】

✔ 强制规则：全部通过
⚠ 建议规则：2 项
  - STATUS 字段建议改为 PATIENT_STATUS
  - PHONE_NO 长度可考虑统一为 20

结论：DDL 符合当前模型规范，可用于落库
```

**失败示例**：

```
【DDL 规则校验失败】

✘ 违规项：
1. 缺失预置字段 MODIFIED_BY
2. 枚举字段 GENDER 使用了 VARCHAR

请修正后重新生成
```

## 跨数据库类型映射

### 主键类型

| 数据库     | 类型         |
| ---------- | ------------ |
| SQL Server | BIGINT       |
| MySQL      | BIGINT       |
| Oracle     | NUMBER(19,0) |

### 金额类型

| 数据库     | 类型          |
| ---------- | ------------- |
| SQL Server | money         |
| MySQL      | decimal(16,6) |
| Oracle     | number(19,4)  |

### 长文本类型

| 数据库     | 类型                       |
| ---------- | -------------------------- |
| SQL Server | VARCHAR(MAX)/NVARCHAR(MAX) |
| MySQL      | TEXT                       |
| Oracle     | CLOB/NCLOB                 |

## 使用示例

### 示例 1：生成符合规范的 DDL

**用户请求**：

```
创建患者信息表，包含患者姓名、性别、年龄、联系电话
```

**Cursor 应**：

1. 根据命名规范设计表名 `PATIENT_INFO`
2. 添加预置字段
3. 使用正确的数据类型
4. 生成建表语句
5. **执行自动校验**
6. 输出校验结果

### 示例 2：DDL 规范检查

**用户请求**：

```
检查以下 DDL 是否符合规范：
CREATE TABLE PATIENT (
  ID BIGINT PRIMARY KEY,
  NAME VARCHAR(50),
  GENDER VARCHAR(10),
  CREATE_TIME DATETIME
);
```

**Cursor 应**：

1. 执行规范校验
2. 输出违规项：
   - 主键应命名为 PATIENT_ID
   - 缺少预置字段 IS_DEL, CREATED_AT, CREATED_BY, MODIFIED_AT, MODIFIED_BY
   - CREATE_TIME 应改为 CREATED_AT
   - GENDER 应改为 GENDER_CODE 或 GENDER_STATUS，类型改为 BIGINT

## CLI Commands

```bash
# Add user content
skill-creator add-skill --pwd "/Users/myron/.claude/skills/ddl-std" --title "自定义规范" --content "内容"

# Search documentation
skill-creator search-skill --pwd "/Users/myron/.claude/skills/ddl-std" "查询关键词"

# Download Context7 docs
skill-creator download-context7 --pwd "/Users/myron/.claude/skills/ddl-std" <context7_library_id>

# Update Context7 docs
skill-creator download-context7 --pwd "/Users/myron/.claude/skills/ddl-std" --force

# List all Context7 projects
skill-creator list-context7 --pwd "/Users/myron/.claude/skills/ddl-std"

# Remove Context7 project
skill-creator remove-context7 --pwd "/Users/myron/.claude/skills/ddl-std" <context7_library_id>
```

## User Skills

<user-skills baseDir="assets/references/user">
- ddl.md
- ddl_std.md
</user-skills>

## Context7 Documentation

<!-- Context7 projects will be listed here automatically -->
