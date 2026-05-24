-- 2025年1月门诊医保结算信息查询（医保飞检专用）
-- 查询范围：2025年1月1日至2025年1月31日
-- 数据来源：使用指定的医保存储过程
-- 适用场景：医保局飞检数据提供

-- 步骤1：调用门诊医保结算主表存储过程获取结算信息
-- EXEC usp_wgbb_hz_mz @StartDate = '20250101', @EndDate = '2025013124';

-- 步骤2：调用门诊医保结算明细表存储过程获取项目明细
-- EXEC hzybsb_mx_mz @StartDate = '20250101', @EndDate = '2025013124';

-- 以下是使用存储过程结果的综合查询示例
-- 实际使用时，需要先执行存储过程获取结果，再进行分析

-- 示例1：使用存储过程结果进行门诊医保结算汇总分析
CREATE PROCEDURE [dbo].[usp_mz_medical_insurance_audit_202501]
    @OutputDetail BIT = 0 -- 1=输出详细信息，0=仅输出汇总信息
AS
BEGIN
    SET NOCOUNT ON;
    
    -- 变量定义
    DECLARE @StartDate VARCHAR(8) = '20250101';
    DECLARE @EndDate VARCHAR(12) = '2025013124';
    
    -- 创建临时表存储存储过程结果
    CREATE TABLE #mz_main (
        结算流水号 VARCHAR(20),
        患者姓名 VARCHAR(50),
        挂号号 VARCHAR(20),
        医保代码 VARCHAR(10),
        医保单位名称 VARCHAR(100),
        科室代码 VARCHAR(10),
        科室名称 VARCHAR(50),
        结算时间 DATETIME,
        医保金额 DECIMAL(12,2),
        自费金额 DECIMAL(12,2),
        总金额 DECIMAL(12,2),
        医保结算状态 INT,
        医保结算状态名称 VARCHAR(20)
    );
    
    CREATE TABLE #mz_detail (
        结算流水号 VARCHAR(20),
        患者姓名 VARCHAR(50),
        挂号号 VARCHAR(20),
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
        项目性质 VARCHAR(20)
    );
    
    -- 调用存储过程获取数据
    PRINT '正在获取门诊医保结算主表数据...';
    INSERT INTO #mz_main
    EXEC usp_wgbb_hz_mz @StartDate, @EndDate;
    
    PRINT '正在获取门诊医保结算明细表数据...';
    INSERT INTO #mz_detail
    EXEC hzybsb_mx_mz @StartDate, @EndDate;
    
    -- 输出汇总信息
    PRINT '\n===== 2025年1月门诊医保结算汇总信息 =====';
    SELECT
        '2025年1月' AS 统计期间,
        COUNT(DISTINCT 结算流水号) AS 结算总次数,
        COUNT(DISTINCT 挂号号) AS 患者总人次,
        SUM(总金额) AS 总金额,
        SUM(医保金额) AS 医保总金额,
        SUM(自费金额) AS 自费总金额,
        ROUND(SUM(医保金额) * 100.0 / SUM(总金额), 2) AS 医保占比,
        ROUND(SUM(自费金额) * 100.0 / SUM(总金额), 2) AS 自费占比
    FROM #mz_main;
    
    -- 输出科室分布
    PRINT '\n===== 2025年1月门诊医保结算科室分布 =====';
    SELECT TOP 10
        科室名称,
        COUNT(DISTINCT 结算流水号) AS 结算次数,
        SUM(总金额) AS 科室总金额,
        SUM(医保金额) AS 科室医保金额,
        ROUND(SUM(医保金额) * 100.0 / SUM(总金额), 2) AS 科室医保占比
    FROM #mz_main
    GROUP BY 科室名称
    ORDER BY 科室总金额 DESC;
    
    -- 输出项目类型分析
    PRINT '\n===== 2025年1月门诊医保结算项目类型分析 =====';
    SELECT
        项目性质,
        COUNT(*) AS 项目数量,
        SUM(金额) AS 项目总金额,
        AVG(单价) AS 平均单价
    FROM #mz_detail
    GROUP BY 项目性质
    ORDER BY 项目总金额 DESC;
    
    -- 输出高值项目统计
    PRINT '\n===== 2025年1月门诊医保结算高值项目统计 =====';
    SELECT TOP 10
        项目名称,
        单价,
        COUNT(*) AS 使用次数,
        SUM(数量) AS 总数量,
        SUM(金额) AS 总金额,
        SUM(医保金额) AS 医保总金额,
        项目性质
    FROM #mz_detail
    WHERE 金额 > 500  -- 高值项目定义：金额>500元
    GROUP BY 项目名称, 单价, 项目性质
    ORDER BY 总金额 DESC;
    
    -- 如果需要详细信息，输出详细数据
    IF @OutputDetail = 1
    BEGIN
        PRINT '\n===== 2025年1月门诊医保结算详细信息 =====';
        SELECT
            m.结算流水号,
            m.患者姓名,
            m.挂号号,
            m.医保单位名称,
            m.科室名称,
            m.结算时间,
            m.总金额,
            m.医保金额,
            m.自费金额,
            d.明细序号,
            d.项目代码,
            d.项目名称,
            d.单位,
            d.单价,
            d.数量,
            d.金额,
            d.医保金额,
            d.项目性质
        FROM
            #mz_main m
            INNER JOIN #mz_detail d ON m.结算流水号 = d.结算流水号
        ORDER BY
            m.结算时间 DESC,
            m.结算流水号,
            d.明细序号;
    END;
    
    -- 清理临时表
    DROP TABLE #mz_main;
    DROP TABLE #mz_detail;
    
    PRINT '\n查询完成！';
