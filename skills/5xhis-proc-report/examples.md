# HIS Report SP Generation Examples

## Example 1：按收费日期统计门诊处方收费，按科室汇总

### 用户需求

“按收费日期统计门诊费用，维度是科室，支持按院区过滤。”

### 需求归一化

- 业务域：门诊
- 事实路径：`VW_MZBRJSK -> VW_MZCFK -> VW_MZCFMXK`
- 时间字段：`a.sfrq`
- 统计粒度：科室
- 指标：处方收费金额
- 强制过滤：`a.ybjszt=2 and a.jlzt in (0,1,2)`
- 收费类型：`a.ghsfbz = 1`
- 说明：本例为大跨度优先视图写法

### SQL 骨架

```sql
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER OFF
GO
create or alter proc dbo.usp_report_example_mz_cffy_by_ks_5X
    @ksrq ut_rq8,
    @jsrq ut_rq8,
    @yydm ut_dm2 = '-1'
as
/***
[作    者] AI
[创建日期] 2026-04-10
[报表描述] 按收费日期统计门诊处方收费，按科室汇总
[口径说明]
1. 时间口径：SF_BRJSK.sfrq（收费日期）
2. 业务口径：SF_BRJSK.ghsfbz = 1（处方收费）
3. 强制过滤：ybjszt = 2，jlzt in (0,1,2)
4. 金额口径：处方明细金额 `VW_MZCFMXK.zje`
[调用示例]
exec dbo.usp_report_example_mz_cffy_by_ks_5X '20260401','20260430','-1'
***/
set nocount on;

declare @jsrq_next varchar(8);
select @jsrq_next = convert(varchar(8), dateadd(day, 1, convert(datetime, @jsrq)), 112);

select
    b.ksdm,
    e.name as ksmc,
    sum(c.zje) as je
from VW_MZBRJSK a with (nolock)
inner join VW_MZCFK b with (nolock) on a.sjh = b.jssjh
inner join VW_MZCFMXK c with (nolock) on b.xh = c.cfxh
left join YY_KSBMK e with (nolock) on b.ksdm = e.id
where a.sfrq >= @ksrq
  and a.sfrq < @jsrq_next
  and a.ybjszt = 2
  and a.jlzt in (0,1,2)
  and a.ghsfbz = 1
  and (e.yydm = @yydm or @yydm = '-1')
group by b.ksdm, e.name;
```

## Example 2：按挂号时间统计挂号/门诊/急诊人次

### 用户需求

“按挂号时间统计挂号人次、门诊人次、急诊人次，按科室汇总。”

### 规则要点

- 时间字段必须是 `GH_GHZDK.ghrq`
- 人次正负号必须依据挂号记录状态处理
- 不应改走 `SF_BRJSK.sfrq`

### SQL 骨架

```sql
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER OFF
GO
create or alter proc dbo.usp_report_example_ghrc_by_ks_5X
    @ksrq ut_rq8,
    @jsrq ut_rq8,
    @yydm ut_dm2 = '-1'
as
/***
[作    者] AI
[创建日期] 2026-04-10
[报表描述] 按挂号时间统计挂号/门诊/急诊人次，按科室汇总
[口径说明]
1. 时间口径：GH_GHZDK.ghrq（挂号时间）
2. 人次口径：jlzt in (0,1) 记 +1；jlzt = 2 记 -1
[调用示例]
exec dbo.usp_report_example_ghrc_by_ks_5X '20260401','20260430','-1'
***/
set nocount on;

declare @jsrq_next varchar(8);
select @jsrq_next = convert(varchar(8), dateadd(day, 1, convert(datetime, @jsrq)), 112);

select
    b.ghksdm as ksdm,
    sum(case when b.jlzt in (0,1) then 1 when b.jlzt = 2 then -1 else 0 end) as ghrc,
    sum(case when b.ghlb <> 1 then case when b.jlzt in (0,1) then 1 when b.jlzt = 2 then -1 else 0 end else 0 end) as mzrc,
    sum(case when b.ghlb = 1 then case when b.jlzt in (0,1) then 1 when b.jlzt = 2 then -1 else 0 end else 0 end) as jzrc
from VW_GHZDK b with (nolock)
left join YY_KSBMK c with (nolock) on b.ghksdm = c.id
where b.ghrq >= @ksrq
  and b.ghrq < @jsrq_next
  and (c.yydm = @yydm or @yydm = '-1')
group by b.ghksdm;
```

## Example 3：强制过滤反例

### 错误写法

```sql
from SF_BRJSK a
where a.sfrq between @ksrq and @jsrq
```

### 错误原因

- 缺失 `a.ybjszt = 2`
- 缺失 `a.jlzt in (0,1,2)`
- 未说明 `between` 的边界语义

### 修正写法

```sql
declare @jsrq_next varchar(8)
select @jsrq_next = convert(varchar(8), dateadd(day, 1, convert(datetime, @jsrq)), 112)

from SF_BRJSK a with (nolock)
where a.sfrq >= @ksrq
  and a.sfrq < @jsrq_next
  and a.ybjszt = 2
  and a.jlzt in (0,1,2)
```

