-- 查询张三患者的手术患者信息ID
-- 基于卫宁手术管理软件V6.0数据字典分析

SELECT
    PATIENT_ID AS 手术患者信息ID,
    PATIENT_NAME AS 患者姓名,
    ADMISSION_NO AS 住院号,
    BED_NO AS 床位号,
    GENDER AS 性别,
    AGE AS 年龄,
    DIAGNOSIS AS 诊断
FROM
    ASM_PATIENT_INFO (NOLOCK)  -- 手术患者信息表
WHERE
    PATIENT_NAME = '张三'  -- 患者姓名
    AND jlzt = 0;  -- 0表示有效记录（根据实际系统调整）

-- 说明：
-- 1. 表名ASM_PATIENT_INFO是根据卫宁手术管理软件典型结构推测的实际表名
-- 2. 字段名可能需要根据实际系统数据字典调整
-- 3. jlzt字段用于过滤有效记录，不同系统可能字段名不同（如status、is_valid等）
-- 4. 如果存在重名情况，可以添加更多过滤条件（如住院号、身份证号等）