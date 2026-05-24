-- 医保飞检专用：门诊耗材项目明细查询
-- 数据来源：VW_MZBRJSK(门诊病人收费视图)、VW_MZBRJSMXK(门诊病人结算明细视图)、YY_SFXXMK(收费项目库)
-- 查询范围：2025年1月1日至2025年12月31日（可根据需要调整）

SELECT
    -- 患者基本信息
    js.blh AS 病历号,
    js.brxm AS 患者姓名,
    js.sfzh AS 身份证号,
    js.ghrq AS 挂号日期,
    js.ksmc AS 科室名称,
    js.ysmc AS 医生姓名,
    js.ybdm AS 医保代码,
    js.ybdwmc AS 医保单位名称,
    js.yblx AS 医保类型,
    
    -- 门诊结算信息
    js.sjh AS 结算流水号,
    js.jssjh AS 结算收据号,
    js.sfrq AS 收费日期,
    js.jsje AS 总结算金额,
    js.ybje AS 医保总金额,
    js.ybzfbz AS 医保自费标志,
    
    -- 耗材项目明细（核心医保飞检数据）
    mx.xh AS 明细序号,
    mx.xmdm AS 项目代码,
    m.xmmc AS 项目名称,
    m.xmgg AS 项目规格,
    m.xmcd AS 项目产地,
    m.xmsx AS 项目属性,
    mx.sl AS 数量,
    mx.dj AS 单价,
    mx.je AS 金额,
    mx.ybje AS 医保金额,
    mx.ybbl AS 医保比例,
    mx.fyfs AS 费用方式,
    
    -- 耗材特定信息
    m.hcfl AS 耗材分类,
    m.hcgg AS 耗材规格,
    m.hcdj AS 耗材等级,
    m.syzl AS 使用数量,
    m.pcmc AS 批准名称,
    m.yplb AS 医保类别,
    
    -- 医保飞检需要的额外信息
    mx.yplx AS 药品类型,
    mx.cflb AS 材料类别,
    mx.zyzd AS 中医诊断,
    mx.ybdj AS 医保等级,
    mx.ybzk AS 医保子科

FROM
    -- 门诊病人收费视图（获取患者和结算基本信息）
    VW_MZBRJSK js (NOLOCK)
    
    -- 关联门诊病人结算明细视图（获取项目明细）
    INNER JOIN VW_MZBRJSMXK mx (NOLOCK) ON js.sjh = mx.jssjh
    
    -- 关联收费项目库（获取项目详细信息）
    INNER JOIN YY_SFXXMK m (NOLOCK) ON mx.xmdm = m.xmdm

WHERE
    -- 时间范围（可根据需要调整）
    js.sfrq BETWEEN '20250101' AND '20251231'
    
    -- 仅查询有效记录
    AND js.jlzt = 0
    AND mx.jlzt = 0
    AND m.jlzt = 0
    
    -- 医保飞检条件：
    -- 1. 仅查询门诊数据
    AND js.jzlx = '门诊'  -- 门诊结算类型
    
    -- 2. 仅查询耗材项目
    AND (m.xmsx LIKE '%耗材%' OR m.xmmc LIKE '%耗材%' OR m.cflb LIKE '%耗材%')
    
    -- 3. 医保结算状态为成功
    AND js.ybjszt = 2
    
    -- 4. 排除自费项目（可根据需要调整）
    -- AND js.ybzfbz <> '全自费'

ORDER BY
    -- 按收费日期和结算流水号排序
    js.sfrq DESC,
    js.sjh,
    mx.xh;

-- 附加查询：按科室统计耗材使用情况
/*
SELECT
    js.ksdm AS 科室代码,
    js.ksmc AS 科室名称,
    COUNT(DISTINCT js.blh) AS 使用患者数,
    COUNT(DISTINCT mx.xmdm) AS 耗材种类数,
    SUM(mx.sl) AS 耗材总数量,
    ROUND(SUM(mx.je), 2) AS 耗材总金额,
    ROUND(SUM(mx.ybje), 2) AS 医保报销金额
FROM
    VW_MZBRJSK js (NOLOCK)
    INNER JOIN VW_MZBRJSMXK mx (NOLOCK) ON js.sjh = mx.jssjh
    INNER JOIN YY_SFXXMK m (NOLOCK) ON mx.xmdm = m.xmdm
WHERE
    js.sfrq BETWEEN '20250101' AND '20251231'
    AND js.jlzt = 0
    AND mx.jlzt = 0
    AND m.jlzt = 0
    AND js.jzlx = '门诊'
    AND (m.xmsx LIKE '%耗材%' OR m.xmmc LIKE '%耗材%' OR m.cflb LIKE '%耗材%')
    AND js.ybjszt = 2
GROUP BY
    js.ksdm,
    js.ksmc
ORDER BY
    耗材总金额 DESC;
*/

-- 附加查询：按耗材分类统计
/*
SELECT
    m.hcfl AS 耗材分类,
    COUNT(DISTINCT js.blh) AS 使用患者数,
    COUNT(DISTINCT mx.xmdm) AS 耗材种类数,
    SUM(mx.sl) AS 耗材总数量,
    ROUND(SUM(mx.je), 2) AS 耗材总金额,
    ROUND(SUM(mx.ybje), 2) AS 医保报销金额
FROM
    VW_MZBRJSK js (NOLOCK)
    INNER JOIN VW_MZBRJSMXK mx (NOLOCK) ON js.sjh = mx.jssjh
    INNER JOIN YY_SFXXMK m (NOLOCK) ON mx.xmdm = m.xmdm
WHERE
    js.sfrq BETWEEN '20250101' AND '20251231'
    AND js.jlzt = 0
    AND mx.jlzt = 0
    AND m.jlzt = 0
    AND js.jzlx = '门诊'
    AND (m.xmsx LIKE '%耗材%' OR m.xmmc LIKE '%耗材%' OR m.cflb LIKE '%耗材%')
    AND js.ybjszt = 2
GROUP BY
    m.hcfl
ORDER BY
    耗材总金额 DESC;
*/