# DDL 自动校验流程

# DDL 自动校验流程

## 校验触发时机

当完成建表 SQL 生成后，必须立即进行规则校验。

## 校验步骤

### 1. 字段完整性校验

检查是否包含所有预置字段：

- IS_DEL (SMALLINT, NOT NULL)
- CREATED_AT (DATETIME, NOT NULL)
- CREATED_BY (BIGINT/VARCHAR(128), NULL)
- MODIFIED_AT (DATETIME, NULL)
- MODIFIED_BY (BIGINT/VARCHAR(128), NULL)

### 2. 命名规范校验

- 主键字段必须以 \_ID 结尾
- 枚举字段必须以 \_CODE/\_STATUS/\_TYPE/\_CATEGORY/\_CLASS 结尾
- 标志位字段必须以 \_FLAG 结尾
- 不允许语义模糊的字段名（如单独的 STATUS）

### 3. 数据类型校验

- 枚举/状态字段必须使用 BIGINT，禁止 VARCHAR
- 标志位使用 SMALLINT 或 CHAR(1)，禁止 boolean
- 日期字段使用 DATE/DATETIME，禁止字符串
- 禁止使用 JSON 类型（保证跨数据库兼容）

### 4. 主键生成策略校验

- 主键必须显式自增（IDENTITY/AUTO_INCREMENT）
- 或在注释中明确注明由业务生成

### 5. 索引规则校验

- 状态字段建议建索引
- 索引数量不超过 8 个
- 不允许重复索引字段组合

## 输出格式

通过示例：

```
【DDL 规则校验结果】
✔ 强制规则：全部通过
⚠ 建议规则：2 项
  - STATUS 字段建议改为 PATIENT_STATUS
  - PHONE_NO 长度可考虑统一为 20
结论：DDL 符合当前模型规范，可用于落库
```

失败示例：

```
【DDL 规则校验失败】
✘ 违规项：
1. 缺失预置字段 MODIFIED_BY
2. 枚举字段 GENDER 使用了 VARCHAR
请修正后重新生成
```
