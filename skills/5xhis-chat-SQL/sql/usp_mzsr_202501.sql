/*
    存储过程名称：usp_mzsr_202501
    功能：查询2025年1月份门诊收入统计
    作者：AI Assistant
    创建日期：2026-03-23
    
    说明：
    1. 统计门诊收费收入（已结算成功的记录）
    2. 可按科室、收费项目等维度汇总
    3. 数据来源：SF_MZCFK、SF_CFMXK、SF_BRJSK
*/

IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'usp_mzsr_202501')
    DROP PROCEDURE usp_mzsr_202501
GO

CREATE PROCEDURE usp_mzsr_202501
    @tjfs VARCHAR(20) = 'ks'  -- 统计方式：'ks'按科室, 'xm'按项目, 'ys'按医生
AS
BEGIN
    SET NOCOUNT ON;
    
    -- 定义日期范围（2025年1月）
    DECLARE @ksrq VARCHAR(8) = '20250101'  -- 开始日期
    DECLARE @jsrq VARCHAR(8) = '20250131'  -- 结束日期
    
    -- 创建临时表存储明细数据
    CREATE TABLE #mzsr_mx (
        收费序号 BIGINT,
        科室代码 VARCHAR(20),
        科室名称 VARCHAR(100),
        医生代码 VARCHAR(20),
        医生姓名 VARCHAR(50),
        收费项目代码 VARCHAR(20),
        收费项目名称 VARCHAR(200),
        大项目代码 VARCHAR(10),
        大项目名称 VARCHAR(50),
        数量 DECIMAL(18,4),
        单价 DECIMAL(18,4),
        金额 DECIMAL(18,2),
        收费日期 VARCHAR(20)
    )
    
    -- 插入门诊收入明细数据
    INSERT INTO #mzsr_mx
    SELECT 
        cf.xh AS 收费序号,
        cf.ghksdm AS 科室代码,
        ISNULL(ks.name, '未分配科室') AS 科室名称,
        cf.ghysdm AS 医生代码,
        ISNULL(zg.name, '未知医生') AS 医生姓名,
        cfmx.sfxmdh AS 收费项目代码,
        cfmx.sfxmmc AS 收费项目名称,
        cfmx.dxmdm AS 大项目代码,
        ISNULL(dx.dxmmc, '其他') AS 大项目名称,
        cfmx.ypsl AS 数量,
        cfmx.dj AS 单价,
        cfmx.zje AS 金额,
        cf.lrrq AS 收费日期
    FROM SF_MZCFK cf
    INNER JOIN SF_CFMXK cfmx ON cf.xh = cfmx.cfxh
    INNER JOIN SF_BRJSK js ON cf.jssjh = js.sjh
    LEFT JOIN YY_KSBMK ks ON cf.ghksdm = ks.id
    LEFT JOIN YY_ZGBMK zg ON cf.ghysdm = zg.id
    LEFT JOIN YY_SFDXMK dx ON cfmx.dxmdm = dx.id
    WHERE cf.lrrq >= @ksrq 
      AND cf.lrrq <= @jsrq
      AND js.ybjszt = 2    -- 已结算
      AND js.jlzt = 0      -- 记录有效
      AND cfmx.zje > 0     -- 金额大于0
    
    -- 根据统计方式返回结果
    IF @tjfs = 'ks'  -- 按科室统计
    BEGIN
        SELECT 
            ROW_NUMBER() OVER (ORDER BY SUM(金额) DESC) AS 序号,
            科室代码,
            科室名称,
            COUNT(DISTINCT 收费序号) AS 处方数,
            SUM(数量) AS 总数量,
            SUM(金额) AS 收入金额,
            ROUND(SUM(金额) * 100.0 / NULLIF((SELECT SUM(金额) FROM #mzsr_mx), 0), 2) AS 占比
        FROM #mzsr_mx
        GROUP BY 科室代码, 科室名称
        ORDER BY 收入金额 DESC
    END
    ELSE IF @tjfs = 'xm'  -- 按大项目统计
    BEGIN
        SELECT 
            ROW_NUMBER() OVER (ORDER BY SUM(金额) DESC) AS 序号,
            大项目代码,
            大项目名称,
            COUNT(DISTINCT 收费序号) AS 处方数,
            SUM(数量) AS 总数量,
            SUM(金额) AS 收入金额,
            ROUND(SUM(金额) * 100.0 / NULLIF((SELECT SUM(金额) FROM #mzsr_mx), 0), 2) AS 占比
        FROM #mzsr_mx
        GROUP BY 大项目代码, 大项目名称
        ORDER BY 收入金额 DESC
    END
    ELSE IF @tjfs = 'ys'  -- 按医生统计
    BEGIN
        SELECT 
            ROW_NUMBER() OVER (ORDER BY SUM(金额) DESC) AS 序号,
            医生代码,
            医生姓名,
            科室名称,
            COUNT(DISTINCT 收费序号) AS 处方数,
            SUM(数量) AS 总数量,
            SUM(金额) AS 收入金额,
            ROUND(SUM(金额) * 100.0 / NULLIF((SELECT SUM(金额) FROM #mzsr_mx), 0), 2) AS 占比
        FROM #mzsr_mx
        GROUP BY 医生代码, 医生姓名, 科室名称
        ORDER BY 收入金额 DESC
    END
    ELSE  -- 默认返回明细
    BEGIN
        SELECT TOP 1000
            收费序号,
            科室名称,
            医生姓名,
            收费项目名称,
            大项目名称,
            数量,
            单价,
            金额,
            收费日期
        FROM #mzsr_mx
        ORDER BY 金额 DESC
    END
    
    -- 输出汇总信息
    SELECT 
        '2025年1月门诊收入汇总' AS 统计说明,
        @ksrq + ' 至 ' + @jsrq AS 统计期间,
        COUNT(DISTINCT 收费序号) AS 总处方数,
        COUNT(DISTINCT 科室代码) AS 涉及科室数,
        COUNT(DISTINCT 医生代码) AS 涉及医生数,
        SUM(金额) AS 总收入金额,
        SUM(CASE WHEN 大项目代码 = '1' THEN 金额 ELSE 0 END) AS 西药费,
        SUM(CASE WHEN 大项目代码 = '2' THEN 金额 ELSE 0 END) AS 中成药费,
        SUM(CASE WHEN 大项目代码 = '3' THEN 金额 ELSE 0 END) AS 中草药费,
        SUM(CASE WHEN 大项目代码 = '4' THEN 金额 ELSE 0 END) AS 检查费,
        SUM(CASE WHEN 大项目代码 = '5' THEN 金额 ELSE 0 END) AS 治疗费,
        SUM(CASE WHEN 大项目代码 NOT IN ('1','2','3','4','5') THEN 金额 ELSE 0 END) AS 其他费用
    FROM #mzsr_mx
    
    -- 清理临时表
    DROP TABLE #mzsr_mx
    
END
GO

-- 使用示例：
-- EXEC usp_mzsr_202501 'ks'    -- 按科室统计
-- EXEC usp_mzsr_202501 'xm'    -- 按大项目统计
-- EXEC usp_mzsr_202501 'ys'    -- 按医生统计
-- EXEC usp_mzsr_202501         -- 查看明细
