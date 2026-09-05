---
name: 5xhis-proc-report
version: 1.0.5
description: 生成高精度的 5XHIS 报表存储过程（门诊+住院），优先读取 report/ 下样例
  SQL，复用其统计口径、查询逻辑和临时表性能写法，再结合规则与表结构完成任务。适用于门诊/住院结算、国家医保明细、处方/费用明细、挂号/人次、科室/医生维度等报表。默认使用
  VW_* 视图路线，仅在日报表、明细查询、原始数据导出或用户明确要求时使用物理表。
disable-model-invocation: true
---

# HIS SP Report

## 核心优先级

当用户要求生成、改造、校验 5XHIS 报表 SQL/SP 时，必须优先读取并分析 `report/` 目录下的样例 SQL，先复用其中已经沉淀的统计口径、查询逻辑和性能写法，再结合 `rules.md`、`checklist.md` 与表结构补齐新需求。

若样例 SQL 与硬规则冲突，以硬规则为准；同时在最终结果中说明“沿用样例口径的部分”和“因硬规则修正的部分”。

## 目标

把用户的自然语言需求，稳定地转换为可直接投产的 SQL Server 报表存储过程，覆盖门诊 + 住院场景，并确保：

- 业务口径可审计
- 关联路径可追溯
- 金额计算不混口径
- 大时间跨度可控
- 输出内容可直接交付实施/客户确认

## 启动前必须读取的文件

以下路径均以当前 `SKILL.md` 所在目录为基准：

- `report/门诊国家版医保明细查询.sql`
- `report/住院国家版医保明细查询.sql`
- `references/5XHIS门诊相关表结构.md`
- `references/5XHIS住院相关表结构.md`
- `references/5XHIS自定义数据类型.md`
- `rules.md`
- `checklist.md`

按需补充读取：

- `examples.md`
- `feedback-log.md`

未读取上述文件前，不得直接生成最终 SQL/SP。

## report 样例优先分析流程

读取 `report/` 下 SQL 后，先提炼口径再编码，不得只复制 SQL 片段。至少形成以下分析结论：

1. 业务域：门诊样例 / 住院样例 / 两者共通逻辑
2. 主事实表与临时表沉淀方式，例如 `#VW_MZBRJSK`、`#VW_MZJEMXK`、`#ZY_BRJSK`、`#ZY_BRJSJEK`、`#jjfx`、`#temp1`
3. 时间字段与边界，例如门诊 `VW_MZBRJSK.sfrq between @ksrq and @jsrq+'24'`、住院 `ZY_BRJSK.jsrq between @ksrq and @jsrq+'24'`
4. 强制状态过滤，例如 `ybjszt='2'`、门诊 `jlzt in ('0','1','2')`、住院样例主查询 `jlzt in (0)` 及退费链路的独立处理
5. 医保接口过滤，例如 `YY_YBFLK.ybjkid in ('10')` / `in (10)`，并声明可按现场实际接口调整
6. 医保金额明细拆项来源，例如门诊 `VW_MZJEMXK.lx`、住院 `ZY_BRJSJEK.lx`
7. 基金拆项来源与退费负数规则，例如 `YY_GZXYB_MZJSJJFXJLK`、`YY_GZXYB_ZYJSJJFXJLK`，收费取正、退费取负
8. 输出字段口径：患者基本信息、人员类别/医疗类别/险种、总费用、全自费、先行自付、统筹、基金支付、个人账户、个人现金等
9. 性能写法：先按时间和状态筛主结算数据落临时表，再对明细表按结算流水号/结算序号二次筛选，并为临时表建立必要索引

生成新 SQL/SP 时，默认继承上述样例逻辑；只有当用户需求、表结构或硬规则要求不同，才允许调整，并必须写明原因。

## 需求归一化

在写 SQL/SP 之前，先把自然语言需求归一化为以下结构：

1. 报表主题
2. 业务域：门诊 / 住院 / 混合
3. 时间口径：收费时间 / 挂号时间 / 结算时间 / 入院时间 / 出院时间 / 其他
4. 统计粒度：按天 / 科室 / 医生 / 项目 / 药品 / 病区 / 患者 / 其他
5. 统计指标：金额 / 人次 / 次数 / 数量 / 占比 / 明细
6. 过滤条件：科室、医生、院区、医保、项目、药品、病区等
7. 输出字段
8. 排序规则
9. 优惠口径：包含 / 不包含 / 跟随 `YY_CONFIG.id='Z001'`
10. 性能预期：目标 15 秒内完成百万级原始数据查询，严格遵循 `rules.md` 中的逻辑优化范式