## Example 4：一对多链路放大反例

### 错误写法

```sql
select
    a.sjh,
    sum(b.xmje) as jsmx_je,
    sum(d.zje) as cfmx_je
from SF_BRJSK a with (nolock)
inner join SF_BRJSMXK b with (nolock) on a.sjh = b.jssjh
inner join SF_MZCFK c with (nolock) on a.sjh = c.jssjh
inner join SF_CFMXK d with (nolock) on c.xh = d.cfxh
where a.ybjszt = 2
  and a.jlzt in (0,1,2)
group by a.sjh
```

### 错误原因

- `SF_BRJSMXK` 与 `SF_CFMXK` 都是头表下的一对多明细
- 直接横向 join 会造成金额乘积放大

### 正确思路

- 先把 `SF_BRJSMXK` 聚合到 `sjh`
- 再把 `SF_CFMXK` 聚合到 `sjh`
- 最后按 `sjh` 关联

### 修正骨架

```sql
with jsmx as (
    select
        a.sjh,
        sum(b.xmje) as jsmx_je
    from SF_BRJSK a with (nolock)
    inner join SF_BRJSMXK b with (nolock) on a.sjh = b.jssjh
    where a.ybjszt = 2
      and a.jlzt in (0,1,2)
    group by a.sjh
),
cfmx as (
    select
        a.sjh,
        sum(d.zje) as cfmx_je
    from SF_BRJSK a with (nolock)
    inner join SF_MZCFK c with (nolock) on a.sjh = c.jssjh
    inner join SF_CFMXK d with (nolock) on c.xh = d.cfxh
    where a.ybjszt = 2
      and a.jlzt in (0,1,2)
    group by a.sjh
)
select
    a.sjh,
    isnull(b.jsmx_je, 0) as jsmx_je,
    isnull(c.cfmx_je, 0) as cfmx_je
from SF_BRJSK a with (nolock)
left join jsmx b on a.sjh = b.sjh
left join cfmx c on a.sjh = c.sjh
where a.ybjszt = 2
  and a.jlzt in (0,1,2)
```

## Example 5：住院费用明细按结算状态分路

### 场景

“统计住院费用金额，要求包含正常结算与取消结算记录。”

### 规则要点

- `jlzt = 0` 走 `ZY_BRFYMXK`
- `jlzt in (1,2)` 走 `ZY_BRFYMXK_QXJS`
- 两条链路应 `union all` 后再汇总

### SQL 骨架

```sql
select
    x.ksdm,
    sum(x.zje) as zje
from (
    select
        b.ksdm,
        c.zje
    from ZY_BRJSK a with (nolock)
    inner join ZY_BRSYK b with (nolock) on a.syxh = b.syxh
    inner join VW_BRFYMXK c with (nolock) on a.xh = c.jsxh
    where a.ybjszt = 2
      and a.jlzt = 0

    union all

    select
        b.ksdm,
        c.zje
    from ZY_BRJSK a with (nolock)
    inner join ZY_BRSYK b with (nolock) on a.syxh = b.syxh
    inner join VW_BRFYMXK_QXJS c with (nolock) on a.xh = c.jsxh
    where a.ybjszt = 2
      and a.jlzt in (1,2)
) x
group by x.ksdm
```

## Example 6：动态纵横转换 (PIVOT) 高性能优化范式 (Validated 4s)

### 场景

“按医师汇总住院收入，大项目横向展示，并计算各类药占比。要求针对年度数据量进行极致性能优化。”

### 关键规则 (三步聚合模型)

1.  **第一步：谓词下推**：将结算 ID 存入窄临时表，并建立主键。
2.  **第二步：基于 ID 聚合**：仅按医师 ID 和大项 ID 聚合金额，严禁在此步骤 Join 字典表。
3.  **第三步：延后关联与透视**：行数降维后才关联名称，并在 PIVOT 结果集上关联医师姓名。

### SQL 骨架

```sql
-- 1. 早期过滤 (Predicate Pushdown)
CREATE TABLE #target_js (xh ut_xh12 PRIMARY KEY);
INSERT INTO #target_js SELECT xh FROM ZY_BRJSK WITH (NOLOCK)
WHERE jsrq >= @ksrq AND jsrq <= @jsrq + ' 23:59:59' AND ybjszt=2 AND jlzt=0
OPTION (RECOMPILE);

-- 2. 早期聚合 (Aggregation by ID Only)
SELECT d.ysdm, d.dxmdm, SUM(d.zje) as zje
INTO #temp_agg
FROM #target_js a
INNER JOIN VW_BRFYMXK d WITH (NOLOCK) ON a.xh = d.jsxh
GROUP BY d.ysdm, d.dxmdm
OPTION (RECOMPILE);

-- 3. 延后关联字典并准备透视数据
SELECT t.ysdm, c.name as dxmmc, t.zje
INTO #temp_ready
FROM #temp_agg t
INNER JOIN YY_SFDXMK c WITH (NOLOCK) ON t.dxmdm = c.id;

-- 4. 医师级汇总数据 (用于占比计算)
SELECT ysdm, sum(zje) as TotalJE
INTO #summary FROM #temp_agg GROUP BY ysdm;

-- 5. 动态透视 + 结果集 Join
-- [构建动态列 @cols 略...]
DECLARE @sql NVARCHAR(MAX) = N'
SELECT pvt.ysdm AS 医师代码, ys.name AS 医师名称, ' + @select_cols + ', s.TotalJE
FROM (SELECT ysdm, dxmmc, zje FROM #temp_ready) src
PIVOT (SUM(zje) FOR dxmmc IN (' + @cols + ')) pvt
LEFT JOIN YY_ZGBMK ys WITH (NOLOCK) ON pvt.ysdm = ys.id
LEFT JOIN #summary s ON pvt.ysdm = s.ysdm
ORDER BY pvt.ysdm';

EXEC sp_executesql @sql;
```

