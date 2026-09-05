# 5xChat2SQL 可移植知识档案

本目录把 SQL 生成所需的知识拆成两层：`common/` 是跨客户复用的标准知识；`customer-current/` 是当前客户数据库导出的结构、关联、查询对象和历史版本。

## 使用原则

- 数据库连接信息只在部署环境配置，不写入本档案。
- 档案只保存对象定义、表字段元数据、关联关系、规则和查询模板，不保存患者或业务明细数据。
- `objects/` 中的历史 `_bak_` 对象和日期版本必须保留，用于审计与回滚。
- 新客户复制 `customer-template/`（或已有客户层），重新导入该客户的元数据和对象定义即可。

## 目录

```text
common/                 HIS/CIS/医保字典及通用 SQL 规则
customer-current/       当前客户导出快照
customer-template/      新客户适配层模板
import/                 元数据建表与导入脚本
security/               独立配置和脱敏规则
```

## 导出

```bash
python scripts/export_knowledge_archive.py --output knowledge/customer-current
```

脚本从运行时环境读取 `DB_SERVER`、`DB_PORT`、`DB_NAME`、`DB_USER`、`DB_PASSWORD`，不会把这些值写入输出。
