# HIS Report SQL Hard Rules

## 1) 核心事实表角色

### 门诊

- 结算主表：**默认** `VW_MZBRJSK`，备选 `SF_BRJSK`
- 结算明细：**默认** `VW_MZBRJSMXK`，备选 `SF_BRJSMXK`
- 处方主表：**默认** `VW_MZCFK`，备选 `SF_MZCFK`
- 处方明细：**默认** `VW_MZCFMXK`，备选 `SF_CFMXK`
- 挂号主表：**默认** `VW_GHZDK`，备选 `GH_GHZDK`
- 结算金额明细：**默认** `VW_MZJEMXK`，备选 `SF_JEMXK`

### 住院

- 住院首页：`ZY_BRSYK`（无视图）
- 住院结算主表：`ZY_BRJSK`（无视图）
- 住院结算明细：`ZY_BRJSMXK`（无视图）
- 住院病人预交金库：`ZYB_BRYJK`（无视图，日报/在院押金明细优先使用）
- 正常结算费用明细：**默认** `VW_BRFYMXK`，备选 `ZY_BRFYMXK`
- 取消结算费用明细：**默认** `VW_BRFYMXK_QXJS`，备选 `ZY_BRFYMXK_QXJS`
- 住院诊断：**默认** `VW_BRZDQK`，备选 `ZY_BRZDQK` 
- 长期医嘱：**默认** `VW_CQYZK`，备选 `BQ_CQYZK`
- 临时医嘱：**默认** `VW_LSYZK`，备选 `BQ_LSYZK`

## 2) 允许的关联路径

除非用户明确要求非标准口径，否则只能使用以下路径：

### 门诊标准路径

1. `SF_BRJSK.sjh -> SF_BRJSMXK.jssjh`
2. `SF_BRJSK.sjh -> SF_MZCFK.jssjh`
3. `SF_MZCFK.xh -> SF_CFMXK.cfxh`
4. `GH_GHZDK.jssjh -> SF_BRJSK.sjh`
5. `SF_BRJSK.sjh -> SF_JEMXK.jssjh`
6. `SF_CFMXK.cd_idm -> YK_YPCDMLK.idm`
7. `YK_YPCDMLK.idm -> YK_YPCDMLKZK.idm`

### 住院标准路径

1. `ZY_BRJSK.syxh -> ZY_BRSYK.syxh`
2. `ZY_BRJSK.xh -> ZY_BRJSMXK.jsxh`
3. `ZY_BRJSK.xh[jlzt=0] -> ZY_BRFYMXK.jsxh`
4. `ZY_BRJSK.xh[jlzt in (1,2)] -> ZY_BRFYMXK_QXJS.jsxh`
5. `ZY_BRSYK.syxh -> ZY_BRZDQK.syxh`
6. `ZY_BRFYMXK.cd_idm -> YK_YPCDMLK.idm`
7. `YK_YPCDMLK.idm -> YK_YPCDMLKZK.idm`
8. `ZY_BRSYK.syxh -> BQ_CQYZK.syxh`
9. `ZY_BRSYK.syxh -> BQ_LSYZK.syxh`
10. `ZYB_BRYJK.syxh -> ZY_BRSYK.syxh`
11. `ZY_BRSYK.bqdm -> ZY_BQDMK.id`

## 3) 强制过滤规则

### 门诊结算主表

凡是使用 `SF_BRJSK` 或 `VW_MZBRJSK`，必须包含：

- `ybjszt = 2`
- `jlzt in (0,1,2)`

### 住院结算主表

凡是使用 `ZY_BRJSK`，必须包含：

- `ybjszt = 2`
- `jlzt in (0,1,2)`

### 住院医嘱统计

凡是使用住院医嘱表 `VW_LSYZK` / `BQ_LSYZK`、`VW_CQYZK` / `BQ_CQYZK` 做统计时，如用户未另行指定口径，默认必须包含：

