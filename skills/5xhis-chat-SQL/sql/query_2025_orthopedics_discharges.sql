-- 查询2025年骨科出院人数统计
-- 数据来源：ZY_BRSYK(住院病人信息库)、YY_KSBMK(科室编码表)
-- 查询范围：2025年1月1日至2025年12月31日

SELECT
    -- 科室信息
    ks.ksdm AS 科室代码,
    ks.ksmc AS 科室名称,
    
    -- 统计指标
    COUNT(DISTINCT zy.syxh) AS 出院人数,
    COUNT(DISTINCT CASE WHEN zy.brzt = 2 THEN zy.syxh END) AS 出区人数,  -- 出区但未结算
    COUNT(DISTINCT CASE WHEN zy.brzt = 3 THEN zy.syxh END) AS 结算人数,  -- 已结算
    
    -- 按月份统计（可选）
    /*
    SUBSTRING(zy.cyrq, 1, 6) AS 年月,
    COUNT(DISTINCT zy.syxh) AS 月出院人数
    */

FROM
    -- 住院病人信息库
    ZY_BRSYK zy (NOLOCK)
    
    -- 关联科室编码表获取科室名称
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zy.ksdm = ks.ksdm

WHERE
    -- 时间范围：2025年全年
    zy.cyrq BETWEEN '20250101' AND '20251231'
    
    -- 仅查询有效记录
    AND zy.jlzt = 0
    
    -- 科室条件：骨科（可根据实际情况调整）
    AND (ks.ksmc LIKE '%骨科%' OR ks.ksdm = '02')  -- 科室名称包含骨科或科室代码为02
    
    -- 出院状态：
    -- 2：出区（已出院但未结算）
    -- 3：结算（已出院并完成结算）
    AND zy.brzt IN (2, 3)

-- 按科室分组
GROUP BY
    ks.ksdm,
    ks.ksmc
    --, SUBSTRING(zy.cyrq, 1, 6)  -- 按月份分组时启用

-- 按出院人数降序排序
ORDER BY
    出院人数 DESC;

-- 附加查询：按医生统计骨科出院人数
/*
SELECT
    ks.ksdm AS 科室代码,
    ks.ksmc AS 科室名称,
    yg.ygdm AS 医生代码,
    yg.xm AS 医生姓名,
    COUNT(DISTINCT zy.syxh) AS 出院人数
FROM
    ZY_BRSYK zy (NOLOCK)
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zy.ksdm = ks.ksdm
    LEFT JOIN YY_ZGBMK yg (NOLOCK) ON zy.jzysdm = yg.ygdm
WHERE
    zy.cyrq BETWEEN '20250101' AND '20251231'
    AND zy.jlzt = 0
    AND (ks.ksmc LIKE '%骨科%' OR ks.ksdm = '02')
    AND zy.brzt IN (2, 3)
GROUP BY
    ks.ksdm,
    ks.ksmc,
    yg.ygdm,
    yg.xm
ORDER BY
    出院人数 DESC;
*/

-- 附加查询：骨科出院患者年龄分布
/*
SELECT
    -- 年龄分组
    CASE 
        WHEN DATEDIFF(YEAR, zy.csrq, zy.cyrq) < 18 THEN '18岁以下'
        WHEN DATEDIFF(YEAR, zy.csrq, zy.cyrq) BETWEEN 18 AND 35 THEN '18-35岁'
        WHEN DATEDIFF(YEAR, zy.csrq, zy.cyrq) BETWEEN 36 AND 59 THEN '36-59岁'
        ELSE '60岁以上'
    END AS 年龄分组,
    COUNT(DISTINCT zy.syxh) AS 出院人数
FROM
    ZY_BRSYK zy (NOLOCK)
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zy.ksdm = ks.ksdm
WHERE
    zy.cyrq BETWEEN '20250101' AND '20251231'
    AND zy.jlzt = 0
    AND (ks.ksmc LIKE '%骨科%' OR ks.ksdm = '02')
    AND zy.brzt IN (2, 3)
GROUP BY
    CASE 
        WHEN DATEDIFF(YEAR, zy.csrq, zy.cyrq) < 18 THEN '18岁以下'
        WHEN DATEDIFF(YEAR, zy.csrq, zy.cyrq) BETWEEN 18 AND 35 THEN '18-35岁'
        WHEN DATEDIFF(YEAR, zy.cyrq, zy.cyrq) BETWEEN 36 AND 59 THEN '36-59岁'
        ELSE '60岁以上'
    END
ORDER BY
    年龄分组;
*/