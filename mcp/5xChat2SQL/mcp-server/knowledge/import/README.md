# 导入与迁移

1. 在目标客户数据库执行 `scripts/init_schema.sql`，创建 `dict_*` 元数据表。
2. 用目标客户的连接环境运行 `scripts/load_data_dictionary.py`，导入通用 HIS/CIS/医保字典。
3. 将客户层 `metadata/*.json` 按审核结果导入，或重新从客户数据库导出。
4. 将 `objects/` 中经审核的视图、函数、存储过程和触发器作为脚本资产，不自动部署。
5. 使用 MCP 的只读查询验证表结构、对象定义和关键业务口径后，才允许部署变更。

`init_schema.sql` 是现有元数据表定义；部署到其他客户前必须由 DBA 审核其中的 DDL。
