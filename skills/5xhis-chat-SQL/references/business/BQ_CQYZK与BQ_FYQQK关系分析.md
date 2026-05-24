# BQ_CQYZK与BQ_FYQQK表关系分析报告

## 一、表名含义与定位

### 1. BQ_CQYZK
- **中文名称**：病区长期医嘱库
- **命名规则**：
  - BQ：病区（Bìng Qū）
  - CQ：长期（Cháng Qī）
  - YZ：医嘱（Yī Zhǔ）
  - K：库（Kù）
- **功能定位**：存储住院患者的长期医嘱信息，包括需要持续执行一段时间的医嘱（如长期用药、长期治疗等）

### 2. BQ_FYQQK
- **中文名称**：病区费用申请库
- **命名规则**：
  - BQ：病区（Bìng Qū）
  - FY：费用（Fèi Yòng）
  - QQ：申请（Shēn Qǐng）
  - K：库（Kù）
- **功能定位**：存储基于医嘱生成的费用申请信息，用于记录和管理医嘱的计费申请流程

## 二、核心字段分析

### 1. BQ_CQYZK（长期医嘱库）核心字段

| 字段名 | 说明 |
|-------|------|
| xh | 医嘱序号（主键） |
| syxh | 住院序号（与ZY_BRSYK关联） |
| ysdm | 医生代码（与YY_ZGBMK关联） |
| ksdm | 科室代码（与YY_KSBMK关联） |
| ypmc | 药品/项目名称 |
| ypdm | 药品/项目代码 |
| ypyf | 用药方法（与ZY_YPFYK关联） |
| yzlb | 医嘱类别（0=药品医嘱等） |
| zxrq | 执行日期 |
| ksrq | 开始日期 |
| jzrq | 结束日期 |
| yzzt | 医嘱状态 |
| shczyh | 审核操作员（与YY_ZGBMK关联） |
| pcdm | 批次代码 |

### 2. BQ_FYQQK（费用申请库）核心字段

| 字段名 | 说明 |
|-------|------|
| xh | 申请序号（主键） |
| syxh | 住院序号（与ZY_BRSYK、BQ_CQYZK关联） |
| yzxh | 医嘱序号（与BQ_CQYZK的xh关联） |
| fybh | 费用编号 |
| fymc | 费用名称 |
| fyje | 费用金额 |
| qqsj | 申请时间 |
| qqzt | 申请状态 |
| shsj | 审核时间 |
| shzt | 审核状态 |

## 三、表间关联关系

### 1. 核心关联方式
BQ_CQYZK与BQ_FYQQK通过以下字段建立关联：

```sql
-- BQ_FYQQK关联BQ_CQYZK获取医嘱信息
left join BQ_FYQQK qq(nolock) on a.syxh=qq.syxh and a.xh=qq.yzxh
```

**关联关系类型**：一对多关系
- 一个长期医嘱（BQ_CQYZK）可以对应多个费用申请（BQ_FYQQK）
- 每个费用申请都属于一个特定的长期医嘱

### 2. 与其他表的关联

#### BQ_CQYZK的关联
```sql
-- 与住院病人信息库关联
INNER JOIN ZY_BRSYK sy(nolock) ON a.syxh = sy.syxh

-- 与职工编码库关联获取医生信息
JOIN YY_ZGBMK b(nolock) ON a.ysdm = b.id

-- 与科室编码库关联
JOIN YY_KSBMK c(nolock) ON a.ksdm = c.id

-- 与用药方法库关联
LEFT JOIN ZY_YPFYK i(nolock) ON h.ypyf = i.id

-- 与费用明细表关联
and c.yzxh = h.xh  -- c是YF_ZYFYMX，h是BQ_CQYZK
```

#### BQ_FYQQK的关联
```sql
-- 与长期医嘱库关联
left join BQ_FYQQK qq(nolock) on a.syxh=qq.syxh and a.xh=qq.yzxh

-- 与住院病人信息库关联
INNER join ZY_BRSYK sy(nolock) ON a.syxh = sy.syxh
```

## 四、业务应用场景

