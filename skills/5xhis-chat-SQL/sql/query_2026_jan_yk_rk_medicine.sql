-- 统计2026年1月药库西药入库数据（按药品清单）
-- 说明：此查询基于医院HIS系统常见的药库入库表命名规范
-- 实际表名可能需要根据医院系统实际情况调整

-- 假设的表名说明：
-- YK_RKDZ：药库入库单主表
-- YK_RKDMX：药库入库单明细表
-- YK_YPCDMLK：药品字典表（已确认存在）
-- YY_YJLBDM：药品剂型代码表（用于筛选西药）

SELECT
    -- 药品基本信息
    yp.ypdm AS 药品代码,
    yp.ypmc AS 药品名称,
    yp.ypgg AS 药品规格,
    yp.ypdw AS 药品单位,
    yp.cjmc AS 生产厂家,
    -- 入库统计信息
    ROUND(SUM(rkmx.rksl / rkmx.ykxs), 2) AS 入库总数量,
    ROUND(SUM((rkmx.rksl / rkmx.ykxs) * rkmx.ylsj), 2) AS 入库总金额,
    COUNT(DISTINCT rkd.xh) AS 入库次数
FROM
    -- 药库入库单主表
    YK_RKDZ rkd (NOLOCK)
    -- 关联入库明细表
    INNER JOIN YK_RKDMX rkmx (NOLOCK) ON rkd.xh = rkmx.rkd_id
    -- 关联药品字典表
    INNER JOIN YK_YPCDMLK yp (NOLOCK) ON rkmx.ypdm = yp.ypdm AND rkmx.cd_idm = yp.idm
    -- 关联剂型代码表（用于筛选西药）
    LEFT JOIN YY_YJLBDM jl (NOLOCK) ON yp.jxdm = jl.id
WHERE
    -- 统计2026年1月
    rkd.rkrq BETWEEN '20260101' AND '20260131'
    -- 有效入库记录
    AND rkd.jlzt = 0
    -- 已验收的入库单
    AND rkd.ysbz = 1
    -- 西药筛选条件（根据实际剂型代码调整）
    -- 常见西药剂型代码：01=注射剂，02=片剂，03=胶囊剂，04=颗粒剂等
    AND yp.jxdm IN ('01', '02', '03', '04', '05', '06', '07', '08', '09', '10')
    -- 或者通过药品分类字段筛选（如果有的话）
    -- AND yp.fldm LIKE '01%' -- 假设01开头是西药
GROUP BY
    yp.ypdm,
    yp.ypmc,
    yp.ypgg,
    yp.ypdw,
    yp.cjmc
ORDER BY
    入库总数量 DESC;

-- 扩展查询：按供应商统计西药入库情况
/*
SELECT
    gy.name AS 供应商名称,
    COUNT(DISTINCT rkd.xh) AS 入库单数,
    COUNT(*) AS 入库药品种类,
    ROUND(SUM(rkmx.rksl / rkmx.ykxs), 2) AS 入库总数量,
    ROUND(SUM((rkmx.rksl / rkmx.ykxs) * rkmx.ylsj), 2) AS 入库总金额
FROM
    YK_RKDZ rkd (NOLOCK)
    INNER JOIN YK_RKDMX rkmx (NOLOCK) ON rkd.xh = rkmx.rkd_id
    INNER JOIN YK_YPCDMLK yp (NOLOCK) ON rkmx.ypdm = yp.ypdm AND rkmx.cd_idm = yp.idm
    LEFT JOIN YY_GYSBMK gy (NOLOCK) ON rkd.gysdm = gy.id
WHERE
    rkd.rkrq BETWEEN '20260101' AND '20260131'
    AND rkd.jlzt = 0
    AND rkd.ysbz = 1
    AND yp.jxdm IN ('01', '02', '03', '04', '05', '06', '07', '08', '09', '10')
GROUP BY
    gy.name
ORDER BY
    入库总金额 DESC;
*/

-- 扩展查询：按入库日期统计西药入库趋势
/*
SELECT
    rkd.rkrq AS 入库日期,
    COUNT(DISTINCT rkd.xh) AS 入库单数,
    COUNT(*) AS 入库药品种类,
    ROUND(SUM(rkmx.rksl / rkmx.ykxs), 2) AS 入库总数量,
    ROUND(SUM((rkmx.rksl / rkmx.ykxs) * rkmx.ylsj), 2) AS 入库总金额
FROM
    YK_RKDZ rkd (NOLOCK)
    INNER JOIN YK_RKDMX rkmx (NOLOCK) ON rkd.xh = rkmx.rkd_id
    INNER JOIN YK_YPCDMLK yp (NOLOCK) ON rkmx.ypdm = yp.ypdm AND rkmx.cd_idm = yp.idm
WHERE
    rkd.rkrq BETWEEN '20260101' AND '20260131'
    AND rkd.jlzt = 0
    AND rkd.ysbz = 1
    AND yp.jxdm IN ('01', '02', '03', '04', '05', '06', '07', '08', '09', '10')
GROUP BY
    rkd.rkrq
ORDER BY
    rkd.rkrq;
*/

-- 注意事项：
-- 1. 实际表名可能与假设不同，需要根据医院HIS系统实际情况调整
-- 2. 西药的剂型代码（jxdm）需要根据医院实际编码规则调整
-- 3. 入库单状态字段（如jlzt、ysbz）的含义和值需要确认
-- 4. 金额计算可能需要考虑单位系数等因素
-- 5. 建议先查看表结构和样例数据后再执行查询