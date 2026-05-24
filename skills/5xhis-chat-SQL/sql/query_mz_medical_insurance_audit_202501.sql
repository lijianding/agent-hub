-- 2025年1月门诊医保结算信息查询（医保飞检专用）
-- 查询范围：2025年1月1日至2025年1月31日
-- 适用场景：医保局飞检数据提供
-- 包含内容：患者基本信息、结算信息、项目明细、医保支付情况

SELECT
    -- 结算主表信息
    js.sjh AS 结算流水号,
    js.brgh AS 挂号号,
    js.brxm AS 患者姓名,
    js.sfzh AS 身份证号,
    js.ghksdm AS 科室代码,
    ks.ksmc AS 科室名称,
    js.ghysdm AS 医生代码,
    yg.xm AS 医生姓名,
    js.ybdm AS 医保代码,
    yb.ybdwmc AS 医保单位名称,
    js.yblx AS 医保类型,
    CONVERT(DATE, js.sfrq, 112) AS 收费日期,
    js.jssj AS 结算时间,
    js.ybjszt AS 医保结算状态,
    CASE js.ybjszt
        WHEN 0 THEN '未结算'
        WHEN 1 THEN '结算中'
        WHEN 2 THEN '结算成功'
        WHEN 3 THEN '结算失败'
        ELSE '未知状态'
    END AS 医保结算状态名称,
    
    -- 结算金额信息
    js.je AS 总金额,
    js.ybje AS 医保统筹金额,
    js.ybssje AS 医保实际支付金额,
    js.zjje AS 自付金额,
    js.sfje AS 自费金额,
    js.ybjjs AS 医保记账金额,
    js.jjje AS 减免金额,
    
    -- 结算明细信息
    mx.xh AS 明细序号,
    mx.xmdm AS 项目代码,
    sf.xmmc AS 项目名称,
    sf.lbmc AS 项目类别,
    sf.dw AS 计量单位,
    sf.dj AS 项目单价,
    mx.xmsl AS 收费数量,
    mx.xmje AS 项目金额,
    mx.ybje AS 项目医保金额,
    mx.zybz AS 自费标志,
    CASE mx.zybz
        WHEN 0 THEN '医保项目'
        WHEN 1 THEN '自费项目'
        ELSE '其他'
    END AS 项目性质,
    
    -- 医保相关信息
    mx.ybdm AS 项目医保代码,
    mx.yblb AS 医保类别,
    mx.ybzfbl AS 医保自费比例,
    mx.ypdm AS 药品代码,
    CASE WHEN mx.ypdm IS NOT NULL THEN '药品' ELSE '非药品' END AS 是否药品,
    
    -- 诊断信息
    zdd.zdmc AS 主要诊断,
    zdd.zdxh AS 诊断序号

FROM
    -- 门诊病人收费主表
    VW_MZBRJSK js (NOLOCK)
    
    -- 门诊病人结算明细表
    INNER JOIN VW_MZBRJSMXK mx (NOLOCK) ON js.sjh = mx.jssjh
    
    -- 科室信息
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON js.ghksdm = ks.ksdm
    
    -- 医生信息
    LEFT JOIN YY_ZGBMK yg (NOLOCK) ON js.ghysdm = yg.gh
    
    -- 医保分类信息
    LEFT JOIN YY_YBFLK yb (NOLOCK) ON js.ybdm = yb.ybdm
    
    -- 收费项目信息
    LEFT JOIN YY_SFXXMK sf (NOLOCK) ON mx.xmdm = sf.xmdm
    
    -- 诊断信息（关联挂号信息获取诊断）
    LEFT JOIN VW_GHZDK gh (NOLOCK) ON js.ghxh = gh.xh
    LEFT JOIN VW_MZBLZDK zdd (NOLOCK) ON gh.xh = zdd.ghxh AND zdd.zyzd = 1

WHERE
    -- 时间范围：2025年1月
    js.sfrq BETWEEN '20250101' AND '2025013124'
    
    -- 仅查询医保结算成功的记录
    AND js.ybjszt = 2
    
    -- 仅查询有效记录
    AND js.jlzt = 0

ORDER BY
    -- 按结算时间和流水号排序
    js.jssj DESC,
    js.sjh,
    mx.xh;

-- 统计信息（可单独执行）
/*
SELECT
    '2025年1月门诊医保结算统计' AS 统计名称,
    COUNT(DISTINCT js.sjh) AS 结算总次数,
    COUNT(DISTINCT js.brgh) AS 患者总人次,
    SUM(js.je) AS 总金额,
    SUM(js.ybje) AS 医保统筹总金额,
    SUM(js.sfje) AS 自费总金额,
    ROUND(SUM(js.ybje) * 100.0 / SUM(js.je), 2) AS 医保统筹占比,
    ROUND(SUM(js.sfje) * 100.0 / SUM(js.je), 2) AS 自费占比,
    COUNT(DISTINCT CASE WHEN mx.zybz = 1 THEN CONCAT(js.sjh, '-', mx.xh) END) AS 自费项目总数,
    COUNT(DISTINCT CASE WHEN mx.zybz = 0 THEN CONCAT(js.sjh, '-', mx.xh) END) AS 医保项目总数
FROM
    VW_MZBRJSK js (NOLOCK)
    INNER JOIN VW_MZBRJSMXK mx (NOLOCK) ON js.sjh = mx.jssjh
WHERE
    js.sfrq BETWEEN '20250101' AND '2025013124'
    AND js.ybjszt = 2
    AND js.jlzt = 0;
*/