- 临时医嘱：`yzzt = 2`
- 长期医嘱：`yzzt in (2,4)`

不得用 `yzzt <> 3` 代替上述默认口径。

### 门诊收费类型

凡是使用 `SF_BRJSK` 统计门诊收费，必须明确：

- `ghsfbz = 0` 表示挂号收费
- `ghsfbz > 0` 或 `ghsfbz = 1` 表示处方收费

不得在未说明的情况下混合挂号收费和处方收费。

### 住院预交金/押金统计

凡是使用 `ZYB_BRYJK` 统计住院预交金、押金、在院押金、出院未结押金时，如用户未另行指定口径，默认必须包含：

- `jlzt in (0,1)`
- `jszt = 0`
- 与患者属性关联时走 `ZYB_BRYJK.syxh -> ZY_BRSYK.syxh`
- 与病区名称关联时走 `ZY_BRSYK.bqdm -> ZY_BQDMK.id`

日报表或单日明细优先使用 `ZYB_BRYJK.lrrq` 作为时间字段，不得擅自改走 `ZY_BRJSK.jsrq`、`ZY_BRSYK.ryrq`、`ZY_BRSYK.cyrq`。

若需求是“住院病人预交金库/在院押金明细”，默认金额口径为：

- `sum(round(a.jje,2) - round(case when a.jlzt in (0,1) and a.jje = 0 then round(a.dje,2) else 0 end,2))`

若需求要区分“在院押金 / 出院未结押金”，默认说明口径为：

- `case a.jsxh when -1 then '出院未结押金' else '在院押金' end`

## 4) 时间字段规则

- 挂号相关统计：优先 `GH_GHZDK.ghrq`
- 门诊收费相关统计：优先 `SF_BRJSK.sfrq`
- 住院结算相关统计：优先 `ZY_BRJSK.jsrq`
- 住院首页相关统计：根据需求选择 `ZY_BRSYK.ryrq` / `cyrq` / 其他首页时间字段
- 住院预交金/押金相关统计：优先 `ZYB_BRYJK.lrrq`

默认区间语义：

- 优先半开区间：`>= @ksrq and < @jsrq_next`
- 如果沿用历史系统写法 `between @ksrq and @jsrq + '24'`，必须在最终口径说明中明确声明
- **闭区间时刻方案**：对于 5XHIS 常见的 `ut_rq16` (yyyyMMddHH:mm:ss) 字段，如需包含整天，可使用 `a.jsrq >= @ksrq AND a.jsrq <= @jsrq + '23:59:59'`。

## 5) 默认视图规则

**默认原则**：优先使用 `VW_*` 视图路线。

仅在以下明确情况使用物理表而非视图：

- 用户明确要求"日报表"、"日统计"、"单日数据"等仅涉及单日或少于 3 天的报表
- 用户明确要求是查询在院患者数据
- 用户明确要求不使用视图
- 需要某些视图不包含的特定字段

门诊视图与物理表对照：

- 结算主表：默认 `VW_MZBRJSK`，备选 `SF_BRJSK`
- 结算明细：默认 `VW_MZBRJSMXK`，备选 `SF_BRJSMXK`
- 处方主表：默认 `VW_MZCFK`，备选 `SF_MZCFK`
- 处方明细：默认 `VW_MZCFMXK`，备选 `SF_CFMXK`
- 挂号主表：默认 `VW_GHZDK`，备选 `GH_GHZDK`
- 金额明细：默认 `VW_MZJEMXK`，备选 `SF_JEMXK`
- 门诊病历诊断：默认 `VW_SF_YS_MZBLZDK`，备选 `SF_YS_MZBLZDK`

住院视图与物理表对照：

- 住院病人预交金库：`ZYB_BRYJK`（无视图）
- 正常结算费用明细：默认 `VW_BRFYMXK`，备选 `ZY_BRFYMXK`
- 取消结算费用明细：默认 `VW_BRFYMXK_QXJS`，备选 `ZY_BRFYMXK_QXJS`

