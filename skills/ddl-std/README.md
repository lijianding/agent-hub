# ddl-std Skill 使用说明

## 技能简介

`ddl-std` 是一个数据库设计规范标准化技能，基于架构规划部的 DDL 设计规范文档开发。该技能能够：

1. **自动检查 DDL 语句是否符合规范**
2. **提供命名规则、字段类型等标准化建议**
3. **确保跨数据库兼容性（SQL Server / MySQL / Oracle）**

## 核心功能

### 1. 命名规范检查

- 表名使用大写下划线命名法
- 主键字段以 `_ID` 结尾
- 枚举字段以 `_CODE/_STATUS/_TYPE` 等结尾
- 标志位字段以 `_FLAG` 结尾

### 2. 预置字段验证

所有业务表必须包含以下预置字段：

- `IS_DEL` - 逻辑删除标志
- `CREATED_AT` - 创建时间
- `CREATED_BY` - 创建人
- `MODIFIED_AT` - 修改时间
- `MODIFIED_BY` - 修改人

### 3. 数据类型规范

- 枚举/状态字段必须使用 `BIGINT`
- 标志位使用 `SMALLINT` 或 `CHAR(1)`
- 日期字段使用 `DATE/DATETIME`
- 禁止使用 `boolean` 和 `json` 类型

### 4. 跨数据库类型映射

自动根据目标数据库选择正确的数据类型：

- **主键**: BIGINT / NUMBER(19,0)
- **金额**: money / decimal(16,6) / number(19,4)
- **长文本**: VARCHAR(MAX) / TEXT / CLOB

## 使用方式

### 在 Claude Code 中使用

当您需要生成或检查 DDL 语句时，可以这样说：

```
请根据 ddl-std 规范创建患者信息表
```

```
检查以下 DDL 是否符合规范：
CREATE TABLE PATIENT (
  ID BIGINT PRIMARY KEY,
  NAME VARCHAR(50),
  GENDER VARCHAR(10)
);
```

### 自动校验流程

生成 DDL 后，skill 会自动执行以下校验：

1. **字段完整性** - 检查预置字段
2. **命名规范** - 检查字段命名
3. **数据类型** - 检查类型是否符合规范
4. **主键策略** - 检查主键生成方式
5. **索引规则** - 检查索引配置

## 校验输出示例

### 通过示例

```
【DDL 规则校验结果】
✔ 强制规则：全部通过
⚠ 建议规则：2 项
  - STATUS 字段建议改为 PATIENT_STATUS
  - PHONE_NO 长度可考虑统一为 20
结论：DDL 符合当前模型规范，可用于落库
```

### 失败示例

```
【DDL 规则校验失败】
✘ 违规项：
1. 缺失预置字段 MODIFIED_BY
2. 枚举字段 GENDER 使用了 VARCHAR
请修正后重新生成
```

## 知识点文件

skill 包含以下知识点：

1. **ddl_std.md** - 完整的 DDL 规范文档
2. **ddl.md** - DDL 自动校验流程

## CLI 命令

```bash
# 搜索知识点
skill-creator search-skill --pwd "/Users/myron/.claude/skills/ddl-std" "查询关键词"

# 添加自定义知识点
skill-creator add-skill --pwd "/Users/myron/.claude/skills/ddl-std" --title "标题" --content "内容"

# 下载 Context7 文档
skill-creator download-context7 --pwd "/Users/myron/.claude/skills/ddl-std" <context7_library_id>
```

## 版本信息

- **版本**: 1.0.0
- **作者**: 架构规划部
- **来源**: 内部规范文档

## 相关资源

- 原始规范文档: `~/Documents/架构规划部/DDL_Std.mdc`
- Skill 路径: `/Users/myron/.claude/skills/ddl-std`

---

**注意**: 本技能基于企业内部数据库设计规范，确保所有 DDL 语句符合命名自解释、类型可推导、跨数据库可迁移的设计目标。