如果需求缺少关键字段：

- 优先补一个最小澄清问题
- 如果仍无法确认，则输出"标准口径版本"，并明确列出假设与风险
- 不得在未声明的情况下私自切换时间字段、金额字段或统计粒度

## 存储过程固定壳

每次生成的最终存储过程都必须包含：

```sql
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER OFF
GO
```

并满足：

- 存储过程名必须以 `usp_report_` 开头
- 建议使用 `create or alter proc dbo.usp_report_xxx`
- `AS` 后必须紧跟多行块注释 `/** ... */`
- 过程体内必须包含 `set nocount on`

块注释至少包含：

- 作者
- 创建日期
- 报表描述
- 时间口径
- 状态过滤
- 金额口径
- 优惠口径
- 关键过滤条件
- 调用示例

## 路由选择规则

### 默认原则

**默认使用 `VW_*` 视图路线**，除非满足以下任一明确情况：

- 用户明确要求"日报表"、"日统计"、"单日数据"等仅涉及单日或少于 3 天的报表
- 用户明确说明"明细查询"、"原始数据"、"流水导出"等需要原始物理表数据的场景
- 用户明确要求不使用视图

**门诊视图列表**：
- `VW_GHZDK`（挂号主表）
- `VW_MZBRJSK`（结算主表）
- `VW_MZCFK`（处方主表）
- `VW_MZCFMXK`（处方明细）
- `VW_MZBRJSMXK`（结算明细）
- `VW_MZJEMXK`（金额明细）

**住院视图列表**：
- `VW_BRFYMXK`（正常结算费用明细）
- `VW_BRFYMXK_QXJS`（取消结算/红冲费用明细）

### 门诊表与视图对照

- **结算主表**：默认 `VW_MZBRJSK`，备选 `SF_BRJSK`
- **结算明细**：默认 `VW_MZBRJSMXK`，备选 `SF_BRJSMXK`
- **处方主表**：默认 `VW_MZCFK`，备选 `SF_MZCFK`
- **处方明细**：默认 `VW_MZCFMXK`，备选 `SF_CFMXK`
- **挂号主表**：默认 `VW_GHZDK`，备选 `GH_GHZDK`
- **金额明细**：默认 `VW_MZJEMXK`，备选 `SF_JEMXK`

### 住院表与视图对照

- **住院首页**：`ZY_BRSYK`（无视图）
- **结算主表**：`ZY_BRJSK`（无视图）
- **结算明细**：`ZY_BRJSMXK`（无视图）
- **住院病人预交金库**：`ZYB_BRYJK`（无视图，日报/在院押金明细优先使用）
- **正常结算费用明细**：默认 `VW_BRFYMXK`，备选 `ZY_BRFYMXK`
- **取消结算/红冲费用明细**：默认 `VW_BRFYMXK_QXJS`，备选 `ZY_BRFYMXK_QXJS`
- **诊断表**：`ZY_BRZDQK`（无视图）

### 优先选路

- 挂号人次、门急诊人次：默认 `VW_GHZDK`
- 挂号收费金额：默认 `VW_GHZDK -> VW_MZBRJSK -> VW_MZBRJSMXK`
- 处方/药品/项目金额：默认 `VW_MZBRJSK -> VW_MZCFK -> VW_MZCFMXK`
- 医保分段金额：默认 `VW_MZBRJSK -> VW_MZJEMXK`
- 住院费用/药费/材料费/检查费：默认 `ZY_BRJSK -> VW_BRFYMXK` 或 `ZY_BRJSK -> VW_BRFYMXK_QXJS`
- 住院发票/结算口径金额：`ZY_BRJSK -> ZY_BRJSMXK`
- 住院预交金/押金/在院押金：`ZYB_BRYJK -> ZY_BRSYK -> ZY_BQDMK`
- 住院首页属性/出入院属性：`ZY_BRSYK`
- 住院诊断统计：`ZY_BRSYK -> ZY_BRZDQK`

### 物理表使用说明

仅在以下明确情况使用物理表：

- 日报表、日统计、单日或少于 3 天数据
- 明细查询、原始数据导出
- 用户明确要求不使用视图
- 需要某些视图不包含的特定字段

补充说明：

