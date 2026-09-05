"""SQL 生成规则。"""


DEFAULT_TABLE_HINT_RULE = """
表访问规则：
- 查询语句中的每个真实业务表，在 FROM/JOIN 后默认使用 SQL Server 表提示 WITH (NOLOCK)，例如：FROM dbo.TableName WITH (NOLOCK) AS t。
- 该规则适用于只读查询；不要对 INSERT/UPDATE/DELETE 的目标表、CTE、临时表、表变量或派生表强行添加表提示。
- 财务对账、结算、库存扣减、医保上传等强一致场景禁止自动添加 NOLOCK，必须按业务要求使用一致性读并在说明中注明原因。
""".strip()


DEFAULT_QUERY_ROUTING_RULE = """
年表与视图路由规则：
- 只读业务查询默认优先使用已存在的 VW_* 统一视图；使用视图前必须核对对象定义和 sys.columns，不能假定视图列与物理表完全一致。
- 仅当用户明确要求日报/日统计/单日或少于 3 天、明细/原始数据/流水导出、明确要求不使用视图，或所需字段经核验确实不在视图中时，才直查物理表；此时仍须核对年表范围和字段清单，并在生成 SQL 的注释中说明原因。
- 门诊默认映射（视图/备选物理表）：结算主表 VW_MZBRJSK/SF_BRJSK；结算明细 VW_MZBRJSMXK/SF_BRJSMXK；处方主表 VW_MZCFK/SF_MZCFK；处方明细 VW_MZCFMXK/SF_CFMXK；挂号主表 VW_GHZDK/GH_GHZDK；金额明细 VW_MZJEMXK/SF_JEMXK。
- 住院首页、结算主表、结算明细和诊断表无统一视图，分别使用 ZY_BRSYK、ZY_BRJSK、ZY_BRJSMXK、ZY_BRZDQK；不要因默认视图规则擅自创建或替换对象。
- 住院正常结算费用明细默认使用 VW_BRFYMXK，备选 ZY_BRFYMXK；取消结算/红冲费用明细默认使用 VW_BRFYMXK_QXJS，备选 ZY_BRFYMXK_QXJS。只有目标库确实不存在视图或视图缺少已核验字段时才使用备选物理表。
- 挂号人次、门急诊人次默认使用 VW_GHZDK；挂号收费金额默认使用 VW_GHZDK -> VW_MZBRJSK -> VW_MZBRJSMXK。
- 处方、药品、项目金额默认使用 VW_MZBRJSK -> VW_MZCFK -> VW_MZCFMXK；医保分段金额默认使用 VW_MZBRJSK -> VW_MZJEMXK。
- 住院费用、药费、材料费、检查费默认使用 ZY_BRJSK -> VW_BRFYMXK，取消结算/红冲场景使用 ZY_BRJSK -> VW_BRFYMXK_QXJS；住院发票/结算口径金额使用 ZY_BRJSK -> ZY_BRJSMXK；住院诊断统计使用 ZY_BRSYK -> ZY_BRZDQK。
- ZYB_BRYJK 无对应视图；住院预交金、押金、在院押金、出院未结押金和预交金日报默认使用 ZYB_BRYJK -> ZY_BRSYK -> ZY_BQDMK，时间字段为 ZYB_BRYJK.lrrq，默认过滤 jlzt IN (0,1) AND jszt = 0，默认金额口径为 ROUND(jje,2) - CASE WHEN jje = 0 THEN ROUND(dje,2) ELSE 0 END。
- 切换物理表与统一视图时，必须重新确认别名字段血缘；例如引用 a.idm 前先确认当前 FROM 对象确实暴露 idm，避免把物理表字段假定带入不含该列的视图。
""".strip()


DEFAULT_DICT_MAPPING_RULE = """
字典对照规则：
- 涉及 HIS 到接口标准字典的单值转换，默认调用 dbo.fun_GetStrDictCode 或 dbo.fun_GetStrDictName，并传入明确的字典大类代码；禁止在业务查询中直接 JOIN API_DICT_JCZDDYK/API_DICT_JCZD。
- 只有接口文档明确要求由 CASE WHEN 直接生成的字典，才保留 CASE WHEN；来源是中文名称或复合原值时，可先用最小范围 CASE WHEN 归一化为已确认的 HIS 编码，再调用字典函数。
- 函数返回空时必须按接口文档和已核验业务规则处理兜底值，不得用未确认的默认码值掩盖映射缺失。
""".strip()