### 1. 长期医嘱管理
```sql
-- 查询特定患者的长期医嘱
SELECT 
    a.xh AS 医嘱序号,
    a.ypmc AS 药品名称,
    a.ypyf AS 用药方法,
    a.ksrq AS 开始日期,
    a.jzrq AS 结束日期,
    a.yzzt AS 医嘱状态
FROM 
    BQ_CQYZK a (NOLOCK)
WHERE 
    a.syxh = '251245'  -- 住院序号
    AND a.yzlb = '0'  -- 药品医嘱
    AND a.yzzt = '2'; -- 执行中
```

### 2. 医嘱费用申请查询
```sql
-- 查询长期医嘱对应的费用申请
SELECT 
    cq.xh AS 医嘱序号,
    cq.ypmc AS 医嘱名称,
    qq.xh AS 申请序号,
    qq.fymc AS 费用名称,
    qq.fyje AS 费用金额,
    qq.qqzt AS 申请状态
FROM 
    BQ_CQYZK cq (NOLOCK)
    LEFT JOIN BQ_FYQQK qq (NOLOCK) ON cq.syxh = qq.syxh AND cq.xh = qq.yzxh
WHERE 
    cq.syxh = '251245'  -- 住院序号
    AND cq.ksrq BETWEEN '20250101' AND '20250131';
```

### 3. 费用申请统计
```sql
-- 统计各科室长期医嘱费用申请情况
SELECT 
    ks.name AS 科室名称,
    COUNT(DISTINCT cq.xh) AS 医嘱数量,
    COUNT(DISTINCT qq.xh) AS 申请数量,
    SUM(qq.fyje) AS 申请总金额
FROM 
    BQ_CQYZK cq (NOLOCK)
    LEFT JOIN BQ_FYQQK qq (NOLOCK) ON cq.syxh = qq.syxh AND cq.xh = qq.yzxh
    JOIN YY_KSBMK ks (NOLOCK) ON cq.ksdm = ks.id
WHERE 
    cq.ksrq BETWEEN '20250101' AND '20250131'
GROUP BY 
    ks.name
ORDER BY 
    申请总金额 DESC;
```

## 五、数据流向

```
医生开具长期医嘱 → BQ_CQYZK (长期医嘱) → 生成费用申请 → BQ_FYQQK (费用申请)
                                 ↓
                            YF_ZYFYMX (费用明细)
                                 ↓
                            医保结算系统
                                 ↓
                            统计报表
```

## 六、与其他医嘱表的关系

BQ_CQYZK与其他医嘱表共同构成了完整的医嘱管理体系：

1. **BQ_LSYZK**：病区临时医嘱库（短期医嘱）
2. **BQ_CQYZK**：病区长期医嘱库（长期医嘱）
3. **BQ_NLSYZK**：病区临时医嘱库（可能是另一种临时医嘱）
4. **BQ_NCQYZK**：病区长期医嘱库（可能是另一种长期医嘱）

这些表结构相似，经常一起使用UNION ALL查询：

```sql
SELECT xh, ypyf, syxh FROM BQ_LSYZK WHERE yzlb = '0'
UNION ALL
SELECT xh, ypyf, syxh FROM BQ_CQYZK WHERE yzlb = '0'
UNION ALL
SELECT xh, ypyf, syxh FROM BQ_NLSYZK WHERE yzlb = '0'
UNION ALL
SELECT xh, ypyf, syxh FROM BQ_NCQYZK WHERE yzlb = '0'
```

## 七、总结

BQ_CQYZK与BQ_FYQQK是医院HIS系统中医嘱管理和费用申请的核心表对：

1. **BQ_CQYZK**：作为长期医嘱的存储库，记录患者需要持续执行的医嘱信息
2. **BQ_FYQQK**：作为费用申请的存储库，记录基于长期医嘱生成的费用申请信息
3. **关联关系**：通过syxh（住院序号）和yzxh/xh（医嘱序号）建立一对多关联
4. **业务流程**：医生开具长期医嘱 → 系统生成费用申请 → 费用审核 → 费用执行 → 医保结算

这种设计确保了长期医嘱与费用申请的有机结合，支持医院的医嘱管理、费用控制和医保结算等核心业务功能。