# CIS系统数据字典

> ⚠️ **数据脱敏警告**：使用本数据字典查询数据时，严禁向AI提交任何可识别患者的真实数据。所有字段值应先脱敏：姓名→张某/李某，住院号→P0001，身份证号→保留前6位+****。

> **文档说明**：本数据字典涵盖 CIS门诊医生站、CIS住院医生站及CIS电子病历系统的完整数据库结构设计，专为AI理解SQL Server数据库查询优化。

> **版本信息**：
> - 电子病历系统：V5.6.2008
> - 住院医生站：V5.6.2008  
> - 门诊医生站：综合文档版本
> - 病历接口：CISDB_DATA

> **生成日期**：2026-06-13

---

## AI查询指南

### 核心业务模块概览

| 模块 | 表前缀 | 核心功能 | 主键特征 |
|------|--------|----------|----------|
| 电子病历 | EMR | 病历文档、诊断、病案首页 | XH主键，EMRXH关联病人 |
| 住院医生站 | INP | 医嘱、申请单、病人信息 | CISXH主键（病人），XH主键（医嘱） |
| 门诊医生站 | OUTP | 处方(ORDER)、申请单、病历 | XH主键，GHXH/PATID关联病人 |
| 公共字典 | PUB | 科室、药品、诊断等基础字典 | 多种编码主键 |

### 关键字段命名规范（必读）

```
【病人标识】
- CISXH: 住院病人唯一序号（CIS系统内部主键）DECIMAL(9,0)
- EMRXH: 电子病历病人序号 DECIMAL(9,0) 
- SYXH: HIS系统首页序号 DECIMAL(14,0)
- PATID: 病人唯一标识（跨系统）DECIMAL(9,0)
- BLH: 病历号/住院号 VARCHAR(24)
- MZH: 门诊号 VARCHAR(20)
- GHXH: 挂号序号 VARCHAR(12) - 门诊就诊标识

【序号主键】
- XH: 通用序号主键 DECIMAL(12,0) 或 VARCHAR(12)
- YZXH: 医嘱序号 - 关联医嘱表
- SQDXH/SQXH: 申请单序号 - 关联申请单表
- CFXH: 处方序号 - 关联处方表
- BLXH: 病历序号

【代码字段】（后缀DM）
- KSDM: 科室代码 VARCHAR(12)
- BQDM: 病区代码 VARCHAR(12)
- CWDM: 床位代码 VARCHAR(12)
- YSDM: 医生/职工代码 VARCHAR(16)
- YPDM: 药品代码 VARCHAR(12)
- ZDDM: 诊断代码 VARCHAR(32-64) - ICD-10编码
- PCDM: 频次代码 VARCHAR(2)
- YFDM: 用法代码 VARCHAR(2)

【名称字段】（后缀MC）
- KSMC: 科室名称 VARCHAR(32-64)
- HZXM: 患者姓名 NVARCHAR(64)

【日期时间】
- RQ后缀: HIS日期 VARCHAR(16) 格式YYYYMMDDHHMMSS
- SJ后缀: HIS时间 VARCHAR(16)
- DATETIME类型: 标准SQL日期时间
- DATE类型: 标准SQL日期

【状态标志】（后缀BZ/ZT/LB）
- BRZT: 病人状态 INT (1在院/2出院/3转科)
- YZZT: 医嘱状态 INT (0未审/1审核/2执行/3停止/4作废)
- YZLB: 医嘱类别 INT (0药品/1诊疗/7检验/8检查)
- ZDLB: 诊断类别 INT (0门诊/1入院/2出院)
- SQDZT: 申请单状态 INT (1新增/2审核/4执行)
- JLZT: 记录状态 INT (0有效/1无效) - 重要过滤条件！

【操作员】
- CZYH: 操作员号 VARCHAR(16)
- CZYM/CZYMC: 操作员名 VARCHAR(64)
- LRCZYH: 录入操作员号
- SHCZYH: 审核操作员号
```

### 常用过滤条件模板

```sql
-- 有效记录过滤（必须）
WHERE JLZT = 0

-- 病人状态过滤
WHERE BRZT = 1  -- 在院病人
WHERE BRZT = 2  -- 出院病人

-- 医嘱有效过滤
WHERE YZZT IN (1, 2)  -- 已审核或已执行
WHERE YZZT >= 1       -- 已审核以上

-- 日期范围（HIS格式）
WHERE CJRQ >= '20260601' AND CJRQ < '20260632'
WHERE CONVERT(DATE, LRRQ) BETWEEN '2026-06-01' AND '2026-06-30'

-- 科室过滤
WHERE KSDM = '001'    -- 指定科室
WHERE BQDM = '001001' -- 指定病区
```

### 表关联核心路径

```
住院病人查询链:
INP_BRSYK.CISXH (病人主表)
    ├── INP_CQYZK.CISXH (长期医嘱)
    ├── INP_LSYZK.CISXH (临时医嘱)
    ├── INP_BRSYJBXXK.CISXH (基本信息扩展)
    └── EMR_CPOE_BRZDK.EMRXH (诊断，EMRXH≈CISXH)

医嘱明细链:
INP_CQYZK.XH (医嘱主表)
    └── INP_CQYZYPK.YZXH (药品明细)

门诊处方链:
OUTP_ORDER.XH (处方/医嘱主表)
    └── OUTP_ORDERITEM.CFXH (处方明细，CFXH=XH)

申请单链:
OUTP_BRSQDK.XH (申请单主表)
    └── OUTP_BRSQDMXK.SQXH (申请明细)
```

---

## 目录

