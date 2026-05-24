-- 医保飞检专用：使用门诊医保结算明细表的耗材查询
-- 数据来源：usp_wgbb_hz_mz(门诊医保结算主表)、hzybsb_mx_mz(门诊医保结算明细表)
-- 查询范围：2025年1月1日至2025年12月31日（可根据需要调整）

-- 1. 声明时间参数
DECLARE @StartDate VARCHAR(8) = '20250101';
DECLARE @EndDate VARCHAR(12) = '2025013124';

-- 2. 查询门诊医保结算主表和明细表获取耗材数据
SELECT
    -- 医保结算主表信息
    mz.jssjh AS 结算收据号,
    mz.sjh AS 结算流水号,
    mz.brgh AS 挂号号,
    mz.brxm AS 患者姓名,
    mz.sfzh AS 身份证号,
    mz.ghksdm AS 科室代码,
    mz.ghksmc AS 科室名称,
    mz.ghysdm AS 医生代码,
    mz.ghysmc AS 医生姓名,
    mz.ybdm AS 医保代码,
    mz.ybdwmc AS 医保单位名称,
    mz.yblx AS 医保类型,
    mz.sfrq AS 收费日期,
    mz.jssj AS 结算时间,
    mz.ybjszt AS 医保结算状态,
    mz.jsje AS 总结算金额,
    mz.ybje AS 医保总金额,
    mz.ybzfbz AS 医保自费标志,
    
    -- 医保结算明细表（耗材项目明细）
    mx.xh AS 明细序号,
    mx.jssjh AS 明细结算收据号,
    mx.xmdm AS 项目代码,
    mx.xmmc AS 项目名称,
    mx.xmgg AS 项目规格,
    mx.sl AS 数量,
    mx.dj AS 单价,
    mx.je AS 金额,
    mx.ybje AS 医保金额,
    mx.ybbl AS 医保报销比例,
    mx.yplx AS 药品类型,
    mx.xmsx AS 项目属性,
    mx.cflb AS 材料类别,
    mx.yplb AS 医保类别,
    mx.ybdj AS 医保等级,
    mx.zyzd AS 中医诊断,
    mx.ypgg AS 药品规格,
    mx.hcgg AS 耗材规格,
    mx.hcfl AS 耗材分类,
    mx.hcdj AS 耗材等级

FROM
    -- 门诊医保结算主表
    usp_wgbb_hz_mz mz (NOLOCK)
    
    -- 关联门诊医保结算明细表
    INNER JOIN hzybsb_mx_mz mx (NOLOCK) ON mz.jssjh = mx.jssjh

WHERE
    -- 时间范围
    mz.sfrq BETWEEN @StartDate AND @EndDate
    
    -- 仅查询有效记录
    AND mz.jlzt = 0
    AND mx.jlzt = 0
    
    -- 医保结算状态为成功
    AND mz.ybjszt = 2
    
    -- 仅查询耗材项目（医保飞检重点关注）
    AND (
        mx.xmsx LIKE '%耗材%' OR 
        mx.xmmc LIKE '%耗材%' OR 
        mx.cflb LIKE '%耗材%' OR
        mx.yplx = '耗材' OR
        mx.hcfl IS NOT NULL
    )

ORDER BY
    -- 按收费日期、结算收据号、明细序号排序
    mz.sfrq DESC,
    mz.jssjh,
    mx.xh;

-- 附加查询：按科室统计医保耗材使用情况
/*
SELECT
    mz.ghksdm AS 科室代码,
    mz.ghksmc AS 科室名称,
    COUNT(DISTINCT mz.brgh) AS 就诊人次,
    COUNT(DISTINCT mx.xmdm) AS 耗材种类数,
    SUM(mx.sl) AS 耗材总数量,
    ROUND(SUM(mx.je), 2) AS 耗材总金额,
    ROUND(SUM(mx.ybje), 2) AS 医保报销金额,
    ROUND(AVG(mx.ybbl), 2) AS 平均报销比例
FROM
    usp_wgbb_hz_mz mz (NOLOCK)
    INNER JOIN hzybsb_mx_mz mx (NOLOCK) ON mz.jssjh = mx.jssjh
WHERE
    mz.sfrq BETWEEN @StartDate AND @EndDate
    AND mz.jlzt = 0
    AND mx.jlzt = 0
    AND mz.ybjszt = 2
    AND (
        mx.xmsx LIKE '%耗材%' OR 
        mx.xmmc LIKE '%耗材%' OR 
        mx.cflb LIKE '%耗材%' OR
        mx.yplx = '耗材' OR
        mx.hcfl IS NOT NULL
    )
GROUP BY
    mz.ghksdm,
    mz.ghksmc
ORDER BY
    耗材总金额 DESC;
*/

-- 附加查询：按医保类型统计耗材使用情况
/*
SELECT
    mz.yblx AS 医保类型,
    COUNT(DISTINCT mz.brgh) AS 就诊人次,
    SUM(mx.sl) AS 耗材总数量,
    ROUND(SUM(mx.je), 2) AS 耗材总金额,
    ROUND(SUM(mx.ybje), 2) AS 医保报销金额
FROM
    usp_wgbb_hz_mz mz (NOLOCK)
    INNER JOIN hzybsb_mx_mz mx (NOLOCK) ON mz.jssjh = mx.jssjh
WHERE
    mz.sfrq BETWEEN @StartDate AND @EndDate
    AND mz.jlzt = 0
    AND mx.jlzt = 0
    AND mz.ybjszt = 2
    AND (
        mx.xmsx LIKE '%耗材%' OR 
        mx.xmmc LIKE '%耗材%' OR 
        mx.cflb LIKE '%耗材%' OR
        mx.yplx = '耗材' OR
        mx.hcfl IS NOT NULL
    )
GROUP BY
    mz.yblx
ORDER BY
    耗材总金额 DESC;
*/