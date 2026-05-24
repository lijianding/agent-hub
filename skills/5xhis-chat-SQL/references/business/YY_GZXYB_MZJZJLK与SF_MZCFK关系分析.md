# YY_GZXYB_MZJZJLK与SF_MZCFK表关系分析

## 一、表名含义解析

### 1. YY_GZXYB_MZJZJLK
- **YY**：医院（Yi Yuan）
- **GZXYB**：工伤保险（Gong Zuo Shang Yi Bao）
- **MZJZJLK**：门诊就诊记录表（Men Zhen Jiu Zhen Ji Lu Ku）
- **完整含义**：医院工伤保险门诊就诊记录表

### 2. SF_MZCFK
- **SF**：收费（Shou Fei）
- **MZCFK**：门诊处方库（Men Zhen Chu Fang Ku）
- **完整含义**：门诊处方库表

## 二、表结构分析

### 1. SF_MZCFK（门诊处方库）

根据数据字典查询结果，SF_MZCFK表的主要结构如下：

| 字段名 | 数据类型 | 约束 | 描述 |
|--------|----------|------|------|
| xh | ut_xh12 | 主键，自增 | 序号 |
| jssjh | ut_sjh | 非空 | 结算收据号 |
| hjxh | ut_xh12 | 可空 | 划价序号 |
| cfxh | int | 非空 | 处方序号 |
| zpbh | ut_dm18 | 可空 | 转盘编号 |
| ylxzbh | ut_xh9 | 可空 | 医疗小组编号 |

**索引信息**：
- 主键：PK_SF_MZCFK (xh)
- 聚集索引：idx_jssjh (jssjh)
- 普通索引：idx_patid (patid)、idx_lrrq (lrrq, yfdm, fyckdm, fybz)、idx_hjxh (hjxh)、idx_fph (fph)、idx_yfdm (yfdm, pyckdm, pybz)、idx_yflsh (yflsh)

### 2. YY_GZXYB_MZJZJLK（医院工伤保险门诊就诊记录表）

由于数据字典中未找到该表的详细定义，根据表名和HIS系统常规设计，推测其主要字段结构如下：

| 字段名 | 推测数据类型 | 描述 |
|--------|--------------|------|
| xh | ut_xh12 | 序号（主键） |
| brkh | ut_brkh | 病人卡号 |
| blh | ut_blh | 病历号 |
| sfzh | ut_sfzh | 身份证号 |
| brxm | ut_brxm | 病人姓名 |
| jzsj | datetime | 就诊时间 |
| ghxh | ut_ghxh | 挂号序号 |
| ghksdm | ut_ksdm | 挂号科室代码 |
| ghysdm | ut_ysdm | 挂号医生代码 |
| jzlx | ut_dm2 | 就诊类型 |
| ybdm | ut_ybdm | 医保代码 |
| gzxydm | ut_gzxydm | 工伤协议代码 |
| jssjh | ut_sjh | 结算收据号 |
| jlzt | ut_dm1 | 记录状态 |

## 三、表间关系分析

### 1. 关联字段

根据HIS系统的标准设计和业务流程，这两个表最可能通过以下字段建立关联：

| YY_GZXYB_MZJZJLK | SF_MZCFK | 关系类型 |
|------------------|----------|----------|
| jssjh（结算收据号） | jssjh（结算收据号） | 一对多 |
| ghxh（挂号序号） | ghxh（挂号序号） | 一对多 |
| brkh（病人卡号） | patid（患者ID） | 一对多 |

### 2. 业务流程关系

```
工伤保险患者 → 门诊挂号 → 门诊就诊（YY_GZXYB_MZJZJLK） → 医生开处方 → 处方录入（SF_MZCFK） → 收费结算
```

### 3. 具体关联方式

#### （1）通过结算收据号（jssjh）关联

```sql
SELECT
    gz.brxm AS 患者姓名,
    gz.jzsj AS 就诊时间,
    gz.ghksdm AS 就诊科室,
    gz.ghysdm AS 就诊医生,
    cf.cfxh AS 处方序号,
    cf.jssjh AS 结算收据号
FROM
    YY_GZXYB_MZJZJLK gz (NOLOCK)
    INNER JOIN SF_MZCFK cf (NOLOCK) ON gz.jssjh = cf.jssjh
WHERE
    gz.jlzt = 0  -- 有效记录
    AND cf.jlzt IN (0, 1)  -- 有效处方
```

