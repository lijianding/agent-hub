-- 查询2025年住院患者心电图检查统计
-- 统计维度：检查总次数、患者人次

SELECT
    -- 检查总次数
    COUNT(*) AS 心电图检查总次数,
    -- 患者人次（去重）
    COUNT(DISTINCT a.syxh) AS 心电图检查患者人次
FROM
    -- 住院病人信息表
    ZY_BRSYK a (NOLOCK)
    -- 关联临时医嘱表（检查类医嘱通常在临时医嘱）
    INNER JOIN BQ_LSYZK b (NOLOCK) ON a.syxh = b.syxh
    -- 关联医技申请表
    INNER JOIN BQ_YJQQK c (NOLOCK) ON b.xh = c.yzxh AND b.syxh = c.syxh
WHERE
    -- 筛选心电图检查
    (b.ypmc LIKE '%心电图%' OR c.yjxm LIKE '%心电图%')
    -- 2025年全年
    AND b.zxrq BETWEEN '20250101' AND '20251231'
    -- 有效患者记录
    AND a.jlzt = 0
    -- 在院患者（0=入院，1=在区）
    AND a.brzt IN (0, 1)
    -- 已执行的医嘱（yzzt=2表示执行）
    AND b.yzzt = 2
    -- 有效申请记录
    AND c.jlzt = 0
    -- 已执行的申请（yjqrbz=1表示已执行）
    AND c.yjqrbz = 1;

-- 扩展：按科室统计心电图检查情况
/*
SELECT
    ks.name AS 科室名称,
    COUNT(*) AS 心电图检查次数,
    COUNT(DISTINCT a.syxh) AS 患者人次
FROM
    ZY_BRSYK a (NOLOCK)
    INNER JOIN BQ_LSYZK b (NOLOCK) ON a.syxh = b.syxh
    INNER JOIN BQ_YJQQK c (NOLOCK) ON b.xh = c.yzxh AND b.syxh = c.syxh
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON a.ksdm = ks.id
WHERE
    (b.ypmc LIKE '%心电图%' OR c.yjxm LIKE '%心电图%')
    AND b.zxrq BETWEEN '20250101' AND '20251231'
    AND a.jlzt = 0
    -- 在院患者（0=入院，1=在区）
    AND a.brzt IN (0, 1)
    AND b.yzzt = 2
    AND c.jlzt = 0
    AND c.yjqrbz = 1
GROUP BY
    ks.name
ORDER BY
    心电图检查次数 DESC;
*/

-- 扩展：按月份统计心电图检查趋势
/*
SELECT
    SUBSTRING(b.zxrq, 1, 6) AS 统计月份,
    COUNT(*) AS 心电图检查次数,
    COUNT(DISTINCT a.syxh) AS 患者人次
FROM
    ZY_BRSYK a (NOLOCK)
    INNER JOIN BQ_LSYZK b (NOLOCK) ON a.syxh = b.syxh
    INNER JOIN BQ_YJQQK c (NOLOCK) ON b.xh = c.yzxh AND b.syxh = c.syxh
WHERE
    (b.ypmc LIKE '%心电图%' OR c.yjxm LIKE '%心电图%')
    AND b.zxrq BETWEEN '20250101' AND '20251231'
    AND a.jlzt = 0
    -- 在院患者（0=入院，1=在区）
    AND a.brzt IN (0, 1)
    AND b.yzzt = 2
    AND c.jlzt = 0
    AND c.yjqrbz = 1
GROUP BY
    SUBSTRING(b.zxrq, 1, 6)
ORDER BY
    统计月份;
*/