END;
GO

-- 调用示例
-- 1. 仅获取汇总信息
-- EXEC usp_mz_medical_insurance_audit_202501 @OutputDetail = 0;

-- 2. 获取详细信息（包括所有结算明细）
-- EXEC usp_mz_medical_insurance_audit_202501 @OutputDetail = 1;

-- 示例2：直接使用存储过程结果进行医保飞检特定分析
-- 执行此脚本前，请先确保已经运行了以下存储过程：
-- EXEC usp_wgbb_hz_mz @StartDate = '20250101', @EndDate = '2025013124';
-- EXEC hzybsb_mx_mz @StartDate = '20250101', @EndDate = '2025013124';

/*
-- 医保飞检重点分析：自费项目占比异常的结算记录
SELECT
    m.结算流水号,
    m.患者姓名,
    m.医保单位名称,
    m.科室名称,
    m.总金额,
    m.医保金额,
    m.自费金额,
    ROUND(m.自费金额 * 100.0 / m.总金额, 2) AS 自费占比,
    COUNT(d.明细序号) AS 项目总数,
    SUM(CASE WHEN d.项目性质 = '自费项目' THEN 1 ELSE 0 END) AS 自费项目数,
    SUM(CASE WHEN d.项目性质 = '医保项目' THEN 1 ELSE 0 END) AS 医保项目数
FROM
    (#RESULT1#) m  -- 门诊医保结算主表结果
    INNER JOIN (#RESULT2#) d ON m.结算流水号 = d.结算流水号
WHERE
    m.总金额 > 1000  -- 仅分析大额结算
GROUP BY
    m.结算流水号, m.患者姓名, m.医保单位名称, m.科室名称, m.总金额, m.医保金额, m.自费金额
HAVING
    ROUND(m.自费金额 * 100.0 / m.总金额, 2) > 50  -- 自费占比超过50%
ORDER BY
    自费占比 DESC;
*/

-- 示例3：医保飞检重点分析：同一患者多次结算情况
/*
SELECT
    患者姓名,
    COUNT(DISTINCT 结算流水号) AS 结算次数,
    SUM(总金额) AS 总费用,
    SUM(医保金额) AS 医保总费用,
    MIN(结算时间) AS 首次结算时间,
    MAX(结算时间) AS 末次结算时间
FROM
    (#RESULT1#)  -- 门诊医保结算主表结果
GROUP BY
    患者姓名
HAVING
    COUNT(DISTINCT 结算流水号) > 5  -- 同一患者结算次数超过5次
ORDER BY
    结算次数 DESC;
*/