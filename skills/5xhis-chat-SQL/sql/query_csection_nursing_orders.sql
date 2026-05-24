-- 剖宫产患者护理医嘱统计（按科室）
SELECT
    ks.id AS 科室代码,
    ks.name AS 科室名称,
    COUNT(DISTINCT zy.zyh) AS 患者人次,
    COUNT(DISTINCT yz.yzid) AS 护理医嘱条数,
    COUNT(DISTINCT jf.jfid) AS 计费次数,
    SUM(jf.jfje) AS 总计费金额
FROM
    ZY_BRSYK zy (NOLOCK)
    INNER JOIN ZY_BRZDQK zd (NOLOCK) ON zy.syxh = zd.syxh
    INNER JOIN ZY_YSZDK yz (NOLOCK) ON zy.syxh = yz.syxh
    LEFT JOIN ZY_YZJFK jf (NOLOCK) ON yz.yzid = jf.yzid AND (jf.jlzt IS NULL OR jf.jlzt = 0)
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zy.ksdm = ks.id
    LEFT JOIN YY_SFXXMK sf (NOLOCK) ON yz.xmdm = sf.xmdm
WHERE
    zd.zdmc LIKE '%剖宫产%' AND zd.zdlx = 0
    AND (
        yz.yzlb = '护理'
        OR yz.xmdm LIKE '0113%'
        OR sf.lbmc = '护理类'
    )
    AND zy.jlzt = 0 AND yz.jlzt = 0
GROUP BY
    ks.id, ks.name
ORDER BY
    患者人次 DESC;

-- 剖宫产患者护理医嘱明细统计
SELECT
    ks.name AS 科室名称,
    yz.yzmc AS 护理医嘱名称,
    sf.xmmc AS 收费项目名称,
    COUNT(DISTINCT zy.zyh) AS 患者人次,
    COUNT(DISTINCT yz.yzid) AS 医嘱条数,
    COUNT(DISTINCT jf.jfid) AS 计费次数,
    SUM(jf.jfje) AS 计费金额
FROM
    ZY_BRSYK zy (NOLOCK)
    INNER JOIN ZY_BRZDQK zd (NOLOCK) ON zy.syxh = zd.syxh
    INNER JOIN ZY_YSZDK yz (NOLOCK) ON zy.syxh = yz.syxh
    LEFT JOIN ZY_YZJFK jf (NOLOCK) ON yz.yzid = jf.yzid
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zy.ksdm = ks.id
    LEFT JOIN YY_SFXXMK sf (NOLOCK) ON yz.xmdm = sf.xmdm
WHERE
    zd.zdmc LIKE '%剖宫产%' AND zd.zdlx = 0
    AND (
        yz.yzlb = '护理'
        OR yz.xmdm LIKE '0113%'
        OR sf.lbmc = '护理类'
    )
    AND zy.jlzt = 0 AND yz.jlzt = 0
GROUP BY
    ks.name, yz.yzmc, sf.xmmc
ORDER BY
    ks.name, 患者人次 DESC;