-- 医保飞检数据分析综合查询存储过程
CREATE PROCEDURE [dbo].[usp_medical_insurance_audit]
    @StartDate VARCHAR(8),        -- 开始日期 YYYYMMDD
    @EndDate VARCHAR(12),          -- 结束日期 YYYYMMDD24
    @AuditType VARCHAR(20) = NULL -- 飞检类型：'门诊'、'住院'、'全部'
AS
BEGIN
    SET NOCOUNT ON;
    
    -- 1. 门诊医保结算统计
    IF @AuditType IS NULL OR @AuditType IN ('门诊', '全部')
    BEGIN
        PRINT '===== 门诊医保结算统计 =====';
        
        -- 调用门诊医保结算主表存储过程
        CREATE TABLE #mz_audit (
            结算流水号 VARCHAR(20),
            患者姓名 VARCHAR(50),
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
        
        INSERT INTO #mz_audit
        EXEC usp_wgbb_hz_mz @StartDate, @EndDate;
        
        -- 门诊医保结算汇总
        SELECT
            COUNT(*) AS 门诊结算总次数,
            COUNT(DISTINCT 患者姓名) AS 门诊患者人次,
            SUM(总金额) AS 门诊总金额,
            SUM(医保金额) AS 门诊医保总金额,
            SUM(自费金额) AS 门诊自费总金额,
            ROUND(SUM(医保金额) * 100.0 / SUM(总金额), 2) AS 门诊医保占比
        FROM #mz_audit;
        
        -- 门诊医保结算按科室统计
        SELECT TOP 10
            科室名称,
            COUNT(*) AS 结算次数,
            SUM(总金额) AS 科室总金额,
            SUM(医保金额) AS 科室医保金额
        FROM #mz_audit
        GROUP BY 科室名称
        ORDER BY 科室总金额 DESC;
        
        DROP TABLE #mz_audit;
    END;
    
    -- 2. 住院医保结算统计
    IF @AuditType IS NULL OR @AuditType IN ('住院', '全部')
    BEGIN
        PRINT '\n===== 住院医保结算统计 =====';
        
        -- 调用住院医保结算主表存储过程
        CREATE TABLE #zy_audit (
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
        
        INSERT INTO #zy_audit
        EXEC usp_wgbb_hz_ybsb @StartDate, @EndDate;
        
        -- 住院医保结算汇总
        SELECT
            COUNT(*) AS 住院结算总次数,
            COUNT(DISTINCT 病历号) AS 住院患者人次,
            AVG(住院天数) AS 平均住院天数,
            SUM(住院总金额) AS 住院总金额,
            SUM(医保金额) AS 住院医保总金额,
            SUM(自费金额) AS 住院自费总金额,
            ROUND(SUM(医保金额) * 100.0 / SUM(住院总金额), 2) AS 住院医保占比
        FROM #zy_audit;
        
        -- 住院医保结算按科室统计
        SELECT TOP 10
            科室名称,
            COUNT(*) AS 结算次数,
            SUM(住院总金额) AS 科室总金额,
            SUM(医保金额) AS 科室医保金额,
            AVG(住院天数) AS 平均住院天数
        FROM #zy_audit
        GROUP BY 科室名称
        ORDER BY 科室总金额 DESC;
        
        DROP TABLE #zy_audit;
    END;
    
    -- 3. 高值医保项目分析
    IF @AuditType IS NULL OR @AuditType IN ('住院', '全部')
    BEGIN
        PRINT '\n===== 高值医保项目分析 =====';
        
        -- 调用住院医保结算明细表存储过程
        CREATE TABLE #zy_items (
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
        
        INSERT INTO #zy_items
        EXEC usp_wgbb_hz_ybsb_mx NULL, NULL, @StartDate, @EndDate;
        
        -- 高值项目统计（金额>1000元）
        SELECT TOP 10
            项目名称,
            单价,
            COUNT(*) AS 使用次数,
            SUM(数量) AS 总数量,
            SUM(金额) AS 总金额,
            SUM(医保金额) AS 医保总金额,
            项目性质
        FROM #zy_items
        WHERE 金额 > 1000
        GROUP BY 项目名称, 单价, 项目性质
        ORDER BY 总金额 DESC;
        
        DROP TABLE #zy_items;
    END;
    
    -- 4. 医保自费项目占比分析
    PRINT '\n===== 医保自费项目占比分析 =====';
    
    -- 门诊自费项目统计
    IF @AuditType IS NULL OR @AuditType IN ('门诊', '全部')
    BEGIN
        CREATE TABLE #mz_mx (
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
        
        INSERT INTO #mz_mx
        EXEC hzybsb_mx_mz NULL, @StartDate, @EndDate;
        
        SELECT
            '门诊' AS 业务类型,
            COUNT(*) AS 总项目数,
            SUM(CASE WHEN 项目性质 = '自费项目' THEN 1 ELSE 0 END) AS 自费项目数,
            SUM(CASE WHEN 项目性质 = '医保项目' THEN 1 ELSE 0 END) AS 医保项目数,
            SUM(金额) AS 总金额,
            SUM(CASE WHEN 项目性质 = '自费项目' THEN 金额 ELSE 0 END) AS 自费项目总金额,
            ROUND(SUM(CASE WHEN 项目性质 = '自费项目' THEN 金额 ELSE 0 END) * 100.0 / SUM(金额), 2) AS 自费项目占比
        FROM #mz_mx;
        
        DROP TABLE #mz_mx;
    END;
    
    -- 住院自费项目统计
    IF @AuditType IS NULL OR @AuditType IN ('住院', '全部')
    BEGIN
        CREATE TABLE #zy_mx (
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
        
        INSERT INTO #zy_mx
        EXEC usp_wgbb_hz_ybsb_mx NULL, NULL, @StartDate, @EndDate;
        
        SELECT
            '住院' AS 业务类型,
            COUNT(*) AS 总项目数,
            SUM(CASE WHEN 项目性质 = '自费项目' THEN 1 ELSE 0 END) AS 自费项目数,
            SUM(CASE WHEN 项目性质 = '医保项目' THEN 1 ELSE 0 END) AS 医保项目数,
            SUM(金额) AS 总金额,
            SUM(CASE WHEN 项目性质 = '自费项目' THEN 金额 ELSE 0 END) AS 自费项目总金额,
            ROUND(SUM(CASE WHEN 项目性质 = '自费项目' THEN 金额 ELSE 0 END) * 100.0 / SUM(金额), 2) AS 自费项目占比
        FROM #zy_mx;
        
        DROP TABLE #zy_mx;
    END;
    
    -- 5. 特殊病种医保使用分析
    PRINT '\n===== 特殊病种医保使用分析 =====';
    
    -- 调用住院医保诊断表存储过程
    CREATE TABLE #diagnosis (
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
    
    INSERT INTO #diagnosis
    EXEC usp_wgbb_hz_ybsb_zd @StartDate, @EndDate;
    
    -- 特殊病种（糖尿病、高血压、冠心病）统计
    SELECT
        诊断分类,
        COUNT(DISTINCT 病历号) AS 患者人次,
        COUNT(*) AS 诊断次数
    FROM (
        SELECT
            病历号,
            诊断名称,
            CASE 
                WHEN 诊断名称 LIKE '%糖尿病%' THEN '糖尿病'
                WHEN 诊断名称 LIKE '%高血压%' THEN '高血压'
                WHEN 诊断名称 LIKE '%冠心病%' THEN '冠心病'
                ELSE '其他'
            END AS 诊断分类
        FROM #diagnosis
        WHERE 主要诊断标志 = 1  -- 主要诊断
    ) t
    WHERE 诊断分类 != '其他'
    GROUP BY 诊断分类
    ORDER BY 患者人次 DESC;
    
    DROP TABLE #diagnosis;
END;
GO

-- 调用示例
-- EXEC usp_medical_insurance_audit '20250101', '2025013124', '全部';