-- 按科室汇总挂号数据（缴费成功）
-- 统计指标：科室挂号人数、挂号金额
-- 数据来源：VW_GHZDK(挂号信息视图)和VW_GHMXK(挂号明细视图)
-- 查询范围：2025年1月1日至2025年12月31日（可根据需要调整）

SELECT
    -- 科室信息
    gzdk.ghksdm AS 科室代码,
    gzdk.ghksmc AS 科室名称,
    
    -- 挂号人数统计（按患者ID去重）
    COUNT(DISTINCT gzdk.patid) AS 挂号人数,
    
    -- 挂号金额统计（从VW_GHMXK获取）
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 挂号总金额,
    
    -- 平均每人挂号金额
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl) / NULLIF(COUNT(DISTINCT gzdk.patid), 0), 2) AS 人均挂号金额,
    
    -- 挂号总次数（按挂号序号统计）
    COUNT(DISTINCT gzdk.xh) AS 挂号总次数,
    
    -- 平均每人次挂号金额
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl) / NULLIF(COUNT(DISTINCT gzdk.xh), 0), 2) AS 平均每人次挂号金额

FROM
    -- 挂号信息视图
    VW_GHZDK gzdk (NOLOCK)
    
    -- 关联挂号明细视图获取费用信息
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh

WHERE
    -- 时间范围（可根据需要调整）
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    
    -- 仅查询缴费成功的挂号
    AND gzdk.jlzt = 0  -- 0:正常（已缴费）
    AND ghmx.jlzt = 0

GROUP BY
    -- 按科室分组
    gzdk.ghksdm,
    gzdk.ghksmc

ORDER BY
    -- 按挂号人数降序排序（可根据需要调整为：挂号总金额 DESC）
    挂号人数 DESC;

-- 附加查询：按科室和挂号类别汇总
/*
SELECT
    gzdk.ghksdm AS 科室代码,
    gzdk.ghksmc AS 科室名称,
    gzdk.ghlb AS 挂号类别,
    CASE gzdk.ghlb
        WHEN 0 THEN '普通挂号'
        WHEN 1 THEN '急诊挂号'
        WHEN 2 THEN '专家挂号'
        WHEN 3 THEN '点名专家'
        WHEN 4 THEN '特殊挂号'
        WHEN 5 THEN '义诊'
        WHEN 6 THEN '外宾挂号'
        ELSE '其他'
    END AS 挂号类别名称,
    COUNT(DISTINCT gzdk.patid) AS 挂号人数,
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 挂号总金额
FROM
    VW_GHZDK gzdk (NOLOCK)
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
WHERE
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    AND gzdk.jlzt = 0
    AND ghmx.jlzt = 0
GROUP BY
    gzdk.ghksdm,
    gzdk.ghksmc,
    gzdk.ghlb
ORDER BY
    gzdk.ghksdm,
    挂号人数 DESC;
*/

-- 附加查询：按月份和科室汇总趋势
/*
SELECT
    SUBSTRING(gzdk.ghrq, 1, 6) AS 年月,
    gzdk.ghksdm AS 科室代码,
    gzdk.ghksmc AS 科室名称,
    COUNT(DISTINCT gzdk.patid) AS 挂号人数,
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 挂号总金额
FROM
    VW_GHZDK gzdk (NOLOCK)
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
WHERE
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    AND gzdk.jlzt = 0
    AND ghmx.jlzt = 0
GROUP BY
    SUBSTRING(gzdk.ghrq, 1, 6),
    gzdk.ghksdm,
    gzdk.ghksmc
ORDER BY
    年月,
    挂号人数 DESC;
*/