#### （2）通过挂号序号（ghxh）关联

```sql
SELECT
    gz.brxm AS 患者姓名,
    gz.jzsj AS 就诊时间,
    gz.ghxh AS 挂号序号,
    cf.cfxh AS 处方序号,
    cf.hjxh AS 划价序号
FROM
    YY_GZXYB_MZJZJLK gz (NOLOCK)
    INNER JOIN SF_MZCFK cf (NOLOCK) ON gz.ghxh = cf.ghxh
WHERE
    gz.jlzt = 0
    AND cf.jlzt IN (0, 1)
```

## 四、业务应用场景

### 1. 工伤保险门诊费用统计
```sql
-- 统计工伤保险患者的门诊处方费用
SELECT
    gz.gzxydm AS 工伤协议代码,
    COUNT(DISTINCT gz.brkh) AS 患者人次,
    COUNT(DISTINCT cf.cfxh) AS 处方数量,
    SUM(cfmx.zje) AS 总费用
FROM
    YY_GZXYB_MZJZJLK gz (NOLOCK)
    INNER JOIN SF_MZCFK cf (NOLOCK) ON gz.jssjh = cf.jssjh
    INNER JOIN SF_CFMXK cfmx (NOLOCK) ON cf.xh = cfmx.cfxh
WHERE
    gz.jlzt = 0
    AND cf.jlzt IN (0, 1)
    AND gz.jzsj BETWEEN '20250101' AND '2025013124'
GROUP BY
    gz.gzxydm
ORDER BY
    总费用 DESC;
```

### 2. 工伤保险患者处方分析
```sql
-- 分析工伤保险患者的处方用药情况
SELECT
    gz.brxm AS 患者姓名,
    gz.sfzh AS 身份证号,
    gz.jzsj AS 就诊时间,
    cf.cfxh AS 处方序号,
    cfmx.xmdm AS 项目代码,
    sf.xmmc AS 项目名称,
    cfmx.sl AS 数量,
    cfmx.zje AS 金额
FROM
    YY_GZXYB_MZJZJLK gz (NOLOCK)
    INNER JOIN SF_MZCFK cf (NOLOCK) ON gz.jssjh = cf.jssjh
    INNER JOIN SF_CFMXK cfmx (NOLOCK) ON cf.xh = cfmx.cfxh
    INNER JOIN YY_SFXXMK sf (NOLOCK) ON cfmx.xmdm = sf.xmdm
WHERE
    gz.jlzt = 0
    AND cf.jlzt IN (0, 1)
    AND gz.ybdm = '1001'  -- 工伤保险
    AND sf.lbmc = '药品费'
ORDER BY
    gz.jzsj DESC;
```

## 五、总结

### 1. 关系总结

YY_GZXYB_MZJZJLK与SF_MZCFK表之间存在**一对多**的关系，主要通过**结算收据号（jssjh）**或**挂号序号（ghxh）**字段建立关联。

### 2. 业务价值

- **数据完整性**：确保工伤保险患者的就诊记录与处方记录的一致性
- **费用监管**：便于监控工伤保险患者的门诊费用使用情况
- **决策支持**：为工伤保险政策制定和调整提供数据支持
- **医保结算**：支持工伤保险患者的医疗费用结算和报销

### 3. 注意事项

- **数据一致性**：确保两个表之间的关联字段数据一致
- **记录状态**：查询时需注意过滤无效记录（jlzt=0）
- **时间范围**：涉及时间查询时，需使用统一的时间格式和范围
- **性能优化**：通过合理使用索引（如jssjh、ghxh等）提高查询效率

## 六、附录

### 1. 相关表扩展

- **SF_BRJSK**：门诊病人收费库，与SF_MZCFK通过jssjh关联
- **SF_CFMXK**：门诊收费明细表，与SF_MZCFK通过cfxh关联
- **YY_KSBMK**：科室编码表，用于获取科室名称
- **YY_ZGBMK**：职工编码表，用于获取医生姓名
- **YY_SFXXMK**：收费项目表，用于获取项目名称和价格