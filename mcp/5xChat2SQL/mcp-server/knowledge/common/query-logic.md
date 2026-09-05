# 通用查询逻辑来源

5xChat2SQL 生成和验证 SQL 时，逻辑来源按以下优先级使用：

1. 当前客户 `customer-current/metadata/`：客户真实表、字段、关系、字段规则和查询模板。
2. 当前客户 `customer-current/objects/`：客户现有视图、函数、存储过程和触发器定义，包括历史 `_bak_` 版本。
3. `common/data-dictionary/`：跨客户的 HIS、CIS 和国家医保标准字典。
4. MCP 源码：`src/services/dict_service.py` 负责元数据上下文，`query_service.py` 负责查询/对象定义，`view_generator.py` 和 `stored_procedure_generator.py` 负责生成，`validation_service.py` 负责验证。
5. `customer-current/query-assets/`：上传或人工整理的历史 SQL 脚本。

## 生成约定

- 日期、状态、医保结算等口径以客户已验证对象和模板为准。
- 查询真实业务表时，`FROM`/`JOIN` 后默认增加 SQL Server 表提示 `WITH (NOLOCK)`，例如 `FROM dbo.TableName WITH (NOLOCK) AS t`，降低读操作对业务写入的阻塞。
- `NOLOCK` 只适用于非强一致只读分析；财务对账、结算、库存扣减、医保上传等场景禁止自动添加，必须按业务要求使用一致性读并说明原因。
- 不对 `INSERT`/`UPDATE`/`DELETE` 目标表、CTE、临时表、表变量或派生表强行添加 `NOLOCK`。
- 先检索字典和关联关系，再生成 SQL；不把猜测字段当成事实。
- 默认路由以 `src/utils/sql_rules.py` 的 `DEFAULT_QUERY_ROUTING_RULE` 为准：门诊优先使用 `VW_GHZDK`、`VW_MZBRJSK`、`VW_MZBRJSMXK`、`VW_MZCFK`、`VW_MZCFMXK`、`VW_MZJEMXK`；住院费用优先使用 `VW_BRFYMXK`/`VW_BRFYMXK_QXJS`，无统一视图的住院主对象继续使用相应物理表。
- `ZYB_BRYJK` 无对应视图；预交金/押金类查询默认按 `ZYB_BRYJK -> ZY_BRSYK -> ZY_BQDMK` 选路，并使用已核验的时间、状态和金额口径。
- 只有明确命中短周期、原始明细、流水导出、用户指定物理表或视图缺少已核验字段等例外时才切换物理表，并在生成 SQL 的注释中说明原因。
- 生成结果必须经过语法、对象存在性和必要的抽样验证。
- 存储过程、视图、函数、触发器变更前保留数据库自动备份对象，并在档案中保留历史版本。
