-- 2025年1月住院医保结算明细信息查询（医保飞检专用）
-- 查询范围：2025年1月1日至2025年1月31日
-- 数据来源：使用指定的住院医保存储过程
-- 适用场景：医保局飞检数据提供

-- 相关存储过程：
-- usp_wgbb_hz_ybsb_zd(住院医保诊断表)
-- usp_wgbb_hz_ybsb(住院医保结算主表)
-- usp_wgbb_hz_ybsb_mx(住院医保结算明细表)

-- 步骤1：调用住院医保结算主表存储过程获取结算信息
-- EXEC usp_wgbb_hz_ybsb @StartDate = '20250101', @EndDate = '2025013124';

-- 步骤2：调用住院医保结算明细表存储过程获取项目明细
-- EXEC usp_wgbb_hz_ybsb_mx @StartDate = '20250101', @EndDate = '2025013124';

-- 步骤3：调用住院医保诊断表存储过程获取诊断信息
-- EXEC usp_wgbb_hz_ybsb_zd @StartDate = '20250101', @EndDate = '2025013124';

-- 以下是使用存储过程结果的综合查询示例
-- 实际使用时，需要先执行存储过程获取结果，再进行分析

-- 综合查询存储过程：住院医保飞检数据查询
CREATE PROCEDURE [dbo].[usp_zy_medical_insurance_audit_202501]
    @OutputDetail BIT = 0 -- 1=输出详细信息，0=仅输出汇总信息
