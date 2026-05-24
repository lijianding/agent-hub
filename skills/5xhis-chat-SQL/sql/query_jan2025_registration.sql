-- 统计2025年1月份挂号并缴费成功的数据（按天统计）
SELECT
    -- 提取日期部分（YYYY-MM-DD格式）
    SUBSTRING(CONVERT(VARCHAR(10), CONVERT(DATE, a.sfrq, 112)), 1, 10) AS 统计日期,
    -- 提取月份
    MONTH(CONVERT(DATE, a.sfrq, 112)) AS 月份,
    -- 提取日期
    DAY(CONVERT(DATE, a.sfrq, 112)) AS 日期,
    -- 挂号科室代码
    b.ksdm AS 科室代码,
    -- 挂号科室名称
    e.name AS 科室名称,
    -- 统计挂号并缴费成功的人数（按患者ID去重）
    COUNT(DISTINCT a.patid) AS 挂号人数,
    -- 统计挂号并缴费成功的次数
    COUNT(*) AS 挂号次数,
    -- 统计总金额
    SUM(a.zje) AS 总金额
FROM
    -- 门诊病人收费表（包含缴费信息）
    VW_MZBRJSK a (NOLOCK)
    -- 关联挂号信息表
    LEFT JOIN VW_GHZDK b (NOLOCK) ON a.sjh = b.jssjh
    -- 关联科室表
    LEFT JOIN YY_KSBMK e (NOLOCK) ON b.ksdm = e.id
WHERE
    -- 筛选2025年1月份数据
    a.sfrq BETWEEN '20250101' AND '20250131'
    -- 筛选已缴费状态
    AND a.ybjszt = 2
    -- 筛选有效的挂号收费标志
    AND a.ghsfbz IN (0, 1, 2)
    -- 筛选有效的记录状态
    AND a.jlzt IN (0, 1, 2)
    -- 确保有科室信息
    AND b.ksdm IS NOT NULL
GROUP BY
    SUBSTRING(CONVERT(VARCHAR(10), CONVERT(DATE, a.sfrq, 112)), 1, 10),
    MONTH(CONVERT(DATE, a.sfrq, 112)),
    DAY(CONVERT(DATE, a.sfrq, 112)),
    b.ksdm,
    e.name
ORDER BY
    统计日期,
    科室代码;

-- 统计2025年1月份挂号并缴费成功的总数据
SELECT
    '2025年1月' AS 统计期间,
    COUNT(DISTINCT a.patid) AS 总挂号人数,
    COUNT(*) AS 总挂号次数,
    SUM(a.zje) AS 总收费金额
FROM
    VW_MZBRJSK a (NOLOCK)
    LEFT JOIN VW_GHZDK b (NOLOCK) ON a.sjh = b.jssjh
WHERE
    a.sfrq BETWEEN '20250101' AND '20250131'
    AND a.ybjszt = 2
    AND a.ghsfbz IN (0, 1, 2)
    AND a.jlzt IN (0, 1, 2)
    AND b.ksdm IS NOT NULL;

-- 按科室统计2025年1月份挂号并缴费成功的数据
SELECT
    b.ksdm AS 科室代码,
    e.name AS 科室名称,
    COUNT(DISTINCT a.patid) AS 挂号人数,
    COUNT(*) AS 挂号次数,
    SUM(a.zje) AS 总金额
FROM
    VW_MZBRJSK a (NOLOCK)
    LEFT JOIN VW_GHZDK b (NOLOCK) ON a.sjh = b.jssjh
    LEFT JOIN YY_KSBMK e (NOLOCK) ON b.ksdm = e.id
WHERE
    a.sfrq BETWEEN '20250101' AND '20250131'
    AND a.ybjszt = 2
    AND a.ghsfbz IN (0, 1, 2)
    AND a.jlzt IN (0, 1, 2)
    AND b.ksdm IS NOT NULL
GROUP BY
    b.ksdm,
    e.name
ORDER BY
    挂号人数 DESC;