**重要**：如果使用了物理表而非默认视图，必须在结果中明确说明原因。

## 6) 金额优先级与优惠规则

### 门诊金额优先级

1. `SF_CFMXK.zje`
2. `SF_BRJSMXK.xmje`
3. `SF_BRJSK.zje`

### 住院金额优先级

1. `ZY_BRFYMXK.zje`
2. `ZY_BRJSMXK.xmje`
3. `ZY_BRJSK.zje`

不得在同一 KPI 中静默混用多个优先级。

### 优惠金额规则

若需求涉及"是否包含优惠金额"，必须按 `YY_CONFIG.id='Z001'` 处理，并在结果中说明：

- 控制来源：`YY_CONFIG.id='Z001'`
- 缺省策略：配置缺失时采用的默认口径
- 公式类型：处方明细公式 or 结算明细公式

常见公式：

- 处方明细包含优惠：`ypsl * ylsj * cfts * ts / ykxs`
- 处方明细不含优惠：`ypsl * (ylsj - yhdj) * cfts * ts / ykxs`
- 结算明细包含优惠：`xmje`
- 结算明细不含优惠：`xmje - yhje`

## 7) 禁止明细链路横向放大

以下组合如果直接 join，极易造成金额或数量乘积放大：

- `SF_BRJSK -> SF_BRJSMXK` 与 `SF_BRJSK -> SF_MZCFK -> SF_CFMXK`
- `SF_BRJSK -> SF_JEMXK` 与任何其他门诊明细链路
- `ZY_BRJSK -> ZY_BRJSMXK` 与 `ZY_BRJSK -> ZY_BRFYMXK`
- `ZY_BRJSK -> ZY_BRJSMXK` 与 `ZY_BRJSK -> ZY_BRFYMXK_QXJS`

必须采用以下之一：

- 先聚合再关联
- `union all` 后再汇总
- 在相同粒度中做单链路输出

禁止直接把多个一对多明细链路挂在同一个头表上后再汇总总金额。

## 8) 参数规则

- 每个可选参数都必须给默认值
- `'-1'` 作为"全部"默认值，除非用户明确要求改变
- 对空字符串参数，先标准化为 `'-1'`
- **数据类型规范**：参数与局部变量必须优先使用系统定义的 `ut_*` 类型（详见 `references/5XHIS自定义数据类型.md`）。原则上禁止使用原生 SQL 类型，以保证数据库兼容性。
  - 核心字典 ID (科室/医生)：`ut_ksdm` / `ut_czyh`
  - 日期字符串：`ut_rq8` (8位) / `ut_rq16` (16位)
  - 金额：`ut_money` (money) 或 `ut_je18` (numeric(18,2))
  - 数量/系数：`ut_sl10` (numeric(10,2)) / `ut_dwxs` (numeric(12,4))
  - 标志/布尔：`ut_bz` (smallint)

## 9) 输出规则

每个最终交付都必须明确：

1. 统计粒度
2. 分组维度
3. 时间字段
4. 状态过滤
5. 金额来源与公式
6. 优惠口径
7. 排序规则
8. 风险说明

### 9.1) 药房库存（YF_YFZKC）默认口径

当用户需求为“查询药房库存 / 药房药品库存 / 药房库存明细”等未另行指定的库存查询时，默认输出以下字段口径：

- `kcsl3 as 库存量`
- `djsl as 冻结数量`
- `kcsl3 - djsl as 可用库存量`

### 9.2) 药库库存（YK_YKZKC）默认口径

当用户需求为“查询药库库存 / 药库药品库存 / 药库库存明细”等未另行指定的库存查询时，默认按药库系数 `ykxs` 折算后输出：

- `kcsl / b.ykxs as 库存量`
- `djsl / b.ykxs as 冻结数量`
- `(kcsl - djsl) / b.ykxs as 可用库存量`

