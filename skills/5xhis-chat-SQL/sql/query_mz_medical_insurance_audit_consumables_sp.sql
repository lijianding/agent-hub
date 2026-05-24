-- 医保飞检专用：使用门诊医保结算存储过程的耗材查询
-- 存储过程：usp_wgbb_hz_mz(门诊医保结算主表)、hzybsb_mx_mz(门诊医保结算明细表)
-- 查询范围：2025年1月1日至2025年1月31日（可根据需要调整）

-- 1. 声明时间参数
DECLARE @StartDate VARCHAR(8) = '20250101';
DECLARE @EndDate VARCHAR(12) = '2025013124';

-- 2. 创建临时表存储存储过程结果
IF OBJECT_ID('tempdb..#mz_medical_insurance_main') IS NOT NULL
    DROP TABLE #mz_medical_insurance_main;

IF OBJECT_ID('tempdb..#mz_medical_insurance_detail') IS NOT NULL
    DROP TABLE #mz_medical_insurance_detail;

-- 创建门诊医保结算主表临时表
CREATE TABLE #mz_medical_insurance_main (
    jssjh VARCHAR(20),      -- 结算收据号
    sjh VARCHAR(20),        -- 结算流水号
    brgh VARCHAR(20),       -- 挂号号
    brxm VARCHAR(50),       -- 患者姓名
    sfzh VARCHAR(18),       -- 身份证号
    ghksdm VARCHAR(10),     -- 科室代码
    ghksmc VARCHAR(50),     -- 科室名称
    ghysdm VARCHAR(10),     -- 医生代码
    ghysmc VARCHAR(50),     -- 医生姓名
    ybdm VARCHAR(20),       -- 医保代码
    ybdwmc VARCHAR(100),    -- 医保单位名称
    yblx VARCHAR(20),       -- 医保类型
    sfrq VARCHAR(14),       -- 收费日期
    jssj VARCHAR(14),       -- 结算时间
    ybjszt INT,             -- 医保结算状态
    jsje DECIMAL(18,2),     -- 总结算金额
    ybje DECIMAL(18,2),     -- 医保总金额
    ybzfbz VARCHAR(10),     -- 医保自费标志
    jlzt INT                -- 记录状态
);

-- 创建门诊医保结算明细表临时表
CREATE TABLE #mz_medical_insurance_detail (
    xh INT,                 -- 明细序号
    jssjh VARCHAR(20),      -- 明细结算收据号
    xmdm VARCHAR(20),       -- 项目代码
    xmmc VARCHAR(100),      -- 项目名称
    xmgg VARCHAR(50),       -- 项目规格
    sl DECIMAL(18,2),       -- 数量
    dj DECIMAL(18,2),       -- 单价
    je DECIMAL(18,2),       -- 金额
    ybje DECIMAL(18,2),     -- 医保金额
    ybbl DECIMAL(5,2),      -- 医保报销比例
    yplx VARCHAR(20),       -- 药品类型
    xmsx VARCHAR(20),       -- 项目属性
    cflb VARCHAR(20),       -- 材料类别
    yplb VARCHAR(20),       -- 医保类别
    ybdj VARCHAR(20),       -- 医保等级
    zyzd VARCHAR(100),      -- 中医诊断
    ypgg VARCHAR(50),       -- 药品规格
    hcgg VARCHAR(50),       -- 耗材规格
    hcfl VARCHAR(20),       -- 耗材分类
    hcdj VARCHAR(20),       -- 耗材等级
    jlzt INT                -- 记录状态
);

-- 3. 执行存储过程获取数据
-- 执行门诊医保结算主表存储过程
INSERT INTO #mz_medical_insurance_main
EXEC usp_wgbb_hz_mz @StartDate, @EndDate;

-- 执行门诊医保结算明细表存储过程
INSERT INTO #mz_medical_insurance_detail
EXEC hzybsb_mx_mz @StartDate, @EndDate;

