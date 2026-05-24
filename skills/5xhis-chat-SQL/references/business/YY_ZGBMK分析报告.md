# YY_ZGBMK（医院职工编码库）分析报告

## 一、表名含义与定位

### 1. 表名解析
- **中文名称**：医院职工编码库
- **命名规则**：
  - YY：医院（Yī Yuàn）
  - ZGBMK：职工编码库（Zhí Gōng Biān Mǎ Kù）

### 2. 功能定位
YY_ZGBMK是医院HIS系统中用于管理职工信息的核心基础表，主要存储医院职工（尤其是医护人员）的基本信息和编码信息，为其他业务表提供职工信息支持。

## 二、核心字段分析

根据代码库中的使用情况，YY_ZGBMK表包含以下关键字段：

| 字段名 | 说明 | 示例值 |
|-------|------|--------|
| id | 职工ID（主键） | 用于关联其他表的职工字段 |
| name | 职工姓名 | - |
| ysdm | 医生代码 | - |
| zglb | 职工类别 | 0=医生，1=护士，2=行政人员等 |
| ksdm | 所属科室代码 | - |
| zcdm | 职称代码 | - |
| lxdh | 联系电话 | - |
| sfzh | 身份证号 | - |
| jlzt | 记录状态 | 0=有效，1=无效 |

## 三、表间关联关系

### 1. 主要关联方式
YY_ZGBMK主要通过`id`字段与其他表关联，用于获取职工（尤其是医生）的详细信息：

```sql
-- 与门诊处方表关联获取开单医生信息
LEFT JOIN YY_ZGBMK zg ON cf.ghysdm = zg.id

-- 与住院病人信息表关联获取主管医生信息
INNER JOIN YY_ZGBMK c ON a.ysdm = c.id

-- 与科室表关联获取职工所属科室信息
LEFT JOIN YY_KSBMK ks ON zg.ksdm = ks.id
```

### 2. 关联的主要表
- **SF_MZCFK**：门诊处方表（通过ghysdm关联）
- **ZY_BRSYK**：住院病人信息库（通过ysdm关联）
- **ZY_BRJSK**：住院结算表（通过ysdm关联）
- **YY_KSBMK**：科室编码表（通过ksdm关联）
- **YY_ZCBMK**：职称编码表（通过zcdm关联）

## 四、业务应用场景

### 1. 医生信息查询
```sql
-- 查询特定科室的医生列表
SELECT 
    id AS 职工ID,
    name AS 医生姓名,
    ysdm AS 医生代码,
    zcdm AS 职称代码
FROM 
    YY_ZGBMK
WHERE 
    ksdm = '01'  -- 内科
    AND zglb = 0  -- 医生
    AND jlzt = 0  -- 有效记录
ORDER BY 
    name;
```

### 2. 按医生统计工作量
```sql
-- 统计医生的门诊处方数量
SELECT 
    zg.name AS 医生姓名,
    COUNT(*) AS 处方数量
FROM 
    SF_MZCFK cf (NOLOCK)
    LEFT JOIN YY_ZGBMK zg (NOLOCK) ON cf.ghysdm = zg.id
WHERE 
    cf.lrrq BETWEEN '20250101' AND '20250131'
GROUP BY 
    zg.name
ORDER BY 
    处方数量 DESC;
```

### 3. 按医生统计收入
```sql
-- 统计医生的门诊收入
SELECT 
    zg.name AS 医生姓名,
    SUM(cfmx.zje) AS 收入金额
FROM 
    SF_MZCFK cf (NOLOCK)
    JOIN SF_CFMXK cfmx (NOLOCK) ON cf.xh = cfmx.cfxh
    LEFT JOIN YY_ZGBMK zg (NOLOCK) ON cf.ghysdm = zg.id
WHERE 
    cf.lrrq BETWEEN '20250101' AND '20250131'
    AND cf.ybjszt = 2  -- 已结算
GROUP BY 
    zg.name
ORDER BY 
    收入金额 DESC;
```

## 五、职工类别体系

从使用情况推测，YY_ZGBMK可能包含以下职工类别：

| 类别代码 | 类别名称 |
|---------|---------|
| 0 | 医生 |
| 1 | 护士 |
| 2 | 行政人员 |
| 3 | 医技人员 |
| 4 | 药剂人员 |

## 六、数据流向

```
YY_ZGBMK (职工信息) → SF_MZCFK (门诊处方)
                   → ZY_BRSYK (住院病人)
                   → ZY_BRJSK (住院结算)
                   → 其他业务表
                         ↓
                   → 统计报表
                   → 绩效考核
```

## 七、使用示例

### 1. 查看所有在职医生信息
```sql
SELECT 
    zg.id AS 职工ID,
    zg.name AS 医生姓名,
    zg.ysdm AS 医生代码,
    ks.name AS 科室名称,
    zc.name AS 职称名称
FROM 
    YY_ZGBMK zg (NOLOCK)
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zg.ksdm = ks.id
    LEFT JOIN YY_ZCBMK zc (NOLOCK) ON zg.zcdm = zc.id
WHERE 
    zg.zglb = 0  -- 医生
    AND zg.jlzt = 0  -- 有效记录
ORDER BY 
    ks.name, zg.name;
```

### 2. 统计各科室医生数量
```sql
SELECT 
    ks.name AS 科室名称,
    COUNT(*) AS 医生数量
FROM 
    YY_ZGBMK zg (NOLOCK)
    LEFT JOIN YY_KSBMK ks (NOLOCK) ON zg.ksdm = ks.id
WHERE 
    zg.zglb = 0  -- 医生
    AND zg.jlzt = 0  -- 有效记录
GROUP BY 
    ks.name
ORDER BY 
    医生数量 DESC;
```

### 3. 查询医生的详细信息
```sql
SELECT 
    id AS 职工ID,
    name AS 姓名,
    ysdm AS 医生代码,
    zglb AS 职工类别,
    ksdm AS 科室代码,
    zcdm AS 职称代码,
    lxdh AS 联系电话,
    sfzh AS 身份证号,
    jlzt AS 记录状态
FROM 
    YY_ZGBMK
WHERE 
    name LIKE '%张%'  -- 查询姓张的职工
    AND jlzt = 0;
```

## 八、总结

YY_ZGBMK作为医院HIS系统中的职工编码库，是管理医院职工信息的基础表，主要用于存储和管理医护人员及其他职工的基本信息。它通过与门诊处方、住院病人、科室等表的关联，为医院的业务流程和统计分析提供了重要的职工信息支持。

该表主要特点：
- 定义了完整的职工信息体系
- 支持按类别、科室、职称等多维度分类
- 为医生工作量统计、绩效评估提供基础数据
- 确保职工信息的一致性和完整性

通过对YY_ZGBMK的合理使用，可以实现职工信息的精细化管理，提高医院的运营效率，为医院的管理决策提供有力支持。