其中 `ykxs` 默认取 `YK_YPCDMLK.ykxs`，建议关联：`YK_YKZKC.cd_idm -> YK_YPCDMLK.idm`。

## 10) 性能优化与处理 (Performance & Optimization)

针对百万级/千万级数据量（如年度报表），存储过程的执行时长目标为 **<15 秒**。必须遵循以下硬性逻辑建议：

### 10.1) 存储过程编写范式

- **谓词下推与早期过滤**：优先利用索引（如日期）将符合条件的 `xh/sjh` 筛选到窄列 `#Temp` 表中。严禁直接将百万级头表联接千万级明细表。
- **分步聚合（Aggregation Pre-Join）**：
  1. 在明细关联阶段（如 `ZY_BRFYMXK`）只取金额字段进行 `SUM` 或 `COUNT`。
  2. 在临时表中完成数据降维。
  3. 最后一步才关联低频/小规模字典表（如 `YY_KSBMK`, `YY_ZGBMK`）获取展示名称。
- **临时表字段完整性**：使用 `SELECT ... INTO #temp` 创建临时表时，必须确保包含所有后续引用的字段。不得出现"创建时缺少字段,后续引用时报错"的情况。
  - **错误示例**：
    ```sql
    -- 第一步：只插入 sjh
    SELECT a.sjh INTO #target_js FROM SF_BRJSK a WHERE ...;
    -- 第二步：引用 a.ksdm 导致报错
    SELECT a.ksdm, b.dxmdm FROM #target_js a INNER JOIN ...; -- 列名 'ksdm' 无效
    ```
  - **正确示例**：
    ```sql
    -- 第一步：包含所有需要的字段
    SELECT a.sjh, a.ksdm INTO #target_js FROM SF_BRJSK a WHERE ...;
    -- 第二步：正常引用
    SELECT a.ksdm, b.dxmdm FROM #target_js a INNER JOIN ...;
    ```
- **强制使用 (NOLOCK)**：所有物理表查询必须带 `WITH (NOLOCK)`。
- **禁止标量函数**：重聚合路径严禁使用标量 UDF。
- **临时表管理**：优先使用 `SELECT ... INTO #Temp`。明细量大时，为临时表增加聚集索引（如 `CREATE CLUSTERED INDEX`）。
- **PIVOT 优化（Pivot-then-Join）**：在编写动态纵横转换（PIVOT）报表时，应避免在 PIVOT 的源查询中进行多表关联。
  - **错误习惯**：在透视前就 Join 出所有字典名称和计算列。这会导致 Join 运算被千万级数据重复执行。
  - **推荐范式**：先在透视子查询中仅保留 ID 和金额，完成 PIVOT 透视后，再对结果集（已聚合后的少量行）进行 `LEFT JOIN` 关联名称或汇总比例。通常能带来 10-100 倍的性能提升。

### 10.3) 经过验证的高性能范式：三步聚合模型 (Validated Gold Standard)

针对百万级数据量且包含字典关联的报表，**必须**采用以下三步模型，该模型已在年度报表中验证可将耗时从 7s 降低至 4s 以内：

1.  **第一步：谓词下推 (Narrow Filter)**
    - 利用索引列（如 `jsrq`）将符合条件的 `xh` (结算序号) 或 `sjh` (收据号) 筛选到窄列临时表 `#target_js` 中。
    - 为该临时表建立主键或聚集索引。
2.  **第二步：基于 ID 的早期聚合 (Early Aggregation by ID)**
    - 将 `#target_js` 与明细表 (`VW_BRFYMXK`) 关联。
    - **严禁**在此步骤关联字典表（如 `YY_SFDXMK`）。
    - 仅按 ID (如 `ysdm`, `dxmdm`) 进行 `GROUP BY` 聚合金额。
