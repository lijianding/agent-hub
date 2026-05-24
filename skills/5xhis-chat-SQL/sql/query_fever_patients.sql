-- 查询2025年门诊已收费中包含发热诊断的患者
-- 包含所有类型的发热诊断（普通发热、感染性发热、药物性发热等）
SELECT
    a.patid AS 患者ID,
    a.blh AS 病历号,
    a.cardno AS 卡号,
    a.hzxm AS 患者姓名,
    c.sex AS 性别,
    CASE
        WHEN c.birth IS NOT NULL THEN
            CONVERT(VARCHAR(10), DATEDIFF(YEAR, CONVERT(DATE, c.birth), GETDATE())) + '岁'
        ELSE '年龄未知'
    END AS 年龄,
    c.zydm AS 职业代码,
    d.name AS 职业名称,
    c.lxdh AS 联系电话,
    a.sfrq AS 收费日期,
    b.ksdm AS 挂号科室代码,
    e.name AS 挂号科室名称,
    g.zdmc AS 诊断名称,
    g.zddm AS 诊断代码,
    CASE
        WHEN g.cfzbz = 0 THEN '初诊'
        WHEN g.cfzbz = 1 THEN '复诊'
        ELSE '未就诊'
    END AS 初复诊类型,
    a.zje AS 总金额
FROM
    VW_MZBRJSK a (NOLOCK)
    -- 关联挂号信息表
    LEFT JOIN VW_GHZDK b (NOLOCK) ON a.sjh = b.jssjh
    -- 关联患者信息表
    LEFT JOIN SF_BRXXK c (NOLOCK) ON a.patid = c.patid
    -- 关联职业代码表
    LEFT JOIN YY_ZYDMK d (NOLOCK) ON c.zydm = d.id
    -- 关联科室表 (通过挂号表获取科室信息)
    LEFT JOIN YY_KSBMK e (NOLOCK) ON b.ksdm = e.id
    -- 关联门诊病历诊断表
    LEFT JOIN VW_SF_YS_MZBLZDK g (NOLOCK) ON a.ghxh = g.ghxh AND g.zdlx = 0 AND g.zdlb = 0
WHERE
    -- 筛选2025年的数据
    a.sfrq BETWEEN '20250101' AND '20251231'
    -- 筛选已收费状态
    AND a.ybjszt = 2
    -- 筛选有效的挂号收费标志
    AND a.ghsfbz IN (0, 1, 2)
    -- 筛选有效的记录状态
    AND a.jlzt IN (0, 1, 2)
    -- 筛选包含发热的诊断
    AND g.zdmc LIKE '%发热%'
    -- 确保有诊断信息
    AND g.zddm IS NOT NULL
ORDER BY
    a.sfrq DESC,
    a.hzxm;

-- 按科室统计发热患者数量
SELECT
    e.name AS 科室名称,
    COUNT(DISTINCT a.patid) AS 发热患者人数,
    COUNT(*) AS 发热就诊次数,
    SUM(a.zje) AS 总收费金额
FROM
    VW_MZBRJSK a (NOLOCK)
    LEFT JOIN VW_GHZDK b (NOLOCK) ON a.sjh = b.jssjh
    LEFT JOIN SF_BRXXK c (NOLOCK) ON a.patid = c.patid
    LEFT JOIN YY_KSBMK e (NOLOCK) ON b.ksdm = e.id -- 通过挂号表获取科室信息
    LEFT JOIN VW_SF_YS_MZBLZDK g (NOLOCK) ON a.ghxh = g.ghxh AND g.zdlx = 0 AND g.zdlb = 0
WHERE
    a.sfrq BETWEEN '20250101' AND '20251231'
    AND a.ybjszt = 2
    AND a.ghsfbz IN (0, 1, 2)
    AND a.jlzt IN (0, 1, 2)
    AND g.zdmc LIKE '%发热%'
    AND g.zddm IS NOT NULL
GROUP BY
    e.name
ORDER BY
    发热患者人数 DESC;

-- 按发热类型统计患者数量
SELECT
    g.zddm AS 诊断代码,
    g.zdmc AS 诊断名称,
    COUNT(DISTINCT a.patid) AS 患者人数,
    COUNT(*) AS 就诊次数
FROM
    VW_MZBRJSK a (NOLOCK)
    LEFT JOIN VW_SF_YS_MZBLZDK g (NOLOCK) ON a.ghxh = g.ghxh AND g.zdlx = 0 AND g.zdlb = 0
WHERE
    a.sfrq BETWEEN '20250101' AND '20251231'
    AND a.ybjszt = 2
    AND a.ghsfbz IN (0, 1, 2)
    AND a.jlzt IN (0, 1, 2)
    AND g.zdmc LIKE '%发热%'
    AND g.zddm IS NOT NULL
GROUP BY
    g.zddm,
    g.zdmc
ORDER BY
    患者人数 DESC;