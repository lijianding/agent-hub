-- 统计住院II类切口手术经静脉预防使用抗菌药物时长≤24小时比例指标
-- 分母：II类切口手术经静脉预防使用抗菌药物的患者人次数
-- 分子：上述患者中使用时长≤24小时的患者人次数

WITH II类切口手术患者 AS (
    -- 第一步：筛选II类切口手术的患者
    SELECT DISTINCT
        a.syxh AS 住院序号,
        a.blh AS 病历号,
        a.hzxm AS 患者姓名,
        b.ssxh AS 手术序号,
        b.ssmc AS 手术名称,
        b.jssj AS 手术结束时间
    FROM
        ZY_BRSYK a (NOLOCK)
        INNER JOIN SS_SSDJK b (NOLOCK) ON a.syxh = b.syxh
    WHERE
        a.jlzt = 0  -- 有效的住院记录
        AND b.jlzt = 2  -- 手术已完成
        AND b.qklx = '2'  -- II类切口（根据实际编码调整）
        AND b.jssj BETWEEN '20250101' AND '20251231'  -- 统计时间段
),

抗菌药物使用情况 AS (
    -- 第二步：筛选经静脉预防使用的抗菌药物
    SELECT
        cq.syxh AS 住院序号,
        cq.ysdm AS 医生代码,
        cq.ypmc AS 药品名称,
        cq.ypdm AS 药品代码,
        cq.ksrq AS 开始时间,
        cq.jzrq AS 结束时间,
        cq.ypyf AS 用药方法,
        -- 计算用药时长（小时）
        DATEDIFF(HOUR, cq.ksrq, cq.jzrq) AS 用药时长_小时
    FROM
        BQ_CQYZK cq (NOLOCK)
        INNER JOIN II类切口手术患者 ss ON cq.syxh = ss.住院序号
        INNER JOIN YK_YPCDMLK yp (NOLOCK) ON cq.ypdm = yp.ypdm
        LEFT JOIN ZY_YPFYK ypyf (NOLOCK) ON cq.ypyf = ypyf.id
    WHERE
        cq.jlzt = 0  -- 有效的医嘱记录
        AND cq.yzlb = '0'  -- 药品医嘱
        AND cq.yzzt = '2'  -- 医嘱已执行
        AND (
            -- 使用药品用法字典表判断静脉用药
            ypyf.memo = '静脉'  -- 根据实际字段名调整
            OR ypyf.name LIKE '%静%'  -- 静脉用药（静脉滴注、静脉注射等）
            OR cq.ypyf LIKE '%IV%'  -- 英文标识
        )
        AND yp.jxdm = '01'  -- 抗菌药物（根据实际剂型代码调整）
        -- 预防用药判断：手术前后短时间内使用的抗菌药物
        AND (DATEDIFF(HOUR, cq.ksrq, ss.手术结束时间) BETWEEN -24 AND 48)
),

统计结果 AS (
    -- 第三步：按患者统计抗菌药物使用情况
    SELECT
        ss.住院序号,
        ss.病历号,
        ss.患者姓名,
        ss.手术名称,
        ss.手术结束时间,
        MIN(ks.开始时间) AS 首次用药时间,
        MAX(js.结束时间) AS 末次用药时间,
        DATEDIFF(HOUR, MIN(ks.开始时间), MAX(js.结束时间)) AS 总用药时长_小时,
        -- 判断是否≤24小时
        CASE
            WHEN DATEDIFF(HOUR, MIN(ks.开始时间), MAX(js.结束时间)) <= 24 THEN 1
            ELSE 0
        END AS 是否符合要求
    FROM
        II类切口手术患者 ss
        INNER JOIN 抗菌药物使用情况 ks ON ss.住院序号 = ks.住院序号
        INNER JOIN 抗菌药物使用情况 js ON ss.住院序号 = js.住院序号
    GROUP BY
        ss.住院序号,
        ss.病历号,
        ss.患者姓名,
        ss.手术名称,
        ss.手术结束时间
)

-- 第四步：计算比例指标
SELECT
    COUNT(*) AS 分母_总患者人次数,
    SUM(是否符合要求) AS 分子_符合要求人次数,
    CONVERT(DECIMAL(10, 2), SUM(是否符合要求) * 100.0 / COUNT(*)) AS 符合要求比例_百分比
FROM
    统计结果;

-- 详细数据（可选）
/*
SELECT
    病历号,
    患者姓名,
    手术名称,
    手术结束时间,
    首次用药时间,
    末次用药时间,
    总用药时长_小时,
    CASE
        WHEN 是否符合要求 = 1 THEN '是'
        ELSE '否'
    END AS 是否符合要求
FROM
    统计结果
ORDER BY
    手术结束时间 DESC;
*/