3.  **第三步：延后字典关联 (Deferred Dictionary Join)**
    - 将聚合后的结果集（通常已降至几百行）再与字典表关联获取名称和统计标志。

### 10.4) 执行计划与暗示 (Hints)

- **OPTION (RECOMPILE)**：涉及大跨度日期参数（如查 1 个月 vs 1 年）时，必须添加此暗示以防止参数嗅探（Parameter Sniffing）导致性能劣化。
- **MAXDOP 暗示**：对于年度/全院级大扫描报表，建议使用 `OPTION (MAXDOP N)`（N 视服务器核心数而定，通常为 4 或 8）以加速并行处理。
- **SARGable 过滤**：过滤条件两侧严禁对索引列使用函数（如 `substring(lrrq,1,8)`），应使用原生比较（如 `lrrq >= @ksrq`）。


- **视图选路**：时间跨度 > 31 天或跨年查询时，必须走 `VW_*` 路线（即第 5 条规则）。
- **细粒度控制**：输出明细数据时必须严格控制列数和 Top 范围。

## 11) 禁止模式

- 缺失 `SF_BRJSK` / `ZY_BRJSK` 强制结算过滤
- 未声明金额口径
- 未声明时间口径
- 静默把挂号时间换成收费时间，或反之
- 非聚合字段未进入 `group by`
- 多个一对多明细链路直接横向拼接
- 在报表 SP 中对物理表执行 `drop/delete/truncate/update/insert/merge/alter`
- 使用游标
- 临时表存在性判断
- `select *`
- **PIVOT 命名冲突**：PIVOT 后产生的列名（即业务项目名）不得与 PIVOT 源查询中已有的列名冲突（例如在透视前定义了名为"西药费"的汇总列，而透视项中也包含"西药费"）。建议对内部汇总列使用下划线前缀/属性后缀（如 `_药费_Total`）。

## 12) 存储过程固定要求

每个生成的 SP 都必须：

- 以 `SET ANSI_NULLS ON` + `GO` 开头
- 紧跟 `SET QUOTED_IDENTIFIER OFF` + `GO`
- 过程名以 `usp_report_` 开头
- 包含 `set nocount on`
- 在 `AS` 后紧跟块注释
- 建议使用 `create or alter proc dbo.usp_report_xxx`

## 13) 敏感数据合规

如果结果包含以下任一信息，必须给出合规提醒：

- 医生
- 科室
- 药品
- 金额
- 数量
- 患者明细

提醒内容必须包含：

- 该报表涉及敏感数据
- 必须经过客户确认
- 上线或正式交付前需提供确认函/审批文件

## 15) 会话管理与应急处理

由于 HIS 环境数据量巨大，每个存储过程交付时，必须在 SQL 代码块之后附加以下**标准运维提示**：

> **【运维提示】若该报表执行时长异常或需要手动终止：**
> 1. 请在 SSMS (SQL Server Management Studio) 查询窗口右下角状态栏确认当前的会话 ID (SPID)。
> 2. 打开新查询窗口执行 `KILL <SPID>;` 命令即可强制停止该任务。
> 3. 建议优先通过缩小时间范围 `@ksrq/@jsrq` 进行测试，或根据反馈日志进行逻辑优化。

## 14) 兼容性与自定义函数

- **禁止默认依赖非标准自定义函数**：如 `fun_subset`、`fun_getage` 等。并非所有现场环境都预装了这些函数。
- **推荐替代方案**：
  - 列表过滤：使用 `(CHARINDEX(',' + target_col + ',', ',' + @param + ',') > 0 OR @param = '-1')`。
  - 简单逻辑：优先使用原生 T-SQL 内置函数（如 `COALESCE`, `NULLIF`, `CASE WHEN` 等）。
- **特殊情况**：若必须使用自定义函数，应在 SP 注释中明确注明"环境依赖"，或在 SP 内部包含该函数的存在性检查逻辑（不推荐）。