AS
BEGIN
    SET NOCOUNT ON;
    
    -- 变量定义
    DECLARE @StartDate VARCHAR(8) = '20250101';
    DECLARE @EndDate VARCHAR(12) = '2025013124';
    
    -- 创建临时表存储存储过程结果
    CREATE TABLE #zy_main (
        结算序号 VARCHAR(20),
        病历号 VARCHAR(20),
        患者姓名 VARCHAR(50),
        医保代码 VARCHAR(10),
        医保单位名称 VARCHAR(100),
        科室代码 VARCHAR(10),
        科室名称 VARCHAR(50),
        结算时间 DATETIME,
        住院天数 INT,
        住院总金额 DECIMAL(12,2),
        医保金额 DECIMAL(12,2),
        医保实际支付 DECIMAL(12,2),
        自付金额 DECIMAL(12,2),
        自费金额 DECIMAL(12,2),
        结算状态 INT,
        结算状态名称 VARCHAR(20)
    );
    
    CREATE TABLE #zy_detail (
        结算序号 VARCHAR(20),
        住院序号 VARCHAR(20),
        病历号 VARCHAR(20),
        患者姓名 VARCHAR(50),
        明细序号 INT,
        项目代码 VARCHAR(20),
        项目名称 VARCHAR(100),
        单位 VARCHAR(20),
        单价 DECIMAL(10,2),
        数量 DECIMAL(10,2),
        金额 DECIMAL(12,2),
        医保金额 DECIMAL(12,2),
        医保代码 VARCHAR(10),
        医保自费标志 INT,
        费用类型 VARCHAR(10),
        费用类型名称 VARCHAR(20),
        项目性质 VARCHAR(20)
    );
    
    CREATE TABLE #zy_diagnosis (
        住院序号 VARCHAR(20),
        病历号 VARCHAR(20),
        患者姓名 VARCHAR(50),
        医保代码 VARCHAR(10),
        医保单位名称 VARCHAR(100),
        诊断名称 VARCHAR(100),
        主要诊断标志 INT,
        诊断日期 VARCHAR(12),
        科室名称 VARCHAR(50)
    );
    
    -- 调用存储过程获取数据
    PRINT '正在获取住院医保结算主表数据...';
    INSERT INTO #zy_main
    EXEC usp_wgbb_hz_ybsb @StartDate, @EndDate;
    
    PRINT '正在获取住院医保结算明细表数据...';
    INSERT INTO #zy_detail
    EXEC usp_wgbb_hz_ybsb_mx @StartDate, @EndDate;
    
    PRINT '正在获取住院医保诊断表数据...';
    INSERT INTO #zy_diagnosis
    EXEC usp_wgbb_hz_ybsb_zd @StartDate, @EndDate;
    
    -- 输出汇总信息
    PRINT '\n===== 2025年1月住院医保结算汇总信息 =====';
    SELECT
        '2025年1月' AS 统计期间,
        COUNT(DISTINCT 结算序号) AS 结算总次数,
        COUNT(DISTINCT 病历号) AS 患者总人次,
        AVG(住院天数) AS 平均住院天数,
        SUM(住院总金额) AS 总金额,
        SUM(医保金额) AS 医保总金额,
        SUM(医保实际支付) AS 医保实际支付总额,
        SUM(自费金额) AS 自费总金额,
        SUM(自付金额) AS 自付总金额,
        ROUND(SUM(医保金额) * 100.0 / SUM(住院总金额), 2) AS 医保占比,
        ROUND(SUM(自费金额) * 100.0 / SUM(住院总金额), 2) AS 自费占比
    FROM #zy_main;
    
    -- 输出科室分布
    PRINT '\n===== 2025年1月住院医保结算科室分布 =====';
    SELECT TOP 10
        科室名称,
        COUNT(DISTINCT 结算序号) AS 结算次数,
        COUNT(DISTINCT 病历号) AS 患者人次,
        AVG(住院天数) AS 平均住院天数,
        SUM(住院总金额) AS 科室总金额,
        SUM(医保金额) AS 科室医保金额,
        ROUND(SUM(医保金额) * 100.0 / SUM(住院总金额), 2) AS 科室医保占比
    FROM #zy_main
    GROUP BY 科室名称
    ORDER BY 科室总金额 DESC;
    
    -- 输出费用类型分析
    PRINT '\n===== 2025年1月住院医保结算费用类型分析 =====';
    SELECT
        费用类型名称,
        COUNT(*) AS 项目数量,
        SUM(金额) AS 项目总金额,
        SUM(医保金额) AS 医保总金额,
        ROUND(SUM(医保金额) * 100.0 / SUM(金额), 2) AS 医保支付比例
    FROM #zy_detail
    GROUP BY 费用类型名称
    ORDER BY 项目总金额 DESC;
    
    -- 输出项目类型分析
    PRINT '\n===== 2025年1月住院医保结算项目性质分析 =====';
    SELECT
        项目性质,
        COUNT(*) AS 项目数量,
        SUM(金额) AS 项目总金额,
        AVG(单价) AS 平均单价
    FROM #zy_detail
    GROUP BY 项目性质
    ORDER BY 项目总金额 DESC;
    
    -- 输出高值项目统计
    PRINT '\n===== 2025年1月住院医保结算高值项目统计 =====';
    SELECT TOP 10
        项目名称,
        单价,
        COUNT(*) AS 使用次数,
        SUM(数量) AS 总数量,
        SUM(金额) AS 总金额,
        SUM(医保金额) AS 医保总金额,
        项目性质,
        费用类型名称
    FROM #zy_detail
    WHERE 金额 > 1000  -- 高值项目定义：金额>1000元
    GROUP BY 项目名称, 单价, 项目性质, 费用类型名称
    ORDER BY 总金额 DESC;
    
    -- 输出主要诊断分布
    PRINT '\n===== 2025年1月住院医保患者主要诊断分布 =====';
    SELECT TOP 10
        诊断名称,
        COUNT(DISTINCT 病历号) AS 患者人次,
        COUNT(*) AS 诊断次数
    FROM #zy_diagnosis
    WHERE 主要诊断标志 = 1
    GROUP BY 诊断名称
    ORDER BY 患者人次 DESC;
    
    -- 如果需要详细信息，输出详细数据
    IF @OutputDetail = 1
    BEGIN
        PRINT '\n===== 2025年1月住院医保结算详细信息 =====';
        SELECT
            m.结算序号,
            m.病历号,
            m.患者姓名,
            m.医保单位名称,
            m.科室名称,
            m.住院天数,
            m.结算时间,
            m.住院总金额,
            m.医保金额,
            m.医保实际支付,
            m.自付金额,
            m.自费金额,
            d.诊断名称 AS 主要诊断,
            det.明细序号,
            det.项目代码,
            det.项目名称,
            det.费用类型名称,
            det.单位,
            det.单价,
            det.数量,
            det.金额,
            det.医保金额,
            det.项目性质
        FROM
            #zy_main m
            LEFT JOIN #zy_diagnosis d ON m.病历号 = d.病历号 AND d.主要诊断标志 = 1
            INNER JOIN #zy_detail det ON m.结算序号 = det.结算序号
        ORDER BY
            m.结算时间 DESC,
            m.结算序号,
            det.明细序号;
    END;
    
    -- 清理临时表
    DROP TABLE #zy_main;
    DROP TABLE #zy_detail;
    DROP TABLE #zy_diagnosis;
    
    PRINT '\n查询完成！';
