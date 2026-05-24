-- 查询2026年项目代码"0001"的门诊和住院收入明细
-- 包含科室代码、科室名称、项目代码、项目名称、项目单价、收费数量、收费金额、收费日期

-- 定义查询条件
DECLARE @ItemCode VARCHAR(10) = '0001';  -- 项目代码
DECLARE @StartDate VARCHAR(8) = '20260101';  -- 开始日期
DECLARE @EndDate VARCHAR(12) = '20261231'+'24';  -- 结束日期（不包含最后一天）

-- 合并门诊和住院数据
SELECT
    -- 统一字段
    '门诊' AS 收入类型,
    k.ksdm AS 科室代码,
    k.ksmc AS 科室名称,
    m.xmdm AS 项目代码,
    m.xmmc AS 项目名称,
    m.dw AS 计量单位,
    -- 单价：如果有标准单价则使用，否则计算实际单价
    ISNULL(m.dj, ROUND(m.zje / m.sl, 2)) AS 项目单价,
    m.sl AS 收费数量,
    m.zje AS 收费金额,
    -- 收费日期（转换为日期格式）
    CONVERT(DATE, m.sfrq, 112) AS 收费日期
FROM
    -- 门诊收费明细（需要根据实际表结构调整）
    (
        SELECT
            -- 从门诊收费明细表获取基本信息
            cfmx.ypdm AS xmdm,  -- ypdm是收费代码
            cfmx.sl,
            cfmx.zje,
            -- 收费日期
            SUBSTRING(cf.sfrq, 1, 8) AS sfrq,
            -- 科室代码（从挂号信息获取）
            gh.ghksdm AS ksdm
        FROM
            SF_CFMXK cfmx (NOLOCK)  -- 门诊收费明细表
        INNER JOIN
            SF_MZCFK cf (NOLOCK) ON cfmx.cfxh = cf.xh  -- 门诊收费主表
        LEFT JOIN
            VW_GHZDK gh (NOLOCK) ON cf.ghxh = gh.ghxh  -- 挂号信息视图（获取科室）
        WHERE
            cfmx.ypdm = @ItemCode  -- 项目代码（ypdm是收费代码）
            AND SUBSTRING(cf.sfrq, 1, 8) BETWEEN @StartDate AND @EndDate  -- 时间范围
            AND cf.jlzt = 0  -- 有效记录
            AND cf.ybjszt = 2  -- 收费成功
    ) a
-- 关联收费项目库获取项目信息
INNER JOIN
    YY_SFXXMK m (NOLOCK) ON a.xmdm = m.xmdm  -- 收费项目库
-- 关联科室编码表获取科室信息
LEFT JOIN
    YY_KSBMK k (NOLOCK) ON a.ksdm = k.ksdm  -- 科室编码表

UNION ALL

SELECT
    -- 统一字段
    '住院' AS 收入类型,
    k.ksdm AS 科室代码,
    k.ksmc AS 科室名称,
    m.xmdm AS 项目代码,
    m.xmmc AS 项目名称,
    m.dw AS 计量单位,
    -- 单价：如果有标准单价则使用，否则计算实际单价
    ISNULL(m.dj, ROUND(m.fyje / m.fysl, 2)) AS 项目单价,
    m.fysl AS 收费数量,
    m.fyje AS 收费金额,
    -- 收费日期（转换为日期格式）
    CONVERT(DATE, m.fyrq, 112) AS 收费日期
FROM
    -- 住院费用明细（需要根据实际表结构调整）
    (
        SELECT
            -- 从住院费用明细表获取基本信息
            fy.xmdm,
            fy.fysl,
            fy.fyje,
            -- 收费日期
            SUBSTRING(fy.fyrq, 1, 8) AS fyrq,
            -- 科室代码（从住院信息获取）
            yb.ksdm
        FROM
            ZY_BRFYMXK fy (NOLOCK)  -- 住院病人费用明细表
        INNER JOIN
            ZY_BRSYK yb (NOLOCK) ON fy.syxh = yb.syxh  -- 住院病人信息库
        WHERE
            fy.xmdm = @ItemCode  -- 项目代码
            AND SUBSTRING(fy.fyrq, 1, 8) BETWEEN @StartDate AND @EndDate  -- 时间范围
            AND fy.jlzt = 0  -- 有效记录
            AND fy.fybz = 1  -- 已收费
    ) b
-- 关联收费项目库获取项目信息
INNER JOIN
    YY_SFXXMK m (NOLOCK) ON b.xmdm = m.xmdm  -- 收费项目库
-- 关联科室编码表获取科室信息
LEFT JOIN
    YY_KSBMK k (NOLOCK) ON b.ksdm = k.ksdm  -- 科室编码表

-- 排序
ORDER BY
    收费日期 ASC,
    收入类型,
    科室代码,
    项目代码;

-- 说明：
-- 1. 表名和字段名可能需要根据实际HIS系统调整
-- 2. 门诊收入主要从SF_MZCFK/SF_CFMXK获取
-- 3. 住院收入主要从ZY_BRFYMXK获取
-- 4. 项目信息从YY_SFXXMK获取
-- 5. 科室信息从YY_KSBMK获取
-- 6. 使用了UNION ALL合并门诊和住院数据
-- 7. 日期范围使用了'结束日期'+'24'的方式排除最后一天
-- 8. 单价优先使用标准单价，否则通过金额/数量计算
-- 9. 添加了有效记录和收费成功的筛选条件