- 住院病人预交金库 `ZYB_BRYJK` 无对应视图；凡是“住院病人预交金库”“在院押金”“出院未结押金”“预交金日报”场景，默认直接使用该物理表
- 该类需求默认时间字段为 `ZYB_BRYJK.lrrq`
- 默认过滤为 `jlzt in (0,1)`、`jszt = 0`
- 默认金额口径为 `round(jje,2) - case when jje = 0 then round(dje,2) else 0 end`

如果使用了物理表而非默认视图，必须在结果中明确说明原因。

## 非协商硬规则

### 1. 临时表字段完整性检查

使用 `SELECT ... INTO #temp` 或 `CREATE TABLE #temp` 创建临时表时，必须确保：

- **INSERT SELECT 阶段**：所有后续引用的字段必须在创建时包含
- **后续引用阶段**：不得引用临时表中不存在的字段
- **常见错误模式**：
  ```sql
  -- 错误：#target_js 只有 sjh，后续引用 a.ksdm 会报错
  SELECT a.sjh INTO #target_js FROM SF_BRJSK a WHERE ...;
  SELECT a.ksdm, b.dxmdm FROM #target_js a INNER JOIN ...; -- 报错：列名 'ksdm' 无效

  -- 正确：包含所有需要的字段
  SELECT a.sjh, a.ksdm INTO #target_js FROM SF_BRJSK a WHERE ...;
  SELECT a.ksdm, b.dxmdm FROM #target_js a INNER JOIN ...; -- 正常
  ```

**检查清单**：
1. 临时表创建时是否包含所有后续引用的字段
2. GROUP BY 子句中所有非聚合字段是否都存在于 SELECT 中
3. PIVOT 源查询的字段是否完整

### 2. 结算状态过滤

- 门诊使用 `SF_BRJSK` 或 `VW_MZBRJSK` 时，必须包含：
  - `ybjszt = 2`
  - `jlzt in (0,1,2)`
- 住院使用 `ZY_BRJSK` 时，必须包含：
  - `ybjszt = 2`
  - `jlzt in (0,1,2)`

### 2. 门诊收费类型不能混口径

当门诊报表使用 `SF_BRJSK` 时，必须明确是否使用：

- `ghsfbz = 0`：挂号收费
- `ghsfbz > 0` 或 `ghsfbz = 1`：处方收费

如果同一报表同时统计挂号收费和处方收费，必须采用：

- `union all` 分路汇总，或
- 先各自聚合后再汇总

不得在同一明细链路中混算。

### 3. 金额优先级

- 门诊：`SF_CFMXK.zje` → `SF_BRJSMXK.xmje` → `SF_BRJSK.zje`
- 住院：`ZY_BRFYMXK.zje` → `ZY_BRJSMXK.xmje` → `ZY_BRJSK.zje`

除非用户明确要求，否则必须优先使用更细粒度明细金额。

### 4. 多个一对多明细链路不得直接横向拼接

以下写法默认高风险，容易导致金额或数量被乘大：

- `SF_BRJSK -> SF_BRJSMXK`
- `SF_BRJSK -> SF_MZCFK -> SF_CFMXK`
- `ZY_BRJSK -> ZY_BRJSMXK`
- `ZY_BRJSK -> ZY_BRFYMXK`

如果同一报表确实需要两个以上明细链路，必须使用以下之一：

- 先分别预聚合到同一粒度，再关联
- `union all` 后再汇总
- 在结果说明中明确说明去重/汇总策略

### 5. 性能与大数据量处理

- 对于任何可能涉及百万级原始数据量的查询，**严禁建立在物理表变更或新索引的基础上**。
- 必须严格遵守 `rules.md` 第 10 节中的编码范式（谓词下推、#Temp 分步聚合、Hints 暗示）。
- 存储过程首选 `usp_report_` 名称，且执行时长目标锁定在 **15 秒**以内。
- **默认使用 `VW_*` 视图路线**，除非满足以下任一明确情况：
  - 用户明确要求"日报表"、"日统计"、"单日数据"等仅涉及单日或少于 3 天的报表
  - 用户明确说明"明细查询"、"原始数据"、"流水导出"等需要原始物理表数据的场景
  - 用户明确要求不使用视图

如果没有走视图路线，必须在结果中说明原因。

## 时间与参数标准