END;
GO

-- 调用示例
-- 1. 仅获取汇总信息
-- EXEC usp_zy_medical_insurance_audit_202501 @OutputDetail = 0;

-- 2. 获取详细信息（包括所有结算明细）
-- EXEC usp_zy_medical_insurance_audit_202501 @OutputDetail = 1;

-- 示例2：医保飞检重点分析
-- 执行此脚本前，请先确保已经运行了以下存储过程：
-- EXEC usp_wgbb_hz_ybsb @StartDate = '20250101', @EndDate = '2025013124';
-- EXEC usp_wgbb_hz_ybsb_mx @StartDate = '20250101', @EndDate = '2025013124';
-- EXEC usp_wgbb_hz_ybsb_zd @StartDate = '20250101', @EndDate = '2025013124';

/*
-- 分析1：住院天数超长患者
SELECT
    m.结算序号,
    m.病历号,
    m.患者姓名,
    m.科室名称,
    m.住院天数,
    m.住院总金额,
    m.医保金额,
    m.自费金额,
    d.诊断名称 AS 主要诊断
FROM
    (#RESULT1#) m  -- 住院医保结算主表结果
    LEFT JOIN (#RESULT3#) d ON m.病历号 = d.病历号 AND d.主要诊断标志 = 1
WHERE
    m.住院天数 > 30  -- 住院天数超过30天
ORDER BY
    m.住院天数 DESC;

-- 分析2：单次住院费用过高患者
SELECT
    m.结算序号,
    m.病历号,
    m.患者姓名,
    m.科室名称,
    m.住院天数,
    m.住院总金额,
    m.医保金额,
    m.医保实际支付,
    m.自费金额,
    d.诊断名称 AS 主要诊断,
    COUNT(det.明细序号) AS 项目总数
FROM
    (#RESULT1#) m  -- 住院医保结算主表结果
    LEFT JOIN (#RESULT3#) d ON m.病历号 = d.病历号 AND d.主要诊断标志 = 1
    INNER JOIN (#RESULT2#) det ON m.结算序号 = det.结算序号
WHERE
    m.住院总金额 > 50000  -- 总费用超过50000元
GROUP BY
    m.结算序号, m.病历号, m.患者姓名, m.科室名称, m.住院天数, 
    m.住院总金额, m.医保金额, m.医保实际支付, m.自费金额, d.诊断名称
ORDER BY
    m.住院总金额 DESC;

-- 分析3：自费项目占比异常的结算
SELECT
    m.结算序号,
    m.病历号,
    m.患者姓名,
    m.科室名称,
    m.住院总金额,
    m.医保金额,
    m.自费金额,
    ROUND(m.自费金额 * 100.0 / m.住院总金额, 2) AS 自费占比,
    COUNT(det.明细序号) AS 项目总数,
    SUM(CASE WHEN det.项目性质 = '自费项目' THEN 1 ELSE 0 END) AS 自费项目数,
    SUM(CASE WHEN det.项目性质 = '医保项目' THEN 1 ELSE 0 END) AS 医保项目数
FROM
    (#RESULT1#) m  -- 住院医保结算主表结果
    INNER JOIN (#RESULT2#) det ON m.结算序号 = det.结算序号
WHERE
    m.住院总金额 > 10000  -- 仅分析大额结算
GROUP BY
    m.结算序号, m.病历号, m.患者姓名, m.科室名称, 
    m.住院总金额, m.医保金额, m.自费金额
HAVING
    ROUND(m.自费金额 * 100.0 / m.住院总金额, 2) > 40  -- 自费占比超过40%
ORDER BY
    自费占比 DESC;
*/