-- 4. 查询医保飞检所需的耗材数据
SELECT
    -- 医保结算主表信息
    mz.jssjh AS 结算收据号,
    mz.sjh AS 结算流水号,
    mz.brgh AS 挂号号,
    mz.brxm AS 患者姓名,
    mz.sfzh AS 身份证号,
    mz.ghksdm AS 科室代码,
    mz.ghksmc AS 科室名称,
    mz.ghysdm AS 医生代码,
    mz.ghysmc AS 医生姓名,
    mz.ybdm AS 医保代码,
    mz.ybdwmc AS 医保单位名称,
    mz.yblx AS 医保类型,
    mz.sfrq AS 收费日期,
    mz.jssj AS 结算时间,
    mz.ybjszt AS 医保结算状态,
    mz.jsje AS 总结算金额,
    mz.ybje AS 医保总金额,
    mz.ybzfbz AS 医保自费标志,
    
    -- 医保结算明细表（耗材项目明细）
    mx.xh AS 明细序号,
    mx.jssjh AS 明细结算收据号,
    mx.xmdm AS 项目代码,
    mx.xmmc AS 项目名称,
    mx.xmgg AS 项目规格,
    mx.sl AS 数量,
    mx.dj AS 单价,
    mx.je AS 金额,
    mx.ybje AS 医保金额,
    mx.ybbl AS 医保报销比例,
    mx.yplx AS 药品类型,
    mx.xmsx AS 项目属性,
    mx.cflb AS 材料类别,
    mx.yplb AS 医保类别,
    mx.ybdj AS 医保等级,
    mx.zyzd AS 中医诊断,
    mx.ypgg AS 药品规格,
    mx.hcgg AS 耗材规格,
    mx.hcfl AS 耗材分类,
    mx.hcdj AS 耗材等级

FROM
    -- 临时表：门诊医保结算主表
    #mz_medical_insurance_main mz
    
    -- 关联临时表：门诊医保结算明细表
    INNER JOIN #mz_medical_insurance_detail mx ON mz.jssjh = mx.jssjh

WHERE
    -- 仅查询有效记录
    mz.jlzt = 0
    AND mx.jlzt = 0
    
    -- 医保结算状态为成功
    AND mz.ybjszt = 2
    
    -- 仅查询耗材项目（医保飞检重点关注）
    AND (
        mx.xmsx LIKE '%耗材%' OR 
        mx.xmmc LIKE '%耗材%' OR 
        mx.cflb LIKE '%耗材%' OR
        mx.yplx = '耗材' OR
        mx.hcfl IS NOT NULL
    )

ORDER BY
    -- 按收费日期、结算收据号、明细序号排序
    mz.sfrq DESC,
    mz.jssjh,
    mx.xh;

-- 5. 清理临时表
DROP TABLE #mz_medical_insurance_main;
DROP TABLE #mz_medical_insurance_detail;

-- 附加查询：按科室统计医保耗材使用情况
/*
-- 重新创建临时表并执行存储过程
CREATE TABLE #mz_medical_insurance_main (...); -- 同前
CREATE TABLE #mz_medical_insurance_detail (...); -- 同前

INSERT INTO #mz_medical_insurance_main EXEC usp_wgbb_hz_mz @StartDate, @EndDate;
INSERT INTO #mz_medical_insurance_detail EXEC hzybsb_mx_mz @StartDate, @EndDate;

SELECT
    mz.ghksdm AS 科室代码,
    mz.ghksmc AS 科室名称,
    COUNT(DISTINCT mz.brgh) AS 就诊人次,
    COUNT(DISTINCT mx.xmdm) AS 耗材种类数,
    SUM(mx.sl) AS 耗材总数量,
    ROUND(SUM(mx.je), 2) AS 耗材总金额,
    ROUND(SUM(mx.ybje), 2) AS 医保报销金额,
    ROUND(AVG(mx.ybbl), 2) AS 平均报销比例
FROM
    #mz_medical_insurance_main mz
    INNER JOIN #mz_medical_insurance_detail mx ON mz.jssjh = mx.jssjh
WHERE
    mz.jlzt = 0
    AND mx.jlzt = 0
    AND mz.ybjszt = 2
    AND (
        mx.xmsx LIKE '%耗材%' OR 
        mx.xmmc LIKE '%耗材%' OR 
        mx.cflb LIKE '%耗材%' OR
        mx.yplx = '耗材' OR
        mx.hcfl IS NOT NULL
    )
GROUP BY
    mz.ghksdm,
    mz.ghksmc
ORDER BY
    耗材总金额 DESC;

-- 清理临时表
DROP TABLE #mz_medical_insurance_main;
DROP TABLE #mz_medical_insurance_detail;
*/