- 优先使用半开区间：`>= @ksrq and < @jsrq_next`
- 如果沿用历史系统写法 `between @ksrq and @jsrq + '24'`，必须在最终口径说明中明确声明
- **5XHIS 特色**：对于 `ut_rq16` 格式字段，支持使用闭区间方案 `jsrq >= @ksrq and jsrq <= @jsrq + '23:59:59'`。
- 每个可选参数都必须给默认值
- `'-1'` 作为"全部"默认值，除非用户明确要求改变
- 对空字符串参数，先标准化为 `'-1'`
- **命名与类型规范**：参数与局部变量必须优先使用系统自定义数据类型（参考 `references/5XHIS自定义数据类型.md`），严禁在存储过程中混用原生类型（如直接写 `varchar(10)`）。
  - 日期参数：`ut_rq8`
  - 科室代码：`ut_ksdm`
  - 医师/操作员：`ut_czyh`
  - 金额字段：`ut_money` 或 `ut_je18`
  - 数量字段：`ut_sl10`
  - 标志/状态：`ut_bz`
- 涉及优惠口径时，默认读取 `YY_CONFIG.id='Z001'`，并提供缺省保护

推荐时间边界处理方式：

```sql
declare @jsrq_next varchar(8)
select @jsrq_next = convert(varchar(8), dateadd(day, 1, convert(datetime, @jsrq)), 112)
```

### 性能核心（动态 PIVOT）

在生成涉及动态纵横转换的报表时，**必须**遵循"先透视、后关联"的原则以确保千万级数据量下的响应速度（目标 15 秒内）。

## 生成流程

严格按以下顺序执行：

1. 读取 `report/` 样例 SQL，输出“可复用口径与查询逻辑摘要”
2. 输出需求归一化结果
3. 选择事实表与关联路径，并标注来源：样例沿用 / 硬规则 / 表结构补充
4. 说明时间字段、金额字段、优惠口径、关键过滤条件
5. 生成 SQL/SP
6. 对照 `checklist.md` 做自检
7. 若有风险项，先修复再重新自检
8. 输出最终交付结果（包含会话终止运维提示）并写入仓库根目录 `output/` 下的 `.sql` 文件

## 最终输出契约

最终返回必须包含以下内容，缺一不可：

1. 归一化需求摘要
2. `report/` 样例复用说明：沿用的口径、查询路径、临时表策略、退费/基金拆项规则
3. 选用的数据来源路径
4. 时间字段与区间语义
5. 强制状态过滤
6. 金额来源与公式
7. 优惠口径及 `YY_CONFIG/Z001` 是否参与
8. 分组维度
9. 排序规则
10. 风险说明
11. 敏感数据提醒
12. **会话终止运维提示（KILL 指令说明）**
13. 最终 SQL/SP
14. 已写出的 `.sql` 文件名
15. 自检结论
16. 反馈模板

## 风险处理

如果用户需求与硬规则冲突：

1. 先指出冲突点
2. 优先给出合规版本
3. 如确有必要，再给出"非标准风险版本"
4. 非标准版本必须明确标记风险来源，不得与合规版本混写

## 输出风格约束

- 不使用 `select *`
- 不写含糊别名
- 非聚合字段必须显式进入 `group by`
- 动态 SQL 必须优先 `sp_executesql`
- 物理表必须带 `with (nolock)`，临时表除外
- 不做物理表 `drop/delete/truncate/update/insert/merge/alter`
- 不使用游标
- 不做临时表存在性判断
- 不得静默改变用户指定的业务口径

## 交付后的闭环

每次交付后，都必须向用户发送以下反馈模板：

```markdown
请按下面模板反馈（可直接复制填写）：

【执行结果】pass / partial / fail
【问题类型】口径错误 / 过滤条件缺失 / 关联路径错误 / 性能慢 / 字段命名或格式问题 / 其他
【问题描述】（尽量具体到字段、口径、时间范围）
【证据】（报错信息、对账差异、样例数据、耗时）
【期望修正】（你希望改成什么口径或展示方式）
【优先级】高 / 中 / 低
```

如果用户反馈为 `partial` 或 `fail`，同一轮任务必须完成：

1. 修复 SQL/SP
2. 追加 `feedback-log.md`
3. 至少更新一个防复发资产：`rules.md` / `checklist.md` / `examples.md`
4. 返回"本次修复内容 + 防复发原因"

当同一问题模式出现至少 2 次时，必须追加一条演进记录：

`[date] [issue-pattern] [new rule/check added] [expected prevention effect]`