1. [电子病历系统（EMR）](#1-电子病历系统emr)
2. [住院医生站（INP）](#2-住院医生站inp)
3. [门诊医生站（OUTP）](#3-门诊医生站outp)
4. [病历接口（CISDB_DATA）](#4-病历接口cisdb_data)
5. [表间关联关系](#5-表间关联关系)
6. [值域说明汇总](#6-值域说明汇总)
7. [常用SQL模板](#7-常用sql模板)

---

## 1. 电子病历系统（EMR）

电子病历系统是医院临床信息系统的核心，管理病历文档、诊断信息、病案首页等。

### 核心表列表（主要前缀EMR_CPOE）

| 表名 | 中文名 | 主键 | 关键字段 | 用途 |
|------|--------|------|----------|------|
| EMR_CPOE_BAK | 病案库 | XH | EMRXH | 病案创建/修改记录 |
| EMR_CPOE_BLJLK | 病历记录库 | XH | EMRXH, JKDM, MBKID | 病历文书记录（入院/出院/手术记录等） |
| EMR_CPOE_BLK | 病历库 | BLXH | EMRXH | 病历归档/封存状态 |
| EMR_CPOE_BRZDK | 病人诊断库 | XH | EMRXH, ZDLB, ZDDM | 诊断信息（门诊/入院/出院诊断） |
| EMR_CPOE_BA_SYK | 病案首页信息库 | XH | BAXH, EMRXH | 病案首页核心信息 |
| EMR_CPOE_BA_ZDK | 病案首页诊断库 | XH | BAXH, ZDDM | 病案首页诊断 |
| EMR_CPOE_BA_SSK | 病案手术库 | XH | BAXH, SSDM | 病案首页手术信息 |
| EMR_CPOE_BLBCJLK | 病程记录库 | XH | EMRXH | 病程记录 |
| EMR_CPOE_HZSQDJLK | 会诊申请记录 | XH | EMRXH | 会诊申请单 |

### EMR_CPOE_BRZDK - 病人诊断库（核心）

**表用途**：存储病人全流程诊断信息，包括门诊诊断、入院诊断、出院诊断、修正诊断等。

**主键**：XH (DECIMAL(12,0))

**索引**：IDX_EMR_CPOE_BRZDK_EMRXH (EMRXH)

**关键字段**：
| 字段名称 | 中文名称 | 数据类型 | 说明 |
|---------|---------|---------|------|
| XH | 序号 | DECIMAL(12,0) | 主键 |
| EMRXH | 首页序号 | DECIMAL(9,0) | **关联病人**，≈CISXH |
| ZDLB | 诊断类别 | INT | **0门诊/1入院/2出院/5修正/6最终** |
| ZDLX | 诊断类型 | INT | **0主要/1第一辅诊/2第二辅诊** |
| ZDDM | 诊断代码 | VARCHAR(64) | **ICD-10编码** |
| ZDMC | 诊断名称 | NVARCHAR(MAX) | 诊断名称描述 |
| ZDRQ | 诊断日期 | CHAR(19) | YYYY-MM-DD HH:MM:SS |
| ZDYSDM | 诊断医生代码 | VARCHAR(12) | 诊断医生 |
| QZBZ | 确诊标志 | INT | 0否/1是 |
| BQDM | 病区代码 | VARCHAR(12) | 诊断病区 |
| KSDM | 科室代码 | VARCHAR(12) | 诊断科室 |

**常用查询**：
```sql
-- 查询病人出院诊断（主要诊断）
SELECT ZDDM, ZDMC, ZDRQ 
FROM EMR_CPOE_BRZDK (NOLOCK)
WHERE EMRXH = @emrxh AND ZDLB = 2 AND ZDLX = 0

-- 科室诊断统计（按ICD-10）
SELECT ZDDM, ZDMC, COUNT(*) AS 病人数
FROM EMR_CPOE_BRZDK d (NOLOCK)
JOIN INP_BRSYK b ON d.EMRXH = b.CISXH
WHERE b.KSDM = @ksdm AND d.ZDLB = 2
GROUP BY ZDDM, ZDMC
```

### EMR_CPOE_BLJLK - 病历记录库（核心）

**表用途**：存储各类病历文书记录，包括入院记录、出院记录、手术记录、病程记录等。

**主键**：XH

**索引**：IDX_EMR_CPOE_BLJLK_EMRXH (CLUSTERED ON EMRXH)

**关键字段**：
| 字段名称 | 中文名称 | 数据类型 | 说明 |
|---------|---------|---------|------|
| XH | 序号 | DECIMAL(12,0) | 主键 |
| EMRXH | EMR首页序号 | DECIMAL(12,0) | **关联病人** |
| KSDM | 科室代码 | VARCHAR(12) | 创建科室 |
| BQDM | 病区代码 | VARCHAR(12) | 创建病区 |
| JKDM | 监控代码 | VARCHAR(32) | **病历分类**（入院记录/出院记录等） |
| MBKID | 模板ID | VARCHAR(32) | 病历模板 |
| MBKMC | 模板名称 | VARCHAR(256) | 模板名称 |
| BLRQ | 病历日期 | VARCHAR(16) | YYYYMMDDHHMMSS |
| STATE | 病历状态 | INT | **4600未提交/4601提交未审/4602主治审核/4603主任审核** |
| DYZT | 打印状态 | INT | 3600未打印/3601已打印 |
| CJCZY | 创建操作员 | VARCHAR(12) | 创建人 |
| CJSJ | 创建时间 | VARCHAR(16) | 创建时间 |

---

## 2. 住院医生站（INP）

住院医生站管理住院病人的医嘱、申请单、临床路径等，是最常用的查询模块。

### 核心表列表

| 表名 | 中文名 | 主键 | 索引 | 用途 |
|------|--------|------|------|------|
| INP_BRSYK | **病人首页库** | CISXH | 7个索引 | **住院病人主表**，核心查询入口 |
| INP_CQYZK | **长期医嘱库** | XH | CISXH+PXXH(聚簇), KSRQ | 长期医嘱主表 |
| INP_LSYZK | **临时医嘱库** | XH | CISXH+PXXH(聚簇), KSRQ | 临时医嘱主表 |
| INP_CQYZYPK | 长期医嘱药品库 | XH | YZXH | 药品医嘱明细 |
| INP_LSYZYPK | 临时医嘱药品库 | XH | YZXH | 药品医嘱明细 |
| INP_BRSYJBXXK | 病人基本信息库 | CISXH | - | 病人扩展信息 |
| INP_BRSLZBK | 病人生理指标库 | CISXH+LRRQ | - | 传染病筛查结果 |
| INP_JY_SQDK | 检验申请单库 | XH | - | 检验申请主表 |
| INP_JY_SQDMXK | 检验申请明细库 | XH | SQDXH | 检验项目明细 |
| INP_JC_SQDK | 检查申请单库 | XH | - | 检查申请主表 |
| INP_SX_SQDK | 输血申请单库 | XH | - | 输血申请 |

### INP_BRSYK - 病人首页库（最重要）

**表用途**：住院病人主表，包含病人基本信息、床位、医生、入院出院信息等，是住院查询的核心入口。

**主键**：CISXH (DECIMAL(9,0)) - **病人唯一序号**

**重要索引**：
- PK_INP_BRSYK (CLUSTERED UNIQUE ON CISXH)
- IDX_INP_BRSYK_BQDMBRZT (BQDM, BRZT) - **病区+病人状态查询**
- IDX_INP_BRSYK_SYXHYEXH (SYXH, YEXH) - HIS关联

**字段数**：130+

**核心字段分类**：

```
【病人标识】
CISXH: 主键，CIS系统病人唯一序号
BLH: 病历号/住院号 VARCHAR(24)
PATID: 跨系统病人唯一标识 DECIMAL(9,0)
SYXH: HIS系统首页序号 DECIMAL(14,0)

【基本信息】
HZXM: 患者姓名 NVARCHAR(64)
SEX: 性别 VARCHAR(4) (1男/2女)
BIRTH: 出生日期 DATETIME
SFZH: 身份证号 VARCHAR(20)
CARDNO: 就诊卡号 VARCHAR(32)

【位置信息】
CWDM: 床位代码 VARCHAR(12)
KSDM: 科室代码 VARCHAR(12)
KSMC: 科室名称 VARCHAR(32)
BQDM: 病区代码 VARCHAR(12)
BQMC: 病区名称 VARCHAR(32)

【医生信息】
YSDM: 医生代码 VARCHAR(12)
YSXM: 医生姓名 VARCHAR(32)
ZZYSDM: 主治医师代码
ZRYSDM: 主任医师代码

【时间信息】
RYRQ: 入院日期 DATETIME
RQRQ: 入区日期 DATETIME
CQRQ: 出区日期 DATETIME
CYRQ: 出院日期 DATETIME

【状态信息】
BRZT: **病人状态 INT (1在院/2出院/3转科)**
RYQK: 入院情况 INT (1危/2急/3一般)
RYTJ: 入院途径 INT (1门诊/2急诊/3转院)

【诊断】
ZDDM: 诊断代码 VARCHAR(256)
ZDMC: 诊断名称 VARCHAR(256)
```

**常用查询模板**：
```sql
-- 查询在院病人（按病区）
SELECT CISXH, BLH, HZXM, CWDM, YSXM, RYRQ
FROM INP_BRSYK (NOLOCK)
WHERE BRZT = 1 AND BQDM = @bqdm
ORDER BY CWDM

-- 查询出院病人（按日期范围）
SELECT CISXH, BLH, HZXM, KSMC, 
       CYRQ, DATEDIFF(DAY, RYRQ, CYRQ) AS ZYTS
FROM INP_BRSYK (NOLOCK)
WHERE BRZT = 2 
AND CYRQ >= @start_date AND CYRQ < @end_date
ORDER BY CYRQ DESC

-- 科室住院统计
SELECT KSMC, 
       COUNT(CASE WHEN BRZT=1 THEN 1 END) AS 在院人数,
       COUNT(CASE WHEN BRZT=2 THEN 1 END) AS 出院人数
FROM INP_BRSYK (NOLOCK)
WHERE KSDM = @ksdm
GROUP BY KSMC
```

### INP_CQYZK - 长期医嘱库（核心）

**表用途**：长期医嘱主表，存储长期有效的医嘱信息，是医嘱查询的主要表。

**主键**：XH (DECIMAL(12,0))

**重要索引**：
- IDX_INP_CQYZK_CISXHPXXH (CLUSTERED ON CISXH, PXXH) - **病人医嘱查询**
- IDX_INP_CQYZK_KSRQ (KSRQ) - **日期范围查询**
- PK_INP_CQYZK (NONCLUSTERED UNIQUE ON XH)

**字段数**：105

**核心字段**：
| 字段 | 中文名 | 类型 | 说明 |
|------|--------|------|------|
| XH | 医嘱序号 | DECIMAL(12,0) | **主键** |
| CISXH | CIS序号 | DECIMAL(9,0) | **关联病人INP_BRSYK.CISXH** |
| KSDM | 科室代码 | VARCHAR(12) | 开嘱科室 |
| BQDM | 病区代码 | VARCHAR(12) | 开嘱病区 |
| CWDM | 床位代码 | VARCHAR(12) | 床位 |
| HZXM | 患者姓名 | NVARCHAR(64) | 病人姓名 |
| KSRQ | 开始日期 | DATETIME | **医嘱开始时间** |
| YZLB | 医嘱类别 | INT | **0药品/1诊疗/7检验/8检查** |
| YZNR | 医嘱内容 | NVARCHAR(MAX) | 医嘱完整内容 |
| YZMC | 医嘱名称 | VARCHAR(256) | 医嘱简称 |
| YZGG | 医嘱规格 | VARCHAR(256) | 规格 |
| YFDM | 用法代码 | VARCHAR(2) | 用法编码 |
| YFMC | 用法名称 | VARCHAR(64) | 用法描述 |
| PCDM | 频次代码 | VARCHAR(2) | 频次编码 |
| PCMC | 频次名称 | VARCHAR(32) | 频次描述 |
| ZTNR | 嘱托内容 | VARCHAR(256) | 医嘱嘱托 |
| YZZT | 医嘱状态 | INT | **0未审/1审核/2执行/3停止/4作废** |
| ZBZ | 组标志 | INT | **0普通/1组开始/2组中间/3组结束** |
| PXXH | 排序序号 | DECIMAL(12,0) | 显示顺序 |
| LRRQ | 录入日期 | DATETIME | 录入时间 |
| LRCZYH | 录入操作员号 | VARCHAR(12) | 开嘱医生 |
| SHRQ | 审核日期 | DATETIME | 审核时间 |
| SHCZYH | 审核操作员号 | VARCHAR(12) | 审核医生 |
| TZRQ | 停止日期 | DATETIME | 停止时间 |
| TZCZYH | 停止操作员号 | VARCHAR(12) | 停止医生 |

**常用查询**：
```sql
-- 查询病人有效长期医嘱
SELECT XH, YZLB, YZMC, YZNR, YFMC, PCMC, KSRQ, YZZT,
       CASE YZZT WHEN 0 THEN '未审核' WHEN 1 THEN '已审核' 
            WHEN 2 THEN '已执行' WHEN 3 THEN '已停止' END AS 状态
FROM INP_CQYZK (NOLOCK)
WHERE CISXH = @cisxh AND YZZT IN (1, 2)
ORDER BY PXXH

-- 科室医嘱统计（按类别）
SELECT CASE YZLB WHEN 0 THEN '药品' WHEN 1 THEN '诊疗' 
            WHEN 7 THEN '检验' WHEN 8 THEN '检查' END AS 类别,
       COUNT(*) AS 医嘱数, COUNT(DISTINCT CISXH) AS 病人数
FROM INP_CQYZK (NOLOCK)
WHERE KSDM = @ksdm AND CONVERT(DATE, LRRQ) = @date AND YZZT >= 1
GROUP BY YZLB

-- 查询医嘱组（ZBZ处理）
SELECT XH, YZMC, ZBZ, 
       CASE ZBZ WHEN 1 THEN '┌' WHEN 2 THEN '│' WHEN 3 THEN '└' ELSE '' END 
       + YZMC AS 显示医嘱
FROM INP_CQYZK (NOLOCK)
WHERE CISXH = @cisxh AND YZZT >= 1
ORDER BY PXXH
```

### INP_LSYZK - 临时医嘱库

**表用途**：临时医嘱主表，存储一次性执行的医嘱，结构与长期医嘱类似。

**主键**：XH

**索引**：IDX_INP_LSYZK_CISXHPXXH (CLUSTERED ON CISXH, PXXH)

**关键差异**：
- 临时医嘱执行后自动结束，无TZRQ（停止日期）
- ZXCS（执行次数）通常为1

---

## 3. 门诊医生站（OUTP）

门诊医生站管理门诊病人的处方、申请单、病历等。

### 核心表列表

| 表名 | 中文名 | 主键 | 索引 | 用途 |
|------|--------|------|------|------|
| OUTP_ORDER | **门诊医嘱/处方主表** | XH | GHXH, PATID, CFLX, YZZT, LRRQ | **门诊处方主表**（替代OUTP_CFK） |
| OUTP_ORDERITEM | **门诊处方明细表** | XH | CFXH, CD_IDM, JLZT | 处方药品明细 |
| OUTP_BRSQDK | 病人申请单库 | XH | GHXH, PATID, SQDLB, CJRQ | 检验/检查/治疗申请单 |
| OUTP_BRSQDMXK | 申请单明细库 | XH | SQXH | 申请项目明细 |
| OUTP_BRGMJLK | 病人过敏记录库 | XH | GHXH, PATID | 药物过敏信息 |
| OUTP_BRSMTZMX | 病人生命体征明细 | XH | PATID | 血压/血糖/体温等 |
| OUTP_BLMASTER | 门诊病历主表 | XH | GHXH, PATID | 门诊病历 |
| OUTP_BLDETAIL | 门诊病历明细表 | BLXH | - | 病历节点内容 |

### OUTP_ORDER - 门诊医嘱/处方主表（核心）

**表用途**：门诊处方/医嘱主表，管理门诊药品处方信息。

**主键**：XH (DECIMAL(12,0))

**重要索引**：
- PK_OUTP_ORDER (CLUSTERED UNIQUE ON XH)
- IDX_OUTP_ORDER_GHXH (GHXH) - **挂号查询**
- IDX_OUTP_ORDER_PATID (PATID) - **病人查询**
- IDX_OUTP_ORDER_CFLX (CFLX) - **处方类型**
- IDX_OUTP_ORDER_YZZT (YZZT) - **医嘱状态**
- IDX_OUTP_ORDER_LRRQ (LRRQ) - **日期查询**

**核心字段**：
| 字段 | 中文名 | 类型 | 说明 |
|------|--------|------|------|
| XH | 序号 | DECIMAL(12,0) | **主键** |
| GHXH | 挂号序号 | VARCHAR(12) | **关联挂号** |
| PATID | 病人标识 | DECIMAL(9,0) | **病人唯一标识** |
| HZXM | 患者姓名 | NVARCHAR(64) | 病人姓名 |
| KSDM | 科室代码 | VARCHAR(12) | 开方科室 |
| KSMC | 科室名称 | VARCHAR(32) | 科室名 |
| YSDM | 医生代码 | VARCHAR(12) | 开方医生 |
| YSMC | 医生姓名 | VARCHAR(32) | 医生名 |
| CFLX | 处方类型 | INT | **1西药/2中成药/3草药** |
| YZZT | 医嘱状态 | INT | 0未审/1审核/2收费/3发药 |
| LRRQ | 录入日期 | DATETIME | 开方时间 |
| JLZT | 记录状态 | INT | **0有效/1无效** |

**关联**：
- XH → OUTP_ORDERITEM.CFXH（处方明细）

**常用查询**：
```sql
-- 查询门诊处方（按挂号）
SELECT XH, CFLX, KSMC, YSMC, LRRQ
FROM OUTP_ORDER (NOLOCK)
WHERE GHXH = @ghxh AND JLZT = 0

-- 科室处方统计（按日期）
SELECT CASE CFLX WHEN 1 THEN '西药' WHEN 2 THEN '中成药' WHEN 3 THEN '草药' END,
       COUNT(*) AS 处方数, COUNT(DISTINCT PATID) AS 病人数
FROM OUTP_ORDER (NOLOCK)
WHERE KSDM = @ksdm AND CONVERT(DATE, LRRQ) = @date AND JLZT = 0
GROUP BY CFLX
```

### OUTP_ORDERITEM - 门诊处方明细表

**表用途**：处方药品明细，存储处方中的每个药品信息。

**主键**：XH

**索引**：IDX_OUTP_ORDERITEM_CFXH (CFXH)

**核心字段**：
| 字段 | 中文名 | 类型 | 说明 |
|------|--------|------|------|
| XH | 序号 | DECIMAL(12,0) | 主键 |
| CFXH | 处方序号 | DECIMAL(12,0) | **关联OUTP_ORDER.XH** |
| CD_IDM | 产地IDM | VARCHAR(9) | 药品产地 |
| YPDM | 药品代码 | VARCHAR(12) | 药品编码 |
| YPMC | 药品名称 | VARCHAR(64) | 药品名 |
| YPGG | 药品规格 | VARCHAR(32) | 规格 |
| YPJL | 药品剂量 | DECIMAL(14,3) | 剂量 |
| JLDW | 剂量单位 | VARCHAR(16) | 单位 |
| YFDM | 用法代码 | VARCHAR(2) | 用法 |
| YFMC | 用法名称 | VARCHAR(16) | 用法名 |
| PCDM | 频次代码 | VARCHAR(2) | 频次 |
| PCMC | 频次名称 | VARCHAR(32) | 频次名 |
| YPTS | 药品天数 | INT | 用药天数 |
| YPSL | 药品数量 | DECIMAL(10,2) | 数量 |
| YPDJ | 药品单价 | DECIMAL(10,2) | 单价 |
| YPJE | 药品金额 | DECIMAL(14,2) | 金额 |
| KFDM | 药房代码 | VARCHAR(12) | 发药药房 |
| JLZT | 记录状态 | INT | **0有效/1无效** |

### OUTP_BRSQDK - 病人申请单库

**表用途**：门诊检验/检查/治疗申请单主表。

**主键**：XH

**索引**：IDX_OUTP_BRSQDK_GHXH, IDX_OUTP_BRSQDK_PATID, IDX_OUTP_BRSQDK_SQDLB

**核心字段**：
| 字段 | 中文名 | 类型 | 说明 |
|------|--------|------|------|
| XH | 申请序号 | VARCHAR(12) | 主键 |
| SQDLB | 申请单类别 | INT | **1检验/2检查/5治疗** |
| GHXH | 挂号序号 | VARCHAR(12) | 挂号 |
| PATID | 病人标识 | DECIMAL(9,0) | 病人 |
| KSDM | 科室代码 | VARCHAR(12) | 申请科室 |
| ZXKSDM | 执行科室代码 | VARCHAR(12) | 执行科室 |
| MBDM | 模板代码 | VARCHAR(32) | 申请模板 |
| MBMC | 模板名称 | VARCHAR(256) | 模板名 |
| SQDZT | 申请单状态 | INT | **1新增/2审核/4执行/7完成** |
| SFZT | 收费状态 | INT | 1未收/2部分/3全收 |
| CJRQ | 创建日期 | VARCHAR(16) | 申请时间 |
| JJBZ | 加急标志 | INT | 0普通/1加急 |
| JLZT | 记录状态 | INT | **0有效** |

---

## 4. 病历接口（CISDB_DATA）

病历接口数据库用于数据交换和互联互通，存储标准化病历数据结构。

### 核心表

| 表名 | 中文名 | 主键 | 用途 |
|------|--------|------|------|
| EMR_BLK | 病历库 | BLXH | 病历接口主表 |
| EMR_BLSJ_I | 病历数据(整型) | SYXH+... | 整型数据元素 |
| EMR_BLSJ_F | 病历数据(浮点型) | SYXH+... | 浮点数据元素 |
| EMR_BLSJ_S | 病历数据(字符型) | SYXH+... | 字符数据元素 |
| EMR_BLWJJGNRK | 病历文件结构内容库 | SYXH+... | 互联互通文本内容 |
| DC_EMPI | 病人主索引 | MPI | 跨系统病人识别 |

---

## 5. 表间关联关系

### 核心业务关联路径图

```
【住院病人查询链】
INP_BRSYK (病人主表)
    │
    ├─→ INP_CQYZK.CISXH ─→ INP_CQYZYPK.YZXH (长期医嘱+药品)
    │
    ├─→ INP_LSYZK.CISXH ─→ INP_LSYZYPK.YZXH (临时医嘱+药品)
    │
    ├─→ INP_BRSYJBXXK.CISXH (病人扩展信息)
    │
    ├─→ INP_BRSLZBK.CISXH (生理指标/传染病筛查)
    │
    ├─→ INP_JY_SQDK.CISXH ─→ INP_JY_SQDMXK.SQDXH (检验申请)
    │
    ├─→ INP_JC_SQDK.CISXH ─→ INP_JC_SQDMXK.SQDXH (检查申请)
    │
    └─→ EMR_CPOE_BRZDK.EMRXH (诊断，EMRXH≈CISXH)

【门诊病人查询链】
OUTP_ORDER (处方主表)
    │
    ├─→ OUTP_ORDERITEM.CFXH (处方药品明细)
    │
    └─→ OUTP_BRSQDK.GHXH/PATID ─→ OUTP_BRSQDMXK.SQXH (申请单)

【病案首页查询链】
EMR_CPOE_BAK (病案主表)
    │
    ├─→ EMR_CPOE_BA_SYK.BAXH (病案首页信息)
    │
    ├─→ EMR_CPOE_BA_ZDK.BAXH (病案诊断)
    │
    └─→ EMR_CPOE_BA_SSK.BAXH (病案手术)
```

### 常用JOIN模板

```sql
-- 病人+医嘱关联
SELECT b.CISXH, b.BLH, b.HZXM, b.KSMC,
       y.XH, y.YZLB, y.YZMC, y.KSRQ, y.YZZT
FROM INP_BRSYK b (NOLOCK)
INNER JOIN INP_CQYZK y (NOLOCK) ON b.CISXH = y.CISXH
WHERE b.BRZT = 1 AND y.YZZT >= 1

-- 病人+诊断关联
SELECT b.CISXH, b.BLH, b.HZXM,
       d.ZDDM, d.ZDMC, d.ZDLB, d.ZDRQ
FROM INP_BRSYK b (NOLOCK)
INNER JOIN EMR_CPOE_BRZDK d (NOLOCK) ON b.CISXH = d.EMRXH
WHERE d.ZDLB = 2  -- 出院诊断

-- 门诊处方+明细关联
SELECT o.XH, o.CFLX, o.KSMC, o.LRRQ,
       i.YPDM, i.YPMC, i.YPSL, i.YPJE
FROM OUTP_ORDER o (NOLOCK)
INNER JOIN OUTP_ORDERITEM i (NOLOCK) ON o.XH = i.CFXH
WHERE o.KSDM = @ksdm AND o.JLZT = 0

-- 申请单+明细关联
SELECT s.XH, s.SQDLB, s.MBMC, s.CJRQ,
       m.XMDM, m.XMMC, m.XMDJ
FROM OUTP_BRSQDK s (NOLOCK)
INNER JOIN OUTP_BRSQDMXK m (NOLOCK) ON s.XH = m.SQXH
WHERE s.SQDLB = 1 AND s.JLZT = 0
```

---

## 6. 值域说明汇总

### 6.1 病人状态 (BRZT)

| 编码 | 含义 | 使用场景 |
|------|------|----------|
| 1 | 在院 | 查询当前住院病人 |
| 2 | 出院 | 查询历史住院病人 |
| 3 | 转科 | 病人转科状态 |

### 6.2 医嘱状态 (YZZT)

| 编码 | 含义 | 适用表 | 查询建议 |
|------|------|--------|----------|
| 0 | 未审核 | INP_CQYZK, INP_LSYZK | 须过滤，无效医嘱 |
| 1 | 已审核 | 同上 | **有效医嘱起点** |
| 2 | 已执行 | 同上 | 正在/已执行医嘱 |
| 3 | 已停止 | INP_CQYZK | 长期医嘱已停止 |
| 4 | 已作废 | 同上 | 作废医嘱，应过滤 |

**查询建议**：`WHERE YZZT >= 1` 或 `WHERE YZZT IN (1, 2, 3)`

### 6.3 医嘱类别 (YZLB)

| 编码 | 含义 | 说明 |
|------|------|------|
| 0 | 药品医嘱 | 最常见，关联药品明细表 |
| 1 | 诊疗项目医嘱 | 治疗类项目 |
| 2 | 手术医嘱 | 手术申请 |
| 3 | 膳食医嘱 | 饮食医嘱 |
| 4 | 输血医嘱 | 输血申请 |
| 5 | 护理医嘱 | 护理级别等 |
| 7 | 检验医嘱 | 检验申请 |
| 8 | 检查医嘱 | 检查申请 |
| 9 | 草药医嘱 | 中草药处方 |

### 6.4 诊断类别 (ZDLB)

| 编码 | 含义 | 使用场景 |
|------|------|----------|
| 0 | 门诊诊断 | 门诊就诊诊断 |
| 1 | 入院诊断 | 住院入院时诊断 |
| 2 | **出院诊断** | **病案首页诊断，最常用** |
| 5 | 修正诊断 | 诊断修正记录 |
| 6 | 最终诊断 | 最终确认诊断 |
| 7 | 初步诊断 | 初步诊断记录 |
| 9 | 术前诊断 | 手术前诊断 |
| 10 | 术后诊断 | 手术后诊断 |

### 6.5 申请单类别 (SQDLB)

| 编码 | 含义 | 执行系统 |
|------|------|----------|
| 1 | 检验申请单 | LIS系统执行 |
| 2 | 检查申请单 | PACS/RIS执行 |
| 5 | 治疗申请单 | 治疗系统执行 |

### 6.6 申请单状态 (SQDZT)

| 编码 | 含义 | 说明 |
|------|------|------|
| 1 | 新增 | 刚创建 |
| 2 | 医嘱已审核 | 医生审核通过 |
| 3 | 医生作废 | 作废 |
| 4 | 医嘱已执行 | 开始执行 |
| 7 | LIS全部执行 | 检验完成 |
| 8 | LIS全部作废 | 检验作废 |
| 9 | LIS部分执行 | 部分完成 |

### 6.7 处方类型 (CFLX)

| 编码 | 含义 | 发药药房 |
|------|------|----------|
| 1 | 西药处方 | 西药房 |
| 2 | 中成药处方 | 中成药房 |
| 3 | 草药处方 | 草药房 |

### 6.8 入院情况 (RYQK)

| 编码 | 含义 |
|------|------|
| 1 | 危重 |
| 2 | 急症 |
| 3 | 一般 |

### 6.9 入院途径 (RYTJ)

| 编码 | 含义 |
|------|------|
| 1 | 门诊入院 |
| 2 | 急诊入院 |
| 3 | 转院入院 |

### 6.10 病历状态 (STATE)

| 编码 | 含义 | 适用表 |
|------|------|--------|
| 4600 | 未提交 | EMR_CPOE_BLJLK |
| 4601 | 医师提交未审核 | 同上 |
| 4602 | 主治审核 | 同上 |
| 4603 | 主任审核 | 同上 |
| 4604 | 已删除 | 同上 |

---

## 7. 常用SQL模板

### 7.1 病人查询

```sql
-- 在院病人列表（按科室/病区）
SELECT CISXH, BLH, HZXM, CWDM, SEX, 
       CONVERT(VARCHAR(10), BIRTH, 23) AS BIRTH_DATE,
       KSMC, YSXM, CONVERT(VARCHAR(10), RYRQ, 23) AS RY_DATE
FROM INP_BRSYK (NOLOCK)
WHERE BRZT = 1 AND KSDM = @ksdm
ORDER BY CWDM

-- 出院病人列表（日期范围）
SELECT CISXH, BLH, HZXM, KSMC, 
       CONVERT(VARCHAR(10), RYRQ, 23) AS RY_DATE,
       CONVERT(VARCHAR(10), CYRQ, 23) AS CY_DATE,
       DATEDIFF(DAY, RYRQ, CYRQ) AS ZY_DAYS
FROM INP_BRSYK (NOLOCK)
WHERE BRZT = 2 
AND CYRQ >= @start_date AND CYRQ < @end_date
ORDER BY CYRQ DESC

-- 病人基本信息（单病人）
SELECT CISXH, BLH, HZXM, SEX, BIRTH, SFZH, CARDNO,
       KSDM, KSMC, BQDM, BQMC, CWDM, YSDM, YSXM,
       BRZT, RYRQ, CYRQ, ZDDM, ZDMC
FROM INP_BRSYK (NOLOCK)
WHERE CISXH = @cisxh
```

### 7.2 医嘱查询

```sql
-- 病人有效长期医嘱
SELECT XH, YZLB, YZMC, YZNR, YFMC, PCMC, ZTNR,
       CONVERT(VARCHAR(10), KSRQ, 23) AS START_DATE,
       CASE YZZT 
           WHEN 0 THEN '未审核' WHEN 1 THEN '已审核' 
           WHEN 2 THEN '已执行' WHEN 3 THEN '已停止' END AS STATUS_DESC,
       CASE ZBZ WHEN 1 THEN '┌' WHEN 2 THEN '│' WHEN 3 THEN '└' ELSE '' END AS GROUP_MARK
FROM INP_CQYZK (NOLOCK)
WHERE CISXH = @cisxh AND YZZT >= 1
ORDER BY PXXH

-- 科室医嘱统计（按类别）
SELECT 
    CASE YZLB WHEN 0 THEN '药品' WHEN 1 THEN '诊疗' 
         WHEN 7 THEN '检验' WHEN 8 THEN '检查' ELSE '其他' END AS YZ_TYPE,
    COUNT(*) AS YZ_COUNT,
    COUNT(DISTINCT CISXH) AS PAT_COUNT
FROM INP_CQYZK (NOLOCK)
WHERE KSDM = @ksdm
AND CONVERT(DATE, LRRQ) = @date
AND YZZT >= 1
GROUP BY YZLB

-- 医嘱+药品明细关联
SELECT y.XH, y.YZMC, y.YFMC, y.PCMC,
       yp.YPDM, yp.YPMC, yp.YPGG, yp.YPJL, yp.JLDW
FROM INP_CQYZK y (NOLOCK)
INNER JOIN INP_CQYZYPK yp (NOLOCK) ON y.XH = yp.YZXH
WHERE y.CISXH = @cisxh AND y.YZZT >= 1 AND y.YZLB = 0
ORDER BY y.PXXH
```

### 7.3 诊断查询

```sql
-- 病人诊断列表
SELECT XH, ZDLB, ZDLX, ZDDM, ZDMC,
       CASE ZDLB WHEN 0 THEN '门诊诊断' WHEN 1 THEN '入院诊断' 
            WHEN 2 THEN '出院诊断' WHEN 5 THEN '修正诊断' END AS DIAG_TYPE,
       ZDRQ, ZDYSDM
FROM EMR_CPOE_BRZDK (NOLOCK)
WHERE EMRXH = @emrxh
ORDER BY ZDLB, ZDLX

-- 科室出院诊断统计（按ICD-10）
SELECT ZDDM, ZDMC, COUNT(DISTINCT EMRXH) AS PAT_COUNT
FROM EMR_CPOE_BRZDK d (NOLOCK)
INNER JOIN INP_BRSYK b (NOLOCK) ON d.EMRXH = b.CISXH
WHERE b.KSDM = @ksdm AND d.ZDLB = 2
AND b.CYRQ >= @start_date AND b.CYRQ < @end_date
GROUP BY ZDDM, ZDMC
ORDER BY PAT_COUNT DESC

-- 病人+诊断完整查询
SELECT b.CISXH, b.BLH, b.HZXM, b.KSMC, b.CYRQ,
       d.ZDDM, d.ZDMC, d.ZDLX
FROM INP_BRSYK b (NOLOCK)
INNER JOIN EMR_CPOE_BRZDK d (NOLOCK) ON b.CISXH = d.EMRXH
WHERE b.BRZT = 2 AND d.ZDLB = 2 AND d.ZDLX = 0  -- 出院主要诊断
AND b.CYRQ >= @start_date AND b.CYRQ < @end_date
```

### 7.4 申请单查询

```sql
-- 门诊检验申请单
SELECT XH, SQDLB, MBMC, HZXM, KSMC, ZXKSMC,
       CASE SQDZT WHEN 1 THEN '新增' WHEN 2 THEN '已审核' 
            WHEN 4 THEN '已执行' WHEN 7 THEN '完成' END AS STATUS,
       CJRQ
FROM OUTP_BRSQDK (NOLOCK)
WHERE SQDLB = 1 AND KSDM = @ksdm
AND CONVERT(DATE, CJRQ) = @date
AND JLZT = 0
ORDER BY CJRQ DESC

-- 申请单+明细
SELECT s.XH, s.MBMC, s.SQDZT,
       m.XMDM, m.XMMC, m.XMDJ, m.ZXSL
FROM OUTP_BRSQDK s (NOLOCK)
INNER JOIN OUTP_BRSQDMXK m (NOLOCK) ON s.XH = m.SQXH
WHERE s.GHXH = @ghxh AND s.SQDLB = 1
```

### 7.5 处方查询

```sql
-- 门诊处方查询
SELECT XH, CFLX, KSMC, YSMC,
       CASE CFLX WHEN 1 THEN '西药' WHEN 2 THEN '中成药' WHEN 3 THEN '草药' END AS CF_TYPE,
       CONVERT(VARCHAR(10), LRRQ, 23) AS CF_DATE
FROM OUTP_ORDER (NOLOCK)
WHERE GHXH = @ghxh AND JLZT = 0

-- 处方+药品明细
SELECT o.XH, o.CFLX, o.KSMC, o.YSMC, o.LRRQ,
       i.YPDM, i.YPMC, i.YPGG, i.YPJL, i.JLDW,
       i.YFMC, i.PCMC, i.YPTS, i.YPSL, i.YPJE
FROM OUTP_ORDER o (NOLOCK)
INNER JOIN OUTP_ORDERITEM i (NOLOCK) ON o.XH = i.CFXH
WHERE o.KSDM = @ksdm AND o.JLZT = 0 AND i.JLZT = 0
AND CONVERT(DATE, o.LRRQ) = @date
ORDER BY o.LRRQ, o.XH, i.XH
```

### 7.6 综合统计查询

```sql
-- 科室住院统计（日报）
SELECT KSMC,
       COUNT(CASE WHEN BRZT=1 THEN 1 END) AS INPATIENTS,
       COUNT(CASE WHEN BRZT=2 AND CONVERT(DATE,CYRQ)=@date THEN 1 END) AS DISCHARGED,
       AVG(DATEDIFF(DAY, RYRQ, CYRQ)) AS AVG_DAYS
FROM INP_BRSYK (NOLOCK)
WHERE KSDM = @ksdm
GROUP BY KSMC

-- 医生工作量统计
SELECT YSXM,
       COUNT(DISTINCT CISXH) AS PAT_COUNT,
       COUNT(CASE WHEN YZLB=0 THEN 1 END) AS DRUG_YZ,
       COUNT(CASE WHEN YZLB IN (7,8) THEN 1 END) AS TEST_YZ
FROM INP_CQYZK (NOLOCK)
WHERE KSDM = @ksdm AND CONVERT(DATE, LRRQ) BETWEEN @start AND @end
AND YZZT >= 1
GROUP BY YSXM
```

---

## 附录：数据类型速查

### SQL Server字段类型对照

| HIS类型标识 | SQL Server类型 | 说明 | 示例字段 |
|-------------|---------------|------|----------|
| DECIMAL(12,0) | 主键序号 | 12位整数主键 | XH |
| DECIMAL(9,0) | 病人序号 | 9位病人标识 | CISXH, PATID, EMRXH |
| VARCHAR(12) | 科室代码 | 科室编码 | KSDM, BQDM |
| VARCHAR(24) | 病历号 | 病历号字段 | BLH |
| NVARCHAR(64) | 名称字段 | 中文名称（支持Unicode） | HZXM, KSMC |
| NVARCHAR(MAX) | 大文本 | 内容描述 | YZNR, ZDMC |
| VARCHAR(MAX) | 大文本 | 文本内容 | 备注、内容 |
| DATETIME | 日期时间 | SQL标准日期时间 | RYRQ, LRRQ, KSRQ |
| VARCHAR(16) | HIS日期 | HIS格式日期 | CJRQ（YYYYMMDDHHMMSS） |
| CHAR(19) | 标准日期时间 | YYYY-MM-DD HH:MM:SS | ZDRQ |
| DATE | 日期 | SQL标准日期 | 部分日期字段 |
| INT | 状态编码 | 状态/类别/标志 | YZZT, BRZT, ZDLB |
| TIMESTAMP | 时间戳 | 自动更新 | TIMETEMP |

### 日期处理函数

```sql
-- HIS日期字符串转日期
CONVERT(DATE, '20260613080000')

-- 日期转字符串
CONVERT(VARCHAR(10), GETDATE(), 23)  -- YYYY-MM-DD
CONVERT(VARCHAR(16), GETDATE(), 20)  -- YYYY-MM-DD HH:MM:SS
CONVERT(VARCHAR(8), GETDATE(), 112)  -- YYYYMMDD

-- 日期范围查询（HIS格式）
WHERE CJRQ >= '20260601' AND CJRQ < '20260632'
WHERE CJRQ LIKE '202606%'

-- 日期范围查询（DATETIME类型）
WHERE CONVERT(DATE, LRRQ) = '2026-06-13'
WHERE LRRQ >= '2026-06-01 00:00:00' AND LRRQ < '2026-07-01 00:00:00'
WHERE LRRQ BETWEEN @start AND @end
```

---

**文档说明**：本数据字典专为AI理解SQL Server数据库查询优化设计，涵盖CIS系统核心业务模块（电子病历、住院医生站、门诊医生站），重点说明字段命名规范、关联路径、值域取值和常用查询模板，便于生成准确的T-SQL查询语句。