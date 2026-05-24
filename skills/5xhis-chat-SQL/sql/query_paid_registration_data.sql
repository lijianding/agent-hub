-- 查询缴费成功的挂号数据（使用视图查询）
-- 数据来源：VW_GHZDK(挂号信息视图)、VW_GHMXK(挂号明细视图)和VW_MZBRJSK(门诊病人收费视图)
-- 查询范围：2025年1月1日至2025年12月31日（可根据需要调整）

SELECT
    -- 挂号基本信息
    gzdk.xh AS 挂号序号,
    gzdk.jssjh AS 结算收据号,
    gzdk.blh AS 病历号,
    gzdk.hzxm AS 患者姓名,
    gzdk.ghrq AS 挂号日期,
    gzdk.ghksdm AS 挂号科室代码,
    gzdk.ghksmc AS 挂号科室名称,
    gzdk.ghysdm AS 挂号医生代码,
    gzdk.ghysmc AS 挂号医生姓名,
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
    
    -- 缴费状态信息
    js.jfzt AS 缴费状态,
    CASE js.jfzt
        WHEN 0 THEN '未缴费'
        WHEN 1 THEN '缴费中'
        WHEN 2 THEN '缴费成功'
        WHEN 3 THEN '缴费失败'
        ELSE '未知状态'
    END AS 缴费状态名称,
    js.jsrq AS 缴费日期,
    js.jsje AS 缴费金额,
    
    -- 挂号费用明细
    ghmx.xmdm AS 项目代码,
    ghmx.xmmc AS 项目名称,
    ghmx.xmdj AS 项目单价,
    ghmx.xmsl AS 项目数量,
    ghmx.xmdj * ghmx.xmsl AS 项目金额

FROM
    -- 挂号信息视图
    VW_GHZDK gzdk (NOLOCK)
    
    -- 关联挂号明细视图获取费用信息
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
    
    -- 关联门诊病人收费视图获取缴费状态
    INNER JOIN VW_MZBRJSK js (NOLOCK) ON gzdk.jssjh = js.jssjh

WHERE
    -- 时间范围（可根据需要调整）
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    
    -- 仅查询有效记录
    AND gzdk.jlzt = 0
    AND ghmx.jlzt = 0
    AND js.jlzt = 0
    
    -- 缴费成功条件：
    -- 条件1：缴费状态为成功（jfzt = 2）
    AND js.jfzt = 2
    
    -- 条件2：医保结算状态为成功（如适用）
    AND js.ybjszt = 2

ORDER BY
    -- 按挂号日期和挂号序号排序
    gzdk.ghrq DESC,
    gzdk.xh DESC;

-- 附加查询：按科室统计缴费成功的挂号量
/*
SELECT
    gzdk.ghksdm AS 科室代码,
    gzdk.ghksmc AS 科室名称,
    COUNT(DISTINCT gzdk.xh) AS 正常挂号次数,  -- 0:正常（已缴费）
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 正常挂号总费用,
    COUNT(DISTINCT CASE WHEN gzdk.jlzt = 1 THEN gzdk.xh END) AS 退号次数,
    COUNT(DISTINCT CASE WHEN gzdk.jlzt = 2 THEN gzdk.xh END) AS 红冲次数,
    COUNT(DISTINCT CASE WHEN gzdk.jlzt = 9 THEN gzdk.xh END) AS 预算次数
FROM
    VW_GHZDK gzdk (NOLOCK)
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
WHERE
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    AND ghmx.jlzt = 0
GROUP BY
    gzdk.ghksdm,
    gzdk.ghksmc
ORDER BY
    正常挂号次数 DESC;
*/

-- 附加查询：按挂号状态统计
/*
SELECT
    gzdk.jlzt AS 挂号状态,
    CASE gzdk.jlzt
        WHEN 0 THEN '正常（已缴费）'
        WHEN 1 THEN '退号'
        WHEN 2 THEN '红冲'
        WHEN 9 THEN '预算（未缴费）'
        ELSE '未知状态'
    END AS 挂号状态名称,
    COUNT(DISTINCT gzdk.xh) AS 挂号次数,
    ROUND(SUM(ghmx.xmdj * ghmx.xmsl), 2) AS 总费用
FROM
    VW_GHZDK gzdk (NOLOCK)
    INNER JOIN VW_GHMXK ghmx (NOLOCK) ON gzdk.xh = ghmx.ghxh
WHERE
    gzdk.ghrq BETWEEN '20250101' AND '20251231'
    AND ghmx.jlzt = 0
GROUP BY
    gzdk.jlzt
ORDER BY
    gzdk.jlzt;
*/