-- 查询2025年每个科室的挂号量及挂号费用（使用视图查询）
-- 数据来源：VW_GHZDK(挂号信息视图) 和 VW_GHMXK(挂号明细视图)
-- 查询范围：2025年1月1日至2025年12月31日

SELECT
    -- 科室信息
    gzdk.ksdm AS 科室代码,
    gzdk.ksmc AS 科室名称,
    
    -- 挂号量统计（按挂号次数统计）
    COUNT(DISTINCT gzdk.xh) AS 挂号次数,
    
    -- 挂号费用统计（从VW_GHMXK获取费用）
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 挂号总费用,
    
    -- 平均挂号费用
    ROUND(AVG(ghmx.xmdj * ghmx.xmsl), 2) AS 平均挂号费用

FROM
    -- 挂号信息视图，获取挂号基本信息和科室信息
    VW_GHZDK gzdk (NOLOCK)
    
    -- 关联挂号明细视图，获取费用信息
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
    -- 注意：VW_GHZDK中的xh字段就是挂号序号ghxh

WHERE
    -- 时间范围：2025年全年
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    
    -- 仅查询缴费成功的挂号（jlzt=0:正常，1:退号，2:红冲，9：预算）
    AND gzdk.jlzt = 0  -- 0:正常（已缴费）
    AND ghmx.jlzt = 0

GROUP BY
    -- 按科室分组
    gzdk.ksdm,
    gzdk.ksmc

ORDER BY
    -- 按挂号次数降序排序
    挂号次数 DESC;

-- 附加查询：按挂号类别统计各科室挂号量和费用
/*
SELECT
    gzdk.ksdm AS 科室代码,
    gzdk.ksmc AS 科室名称,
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
    COUNT(DISTINCT gzdk.xh) AS 挂号次数,
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 挂号总费用
FROM
    VW_GHZDK gzdk (NOLOCK)
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
WHERE
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    AND gzdk.jlzt = 0
    AND ghmx.jlzt = 0
GROUP BY
    gzdk.ksdm,
    gzdk.ksmc,
    gzdk.ghlb
ORDER BY
    gzdk.ksdm,
    gzdk.ghlb;
*/

-- 附加查询：按月份统计全院挂号量和费用趋势
/*
SELECT
    -- 提取年份和月份
    SUBSTRING(gzdk.ghrq, 1, 4) AS 年份,
    SUBSTRING(gzdk.ghrq, 5, 2) AS 月份,
    
    -- 统计信息
    COUNT(DISTINCT gzdk.xh) AS 挂号次数,
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 挂号总费用
FROM
    VW_GHZDK gzdk (NOLOCK)
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
WHERE
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    AND gzdk.jlzt = 0
    AND ghmx.jlzt = 0
GROUP BY
    SUBSTRING(gzdk.ghrq, 1, 4),
    SUBSTRING(gzdk.ghrq, 5, 2)
ORDER BY
    年份,
    月份;
*/