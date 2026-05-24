-- 日期范围查询处理示例
-- 当日期字段为8位字符串(YYYYMMDD)时，需特殊处理结束日期以排除最后一天

-- 示例1：8位日期字段的查询（不包含最后一天）
-- 需求：查询2025年1月1日至2025年1月31日的数据，但不包含1月31日的数据
SELECT
    *
FROM
    表名 (NOLOCK)
WHERE
    -- 检查日期字段长度
    LEN(日期字段) = 8
    -- 开始日期：20250101
    -- 结束日期：在20250131后面添加'24'，形成2025013124，表示1月31日24点（即2月1日0点）
    AND 日期字段 BETWEEN '20250101' AND '20250131'+'24';

-- 示例2：8位日期字段的简化查询
-- 需求：查询2025年1月的所有数据，但不包含1月31日
SELECT
    *
FROM
    表名 (NOLOCK)
WHERE
    -- 假设日期字段名为rkrq，格式为YYYYMMDD
    LEN(rkrq) = 8
    -- 查询2025年1月1日至2025年1月31日，不包含31日
    AND rkrq BETWEEN '20250101' AND '20250131'+'24';

-- 示例3：应用到实际业务查询（药库入库统计）
-- 统计2025年1月的药库入库数据，不包含1月31日的数据
SELECT
    yp.ypmc AS 药品名称,
    ROUND(SUM(rkmx.rksl / rkmx.ykxs), 2) AS 入库总数量,
    ROUND(SUM((rkmx.rksl / rkmx.ykxs) * rkmx.ylsj), 2) AS 入库总金额
FROM
    YK_RKDZ rkd (NOLOCK)
    INNER JOIN YK_RKDMX rkmx (NOLOCK) ON rkd.xh = rkmx.rkd_id
    INNER JOIN YK_YPCDMLK yp (NOLOCK) ON rkmx.ypdm = yp.ypdm
WHERE
    -- 假设rkd.rkrq是8位日期字段
    LEN(rkd.rkrq) = 8
    -- 查询2025年1月1日至2025年1月31日，不包含31日
    AND rkd.rkrq BETWEEN '20250101' AND '20250131'+'24'
    AND rkd.jlzt = 0
GROUP BY
    yp.ypmc;

-- 注意事项：
-- 1. 确保日期字段的格式为8位字符串(YYYYMMDD)
-- 2. 使用'日期'+'24'的方式可以精确控制结束日期，排除最后一天的数据
-- 3. 这种方法适用于字符串类型的日期字段，无需进行日期类型转换
-- 4. 对于大型数据集，建议在日期字段上创建索引以提高查询性能
-- 5. 示例：'20250131'+'24' = '2025013124'，表示1月31日24点（即2月1日0点）