## Example 7：出院患者开具医嘱按药品用法分组统计数量

### 场景

“统计出院患者开具医嘱，按药品用法分组，看各用法有多少医嘱、涉及多少出院患者。”

### 规则要点

- 时间字段优先用 `ZY_BRSYK.cyrq`
- 关联路径用 `ZY_BRSYK -> VW_LSYZK`、`ZY_BRSYK -> VW_CQYZK`
- 临时医嘱默认过滤：`VW_LSYZK.yzzt = 2`
- 长期医嘱默认过滤：`VW_CQYZK.yzzt in (2,4)`
- 两条医嘱明细链路不得横向直接 join，应分路汇总或 `union all`

### SQL 骨架

```sql
create table #target_br (
    syxh ut_syxh primary key
);

insert into #target_br (syxh)
select a.syxh
from ZY_BRSYK a with (nolock)
where a.cyrq >= @ksrq
  and a.cyrq <= @jsrq + '23:59:59'
  and a.brzt =3;

create table #temp_yz (
    syxh ut_syxh,
    ypyf ut_dm2,
    yzsrc ut_bz
);

insert into #temp_yz (syxh, ypyf, yzsrc)
select a.syxh, a.ypyf, 0
from VW_LSYZK a with (nolock)
inner join #target_br b on a.syxh = b.syxh
where isnull(a.ypyf, '') <> ''
  and isnull(a.ypmc, '') <> ''
  and a.yzzt = 2;

insert into #temp_yz (syxh, ypyf, yzsrc)
select a.syxh, a.ypyf, 1
from VW_CQYZK a with (nolock)
inner join #target_br b on a.syxh = b.syxh
where isnull(a.ypyf, '') <> ''
  and isnull(a.ypmc, '') <> ''
  and a.yzzt in (2,4);

select
    a.ypyf,
    count(1) as yzsl,
    count(distinct a.syxh) as brsl
from #temp_yz a
group by a.ypyf;
```

## Example 8：住院病人预交金库按录入日期统计在院押金明细

### 场景

“按某一天的录入日期统计住院病人预交金库明细，展示住院号、病区、姓名、床号、总预交金额、说明、首页序号和录入日期。”

### 规则要点

- 事实表使用 `ZYB_BRYJK`
- 患者属性关联路径：`ZYB_BRYJK -> ZY_BRSYK`
- 病区名称关联路径：`ZY_BRSYK.bqdm -> ZY_BQDMK.id`
- 时间字段优先用 `ZYB_BRYJK.lrrq`
- 默认过滤：`a.jlzt in (0,1)` 且 `a.jszt = 0`
- 如果需求明确是“在院押金”，应包含 `a.jsxh <> -1`
- 金额口径使用预交金净额公式，不直接 `sum(a.jje)`

### SQL 骨架

```sql
select
    b.blh as 住院号,
    c.name as 病区,
    b.hzxm as 病人姓名,
    b.cwdm as 床号,
    sum(
        round(a.jje, 2) -
        round(case when a.jlzt in (0,1) and a.jje = 0 then round(a.dje, 2) else 0 end, 2)
    ) as 总预交金额,
    case a.jsxh when -1 then '出院未结押金' else '在院押金' end as 说明,
    b.syxh,
    a.lrrq as 录入日期
from ZYB_BRYJK a with (nolock)
inner join ZY_BRSYK b with (nolock) on a.syxh = b.syxh
inner join ZY_BQDMK c with (nolock) on b.bqdm = c.id
where a.jlzt in (0,1)
  and a.jszt = 0
  and a.lrrq between @ksrq + '00:00:00' and @jsrq + '23:59:59'
  and a.jsxh <> -1
group by
    b.blh,
    c.name,
    b.hzxm,
    b.cwdm,
    case a.jsxh when -1 then '出院未结押金' else '在院押金' end,
    b.syxh,
    a.lrrq
order by c.name, b.cwdm, b.blh;
```

### 口径说明

- 本例是单日或短周期预交金明细，允许直接使用物理表 `ZYB_BRYJK`
- 如需同时包含“出院未结押金”，删除 `a.jsxh <> -1`，保留 `case a.jsxh ... end`
- 若按病区汇总而非明细输出，可去掉患者字段和 `a.lrrq` 后重新聚合
