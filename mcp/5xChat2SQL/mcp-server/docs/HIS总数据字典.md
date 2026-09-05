# HIS数据库表关联与业务分析字典

聚焦核心业务表关联关系分析。

---

## 🔗 核心业务域分类

### 1️⃣ 门诊业务（MZ_ / GH_ / SF_）

#### 核心表
| 表名 | 用途 | 关键字段 | 关联表 |
|------|------|---------|--------|
| **GH_GHZDK** | 挂号帐单库（主表） | patid, ghrq, ksdm, ysdm, jlzt | SF_BRXXK, YY_KSBMK, YY_ZGBMK |
| **SF_BRXXK** | 门诊病人基本信息库 | patid, cardno, hzxm | GH_GHZDK, SF_BRJSK |
| **SF_BRJSK** | 门诊病人结算库 | patid, jsrq, zje | SF_BRXXK, SF_BRJSMXK |
| **SF_BRJSMXK** | 门诊结算明细库 | jsxh, fpxh | SF_BRJSK |

#### 关联关系
```
GH_GHZDK.patid → SF_BRXXK.patid （病人内码）
GH_GHZDK.ksdm → YY_KSBMK.ksdm （科室代码）
GH_GHZDK.ysdm → YY_ZGBMK.dm （医生代码）
```

#### 业务流程
```
挂号(GH_GHZDK) → 结算(SF_BRJSK) → 发票(SF_BRJSFPMXK)
```

---

### 2️⃣ 住院业务（ZY_ / BQ_）

#### 核心表
| 表名 | 用途 | 关键字段 | 关联表 |
|------|------|---------|--------|
| **ZY_BRXXK** | 住院病人基本信息 | patid, bah, hzxm | BQ_YS_SYJBK, ZY_BRSYK |
| **ZY_BRSYK** | 住院病人首页库 | syxh, patid, ryrq | ZY_BRXXK, BQ_YS_SYJBK |
| **BQ_YS_SYJBK** | 病案首页基本库 | syxh, ryrq, cyrq | ZY_BRXXK, YY_KSBMK |
| **ZY_BRJSK** | 住院病人结算库 | syxh, jsrq, zje | ZY_BRSYK |

#### 关联关系
```
ZY_BRSYK.patid → ZY_BRXXK.patid （病人内码）
ZY_BRSYK.syxh → BQ_YS_SYJBK.syxh （首页序号）
BQ_YS_SYJBK.ryks → YY_KSBMK.ksdm （入院科室）
BQ_YS_SYJBK.rybq → ZY_BQDMK.bqdm （入院病区）
```

#### 业务流程
```
入院登记(ZY_BRXXK) → 住院首页(BQ_YS_SYJBK) → 医嘱(BQ_LSYZK/BQ_CQYZK) → 出院结算(ZY_BRJSK)
```

---

### 3️⃣ 病区与医嘱（BQ_）

#### 核心表
| 表名 | 用途 | 关键字段 | 关联表 |
|------|------|---------|--------|
| **BQ_LSYZK** | 临时医嘱库 | syxh, yzxh, ysdm | BQ_YS_SYJBK, YF_YPYFK |
| **BQ_CQYZK** | 长期医嘱库 | syxh, yzxh, ysdm | BQ_YS_SYJBK, YF_YPYFK |
| **BQ_YZZXK** | 医嘱执行库 | yzxh, zxrq | BQ_LSYZK, BQ_CQYZK |
| **ZY_BQDMK** | 病区代码库 | bqdm, bqmc | YY_KSBMK |

#### 关联关系
```
BQ_LSYZK.syxh → BQ_YS_SYJBK.syxh （首页序号）
BQ_LSYZK.yzxh → BQ_YZZXK.yzxh （医嘱序号）
BQ_YZZXK.bqdm → ZY_BQDMK.bqdm （病区代码）
```

---

### 4️⃣ 药品管理（YF_ / YK_）

#### 核心表
| 表名 | 用途 | 关键字段 | 关联表 |
|------|------|---------|--------|
| **YF_YPYFK** | 莐房药品库 | ypxh, ypdm, ypmc | YK_YPJXK, YK_YPCDMLK |
| **YK_YPJXK** | 药库药品库 | ypdm, ypmc, ypgg | YF_YPYFK |
| **YK_YPCDMLK** | 药品产地目录库 | cdid, cdmc | YK_YPJXK |
| **YF_ZYFYMX** | 住院发药明细库 | yzxh, ypxh | BQ_LSYZK, YF_YPYFK |
| **ZY_YPYFK** | 住院药房药品库 | ypxh, ypdm | YK_YPJXK |

#### 关联关系
```
YF_YPYFK.ypdm → YK_YPJXK.ypdm （药品代码）
YK_YPJXK.cdid → YK_YPCDMLK.cdid （产地代码）
YF_ZYFYMX.yzxh → BQ_LSYZK.yzxh （医嘱序号）
```

---

### 5️⃣ 收费与结算（SF_）

#### 核心表
| 表名 | 用途 | 关键字段 | 关联表 |
|------|------|---------|--------|
| **SF_BRJSK** | 病人结算库 | patid/syxh, jsrq, zje | SF_BRXXK, ZY_BRSYK |
| **SF_BRJSMXK** | 结算明细库 | jsxh, fpxh, xmje | SF_BRJSK, YY_SFXXMK |
| **YY_SFXXMK** | 收费小项目库 | xmdm, xmmc, xmje | SF_BRJSMXK |
| **SF_HJCFK** | 汇总收费库 | patid, rq | SF_BRJSMXK |

#### 关联关系
```
SF_BRJSK.patid → SF_BRXXK.patid （门诊病人）
SF_BRJSK.syxh → ZY_BRSYK.syxh （住院病人）
SF_BRJSMXK.xmdm → YY_SFXXMK.xmdm （收费项目）
```

---

### 6️⃣ 国家医保业务（GZXYB）

#### 业务概述
国家版医疗保险业务，遵循国家医保信息平台接口规范，用于医保就诊登记、费用上传、结算等业务流程。

**核心接口**：2203A（门诊就诊信息上传）、2206（门诊预结算）、2207（门诊结算）、2401（入院办理）、2303（住院预结算）、2304（住院结算）

#### 核心表分类与关联关系

**门诊医保业务流程**：
```
患者刷卡 → 门诊就诊登记(VW_GZXYB_MZJZJLK)
         → 费用上传(SF_MZCFK)
         → 预结算查询
         → 结算确认(VW_GZXYB_MZJSXXJLK)
```

| 表名 | 用途 | 关键字段 | 关联关系 |
|------|------|---------|---------|
| **VW_GZXYB_MZJZJLK** | 门诊就诊记录库 | psn_no(人员编号), mdtrt_id(就诊ID), med_type(医疗类别) | 通过mdtrt_id关联VW_GZXYB_MZJSXXJLK |
| **VW_GZXYB_MZJSXXJLK** | 门诊结算信息库 | setl_id(结算ID), medfee_sumamt(医疗费总额), fund_pay_sumamt(基金支付总额) | 通过mdtrt_id关联VW_GZXYB_MZJZJLK，通过jssjh关联SF_MZCFK |
| **SF_MZCFK** | 门诊处方库 | jssjh(结算收据号), ghxh(挂号序号) | 通过jssjh/ghxh关联VW_GZXYB_MZJSXXJLK |

**住院医保业务流程**：
```
入院登记(ZY_BRXXK) → 医保入院办理(VW_GZXYB_ZYJZJLK)
                   → 医嘱执行(BQ_LSYZK/BQ_CQYZK)
                   → 费用明细上传
                   → 出院预结算
                   → 结算确认(VW_GZXYB_ZYJSXXJLK)
```

| 表名 | 用途 | 关键字段 | 关联关系 |
|------|------|---------|---------|
| **VW_GZXYB_ZYJZJLK** | 住院就诊记录库 | psn_no(人员编号), mdtrt_id(就诊ID), ipt_no(住院号), begntime(入院时间) | 通过ipt_no关联ZY_BRXXK.bah，通过mdtrt_id关联VW_GZXYB_ZYJSXXJLK |
| **VW_GZXYB_ZYJSXXJLK** | 住院结算信息库 | setl_id(结算ID), medfee_sumamt(医疗费总额), hifp_pay(基本医保基金支出) | 通过mdtrt_id关联VW_GZXYB_ZYJZJLK，通过ipt_no关联ZY_BRSYK.bah |
| **ZY_BRXXK** | 住院病人信息库 | bah(病案号), patid(病人内码) | 通过bah关联VW_GZXYB_ZYJZJLK.ipt_no |
| **ZY_BRSYK** | 住院病人首页库 | syxh(首页序号), patid(病人内码), ryrq(入院日期) | 通过syxh关联BQ_YS_SYJBK |

#### 医保核心字段说明

**标识字段**：
| 字段名 | 含义 | 说明 |
|--------|------|------|
| **psn_no** | 人员编号 | 医保系统人员唯一标识（32位） |
| **mdtrt_id** | 就诊ID | 医保系统就诊唯一流水号（32位） |
| **setl_id** | 结算ID | 医保系统结算唯一标识（住院结算返回） |
| **ipt_no** | 住院号 | 医院内住院流水号 |

**费用字段**：
| 字段名 | 含义 | 说明 |
|--------|------|------|
| **medfee_sumamt** | 医疗费总额 | 本次就医总费用 |
| **fund_pay_sumamt** | 基金支付总额 | 各类医保基金支付合计 |
| **psn_cash_pay** | 个人现金支出 | 个人现金支付金额 |
| **acct_pay** | 个人账户支出 | 医保个人账户支付金额 |
| **hifp_pay** | 基本医保基金支出 | 基本医疗保险统筹基金支付 |

**分类字段**：
| 字段名 | 含义 | 值范围 |
|--------|------|--------|
| **insutype** | 险种类型 | 310(职工医保), 390(城乡居民医保) |
| **med_type** | 医疗类别 | 11(普通门诊), 14(门诊慢特病), 21(普通住院) |
| **mdtrt_cert_type** | 就诊凭证类型 | 01(医保电子凭证), 02(身份证), 03(社保卡) |

#### 基金支付类型编码

| 编码 | 名称 |
|------|------|
| 310100 | 城镇职工基本医疗保险统筹基金 |
| 310200 | 城镇职工基本医疗保险个人账户基金 |
| 320100 | 公务员医疗补助基金 |
| 390100 | 城乡居民基本医疗保险基金 |
| 390200 | 城乡居民大病医疗保险基金 |
| 610100 | 医疗救助基金 |

---

### 7️⃣ 科室与人员（YY_）

#### 核心表
| 表名 | 用途 | 关键字段 | 关联表 |
|------|------|---------|--------|
| **YY_KSBMK** | 科室编码库 | ksdm, ksmc, ksfl | YY_KSLBK, YY_YJKSK |
| **YY_ZGBMK** | 职工编码库 | dm, xm, zcdm | YY_ZCBMK |
| **YY_ZCBMK** | 职称编码库 | zcdm, zcmc | YY_ZGBMK |

#### 关联关系
```
YY_KSBMK.kslb → YY_KSLBK.id （科室类别）
YY_ZGBMK.zcdm → YY_ZCBMK.zcdm （职称代码）
```

---

## 🎯 高频使用表TOP15

| 排名 | 表名 | 使用次数 | 业务域 |
|------|------|---------|--------|
| 1 | **ZY_BRSYK** | 14 | 住院病人首页 |
| 2 | **BQ_FYQQK** | 10 | 病区发药请求库 |
| 3 | **ZY_BRXXK** | 7 | 住院病人信息 |
| 4 | **YY_KSBMK** | 6 | 科室编码库 |
| 5 | **ZY_YPYFK** | 5 | 住院药房药品库 |
| 6 | **YF_ZYFYMX** | 5 | 住院发药明细库 |
| 7 | **SF_BRXXK** | 5 | 门诊病人信息库 |

---

## 📝 关键字段命名规则

### 通用字段
| 字段名 | 含义 | 数据类型 |
|--------|------|---------|
| **patid** | 病人内码 | ut_xh12 |
| **syxh** | 馄页序号（住院） | ut_syxh |
| **ksdm** | 科室代码 | ut_ksdm |
| **ysdm** | 医生代码 | ut_czyh |
| **jlzt** | 记录状态 | ut_bz |
| **lrrq** | 录入日期 | ut_rq16 |

### 状态码含义
| jlzt值 | 含义 |
|--------|------|
| 0 | 正常/有效 |
| 1 | 作废/退号 |
| 2 | 红冲 |
| 9 | 预算 |

---

## 🔧 SQL生成建议

### 门诊查询模板
```sql
SELECT ...
FROM GH_GHZDK WITH (NOLOCK)
INNER JOIN SF_BRXXK ON GH_GHZDK.patid = SF_BRXXK.patid
INNER JOIN YY_KSBMK ON GH_GHZDK.ksdm = YY_KSBMK.ksdm
WHERE ghrq >= '开始日期' AND ghrq < '结束日期' AND jlzt = 0
```

### 住院查询模板
```sql
SELECT ...
FROM ZY_BRSYK WITH (NOLOCK)
INNER JOIN ZY_BRXXK ON ZY_BRSYK.patid = ZY_BRXXK.patid
INNER JOIN BQ_YS_SYJBK ON ZY_BRSYK.syxh = BQ_YS_SYJBK.syxh
WHERE ryrq >= '开始日期' AND ryrq < '结束日期' AND jlzt = 0
```

### 医嘱查询模板
```sql
SELECT ...
FROM BQ_LSYZK WITH (NOLOCK)
INNER JOIN BQ_YS_SYJBK ON BQ_LSYZK.syxh = BQ_YS_SYJBK.syxh
INNER JOIN YF_YPYFK ON BQ_LSYZK.ypxh = YF_YPYFK.ypxh
WHERE zxrq >= '开始日期' AND zxrq < '结束日期' AND jlzt = 0
```

---

## 🎓 使用建议

### 选择核心表
- **门诊业务**: 从 `GH_GHZDK` 开始
- **住院业务**: 从 `ZY_BRSYK` 或 `BQ_YS_SYJBK` 开始
- **药品查询**: 从 `YF_YPYFK` 或 `YK_YPJXK` 开始

### 关联路径
- 通过 `patid` 关联病人信息
- 通过 `ksdm` 关联科室信息
- 通过 `syxh` 关联住院首页

### 过滤条件
- **必须过滤**: `jlzt = 0`（有效记录）
- **日期格式**: YYYYMMDD字符串

---

**文档用途**: 专为Claude生成SQL查询优化，聚焦高频表与核心关联关系。

---

## 表详细定义
## SF_BRXXK

**用途**: 门诊病人基本信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 病人内码 |
| blh | ut_blh | 病人病历号 |
| hzxm | ut_name | 姓名 |
| wb | ut_py | 五笔 |
| py | ut_py | 拼音 |
| cardno | ut_cardno | 卡号 |
| zypatid | ut_xh12 | 关联住院病人内码 |
| sbh | ut_cardno | 社保号 |
| qtkh | ut_cardno | 其它卡号 |
| sfzh | ut_sfzh | 身份证号 |
| sex | ut_sex | 性别 |
| birth | ut_rq16 | 出生年月 |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| yzbm | ut_dm12 | 邮政编码 |
| lxr | ut_name | 联系人 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| pzh | ut_pzh | 凭证号 |
| dwbm | ut_ybdwdm | 单位代码 |
| dwmc | ut_mc64 | 单位名称 |
| 🔗 qxdm | ut_qxdm | 区县代码 |
| zhje | ut_money | 帐户金额 |
| ljje | ut_money | 累计金额 |
| 📅 zhszrq | ut_rq16 | 帐户设置日期 |
| 📅 zjrq | ut_rq8 | 最近访问日期 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| ⚠️ tybz | ut_bz | 停用标志 1：停用、0:未停用 |
| cardtype | ut_dm2 | 卡类别 |
| zhbz | ut_zhbz | 账户标志 |
| centerid | ut_lsh | 医保中心编号(外地医保) |
| memo | ut_memo | 备注 |
| csd_s | ut_dqdm | 出生地（省市） |
| csd_x | ut_dqdm | 出生地(区、县) |
| ⚠️ ghbz | ut_bz | 挂号标志(0：未挂号，1：已挂号) |
| ylxm | ut_dm2 | 医疗项目 |
| hyzk | ut_bz | 婚姻状况(0未婚,1已婚,2离独,3丧偶) |
| gjbm | ut_dm4 | 国家编码 |
| email | ut_mc32 | email |
| dyid | ut_qxdm | 地域代码 |
| ekfmxm | ut_mc32 | 儿科患者父母姓名 |
| 📅 czrq | ut_rq8 | 初诊日期 |
| gms | ut_mc64 | 过敏史 |
| xgh | ut_dm12 | X光号 |
| cth | ut_dm12 | CT号 |
| mrh | ut_dm12 | MR号 |
| qth | ut_dm12 | 其他检查号 |
| lxsj | ut_mc16 | 联系手机 |
| zcbm | ut_dm2 | 职称编码(YY_ZCBMK.id) |
| zwbm | ut_dm4 | 职务编码(YY_ZWBMK.id) |
| xlmc | ut_mc16 | SF_BRXXK表中所对应的patid,用于体检系统 |
| ztqk | ut_dm2 | 职退情况(YY_ZTQKK.id) |
| 🔗 zydm | ut_dm4 | 职业编码(YY_ZYDMK.id) |
| mzzyk | ut_cardno | 麻醉专用卡 |
| jkdabz | ut_bz | 健康档案标志(0-无档案,1-有档案) |
| gxyszbz | ut_bz | 首诊标志 0普通1首诊高血压2社区已抽取 |
| 🔗 gzdm | ut_dm4 | 工种代码 |
| 📅 jgsrq | ut_rq16 | 进公司日期 |
| brnldw | ut_name | 病人年龄单位(YY_NLDWK.name) |
| brnldw1 | ut_name | 病人年龄单位1(YY_NLDWK.name) |
| rylb | ut_dm4 | 病人类别 |
| tsbz | ut_bz | 特殊标志(体检打印用) |
| ssdw | ut_ybdwdm | 所属单位代码 |
| brjob | varchar(50) | - |
| gxybz | ut_bz | 高血压标志0正常 1血压偏高 |
| gxycbcs | ut_bz | 高血压累计次数 |
| tyczyh | ut_czyh | 增加停用员工字段 |
| 📅 tyrq | ut_rq16 | 增加停用时间字段 |
| fzid | ut_dm4 | 分组代码 |
| grxp | image | 个人相片 |
| tjlb_id | ut_ybdm | 对应人员体检分类 |
| 🔗 mzdm | ut_dm4 | 民族代码 |
| bmmc | ut_mc32 | 部门名称 |
| shhjh | ut_mc32 | 上海户籍号 |
| zggh | varchar(8) | 职工工号 |
| lxdz_s | ut_dqdm | 联系地址（省市） |
| lxdz_x | ut_dqdm | 联系地址（县区） |
| zl | ut_xh12 | - |
| chssid | varchar(64) | 社区id |
| mzdblh | ut_blh | - |
| 🔗 zrysdm | ut_czyh | 责任医生代码 |
| 🔗 gwydm | ut_dm2 | 公务员代码(YY_GWYDMK.id) |

### 索引

`idx_blh`(blh), `idx_cardno`(cardno), `idx_py`(py), `idx_wb`(wb), `idx_zjrq`(zjrq), `idx_hzxm`(hzxm), `idx_mzdblh`(mzdblh)

---

## ZY_BRFZXXK

**用途**: 菜单注册


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzyy | ut_mc256 | 封账原因 |
| ⚠️ jlzt | ut_bz | 记录状态   0 封账 1 解锁 |
| fzczyh | ut_czyh | 封账操作员号 |
| 📅 fzrq | ut_rq16 | 封账日期 |
| jsczyh | ut_czyh | 解锁操作员号 |
| 📅 jsrq | ut_rq16 | 解锁日期 |

---

## menuregist

**用途**: 菜单注册


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| menu | ut_menu | 菜单编码 |
| menu_name | ut_mc32 | 菜单名 |
| dll | ut_mc32 | dll名 |
| size | int | dll字节数 |
| xtgzzt | ut_mc16 | 系统工作状态 |
| regist | ut_money | 备用字段 |
| proc_name | ut_mc32 | 入口函数名 |

---

## xtdm

**用途**: 工作岗位


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| menu | ut_menu | 菜单编码 |
| menu_name | ut_mc32 | 菜单名 |
| sgybz | ut_zt | 双操作员标志(1：单人操作,2：双人操作) |
| 🔗 zgdm | ut_czyh | 职工代码 |
| bdsj | ut_rq16 | 登记时间 |
| rzbz | ut_zt | 日志标志 |

---

## gzgw

**用途**: 工作岗位


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gzgw | ut_dm2 | 工作岗位 |
| gzgwmc | ut_mc16 | 岗位名称 |
| shortcut | ut_py | 拼音 |
| 🔗 zgdm | ut_czyh | 职工代码 |
| bdsj | ut_rq16 | 登记时间 |

---

## gzgwqx

**用途**: 工作岗位权限


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gzgw | ut_dm2 | 工作岗位 |
| menu | ut_menu | 菜单编码 |
| czlb | ut_zt | 操作类别 |
| 🔗 zgdm | ut_czyh | 职工代码 |
| bdsj | ut_rq16 | 登记时间 |

---

## YY_BTNQX

**用途**: 按钮权限


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gzgw | ut_dm2 | 工作岗位 |
| menu | ut_menu | 菜单编码 |
| ctrlname | ut_mc32 | 控件名称 |
| clsname | ut_mc32 | 控件类 |
| state | ut_zt | 状态 |
| ctrlcation | ut_mc32 | 控件标题 |

---

## YY_JQBSK

**用途**: 机器标识


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| netaddr | ut_mc32 | 网卡地址 |
| name | ut_mc16 | 机器名 |
| com_mc | ut_mc16 | 网络机器名 |
| ks_id | ut_ksdm | 科室编码 |
| ks_mc | ut_mc32 | 科室名称 |
| bq_id | ut_ksdm | 病区编码 |
| bq_mc | ut_mc16 | 病区名称 |
| jqwz | ut_mc32 | 机器位置 |
| 🔗 xtdm | char(1) | 默认系统 |
| menucode | ut_menu | 默认菜单 |
| menuname | ut_mc32 | 默认菜单名 |
| zdbh | varchar(4) | 站点编号 |
| notice | varchar(64) | 用途 |
| ipadress | varchar(64) | ip地址 |

---

## YY_NEWS

**用途**: 医院新闻


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| czyh | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| title | varchar(100) | 新闻标题 |
| news | varchar(255) | 新闻内容 |
| newsblob | text | blob形式的新闻 |
| deadline | ut_rq8 | 终止日期 |
| tsxt | ut_bz | 提示系统(0：全院,1：门诊,2：住院,3:定制) |
| tzks | varchar(255) | 通知科室用'，'分隔 |
| 🔗 fldm | ut_dm4 | - |

### 索引

`idx_deadline`(deadline)

---

## YY_ERRLOG

**用途**: 错误日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| netaddr | ut_mc32 | 网卡地址 |
| 📅 rq | ut_rq16 | 日期 |
| error | text | 错误信息 |

---

## YY_PACKVERHIS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| updxh | ut_xh9 | 序号 |
| packver | Varchar(20) | 包版本号 |
| packprever | Varchar(20) | 包前版本号 |
| 📅 verreleasedate | Varchar(16) | 版本发布日期 |
| issybasever | char(1) | 是否sybase版本 |
| description | varchar(40) | 描述 |
| opcode | varchar(10) | 操作员 |
| opname | varchar(20) | 操作员名 |
| optime | varchar(16) | - |
| upflag | int | 升级的状态,0:开始,1:结束 |

### 索引

`idx_packver`(packver), `idx_packprever`(packprever)

---

## YY_UPDATELOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| updxh | int | YY_PACKVERHIS.xh |
| filename | Varchar(100) | 升级文件名 |
| filever | Varchar(20) | 文件版本号 |
| regioncode | int | 地区编码 |
| succorfail | char(1) | 失败标志  0:成功 1:失败 |
| issybasever | char(1) | sybase版本 |
| description | varchar(40) | 描述 |
| issync | char(1) | 同步 |

### 索引

`idx_filename`(filename)

---

## YY_FILEVERHIS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| filename | Varchar(100) | 文件名 |
| filever | varchar(20) | version |
| regioncode | int | 地区编码 |
| filetype | varchar(5) | 文件类型 |
| issybasever | char(1) | sybase版本 |
| description | varchar(40) | 描述 |
| author | varchar(20) | - |
| updxh | int | 包xh |
| iscurrentusedver | int | (0:当前版本,>=1:以往版本) |
| issync | char(1) | 同步标志 0：同步1：不同步 |

---

## CX_TABDICT


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | numeric(12 | - |
| tab_name | varchar(50) | - |
| tab_title | varchar(50) | - |
| fld_prop | char(1) | - |
| disp_width | int | - |
| caption | varchar(50) | - |
| n_mix | float | - |
| n_max | float | - |
| d_mix | varchar(50) | - |
| d_max | varchar(50) | - |
| c_equal | varchar(48) | - |
| grouped | smallint | - |
| sorted | smallint | - |
| summed | smallint | - |
| tab_summed | smallint | - |
| fld_out | smallint | - |
| fld_type | smallint | - |

### 索引

`idx_xh`(xh)

---

## CX_CXMBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | numeric(12 | - |
| name | varchar(64) | - |
| title | varchar(64) | - |
| sub_title | varchar(64) | - |
| shortcut | varchar(8) | - |
| condition | varchar(255) | - |
| tabnames | varchar(255) | - |
| t_font | varchar(16) | - |
| t_font_size | smallint | - |
| t_font_style | char(1) | - |
| t_sub_font | varchar(16) | - |
| t_sub_font_size | smallint | - |
| t_sub_font_style | char(1) | - |
| c_font | varchar(16) | - |
| c_font_size | smallint | - |
| c_font_style | char(1) | - |
| b_font | varchar(16) | - |
| b_font_size | smallint | - |
| b_font_style | char(1) | - |
| enclosed | bit | - |
| interlaced | bit | - |
| ks_id | varchar(4) | - |
| czyh | varchar(4) | - |

### 索引

`idx_shortcut`(shortcut)

---

## CX_CXMBMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| mbxh | ut_xh12 | - |
| tab_name | varchar(50) | - |
| fld_prop | char(1) | - |
| disp_width | int | - |
| caption | varchar(50) | - |
| n_mix | float | - |
| n_max | float | - |
| d_mix | varchar(50) | - |
| d_max | varchar(50) | - |
| c_equal | varchar(48) | - |
| grouped | smallint | - |
| sorted | smallint | - |
| summed | smallint | - |
| tab_summed | smallint | - |
| fld_out | smallint | - |
| percent_out | smallint | - |
| fld_type | smallint | - |
| ⚠️ jlzt | smallint | - |
| cxlb | smallint | 查询类型 |
| cxxh | numeric(12 | xh)*/ |

### 索引

`idx_mbxh`(mbxh)

---

## CX_ZDCXMBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | varchar(8) | id |
| name | varchar(32) | 名称(助记名) |
| py | varchar(5) | 拼音 |
| wb | varchar(5) | 五笔 |
| fld_xh | smallint | 返回字段在showlist中的序号 |
| sql | varchar(255) | 查询语句 |
| cxzdpy | varchar(32) | 查询字段1(主要字段) |
| cxzdid | varchar(32) | 查询字段2 |
| cxzdwb | varchar(32) | 查询字段2 |

---

## YY_HOSPITAL

**用途**: 缺省代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 医院代码 |
| name | ut_mc16 | 医院名称 |
| lb | ut_bz | 医院类别0：本院 1：分院 |
| memo | ut_memo | - |

---

## YY_DEFAULT

**用途**: 缺省代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | numeric(12 | 序号 |
| tab_name | ut_mc16 | 表名 |
| pk_name | ut_mc16 | 主键字段 |
| def_value | ut_mc32 | 缺省值 |
| memo | ut_memo | 备注 |
| lb_name | ut_mc16 | 类别字段 |
| lb_value | ut_mc16 | 类别字段的值 |

### 索引

`idx_tab_name`(tab_name,pk_name,def_value)

---

## YY_YBBBK

**用途**: 医保报表库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 报表代码 |
| bbmc | ut_mc32 | 报表名称 |
| ybdmjh | varchar(255) | 医保代码集合(医保代码间','分隔) |
| xtbz | ut_bz | 0:门诊，1：住院 |
| sp_name | ut_mc64 | 存储过程名称 |
| memo | ut_memo | 备注 |

---

## YY_UNIT


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_unit | 单位名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lb | ut_bz | 单位类别 0：包装单位 1：规格单位 |
| memo | ut_memo | memo |

---

## YY_GJDMK

**用途**: 国家代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 国家代码 |
| name | ut_mc32 | 国家名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_QXDMK

**用途**: 区县代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_qxdm | 区县代码 |
| name | ut_mc16 | 区县名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_DQDMK

**用途**: 地区代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dqdm | 地区代码 |
| name | ut_mc32 | 地区名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lb | ut_bz | 类别(0：省、直辖市,1：区县) |
| 🔗 ssdqdm | ut_dqdm | 所属的地区代码 |
| ssdqmc | ut_mc32 | 所属的地区名称 |
| memo | ut_memo | 备注 |
| 🔗 dzdm | ut_dm15 | - |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_YBDWBMK

**用途**: 医保单位编码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ybdwdm | 单位编码 |
| name | ut_mc64 | 单位名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dwxz_id | ut_zt | 单位性质编码 |
| dwxz_mc | ut_mc16 | 单位性质名称 |
| dwfrm | ut_dm12 | 单位法人码 |
| dwbxm | ut_dm12 | 单位保险码 |
| dwfl | ut_bz | 单位分类标志 0=医保,1:=公费,2:=劳保,3:其它 |
| dwlb | ut_bz | 单位类别(0=普通单位，1=付费单位) |
| xtbz | ut_bz | 系统内外标志(0=系统内, 1=系统外) |
| szry | ut_czyh | 设置人员 |
| dwdh | ut_mc16 | 单位电话 |
| dwcz | ut_mc16 | 单位传真 |
| dwdz | ut_mc64 | 单位地址 |
| dwyb | ut_dm12 | 单位邮编 |
| lxrxm | ut_name | 联系人姓名 |
| lxrdh1 | ut_mc16 | 联系人固定电话 |
| lxrdh2 | ut_mc16 | 联系人移动电话 |
| lxrmail | ut_mc32 | 联系人EMAIL |
| lb | ut_bz | 类别标志（0：HIS其它系统使用，1：体检系统使用） |
| ⚠️ jlzt | ut_bz | 记录状态(0=有效记录，1:=作废单位) |
| memo | ut_memo | 备注 |
| fzbz | ut_bz | 0:不分组 1：自动分组2：手动分组 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| 🔗 jgdm | varchar(20) | 机构代码 |
| 🔗 hydm | ut_dm4 | 行业代码 |
| 🔗 qylbdm | ut_dm4 | 企业类别代码 |
| qyzrs | ut_sl10 | 企业总人数 |
| grs | ut_sl10 | 工人数 |
| jcdhrs | ut_sl10 | 接触有毒有害人数 |
| 🔑 xh | ut_xh12 | 序号 |

### 索引

`idx_id`(id), `idx_py`(py), `idx_wb`(wb)

---

## YY_DWXZK

**用途**: 单位性质


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zt | 单位性质编码 |
| name | ut_mc16 | 单位性质名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_MZDMK

**用途**: 民族代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 民族代码 |
| name | ut_mc32 | 民族名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_XXDMK

**用途**: 血型代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 血型代码 |
| name | ut_mc16 | 血型名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_ZYDMK

**用途**: 职业代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 职业代码 |
| name | ut_mc16 | 职业名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_SHGXK

**用途**: 社会关系


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 社会关系代码 |
| name | ut_mc16 | 社会关系名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_WZJBK

**用途**: 危重级别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 危重级别代码 |
| name | ut_mc16 | 危重级别 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| color | ut_color | 显示颜色 |
| memo | ut_memo | 备注 |

---

## YY_JBCONFIG

**用途**: 医院基本情况


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 医院代码 |
| name | ut_mc32 | 医院名称 |
| sqm | ut_dm12 | 授权码 |
| 🔗 yydm | ut_dm12 | 医院代码 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| 🔗 qxdm | ut_qxdm | 医院区县代码 |
| 🔗 qndm | ut_dm4 | 医院区内代码 |
| khyh | ut_mc32 | 开户银行 |
| yhzh | ut_mc16 | 银行账号 |
| addr | ut_mc64 | 地址 |
| yzbm | ut_dm12 | 邮编 |
| phone | ut_mc16 | 电话 |
| bzcws | int | 编制床位数 |
| yydj | ut_bz | 医院等级(1：一级,2：二级,3：三级) |
| lb | ut_bz | 0:当前系统使用医院 1：协作医院 |
| memo | ut_memo | - |
| 🔗 yysqdm | ut_dm12 | 医院社区代码 |
| isnshos | ut_bz | - |
| nshoslb | ut_bz | - |
| bh | varchar(17) | 编号，干保给每个医院编的号 |
| dwfzr | varchar(32) | 单位负责人 |
| ckfzr | varchar(32) | 财会负责人 |
| shr | varchar(32) | 审核人 |
| zbr | varchar(320) | 制表人 |
| dwbm | varchar(9) | 单位编码 |
| ybzfbz | ut_bz | 医保自费标志(0:普通，1:医保病人挂号时作为自费处理) |
| 🔗 mzybdm | ut_ybdm | 门诊医保代码(ybzfbz=1时取该医保代码) |

---

## YY_CARDTYPE

**用途**: 卡类型库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 卡类型名称 |
| memo | ut_memo | 备注 |

---

## YY_YLXMK

**用途**: 特殊医疗项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 医疗项目代码 |
| name | ut_mc16 | 医疗项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_GWYDMK

**用途**: 公务员代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 公务员代码 |
| name | ut_mc16 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | memo |

---

## YY_ICD9

**用途**: ICD9


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| icd9 | ut_zddm | 疾病编码 |
| jb_mc | ut_mc64 | 疾病名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_ICD10

**用途**: ICD10


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| icd10 | ut_zddm | 疾病编码 |
| jb_mc | ut_mc64 | 诊断名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_YBZDDMK

**用途**: 医保诊断代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 医保诊断代码 |
| name | ut_mc64 | 医保诊断名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_ZDDMK

**用途**: 诊断代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 诊断代码(icd9) |
| name | ut_mc64 | 诊断名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| xwmc | ut_mc32 | 西文名称 |
| icd9 | ut_zddm | ICD9 |
| icd10 | ut_zddm | ICD10 |
| 🔗 yjjbdm | ut_zddm | 一级疾病代码 |
| yjjbmc | ut_mc64 | 一级疾病名称 |
| 🔗 ybzddm | ut_zddm | 医保诊断代码 |
| ybzdmc | ut_mc64 | 医保诊断名称 |
| ⚠️ jlzt | ut_bz | 记录状态(0：使用，1：停用) |
| sybz | ut_bz | 0：门诊 1：住院 2通用 |
| memo | ut_memo | 备注 |
| 🔗 nbzddm | ut_zddm | 农保诊断名称 |
| nbzdmc | ut_mc64 | 农保诊断名称 |
| sqsbbz | ut_bz | 社区上报标志 |
| shzdbz | ut_bz | - |
| sxbz | int | 诊断属性标志（1：糖尿病 2：肿瘤 3：冠心病急性 4：脑卒中） |
| zddl | ut_zddm | 诊断大类 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_YJJBDMK

**用途**: 一级疾病代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 一级疾病代码 |
| name | ut_mc64 | 一级疾病名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_BRLXK

**用途**: 病人类型


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 病人类型代码 |
| name | ut_mc16 | 病人类型名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_YBFLK

**用途**: 医保分类


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码 |
| ybsm | ut_mc32 | 医保说明 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 rqfldm | ut_dm2 | 人群分类代码yy_rqflk.id |
| rqflmc | ut_mc16 | 人群分类名称yy_rqflk.name |
| 🔗 ztqkdm | ut_dm2 | 职退情况代码yy_ztqkk.id |
| ztqkmc | ut_mc16 | 职退情况名称yy_ztqkk.name |
| 🔗 bjqkdm | ut_dm2 | 保健情况代码yy_bjqqk.id |
| bjqkmc | ut_mc16 | 保健情况名称yy_bjqqk.name |
| 🔗 tsrydm | ut_dm2 | 特殊人员代码yy_tsryk.id |
| tsrymc | ut_mc16 | 特殊人员名称yy_tsryk.name |
| hzlb | ut_dm2 | 患者类别代码 YY_HZLBK.id |
| hzlbmc | ut_mc16 | 患者类别名称 yy_hzlbk.name |
| 🔗 gwydm | ut_dm2 | 公务员代码yy_gwydmk.id  预留 |
| gwymc | ut_mc16 | 公务员代码YY_GWYDMK.name 预留 |
| pzlx | ut_dm2 | 凭证类型代码 YY_PZLXK.id |
| pzlxmc | ut_mc16 | 凭证类型名称 YY_PZLXK.name |
| 🔗 brlxdm | ut_dm2 | 病人类型代码 |
| brlxmc | ut_mc16 | 病人类型代码 |
| pzyxq | int | 凭证有效期 |
| ybbl | numeric(7 | 医保比例 |
| xtbz | ut_bz | 系统标志(0：门诊,1：住院) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效,1：停用) |
| zfbz | ut_bz | 比例标志( |
| zhbz | ut_bz | 0：无个人帐户，1：有个人账户，2：允许欠费 |
| fpsm | ut_mc64 | 发票说明 |
| qfje | ut_je10 | 默认起付金额 |
| jsfs | ut_bz | 0：按医保总额计算，1：按医保支付计算 |
| yztyx | ut_money | 医嘱停药线 |
| memo | ut_memo | 备注 |
| dyfl | ut_bz | 医保对应分类(非医保设置为0) |
| dyflsm | ut_mc32 | 医保对应分类说明 |
| yxj | ut_bz | 优先级 |
| jctj | ut_bz | 门诊医生站均次参加统计的标记 (0进行统计，1不进行统计,默认为0) |
| 🔗 dyfyckdm | ut_dm2 | 对应发药窗口 |
| 🔗 dypyckdm | ut_dm2 | 对应配药窗口 |
| 🔗 dyyfdm | ut_ksdm | 对应药房代码 |
| ybtype | ut_mc32 | 医保卡号 |
| gzztmc | ut_mc32 | 医保工作状态 |
| mlfl | ut_dm4 | 目录分类 |
| ybxh | ut_bz | - |
| ybjkid | ut_bz | 医保接口id 0 为不需要调用医保接口代理 >0 为医保接口的编号 |
| hysybz | ut_bz | 使用会员卡标志0不使用，1使用 |
| 🔗 hykdm | ut_dm2 | 会员卡代码 |
| zzghbz | ut_bz | 自助挂号标志0允许1不允许 |
| lcyhbz | ut_bz | 零差优惠标志，0：不享受 1享受， |
| zhbzjh | ut_mc64 | 帐户标志集合 |
| pzhcdjh | ut_mc64 | 凭证号长度集合 |
| jsts | integer | 结算天数提示(超过该天数在押金报警中提示，0表示不控制) |
| dbjesx | ut_money | 担保金额上限 |
| pzlrbz | ut_bz | 住院凭证录入标志(0:不录入1:录入） |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_YBSPDMK

**用途**: 医保审批代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dxmmc | ut_mc32 | 大类名称 |
| dyfl | ut_bz | 分类代码 |
| spbm | varchar(50) | 审批编码 |
| memo | ut_memo | - |
| create | index | - |

---

## YY_YBJSK

**用途**: 医保计算


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | char(6) | 计算代码 |
| 🔗 ybdm | ut_ybdm | 关系代码 |
| gxid | char(6) | 关系代码 |
| jsfysx | ut_je14 | 费用上限 |
| jsfyxx | ut_je14 | 费用下限 |
| yzfbl | ut_zfbl | 药品自付比例 |
| zzfbl | ut_zfbl | 诊疗自付比例 |
| deje | ut_je14 | 定额 |
| jsgs | ut_mc64 | 计算公式 |
| memo | ut_memo | 备注 |

### 索引

`idx_ybdm`(ybdm)

---

## YY_YBJELXK

**用途**: 医保金额类型


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 编码 |
| name | ut_mc32 | 名称 |
| zflx | ut_bz | 支付类型(	0：自付 |
| jjlx | ut_bz | 基金类型(	0：起付 |
| zhlx | ut_bz | 帐户类型 |

---

## YY_HZLBK

**用途**: 患者类别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 患者类别代码 |
| name | ut_mc16 | 患者类别名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_ZTQKK

**用途**: 职退情况


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 职退情况代码 |
| name | ut_mc16 | 职退情况 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_BJQKK

**用途**: 保健情况


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 保健情况代码 |
| name | ut_mc16 | 保健情况名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_RQFLK

**用途**: 人群分类


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 人群分类代码 |
| name | ut_mc16 | 人群分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_TSRYK

**用途**: 特殊人员


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 特殊人员代码 |
| name | ut_mc16 | 特殊人员名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_PZLXK

**用途**: 凭证类型


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 凭证类型代码 |
| name | ut_mc16 | 凭证类型名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| pzyxq | int | 有效期 |
| xtbz | ut_bz | 系统标志(0：门诊,1：住院) |
| memo | ut_memo | 备注 |

---

## YY_SFDXMK

**用途**: 收费大项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 大项代码 |
| name | ut_mc16 | 大项名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| xtbz | ut_bz | 系统标志(0：门诊、住院 |
| mzfp_id | ut_fldm | 门诊发票项目 |
| mzfp_mc | ut_mc16 | 门诊发票项目名称 |
| zyfp_id | ut_fldm | 住院发票项目 |
| zyfp_mc | ut_mc16 | 住院发票项目名称 |
| mzyb_id | ut_fldm | 门诊医保项目 |
| mzyb_mc | ut_mc16 | 门诊医保项目名称 |
| zyyb_id | ut_fldm | 住院医保项目 |
| zyyb_mc | ut_mc16 | 住院医保项目名称 |
| mzkj_id | ut_fldm | 门诊会计项目 |
| mzkj_mc | ut_mc16 | 门诊会计项目名称 |
| zykj_id | ut_fldm | 住院会计项目 |
| zykj_mc | ut_mc16 | 住院会计项目名称 |
| hsxm_id | ut_fldm | 核算项目 |
| hsxm_mc | ut_mc16 | 核算项目名称 |
| baxm_id | ut_fldm | 病案项目 |
| baxm_mc | ut_mc16 | 病案项目名称 |
| ypbz | ut_bz | 药品标志0非药品，1西药，2成药，3草药 |
| tsbz | ut_bz | 特殊自费标志0正常，1医保特殊自费(如乙类药品等) |
| yptjbz | ut_bz | 药品统计标志 0：其他，1：西药，2：中成药，3：中草药，4：检查，5：手术，6：治疗。 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_SFXMLBK

**用途**: 收费项目类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | smallint | - |
| name | ut_mc16 | 名称 |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | - |

---

## YY_SFXXMK

**用途**: 收费小项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 项目代码 |
| name | ut_mc64 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| xmdw | ut_unit | 单位 |
| xmgg | ut_mc32 | 规格 |
| xmdj | ut_money | 单价 |
| sxjg | ut_money | 上限价格 |
| yhbl | ut_zfbl | 优惠比例 |
| txbl | ut_zfbl | 特需比例 |
| mzzfbz | ut_bz | 门诊自费标志 |
| mzzfbl | ut_zfbl | 门诊自费比例 |
| zyzfbz | ut_bz | 住院自费标志 |
| zyzfbl | ut_zfbl | 住院自费比例 |
| xmlb | ut_bz | 项目类别 参见(YY_SFXMLBK.lb) |
| yjqrbz | ut_bz | 医技确认标志0：非医技 1：医技确认 2：化验确认 |
| sybz | ut_bz | 使用标志(0：停用,1：使用) |
| yjbz | ut_bz | 医技标志:(0:不使用,1:使用) |
| mzbz | ut_bz | 门诊标志(0:不使用,1:使用) |
| zybz | ut_bz | 住院标志(0:不使用,1:使用) |
| yzxm | ut_bz | 是否纯医嘱项目(0：不是,1：是(单价为0)) |
| yzgl | ut_bz | 医嘱管理标志(	0：普通 |
| cgyzbz | ut_bz | 常规医嘱标志0=普通，1=常规医嘱 |
| zxks_id | ut_ksdm | 缺省科室代码 |
| dybz | ut_bz | 打印标志(0打印，1不打印) |
| yzbz | ut_bz | 医嘱显示用量标志(0显示，1不显示) |
| 🔗 dydm | ut_mc32 | 对应代码(外地医保) |
| isdy | ut_bz | 是否对应(外地医保) |
| memo | varchar(100) | 备注 |
| flzfbz | ut_bz | 门诊分类自负标志 |
| zyflzfbz | ut_bz | 住院分类自负标志 |
| mzyjqrbz | ut_bz | 门诊医技确认标志0：非医技 1：医技确认 2：化验确认 |
| ctyz | int | 成套医嘱序号 |
| mzxdf | int | 门诊协定方序号 |
| id2 | ut_xmdm | 代码2(四角码) |
| bxbz | ut_bz | 报销标志 |
| 🔗 ssicdm | ut_zddm | 手术icd码 |
| 🔗 icucwdm | ut_xmdm | icu床位项目代码 |
| ybkzbz | ut_bz | 医保控制标志(用于审批) |
| 🔗 wtcomputedm | ut_dm15 | 卫统计算机编码  ，add by yjy 20041128（为了满足福州省立需求）。组成：一位标识码+9位卫统编码+2位分码 |
| 🔗 wtdm | ut_mc32 | 卫统编码，add by yjy 20041128（为了满足福州省立需求）。a）有卫统编码的存放卫统编码 b）除外项目存放医院扩充后的12位编码 c）临床用血项目及过渡期项目没有统一编码的存放计算机编码 |
| cwxmbz | ut_bz | 除外项目标志，add by yjy 20041128（为了满足福州省立需求）。0：非除外项目 1：除外项目 |
| zcxmbz | ut_bz | 主从项目标志，add by yjy 20041128（为了满足福州省立需求）。0:普通 1：主项目 2：子项目 |
| zbm | ut_xmdm | 自编码,mit, 广州用,2oo4-12-28 |
| tsbjzbz | ut_bz | 特殊补记账标志 0-非特殊补记账项目 1-特殊补记账项目 |
| syfw | ut_bz | 使用范围(0 全院使用 1自费使用 2医保使用) |
| 📅 zdscrq | ut_rq16 | 自动生成日期(暂时物资使用) |
| cfxe | ut_je14 | 顺序 |
| 🔗 ghsdm | ut_cjdm | 供货商代码 |
| ghsmc | ut_mc64 | 供货商名称 |
| 📅 zsqyrq | ut_rq16 | 正式启用日期(暂时物资使用，用于标识是否已经正式启用及启用日期) |
| sfxmlb1 | ut_dm2 | 项目类别第一节点 |
| sfxmlb2 | ut_dm2 | 项目类别第二节点 |
| xmnh | varchar(255) | 项目内涵 |
| xmsm | varchar(255) | 说明 |
| govprice | ut_money | 政府指导价 |
| ldxmzh | ut_mc32 | 联动项目组号（一组收一个项目费用） |
| isqfkz | ut_bz | 欠费控制标志(0不控制1控制) |
| czyh | ut_czyh | 操作员 |
| ssjsb | ut_zfbl | 手术加收比 |
| tbid | int | 小项目同步代码 |
| secretid | int | 保密代码 0 全部显示在收费小项目中 1 只能特别的引出函数才能使用 |
| sfqrbz | ut_bz | 收费确认标志 |
| cymemo | ut_mc32 | 除外内容 |
| jgbid | ut_mc16 | 医疗服务项目价格表 YY_YLFWXMJGB.id |
| mzaddress | ut_mc32 | 门诊诊治地址 |
| jzaddress | ut_mc32 | 急诊诊治地址 |
| iskybz | ut_bz | 是否可以作为科研项目否是 |
| tjbz | ut_bz | 体检标志(0:不使用,1:使用) |
| jzbz | int | 急诊标志  (0:不使用,1:使用) |
| xmzgxj | ut_money | 收费小项目增加最高价 |
| xmjj | ut_money | 收费小项目增加进价 |
| 🔗 ssdm | ut_xmdm | 手术麻醉代码 SS_SSMZK.id |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_SFZXKSK

**用途**: 收费项目执行科室


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 收费项目 |
| ks_id | ut_ksdm | 科室代码 |
| ks_mc | ut_mc32 | 科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| xtbz | ut_bz | 系统标志 0全院1门诊2住院 |
| pos | ut_bz | 顺序 |

---

## YY_TSSFXMK

**用途**: 特殊收费项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 xmdm | ut_xmdm | 收费项目代码 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| yhbl | ut_zfbl | 优惠比例 |
| zfbl | ut_zfbl | 自费比例 |
| memo | ut_memo | 备注 |
| txbl | ut_zfbl | 特需比例 |
| sxjg | ut_money | 上限价格 |
| czyh | ut_czyh | 操作员 |
| needscbz | ut_bz | YY_TSSFXMK是否需要上传标志 |

---

## YY_MZFPXMK

**用途**: 门诊发票项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 项目代码 |
| name | ut_mc16 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_ZYFPXMK

**用途**: 住院发票项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 项目代码 |
| name | ut_mc16 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_MZYBXMK

**用途**: 门诊医保项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 项目代码 |
| name | ut_mc16 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_ZYYBXMK

**用途**: 住院医保项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 项目代码 |
| name | ut_mc16 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_MZKJXMK

**用途**: 门诊会计项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 项目代码 |
| name | ut_mc16 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_ZYKJXMK

**用途**: 住院会计项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 项目代码 |
| name | ut_mc16 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_HSXMK

**用途**: 核算项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 核算项目代码 |
| name | ut_mc16 | 核算项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_BAXMK

**用途**: 病案项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 病案项目代码 |
| name | ut_mc16 | 病案项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_XMTJZD

**用途**: 项目调价账单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 调价操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 tjrq | ut_rq16 | 调价日期 |
| tjwh | ut_mc64 | 调价文号 |
| tjbz | ut_bz | 调价标志0：录入，1:审核, 2:调价(调价成功), 3:作废 |
| memo | ut_memo | - |

### 索引

`idx_tjrq`(tjrq)

---

## YY_XMTJMX

**用途**: 项目调价明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmgg | ut_mc32 | 项目规格 |
| xmdw | ut_unit | 项目单位 |
| qxmdj | ut_money | 调价前单价 |
| xmdj | ut_money | 调价后单价 |
| memo | ut_memo | memo |
| sxjg | ut_money | 上限价格 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YY_YJKSK

**用途**: 一级科室


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 一级科室编码 |
| name | ut_mc32 | 一级科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_KSLBK

**用途**: 科室类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | smallint | 类别代码 |
| name | ut_mc16 | 类别名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_KSBMK

**用途**: 科室编码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室编码 |
| name | ut_mc32 | 科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 yydm | ut_dm2 | 医院代码(yy_JBCONFIG.id) |
| yjks_id | ut_ksdm | 一级科室编码(yy_yjksk.id) |
| yjks_mc | ut_mc32 | 一级科室名称(yy_yjksk.name) |
| ybks_id | ut_ksdm | 医保科室编码(yy_ybksk.id) |
| ybks_mc | ut_mc32 | 医保科室名称(yy_ybksk.name) |
| ejks_id | ut_ksdm | 二级科室代码(yy_ejksk.id) |
| ejks_mc | ut_mc32 | 二级科室名称(yy_ejksk.name) |
| kslb | ut_bz | 科室类别(0：临床科室 |
| ksbz | ut_bz | 科室标志(0：普通,(此标志取消，增加一个表示手术室) |
| ghf_pt | ut_xmdm | 普通挂号费代码(yy_sfxxmk.id) |
| ghf_jz | ut_xmdm | 急诊挂号费代码 |
| ghf_ts | ut_xmdm | 特殊挂号费(诊疗费用zlf_pt) |
| zlf_pt | ut_xmdm | 普通诊疗费代码 |
| zlf_jz | ut_xmdm | 急诊诊疗费代码 |
| xhs | int | 限号数 |
| zryss | int | 主任医师数 |
| zyyss | int | 住院医师数 |
| zzyss | int | 主治医师数 |
| hss | int | 护士数 |
| cws | int | 考核床位数 |
| hdcws | int | 核定床位数 |
| hds | int | 核定加床数 |
| yjbj | ut_money | 押金报警线 |
| yjty | ut_money | 押金停药线 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| zyblbz | ut_bz | 使作中医病历标志(0:不使用1使用) |
| ekbz | ut_bz | 儿科标志(0:普通1儿科) |
| ip | ut_mc32 | 科室中护士站的IP |
| qrksbz | ut_bz | 确认科室标志 |
| memo | ut_memo | 备注 |
| ghbrlx | varchar(255) | 挂号病人类型 |
| isqfkz | ut_bz | 是否进行欠费控制(住院医技确费用) |
| yydm2 | ut_dm2 | 院长查询用医院代码 |
| cfxe | ut_je14 | 顺序 |
| zlf_ts | ut_xmdm | - |
| hdjcs | int | 核定家床数 |
| zkbz | ut_bz | 专科标志 |
| 🔗 dyhsksdm | ut_ksdm | 对应核算科室代码YY_HSKSK.id |
| mjzbz | ut_bz | 门急诊标志 1:门诊，2：急诊，3：家床 |
| zzghbz | ut_bz | 自助挂号标志0允许1不允许 |
| czry | ut_czyh | 设置人员 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_YBKSK

**用途**: 医保科室


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 医保科室编码 |
| name | ut_mc32 | 医保科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_EJKSK

**用途**: 二级科室代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 二级科室编码 |
| name | ut_mc32 | 二级科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| yjks_id | ut_ksdm | 所属一级科室代码 |
| yjks_mc | ut_mc32 | 所属一级科室名称 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## ZY_BQDMK

**用途**: 病区代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 病区编码 |
| name | ut_mc16 | 病区名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 yydm | ut_dm2 | 医院代码(yy_JBCONFIG.id) |
| yymc | ut_mc32 | 医院名称 |
| cws | int | 床位数 |
| lb | ut_bz | (0:一般，1：急观，2：产房，3：ICU&CCU) |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| 🔗 ybbqdm | ut_ksdm | 医保病区编码(yy_ybbqk.id) |
| ybbqmc | ut_mc32 | 医保病区名称(yy_ybbqk.name) |
| yydm2 | ut_dm2 | 院长查询用医院代码 |
| memo | ut_memo | 备注 |
| sy_sdbz | ut_bz | 输液锁定标志(0未锁定1已锁定) |
| sy_netaddr | ut_mc32 | 输液锁定的网卡地址 |
| orderno | ut_bz | 显示排列号 |
| yzzxczyh | ut_czyh | 医嘱执行操作员号 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_ZGBMK

**用途**: 职工编码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 职工编码 |
| name | ut_name | 职工姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| sex | ut_sex | 性别 |
| birth | ut_rq8 | 出生年月 |
| hyzk | ut_bz | 婚姻状况(0未婚,1已婚,2离独,3丧偶) |
| sfzh | ut_sfzh | 身份证号 |
| ks_id | ut_ksdm | 科室编码 |
| ks_mc | ut_mc32 | 科室名称 |
| bq_id | ut_ksdm | 病区编码 |
| bq_mc | ut_mc32 | 病区名称 |
| zglb | ut_bz | 职工类别(0：普通医生 |
| zc_id | ut_dm2 | 职称编码 |
| zc_mc | ut_mc32 | 职称名称 |
| cfbz | ut_bz | 是否有处方权(0：无,1：有) |
| mzcfbz | ut_bz | 是否有麻醉处方权(0：无,1：有) |
| ghf | ut_xmdm | 挂号费代码 |
| ghf1 | ut_xmdm | 特殊挂号费 |
| zlf | ut_xmdm | 诊疗费代码 |
| xhs | int | 限号数 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| cfzh | ut_czyh | 处方章号 |
| wzzxbz | ut_bz | 物资专项/劳保标志（1：物资专项,0,null:普通） |
| memo | ut_memo | 备注 |
| xzks_id | ut_ksdm | 行政科室编码 |
| xzks_mc | ut_mc32 | 行政科室名称 |
| amxhs | int | 上午限号数 |
| pmxhs | int | 下午限号数 |
| zmxhs | int | 中午限号数 |
| hb | ut_bz | 号别标志 0否1是 |
| hl | ut_bz | 号类： 0普通号1急诊号2专家号 |
| cfxgbz | ut_bz | 处方是否可以被别人修改(0 否  ， 1  是) |
| dzcflrbz | ut_bz | 是否有电子处方录入权(0：无,1：有) |
| ydhm | ut_mc32 | 移动电话号码 |
| ysjb | ut_bz | 医生级别 |
| jzghf | ut_xmdm | 急诊挂号费 |
| jzzlf | ut_xmdm | 急诊治疗费 |
| ismsg | ut_bz | 能否发送消息 0否1是 |
| sszc_id | ut_dm2 | 手术职称编码 |
| sszc_mc | ut_mc32 | 手术职称名称 |
| ghf_jz | ut_xmdm | 急诊挂号费(长沙妇幼要求 急诊挂专家时挂号费和普通不一致) |
| zlf_jz | ut_xmdm | 急诊诊疗费(长沙妇幼要求 急诊挂专家时诊疗费和普通不一致) |
| dzyzimage | image | 电子印章图片 |
| czry | ut_czyh | 设置人员 |
| 🔗 zxysdm | varchar(14) | 中心医师代码 |
| 🔗 zxksdm | varchar(14) | 中心科室代码 |
| ipaddress | ut_mc32 | IP地址 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_ZCBMK

**用途**: 职称编码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 职称编码 |
| name | ut_mc16 | 职称名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## czryk

**用途**: 操作员编码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 操作员编码 |
| name | ut_name | 操作员名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zgbm | ut_czyh | 职工编码 |
| passwd | ut_mc32 | 密码 |
| 🔗 gwdm | varchar(255) | 岗位代码 |
| gzbz | ut_bz | 工作标志 |
| jrsj | ut_rq16 | 进入时间 |
| bdsj | ut_rq16 | 登记时间 |
| menu | ut_menu | 当前菜单 |
| wldz | ut_mc32 | 网卡地址 |
| szry | ut_czyh | 设置人员 |
| isdl | ut_bz | 是否登陆(0：不能，1：登陆) |
| ks_id | ut_ksdm | 科室代码 |
| ks_mc | ut_mc32 | 科室名称 |
| bq_id | ut_ksdm | 病区代码 |
| bq_mc | ut_mc32 | 病区名称 |
| memo | ut_memo | 备注 |
| zyyzshqx | ut_bz | 住院医嘱二审权限 0 不具有, 1 具有 |
| zxtqx | ut_bz | 子系统权限标志 |
| 🔗 zxtdm | varchar(255) | 子系统代码 |

### 索引

`idx_py`(py), `idx_wb`(wb), `idx_zgbm`(zgbm)

---

## YY_KSBQDYK

**用途**: 科室病区对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| cws | int | 床位数 |

---

## orep_node


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| nodeid | ut_xh9 | 节点唯一标识 |
| nodename | varchar(50) | 节点名称 |
| nodeparent | ut_xh9 | 上一级节点编号，0则表示无上级节点，本身是模板集，即最顶层 |

### 索引

`idx_nodeparent`(nodeparent)

---

## orep_mb


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbid | ut_xh9 | 报表模板唯一标识 |
| nodeid | ut_xh9 | 节点号，同属一个报表模板的数据节点号相同 |
| mblx | varchar(10) | 模板信息类型，如“存储过程”、“参数”、“报表标题”等 |
| mbname | varchar(50) | 模板信息内容，如“usp_rybr”、“@bqbh”、“分病区入院病人                                       统计表”等。 |
| paralx | varchar(20) | 参数类型，如“数值型” |

### 索引

`idx_nodeid`(nodeid)

---

## orep_paralx


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lxid | ut_xh9 | 自定义类型唯一标识 |
| lxname | varchar(20) | 自定义类型名称，如“科室” |
| lxsql | varchar(200) | 检索数据所需的SQL语句 |
| lxhint | varchar(20) | 输入该参数值时要显示在窗口上的提示内容，如“请选择科室” |

---

## orep_parahint


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| hintid | ut_xh9 | 自定义提示唯一标识 |
| hintname | varchar(20) | 自定义提示的内容，，如“开始时间”等 |

---

## orep_temp


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| paraid | integer | - |
| paraname | varchar(20) | 参数名称 |
| paralx1 | varchar(20) | 基础类型只有数值型和字符型两种 |
| paralx2 | varchar(20) | 设置的类型 |
| paravalue | varchar(128) | 参数的具体值，(用户的输入) |
| czyh | ut_czyh | 操作员 |

---

## orep_qx


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gzgw | ut_dm2 | 岗位代码 |
| mbj_id | ut_xh9 | 模板集代码 |
| mbj_default | ut_bz | 是否为默认模板1是0否 |

### 索引

`idx_gzgw`(gzgw)

---

## YY_MAIL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 senddate | ut_rq16 | - |
| sendto | ut_mc64 | - |
| sendmessage | varchar(255) | - |

---

## YY_CZLOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| tabname | ut_mc32 | 操作表名 |
| field_xh | ut_mc32 | 字段序号 |
| cznr | varchar(1000) | 操作内容 |

### 索引

`idx_czrq`(czrq), `idx_tabname`(tabname)

---

## YY_XTZTK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 xtdldm | char(1) | 系统大类代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 启动清算操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| czbz | ut_bz | 操作标志 0:结算，1：台帐生成 2：对帐操作,3系统维护(xtdldm=0时有效) |
| wcbz | ut_bz | 完成标志 0:加标志 1：正在工作 2：工作完成 3：工作失败 |
| memo | ut_memo | - |

### 索引

`idx_xtdldm`(ksdm,xtdldm)

---

## YY_JZMBK

**用途**: 结账模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 模板项编码 |
| name | ut_mc32 | 模板项名称 |
| ybdmjh | varchar(255) | 医保代码集合 |
| xtbz | ut_bz | 系统标志0挂号，1收费，2住院 |

---

## YY_YYDMK

**用途**: 原因代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 原因代码 |
| name | ut_mc64 | 原因名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lb | ut_bz | 类别 0:药品报损 1:药品退货 2:药品报溢 3:药品出库(科室发药) 4:物资报损 5:门诊退药原因 6:药房拒绝退药原因,7:发药药品作废原因 |
| memo | ut_memo | - |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YB_BRXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | numeric(12 | - |
| cardtype | int | 卡类别, 1 磁卡;2 保障卡 |
| cardno | varchar(63) | 卡号 |
| hzxm | varchar(32) | 姓名 |
| sex | varchar(2) | 性别 |
| sfzh | varchar(18) | 身份证号 |
| lxdz | varchar(64) | 联系地址 |
| lxdh | varchar(16) | 联系电话 |
| lxyb | varchar(16) | 联系邮编 |
| zdbm | varchar(11) | 诊断编码 |
| 🔗 dbdm | varchar(1) | 大病代码 |
| zhbz | varchar(16) | 账户标志 |
| djlb | int | 登记类别,0 未登记;1 家床;2 急观;3 住院;4 大病 |
| djh | varchar(16) | 登记号, 急观号和住院号(病历号) |
| 📅 ksrq | varchar(8) | 开始日期  yyyymmdd |
| 📅 jsrq | varchar(8) | 结束日期  家床时需要 |
| dnzhye | money | 当年账户余额 |
| lnzhye | money | 历年账户余额 |
| djyy | varchar(20) | 登记医院 |
| djyymc | varchar(60) | 登记医院名称 |
| jszt | ut_bz | 结算状态0:正常,1:已结算,2撤销结算 |
| xjljje | money | 现金累计金额 |
| tcljje | money | 统筹累计金额 |
| fjljje | money | 附加累计金额 |

### 索引

`idx_cardno`(cardno)

---

## YB_JSXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 jsxh | varchar(34) | 结算序号 |
| zxlsh | varchar(16) | 中心流水号 |
| cardno | varchar(63) | 卡号 |
| dnzhye | money | 当年账户余额 |
| lnzhye | money | 历年账户余额 |
| zje | money | 当前结算的总金额 |
| qfdnzhzf | money | 起负当年账户支付 |
| qflnzhzf | money | 起负历年账户支付 |
| qfxjzf | money | 起负现金支付 |
| tclnzhzf | money | 统筹历年账户支付 |
| tcxjzf | money | 统筹现金支付 |
| tczf | money | 统筹支付 |
| fjlnzhzf | money | 附加历年账户支付 |
| fjxjzf | money | 附加现金支付 |
| dffjzf | money | 地方附加支付 |
| ⚠️ jlzt | ut_bz | 记录状态0=正常，1=退款 |

### 索引

`idx_cardno`(cardno), `idx_zxlsh`(zxlsh)

---

## YY_MIGRATE_TABLE


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| table_name | ut_mc64 | - |
| table_title | ut_mc32 | - |

---

## YY_DATABASES


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| rundatabase | ut_mc32 | 当前运行库 |
| historydatabase | ut_mc32 | 历史运行库 |
| hisviewdatabase | ut_mc32 | 历史view库 |
| view_bz | ut_bz | view创建标志 1:创建 |
| data_bz | ut_bz | 历史表创建标志1:创建 |

---

## YY_MIGRATE_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | - |
| 📅 zxrq | ut_rq16 | 执行日期 |
| czyh | ut_czyh | 操作员 |
| 📅 startrq | ut_rq16 | 迁移操作持续开始时间 |
| 📅 endrq | ut_rq16 | 迁移操作持续结束时间 |
| 📅 fromrq | ut_rq16 | 迁移数据开始日期 |
| 📅 torq | ut_rq16 | 迁移数据结束日期 |
| jsbz | ut_bz | 结束标志：0：失败  1：全部成功 |
| xtbz | ut_bz | 系统标志：0：门诊  1：住院 |

---

## YY_MIGRATE_LOG_MX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| log_xh | ut_xh9 | yy_migrate_log.xh |
| table_name | ut_mc64 | 表名 |
| issucceed | ut_bz | 成功标志 |

---

## YY_CKFBDYK

**用途**: 磁卡费别对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 编号 |
| name | ut_mc16 | 卡名 |
| fbjh | varchar(1024) | 费别集合"01","02","03" 表示 |
| xtbz | ut_bz | 系统标志0：门诊 1：住院 |
| memo | ut_memo | - |
| ybjkid | ut_bz | - |
| dkbz | ut_bz | 多卡标志字段0 无1 多张卡 |
| maincardtype | ut_dm2 | 主要院内流通卡卡类型字段 |
| maincardname | ut_dm2 | 主要院内流通卡卡类型说明字段 |

---

## YY_MODULES


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| module_name | ut_mc64 | - |
| memo | ut_memo | - |

---

## YY_MODULE_TABLE


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| table_name | ut_mc64 | - |
| module_name | ut_mc64 | - |
| memo | ut_memo | - |

---

## YY_MODULE_PROC


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| proc_name | ut_mc64 | - |
| module_name | ut_mc64 | - |
| memo | ut_memo | - |

---

## YY_TABLES


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| table_name | ut_mc64 | - |
| table_descript | ut_mc64 | - |
| memo | ut_memo | - |

---

## YY_PROCS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| proc_name | ut_mc64 | - |
| proc_descript | ut_mc64 | - |
| memo | ut_memo | - |

---

## YY_PROC_TABLE


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| proc_name | ut_mc64 | - |
| table_name | ut_mc64 | - |
| memo | ut_memo | - |

---

## YY_HOSPITALS

**用途**: 特殊医院列表，版本控制用


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | int | - |
| name | ut_mc64 | - |
| region_id | ut_dm12 | - |
| memo | ut_memo | - |

---

## YY_REGIONS

**用途**: 地区，版本控制用


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | - |
| name | ut_mc64 | - |
| ss_id | ut_dm12 | - |
| memo | ut_memo | - |

---

## YY_JOBS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sql | varchar(255) | 任务执行采用的sql语句 |
| note | varchar(255) | 任务说明 |
| bz | ut_bz | 0:前半夜任务 1:后半夜任务 |

---

## YY_LCSFXMK

**用途**: 临床收费项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 临床项目代码 |
| name | ut_mc64 | 临床项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| xmdj | ut_money | 项目单价 |
| 🔗 zxmdm | ut_xmdm | 主项目代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| 🔗 xmdm | ut_xmdm | 项目输入码 |
| xmlb | ut_bz | 项目类别 |
| yjml_id | ut_bz | 一级目录id |
| ejml_id | ut_bz | 二级目录id |
| sjml_id | ut_bz | 三级目录id |
| yjml_mc | ut_mc32 | 一级目录名称 |
| ejml_mc | ut_mc32 | 二级目录名称 |
| sjml_mc | ut_mc32 | 三级目录名称 |
| node_id | ut_bz | 所属目录id ，用于区别临床项目库的层次关系 |
| syfw | ut_bz | 使用范围(0全部1门诊2住院) |
| isqfkz | ut_bz | 欠费控制标志(0不控制1控制) |
| xmdw | ut_unit | 项目单位 |
| czyh | ut_czyh | 操作员 |
| ldxmzh | ut_mc32 | 联动项目组号 |
| isextend | ut_bz | 在医技接口调用中是否扩展，0：不显示明细 1：显示明细 |
| xsbl | ut_zfbl | 显示比例 |
| sfbl | ut_zfbl | - |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_LCSFXMDYK

**用途**: 临床收费项目对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 lcxmdm | ut_xmdm | 临床项目代码YY_LCSFXMK.id |
| 🔗 xmdm | ut_xmdm | 项目代码YY_SFXXMK.id |
| xmsl | ut_sl10 | 项目数量 |
| 🔗 dxmdm | ut_kmdm | 所属大项目 |
| memo | ut_memo | 备注 |
| pos | int | 记录位置   1开始 >1中间 1000结束  0只有一条 |

---

## YB_DZJGK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 dzrq | ut_rq8 | 对帐日期 |
| dzzt | ut_dm2 | 对帐状态 |
| dnzhzfje | ut_je14 | - |
| lnzhzfje | ut_je14 | - |
| xjzfje | ut_je14 | - |
| tczfje | ut_je14 | - |
| dffjzfje | ut_je14 | - |

---

## YB_DZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_YYJQK

**用途**: 医院机器库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 机器名 |
| ip | varchar(16) | ip地址 |
| netaddr | ut_mc32 | 网卡地址 |
| com_mc | ut_mc32 | 网络机器名 |
| 🔑 ksdm | ut_ksdm | 科室编码 |
| ksmc | ut_mc32 | 科室名称 |
| 🔗 bqdm | ut_ksdm | 病区编码 |
| bqmc | ut_mc32 | 病区名称 |
| jqwz | ut_mc32 | 机器位置 |
| lb | char(1) | 类别0：药房 1：药库 2：病区 |
| memo | ut_memo | 备注 |

---

## YY_YBREP1

**用途**: 沪医保1号表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| NAME | char(32) | - |
| BXID | CHAR(18) | - |
| YBID | char(17) | - |
| KSID | char(5) | - |
| KSNA | char(10) | - |
| JZDATE | char(8) | - |
| JZNUM | numeric(2) | - |
| GRXZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| GRXJ | numeric(10 | - |
| GRZFD | numeric(10 | - |
| GRZFL | numeric(10 | - |
| FJBX | numeric(10 | - |
| FY00 | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jzdate`(JZDATE)

---

## YY_YBREP2

**用途**: 沪医保2号表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| NAME | char(32) | - |
| BXID | CHAR(18) | - |
| YBID | char(17) | - |
| KSID | char(5) | - |
| KSNA | char(10) | - |
| JZDATE | char(8) | - |
| JZNUM | numeric(2) | - |
| DBXM | CHAR(1) | - |
| GRXZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| GRXJ | numeric(10 | - |
| TCZF | numeric(10 | - |
| GRZFL | numeric(10 | - |
| FJBX | numeric(10 | - |
| FY00 | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jzdate`(JZDATE)

---

## YY_YBREP3

**用途**: 沪医保3号表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jsrq | char(16) | - |
| ZYID | char(10) | - |
| NAME | char(32) | - |
| BXID | char(18) | - |
| YBID | char(17) | - |
| CYDATE | char(8) | - |
| ZYDNUM | numeric(10 | - |
| ZYJGBZ | char(1) | - |
| KSID | CHAR(5) | - |
| KSNA | char(10) | - |
| GRXZ | char(1) | - |
| TOTFY | numeric(10 | - |
| GRXJD | numeric(10 | - |
| GRXJQ | numeric(10 | - |
| TCZF | numeric(10 | - |
| GRZFLD | numeric(10 | - |
| GRZFLQ | numeric(10 | - |
| FJBX | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| FY11 | numeric(10 | - |
| FY12 | numeric(10 | - |
| FY13 | numeric(10 | - |
| FY14 | numeric(10 | - |
| FY15 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jsrq`(jsrq)

---

## YY_YBREP4

**用途**: 沪医保4号表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| NAME | char(32) | - |
| BXID | CHAR(18) | - |
| YBID | char(17) | - |
| KSID | char(5) | - |
| KSNA | char(10) | - |
| JZDATE | char(8) | - |
| JZNUM | numeric(2) | - |
| GRXZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| FY11 | numeric(10 | - |
| FY00 | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jzdate`(JZDATE)

---

## YY_YBREP5

**用途**: 沪医保5号表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jsrq | char(16) | - |
| ZYID | char(10) | - |
| NAME | char(32) | - |
| BXID | char(18) | - |
| YBID | char(17) | - |
| CYDATE | char(8) | - |
| ZYDNUM | numeric(10 | - |
| ZYJGBZ | char(1) | - |
| KSID | CHAR(5) | - |
| KSNA | char(10) | - |
| GRXZ | char(1) | - |
| TOTFY | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| FY11 | numeric(10 | - |
| FY12 | numeric(10 | - |
| FY13 | numeric(10 | - |
| FY14 | numeric(10 | - |
| FY15 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jsrq`(jsrq)

---

## YY_YBREP6

**用途**: 沪医保6号表(个体)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| NAME | char(32) | - |
| BXID | CHAR(18) | - |
| YBID | char(17) | - |
| KSID | char(5) | - |
| KSNA | char(10) | - |
| JZDATE | char(8) | - |
| JZNUM | numeric(2) | - |
| GRXZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| GRXJ | numeric(10 | - |
| GRZFD | numeric(10 | - |
| GRZFL | numeric(10 | - |
| TCZF | numeric(10 | - |
| FY00 | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jzdate`(JZDATE)

---

## YY_YBREP7

**用途**: 沪医保7号表(个体)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| NAME | char(32) | - |
| BXID | CHAR(18) | - |
| YBID | char(17) | - |
| KSID | char(5) | - |
| KSNA | char(10) | - |
| JZDATE | char(8) | - |
| JZNUM | numeric(2) | - |
| DBXM | CHAR(1) | - |
| GRXZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| GRXJ | numeric(10 | - |
| TCZF | numeric(10 | - |
| GRZFL | numeric(10 | - |
| FY00 | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jzdate`(JZDATE)

---

## YY_YBREP8

**用途**: 沪医保8号表(个体)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jsrq | char(16) | - |
| ZYID | char(10) | - |
| NAME | char(32) | - |
| BXID | char(18) | - |
| YBID | char(17) | - |
| CYDATE | char(8) | - |
| ZYDNUM | numeric(10 | - |
| ZYJGBZ | char(1) | - |
| KSID | CHAR(5) | - |
| KSNA | char(10) | - |
| GRXZ | char(1) | - |
| TOTFY | numeric(10 | - |
| GRXJD | numeric(10 | - |
| GRXJQ | numeric(10 | - |
| TCZF | numeric(10 | - |
| GRZFLD | numeric(10 | - |
| GRZFLQ | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| FY11 | numeric(10 | - |
| FY12 | numeric(10 | - |
| FY13 | numeric(10 | - |
| FY14 | numeric(10 | - |
| FY15 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jsrq`(jsrq)

---

## YY_YBREP9

**用途**: 沪医保9号表(个体)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| NAME | char(32) | - |
| BXID | CHAR(18) | - |
| YBID | char(17) | - |
| KSID | char(5) | - |
| KSNA | char(10) | - |
| JZDATE | char(8) | - |
| JZNUM | numeric(2) | - |
| GRXZ | CHAR(1) | - |
| ZTBZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| FY11 | numeric(10 | - |
| FY00 | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jzdate`(JZDATE)

---

## YY_YBREP10

**用途**: 沪医保10号表(个体)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jsrq | char(16) | - |
| ZYID | char(10) | - |
| NAME | char(32) | - |
| BXID | char(18) | - |
| YBID | char(17) | - |
| CYDATE | char(8) | - |
| ZYDNUM | numeric(10 | - |
| ZYJGBZ | char(1) | - |
| KSID | CHAR(5) | - |
| KSNA | char(10) | - |
| GRXZ | CHAR(1) | - |
| ZTBZ | CHAR(1) | - |
| TOTFY | numeric(10 | - |
| FY01 | numeric(10 | - |
| FY02 | numeric(10 | - |
| FY03 | numeric(10 | - |
| FY04 | numeric(10 | - |
| FY05 | numeric(10 | - |
| FY06 | numeric(10 | - |
| FY07 | numeric(10 | - |
| FY08 | numeric(10 | - |
| FY09 | numeric(10 | - |
| FY10 | numeric(10 | - |
| FY11 | numeric(10 | - |
| FY12 | numeric(10 | - |
| FY13 | numeric(10 | - |
| FY14 | numeric(10 | - |
| FY15 | numeric(10 | - |
| ZDICD9 | char(11) | - |
| ZDNAME | char(20) | - |
| BJQK | CHAR(1) | - |
| DAA | CHAR(7) | - |
| YYID | CHAR(9) | - |

### 索引

`idx_jsrq`(jsrq)

---

## YY_XMMBLBK

**用途**: 项目模板类别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | smallint | 模板类别 |
| name | varchar(32) | 类别名称 |

---

## YY_XMMBK

**用途**: 项目消耗模板


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 模板序号 |
| name | ut_mc32 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| mblb | ut_bz | YY_XMMBLBK.lb |

---

## YY_XMMBMXK

**用途**: 项目消耗模板明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| 🔑 id | ut_xmdm | 项目代码 |
| name | ut_mc32 | 项目名称 |

---

## YY_YBJYMX

**用途**: 上海医保交易明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zxlsh | ut_lsh | 中心交易流水号 交易确认应答返回的流水号 |
| 🔗 yydm | varchar(11) | 医疗机构代码 |
| cardno | ut_cardno | 社保卡（医保卡）卡号 |
| zhbz | ut_zhbz | 帐户标志 |
| brlx | ut_dm2 | 病人类型	0：一般病人  1：工伤  2：职业病 |
| jzcs | numeric(10 | 就诊次数或本次结算住院天数 |
| 📅 jsrq | ut_rq16 | 结帐中心端返回时间	格式：“yyyymmdd/hhnnss/”，中心交易的时间 |
| jslx | ut_dm4 | 结算类型标志110=门诊挂号120=门诊结算210=急诊挂号220=急诊结算410=家床结算510=急观结算610=住院结算 |
| zje | ut_je10 | 交易费用总额 |
| dnzhzf | ut_je10 | 当年帐户支付数：门急诊 |
| lnzhzf | ut_je10 | 历年帐户支付数：门急诊 |
| zfdxjzf | ut_je10 | 自负段现金支付数：门急诊 |
| qfdxjzf | ut_je10 | 起付段现金支付数：住院、急观 |
| qfdzhzf | ut_je10 | 起付段帐户支付数：住院、急观 |
| tcxjzf | ut_je10 | 统筹段现金支付数：住院、急观、家床、大病、个保门急诊 |
| tczhzf | ut_je10 | 统筹段帐户支付数：住院、急观、家床、大病 |
| tczf | ut_je10 | 统筹支付数：住院、急观、家床、大病、个保门急诊 |
| fjxjzf | ut_je10 | 附加段现金支付数：除个保外 |
| fjzhzf | ut_je10 | 附加段帐户支付数：除门急诊、个保外 |
| fjzf | ut_je10 | 地方附加支付数：除个保外 |
| ybjsje | ut_je10 | 医保结算范围费用总额 |
| fybjsje | ut_je10 | 非医保结算范围个人自费 |
| yblx | varchar(1) | 适用医保办法 	0：城保、1：个保 |
| fph | ut_mc32 | 打印发票编号 |
| tfbz | ut_bz | 收费、退费标志	1：收费   2：退费 |
| 📅 ksrq | ut_rq8 | 结算开始日期：门急诊、门诊大病为处方日期；家床为建床开始日期；住院(急观)为入院（观）结算开始日期	格式：YYYYMMDD |
| jssjh | ut_sjh | 结算收据号SF_BRJSK.sjh |
| 🔑 jsxh | ut_xh12 | 结算序号ZY_BRJSK.xh |
| jslsh | ut_lsh | 计算流水号 |
| ybjszt | ut_bz | 1预结算,2结算 |
| ghf | ut_je10 | 挂号费 |
| zyf | ut_je10 | 住院费 |
| zlf | ut_je10 | 诊疗费 |
| zlf1 | ut_je10 | 治疗费 |
| hlf | ut_je10 | 护理费 |
| ssclf | ut_je10 | 手术材料费 |
| jcf | ut_je10 | 检查费 |
| hyf | ut_je10 | 化验费 |
| spf | ut_je10 | 摄片费 |
| tsf | ut_je10 | 透视费 |
| sxf | ut_je10 | 输血费 |
| syf | ut_je10 | 输氧费 |
| xyf | ut_je10 | 西药费 |
| zcyf | ut_je10 | 中成药费 |
| cyf | ut_je10 | 中草药费 |
| qtf | ut_je10 | 其他费 |
| gbbz | ut_bz | 干保标志 |
| pzh | ut_pzh | 干保保健号 |
| gbfwje | ut_money | 干保范围金额(自费1) |
| gbfwwje | ut_money | 干保范围外金额(自费2) |
| gbfwgrzf | ut_money | 干保范围内个人现金支付 |
| gbfwgbzf | ut_money | 干保范围内干保支付 |
| jmjsbz | ut_bz | 减免标志(0-正常结算，1-医保减免，2-财政减免) |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YY_LXDZK

**用途**: 病人联系地址库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| name | ut_mc64 | 体位名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| qxbm | ut_dqdm | - |
| create | index | - |
| create | index | - |

---

## YY_CLDYK

**用途**: 卫生材料对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xmdm | 项目代码(YY_SFXXMK.id) |
| name | ut_mc64 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| wzxh | ut_xh12 | 材料序号(WZ_WZPMDMK.wzxh) |
| xxh | ut_xh12 | 物资信息号(WZ_WZGGDMK.xxh) |
| 🔗 wzdm | ut_wzdm | 材料代码 |
| wzmc | ut_mc64 | 材料名称 |
| zxdw | ut_unit | 最小单位 |
| dysl | ut_sl10 | 对应数量 |
| sybz | ut_bz | 使用标志(0：停用,1：使用) |
| memo | ut_memo | 备注 |

---

## YY_CLXSK

**用途**: 科室材料系数库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_ksdm | 库房代码 |
| 🔗 zldm | ut_dm2 | 账类代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| wzxh | ut_xh12 | 材料序号（WZ_WZPMDMK.wzxh） |
| 🔗 wzdm | ut_wzdm | 材料代码 |
| wzmc | ut_mc64 | 材料名称 |
| zxdw | ut_unit | 最小单位 |
| brsl | ut_sl10 | 病人每月消耗数量 |
| bqsl | ut_sl10 | 病区（科室）每月消耗数量 |
| sybz | ut_bz | 使用标志(0：停用,1：使用) |
| kslb | ut_bz | 科室类别（0：门诊，1：住院） |
| memo | ut_memo | 备注 |

---

## YY_YLJYJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ylcardno | ut_mc32 | 卡号 |
| 🔑 patid | ut_xh12 | 门诊病人patid |
| ylkje | ut_money | 银联卡支付金额 |
| 📅 jyrq | ut_rq16 | 交易日期 |
| ylksqxh | ut_lsh | 银联卡交易申请序号 ys+ghsjh |
| ylkzxlsh | ut_lsh | 银联卡交易中心流水号 |
| ⚠️ jlzt | ut_bz | 0冻结，1消费，2被取消，3取消 |
| qxxh | ut_xh12 | 取消序号（jlzt=3时） |
| sjh | ut_sjh | 收据号 |
| lybz | ut_bz | 来源标志0:SF_BRJSK, 1:YY_JZBRYJK |
| yjjxh | ut_xh12 | 预交金序号 |

---

## YYT_MNJLK

**用途**: 模拟前置机程序


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssqxh | ut_lsh | 计算申请序号 |
| zxlsh | ut_lsh | 中心流水号 |
| yyjylb | ut_bz | 医院交易类别 |
| jyje | ut_money | 交易金额 |
| jyzd | ut_dm12 | 交易终端 |
| jysj | ut_rq16 | 交易时间 |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_bz | 卡类别,决定了是否允许预授(0 一般, 1 预授卡) |
| zhxx | ut_memo | 账户信息 |
| ⚠️ jlzt | ut_bz | 记录状态	0,正常 1,红冲,2被红冲 |
| hcxh | ut_xh12 | 红冲序号 |

---

## YY_YYTQDK

**用途**: 银医通签到库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| czyh | ut_czyh | 操作员号 |
| zdh | ut_mc32 | 签到类型0:门诊1:住院 |
| qdsj | ut_rq16 | 签到时间 |
| qtbz | ut_bz | 签退标志0未签退1已签退 |

---

## YY_YLJYLSK

**用途**: 代币卡分类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ylcardno | ut_mc32 | 卡号 |
| ylkje | ut_money | 银联卡支付金额 |
| 📅 jyrq | ut_rq16 | 交易日期 |
| ylksqxh | ut_lsh | 银联卡交易申请序号 |
| ylkzxlsh | ut_lsh | 银联卡交易中心流水号 |
| ⚠️ jlzt | ut_bz | 0初始插入 1银联交易成功 |
| if | not | - |

---

## YY_CARDFLK

**用途**: 代币卡分类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kdm | ut_dm2 | 卡代码 |
| kmc | ut_name | 卡代码名称 |
| cardtype | ut_dm2 | 卡类型 1磁卡，3IC卡 |
| xq | int | 有效期 |
| yz | ut_je14 | 卡原值 |
| czbz | ut_bz | 充值标志  0充值,1 不充值 |
| czsx | ut_je14 | 充值上限 |
| czxx | ut_je14 | 充值下限 |
| czsj | int | 充值年限 |
| yhbz | ut_bz | 优惠标志  0优惠,1 不优惠 |
| yhfs | ut_bz | 优惠方式  0 总金额优惠 1 明细项目优惠 |
| yhsj | int | 优惠年限 |
| yhbl | int | 优惠比例(总金额) |
| ispass | ut_bz | 密码标志  0 有密码 1 无密码 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| bjje | ut_je14 | 报警金额0表示不控制 |
| mftjcs | integer | 免费体检次数 |
| zkrs | integer | 子卡人数（0表示不控制） |

---

## YY_CARDXMK

**用途**: 代币卡对应项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kdm | ut_dm2 | 卡代码 |
| 🔗 idm | ut_xh9 | 药品代码 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| name | ut_mc32 | 项目名称 |
| yhbl | ut_zfbl | 优惠比例 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |

---

## YY_BRDYLYK

**用途**: 病人地域来源库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_qxdm | 地域代码 |
| name | ut_mc16 | 地域名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| yzbm | ut_dm12 | 邮政编码 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_PACKVERTHIS

**用途**: 系统升级表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| updxh | ut_xh9 | 序号 |
| packver | Varchar(20) | 包版本号 |
| packprever | Varchar(20) | 包前版本号 |
| 📅 verreleasedate | Varchar(16) | 版本发布日期 |
| issybasever | char(1) | 是否sybase版本 |
| description | varchar(40) | 描述 |
| opcode | varchar(10) | 操作员 |
| opname | varchar(20) | 操作员名 |
| optime | varchar(16) | 操作时间 |
| upflag | int | 升级的状态,0:开始,1:结束 |
| areacode | varchar(3) | 地区号 公共版为0 |
| hoscode | varchar(3) | 医院号 公共版为0 |
| create | index | - |
| create | index | - |

---

## YB_3QTFJLK

**用途**: 医保三期退费记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zxlsh | ut_lsh | 中心流水号 |
| cardno | ut_cardno | 社保卡（医保卡）卡号 |

---

## YY_SSYBJSK

**用途**: 实时医保计算库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | char(6) | 计算代码 |
| 🔗 ybdm | ut_ybdm | 关系代码 |
| gxid | char(6) | 关系代码 |
| jsfysx | ut_je14 | 费用上限 |
| jsfyxx | ut_je14 | 费用下限 |
| yzfbl | ut_zfbl | 药品自付比例 |
| zzfbl | ut_zfbl | 诊疗自付比例 |
| deje | ut_je14 | 定额 |
| jsgs | ut_mc64 | 计算公式 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## YY_MESSAGER


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | varchar(37) | 序号 |
| czyh | ut_czyh | 操作员号(发送人) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| title | varchar(100) | 消息标题 |
| msg | varchar(255) | 消息内容 |
| fsks | ut_ksdm | 发送科室代码 |
| jsks | varchar(255) | 接收科室代码 |
| jsry | varchar(255) | 接收人员代码 |
| ⚠️ jlzt | ut_bz | 0正常	，1 作废，3 已经察看 |
| fsbq | ut_ksdm | 发送病区代码 |
| jsbq | ut_ksdm | 接收病区代码 |
| rylb | int | 人员类别(转换成二进制后，分别对应对应YY_ZGBMK.zglb 的各种情况，对应位0表示不包括此类别，1表示包括此类别) |
| bfybz | ut_bz | 补摆药标志：1 |
| fyxx | ut_bz | 发药信息标志	0 n  ;  1 y |
| dybz | ut_bz | 打印标志   0：不打印   1：需打印（未打印状态）   -1:已打印 |
| jjbz | ut_bz | 加急标志   0：普通   1：加急 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YY_CONFIG_LOG

**用途**: YY_CONFIG_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 参数序号 |
| yconfig | varchar(2000) | 原设置参数值 |
| xconfig | varchar(2000) | 现设置参数值 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| create | clustered | - |

---

## YY_MNYBFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码 |
| ybsm | ut_mc32 | 医保说明 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 rqfldm | ut_dm2 | 人群分类代码yy_rqflk.id |
| rqflmc | ut_mc16 | 人群分类名称yy_rqflk.name |
| 🔗 ztqkdm | ut_dm2 | 职退情况代码yy_ztqkk.id |
| ztqkmc | ut_mc16 | 职退情况名称yy_ztqkk.name |
| 🔗 bjqkdm | ut_dm2 | 保健情况代码yy_bjqqk.id |
| bjqkmc | ut_mc16 | 保健情况名称yy_bjqqk.name |
| 🔗 tsrydm | ut_dm2 | 特殊人员代码yy_tsryk.id |
| tsrymc | ut_mc16 | 特殊人员名称yy_tsryk.name |
| hzlb | ut_dm2 | 患者类别代码 YY_HZLBK.id |
| hzlbmc | ut_mc16 | 患者类别名称 yy_hzlbk.name |
| 🔗 gwydm | ut_dm2 | 公务员代码yy_gwydmk.id  预留 |
| gwymc | ut_mc16 | 公务员代码YY_GWYDMK.name 预留 |
| pzlx | ut_dm2 | 凭证类型代码 YY_PZLXK.id |
| pzlxmc | ut_mc16 | 凭证类型名称 YY_PZLXK.name |
| 🔗 brlxdm | ut_dm2 | 病人类型代码 |
| brlxmc | ut_mc16 | 病人类型代码 |
| pzyxq | int | 凭证有效期 |
| ybbl | numeric(7 | 医保比例 |
| xtbz | ut_bz | 系统标志(0：门诊,1：住院) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效,1：停用) |
| zfbz | ut_bz | 比例标志( |
| zhbz | ut_bz | 0：无个人帐户，1：有个人账户，2：允许欠费 |
| fpsm | ut_mc64 | 发票说明 |
| qfje | ut_je10 | 默认起付金额 |
| jsfs | ut_bz | 0：按医保总额计算，1：按医保支付计算 |
| yztyx | ut_money | 停药线 |
| memo | ut_memo | 备注 |
| yxj | ut_bz | 优先级 |
| zzxstxbz | varchar(10) | 在职享受退休标志 0：非特殊待遇 1：在职享受退休待遇 |
| ybbfbz | varchar(32) | 医保办法标志 0：城保  1：个体医保  2：镇保 |
| 🔗 dyybdm | ut_ybdm | YY_YBFLK中的代码 |
| dyybsm | varchar(32) | 对应医保说明 |
| create | index | - |
| create | index | - |

---

## YY_ZWBMK

**用途**: 职务编码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 职务编码 |
| name | ut_mc16 | 职称名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_XTTSPZK

**用途**: 系统提示配置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xxid | ut_xh12 | 信息唯一标识 |
| 🔗 xxdm | ut_xh12 | 信息代码 |
| xxmc | ut_mc64 | 信息名称 |
| xxsql2 | varchar(8000) | 信息对应的sql语句(查询将要工作的详细信息) |
| dydll | ut_mc32 | 调用的dll名称 |
| ychs | ut_mc32 | 引出函数的名字 |
| jbbz | int | 级别标志 |

### 索引

`index_xxid`(xxid)

---

## YY_BRCWFXE

**用途**: (病人床位费限额设置)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码(YY_YBFLK.ybdm) |
| xmxe | ut_sl10 | 项目限额 |
| memo | ut_mc32 | 药品标志(0药品1项目) |

---

## YY_YS_BQKSDYK

**用途**: (医生对应病区科室设置)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| bz | ut_bz | 标志(0科室1病区) |
| memo | ut_memo | 备注 |
| create | index | - |

---

## YY_SFXXMBMK

**用途**: (收费小项目别名库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 项目代码 |
| bmmc | ut_mc32 | 别名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | memo |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_FRMCTRLSHOW


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dllname | ut_mc32 | dll名称 |
| frmname | ut_mc32 | 表单名称 |
| ctrlname | ut_mc32 | 控件名称 |
| clsname | ut_mc32 | 控件类名 |
| isshow | ut_bz | 是否显示(0不显示1显示) |
| memo | ut_mc64 | 备注 |

### 索引

`idx_dllname`(dllname)

---

## YY_YLMFL

**用途**: (药理码)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ylmfl | ut_xmdm | 药理码分类 |
| ylmsm | ut_mc32 | 药理码分类说明 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_ZCYPDYK

**用途**: 职称药品对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | integer | 系统类别0：全院1：门诊2：住院 |
| 🔗 zcdm | ut_dm2 | 职称代码 |
| ypbz | ut_bz | 药品标志(VW_YPXMFLK.ypbz:0否1是) |
| 🔗 fldm | ut_fldm | 分类代码(VW_YPXMFLK.id) |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |
| 🔗 sxybdm | ut_ybdm | 受限医保代码 YY_YBFLK.ybdm |

---

## YY_ZDYPDYK

**用途**: 诊断药品对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | integer | 系统类别0：全院1：门诊2：住院 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| ypbz | ut_bz | 药品标志(VW_YPXMFLK.ypbz:0否1是) |
| 🔗 fldm | ut_fldm | 分类代码(VW_YPXMFLK.id) |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |
| 🔗 sxybdm | ut_ybdm | 受限医保代码 YY_YBFLK.ybdm |

---

## YY_KSYPDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | integer | 系统类别0：全院1：门诊2：住院 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ypbz | ut_bz | 药品标志(VW_YPXMFLK.ypbz:0否1是) |
| 🔗 fldm | ut_fldm | 分类代码(VW_YPXMFLK.id) |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |
| 🔗 sxybdm | ut_ybdm | 受限医保代码 YY_YBFLK.ybdm |

---

## YY_YBYPDYK

**用途**: 病人类型对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | integer | 系统类别0：全院1：门诊2：住院 |
| 🔗 ybdm | ut_ybdm | 医保代码 YY_YBFLK.ybdm |
| ypbz | ut_bz | 药品标志(VW_YPXMFLK.ypbz:0否1是) |
| 🔗 fldm | ut_fldm | 分类代码(VW_YPXMFLK.id) |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |

---

## YY_LCSFXMNODEK

**用途**: 临床收费项目目录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 代码 |
| name | ut_mc32 | 目录名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| subid | ut_xh9 | 上级 |
| node | ut_bz | 目录级别(0,1,2..n) |
| memo | ut_memo | 备注 |

---

## YY_YS_CFDLXZL

**用途**: 处方大类限制库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xzlb | ut_bz | 限制标志(1 限制处方帖数 2 药品限额) |
| 🔗 dldm | ut_kmdm | 大项代码 |
| name | ut_mc16 | 大项名称 |
| value | ut_sl10 | 限制内容 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |
| memo | ut_memo | 备注 |

---

## YY_YS_CFDLXZL

**用途**: 处方大类限制库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xzlb | ut_bz | 限制标志(1 限制处方帖数 2 药品限额) |
| ypbz | ut_bz | 药品标志(0 其他 1 西药费 2 中成药费药费 3草药费) |
| value | ut_sl10 | 限制内容 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |
| memo | ut_memo | 备注 |

---

## YY_IPADDRESS

**用途**: 工作岗位权限划分


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ipaddress | char(15) | - |
| computergroup | varchar(20) | - |
| computername | varchar(20) | - |
| memo | varchar(20) | - |
| gentime | datetime | - |
| if | not | - |

---

## gzgwhf

**用途**: 工作岗位权限划分


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 岗位代码 |
| name | ut_mc16 | 岗位名称 |
| gwqxjh | varchar(800) | 岗位权限集合 |
| ryjh | varchar(800) | 主管权限人员集合 |
| memo | ut_memo | 备注 |

---

## YY_ZYZXK

**用途**: 中医证型库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 证型代码 |
| name | ut_mc32 | 证型名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| bzlb | ut_dm4 | 病种类别 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |
| memo | ut_memo | 备注 |

---

## YY_PROBLEMDJK

**用途**: 问题汇总


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| djid | ut_czyh | 登记工号 |
| djname | ut_name | 登记者姓名 |
| 📅 djrq | ut_rq16 | 登记日期 |
| 📅 wtrq | ut_rq16 | 问题发生日期 |
| wtmk | ut_mc64 | 问题模块描述 |
| wtnr | text | 问题内容 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| mkid | ut_dm4 | 问题模块id |
| create | index | - |

---

## YY_PROBLEM_MK

**用途**: 问题模块


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 地区代码 |
| name | ut_mc32 | 地区名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_YEDJFMQK

**用途**: 分娩情况库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_YYBMK

**用途**: 医院编码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | - |
| create | index | - |
| create | index | - |

---

## YY_MENU_SHOWCOL

**用途**: 模块菜单的列显示设置表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| dll | ut_mc32 | dll名 menuregist.dll |
| proc_name | ut_mc32 | 入口函数名 menuregist.proc_name |
| grid_index | ut_bz | 第几个GRID,默认为0，主要处理第一个 |
| glbz | ut_bz | 管理标志0全院1本机 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_MENU_SHOWCOLMX

**用途**: 模块菜单的列显示设置明细表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| szxh | ut_xh9 | 设置序号YY_MENU_SHOWCOL.xh |
| col_name | ut_mc32 | 列名 |
| col_index | ut_bz | 列顺序 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## YY_ERROR

**用途**: 错误记录库，用来跟踪程序中出错的记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 rq | datetime | - |
| msg | varchar(1000) | - |
| create | clustered | - |

---

## YY_MXYPDYK

**用途**: 限制范围药品明细对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| xtbz | ut_bz | 系统标志 |
| fwlb | ut_bz | 范围类别 |
| fwvalue | ut_name | 范围值 |
| ypbz | ut_bz | 药品标志 |
| 🔗 fldm | ut_fldm | 分类代码 |
| 🔗 cd_idm | ut_xh9 | idm |
| 🔗 ypdm | ut_xmdm | 代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| sxbz | ut_bz | 受限标志0不受限1受限 |
| kzlx | ut_bz | 增加控制类别：0提示控制；1提示可选择继续 |
| czxz | ut_bz | 初诊病人限制（0不控制1提示2控制） |
| memo | ut_memo | 初诊限制提示内容 |
| 🔗 sxybdm | ut_ybdm | 受限医保代码 YY_YBFLK.ybdm |
| 🔗 sxybdm | ut_ybdm | 受限医保代码 YY_YBFLK.ybdm |
| jzxz | ut_bz | 初诊病人限制（0不控制1提示2控制3仅急诊可用） |
| memo1 | ut_memo | 急诊限制提示内容 |
| create | index | - |

---

## SF_HJGFK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | primary key |
| cfxhs | varchar(400) | -5,6,7,8 |
| cfbh | int | 处方编号 |
| bzdw | int | 包装单位 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | - |
| hzxm | ut_name | - |
| cfts | ut_sl10 | - |
| yf | ut_je14 | - |
| flf | ut_je14 | - |
| jgf | ut_je14 | - |
| hjf | ut_je14 | - |
| gtf | ut_je14 | - |
| 🔗 ysdm | varchar(24) | - |
| state | ut_bz | - |

---

## YY_YPXMYLFWK

**用途**: 药品项目用量范围库>病人类型


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 xmdm | ut_xmdm | 收费项目代码（默认为''） |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| tjts | ut_sl10 | 统计天数 |
| xzsl | ut_sl10 | 限制数量 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| dwlb | ut_bz | 单位类别(1药库单位，2门诊单位，3住院单位，5最小单位) |
| memo | ut_memo | 备注 |

---

## YY_NLDWK

**用途**: 年龄单位库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_name | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_MODIFYLOG

**用途**: (修改日志表)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| czry | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| czlb | ut_bz | 操作类别(0新增1修改2删除) |
| cztable | varchar(30) | 操作表 |
| czxh | varchar(50) | 操作序号 |
| czsm | text | 操作说明 |

---

## YY_BB_CZJLK

**用途**: 公共报表操作记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dll_mc | ut_mc32 | dll名称 |
| name_m | ut_mc32 | 模块主要说明(关于dll的说明) |
| proc_mc | ut_mc32 | 引出函数名称 |
| usp_mc | ut_mc32 | 执行存储过程名称 |
| name_d | ut_mc64 | 模块具体说明(关于usp的说明,外挂报表名称等) |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 czrq | ut_rq16 | 操作日期 |
| cz_detail | varchar(800) | 操作的具体内容 |
| memo | ut_memo | memo |

---

## YY_DPDYK

**用途**: 大屏和科室对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 dpdm | ut_dm2 | 大屏代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| lb | ut_bz | 科室类别:0预检，1医技 |

---

## YY_MESSAGE

**用途**: 公共消息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 接收操作员号 |
| czym | ut_name | 接收操作员名 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| fwbz | ut_bz | 0职工1科室2病区3全院 |
| msg | text | 内容 |
| ydbz | ut_bz | 阅读标志 |
| ipdz | ut_mc32 | IP地址 |
| fssj | ut_rq16 | 发送时间 |
| sendczyh | ut_czyh | 发送操作员号 |
| sendczym | ut_name | 发送操作员名 |
| lb | ut_dm2 | 类别 |

### 索引

`idx_czyh`(czyh), `idx_ksdm`(ksdm), `idx_bqdm`(bqdm), `idx_ipdz`(ipdz), `idx_ydbz`(ydbz), `idx_fssj`(fssj)

---

## YY_USERIP

**用途**: 用户公共IP信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| ipdz | ut_mc32 | IP地址 |

---

## YY_SFYJXMLB

**用途**: 收费项目一级类别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |

---

## YY_SFEJXMLB

**用途**: 收费项目二级类别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 代码 |
| name | ut_mc64 | 名称 |
| subid | ut_xmdm | 从属代码 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| subname | ut_mc64 | - |

---

## YY_YBYYSP

**用途**: 医保用药审批


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ybfl | ut_dm2 | YY_YBFLK.dyfl |
| fysm | ut_mc64 | YY_YBFLK.dyflsm |
| 🔗 idm | ut_xh9 | YK_YPCDMLK.idm或0 |
| 🔗 ypdm | ut_xmdm | YK_YPCDMLK.yfdm或YY_SFXXM.id |
| ypmc | ut_mc32 | YK_YPCDMLK.ypmc或YY_SFXXM.name |

---

## YY_BRSPXMK

**用途**: 医保审批信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | ZY_BRSYK.syxh |
| 🔑 jsxh | ut_xh12 | ZY_BRJSK.xh |
| sqry | ut_czyh | 申请医生 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| qrry | ut_czyh | 确认医生 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| spry | ut_czyh | 审批员 |
| 📅 sprq | ut_rq16 | 审批日期 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 项目代码 |
| sqsl | ut_sl10 | 申请数量 |
| spsl | ut_sl10 | 审批数量 |
| yyspsl | ut_sl10 | 已用审批数量 |
| sldw | ut_unit | 数量单位 |
| dwxs | ut_dwxs | 单位系数（是否要加？） |
| 🔗 yfdm | ut_ksdm | 药房代码（对药品有效） |
| spbh | ut_memo | 审批编号 |
| spbz | ut_bz | 1申请医生录入0主任确认1：审批通过2：审批执行 |
| spsm | ut_memo | 审批说明 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_JBXXSZ

**用途**: 病人基本信息设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| kjmc | ut_mc32 | 控件名称 |
| kjsm | ut_mc32 | 控件说明 |
| nextkj | ut_mc32 | 对应控件的下一个 |
| lrbz | char(2) | 必须录入标志 0：不是必须录入，1：必须录入 |
| tgbz | char(2) | 跳过标志 0：不跳，1：跳 |
| yxbz | char(2) | 有效标志（是否允许录入） 	0：无效，1：有效 |
| xtbz | ut_bz | 系统标志 0：门诊 1：住院 |
| kjmrz | varchar(50) | 控件默认值 |
| memo | ut_memo | - |

### 索引

`idx_yy_jbxxszkjmc`(kjmc), `idx_yy_jbxxszkjmc`(kjmc)

---

## YY_JBXXKJDY

**用途**: 病人基本信息控件对应


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| xtbz | varchar(10) | 系统分类，按模块分 例如1:挂号 2：收费....... |
| kjmc | ut_mc32 | 控件名称 |
| kjsm | ut_mc32 | 控件说明 |
| prevkj | ut_mc32 | 对应控件的前一个 |
| nextkj | ut_mc32 | 对应控件的下一个 |
| sjly | varchar(1000) | 数据来源 |
| kjlb | varchar(200) | 控件类别 |
| sjlb | ut_bz | 1 基本信息 2 凭证信息 |

### 索引

`idx_yy_jbxxkjdykjmc`(kjmc), `idx_yy_jbxxkjdykjmc`(kjmc)

---

## YY_BQGZLOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 shrq | ut_rq16 | 审核日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| lrz | ut_czyh | 录入人 |
| shr | ut_czyh | 审核人 |
| kfbc | ut_sl10 | 实际开放病床数 |
| brly | ut_sl10 | 本日留院 |
| brry | ut_sl10 | 本日入院 |
| brzr | ut_sl10 | 本日转入 |
| brcy | ut_sl10 | 本日出院 |
| brsw | ut_sl10 | 本日死亡 |
| brzc | ut_sl10 | 本日转出 |
| zrly | ut_sl10 | 昨日留院 |
| shbz | ut_bz | 审核标志	0:审核	1：未审核 |
| ⚠️ jlzt | ut_bz | 记录状态	0:有效	1:无效 |
| memo | ut_memo | 备注 |

---

## YY_BQRYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG.id) |
| hzxm | ut_name | 患者姓名 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## YY_BQCYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG.id) |
| hzxm | ut_name | 患者姓名 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## YY_BQZKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG.id) |
| hzxm | ut_name | 患者姓名 |
| yzkb | ut_ksdm | 原住科别 |
| zwkb | ut_ksdm | 转往科别 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## YY_GBYBJSK

**用途**: 干保医保计算


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | char(6) | 计算代码 |
| 🔗 ybdm | ut_ybdm | 关系代码 |
| gxid | char(6) | 关系代码 |
| jsfysx | ut_je14 | 费用上限 |
| jsfyxx | ut_je14 | 费用下限 |
| yzfbl | ut_zfbl | 药品自付比例 |
| zzfbl | ut_zfbl | 诊疗自付比例 |
| deje | ut_je14 | 定额 |
| jsgs | ut_mc64 | 计算公式 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## YY_GBTSSFXMK

**用途**: 干保特殊收费项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 xmdm | ut_xmdm | 收费项目代码 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| yhbl | ut_zfbl | 优惠比例 |
| zfbl | ut_zfbl | 自费比例 |
| memo | ut_memo | 备注 |
| txbl | ut_zfbl | 特需比例 |
| sxjg | ut_money | 上限价格 |

---

## YY_GBBRTSSFXMK

**用途**: 干保病人特殊收费项目设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtlb | ut_bz | 系统类别0：门诊，1住院 |
| brxh | ut_xh12 | 病人序号（门诊时为patid,住院为syxh） |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 xmdm | ut_xmdm | 收费项目代码 |
| yhbl | ut_zfbl | 优惠比例 |
| zfbl | ut_zfbl | 自费比例 |
| memo | ut_memo | 备注 |
| txbl | ut_zfbl | 特需比例 |
| sxjg | ut_money | 上限价格 |

---

## YY_BDYHKJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yllsh | ut_lsh | 银联流水号 |
| jssjh | ut_sjh | 收据号（SF_BRJSK.sjh 和 ZY_BRJSK.xh） |
| jyyhzh | varchar(19) | 交易银行账号 |
| jyje | ut_money | 交易金额 |
| yyqzjlsh | ut_lsh | 医院前置机的流水号 |
| 📅 skfrq | varchar(4) | 受卡方日期 mmdd |
| skfsj | varchar(6) | 受卡方时间 hhmmss |
| 📅 qsrq | varchar(4) | 清算日期mmdd |
| sqm | varchar(6) | 授权码 |
| 🔗 ydm | varchar(2) | 应答码 |
| shbh | varchar(15) | 商户编号 |
| pch | varchar(6) | 批次号：很重要，作为交易阶段标志;对帐阶段性标志 |
| sbkkh | varchar(9) | 社保卡号 |
| snrxx | varchar(10) | SNR信息 |
| zdbh | varchar(8) | 终端编号 |
| hzxm | varchar(18) | 患者姓名 |
| fph | varchar(18) | 发票号 |
| czyh | ut_czyh | 操作员号 |
| czyxm | ut_name | 操作员姓名 |
| 📅 czrq | varchar(19) | 操作日期时间 |
| fjxysj | varchar(25) | 附加响应数据 |
| mmbz | char(1) | 密码标志 |
| ⚠️ jlzt | ut_bz | 0有效，1退费原纪录 2退费红冲纪录 9作废 |
| snrjym | varchar(10) | snr信息校验码 |

---

## YY_BDYHKXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 医院内唯一号 |
| sbkh | varchar(9) | 社保卡号 |
| snrxx | varchar(10) | snr信息,相当于内卡号 |
| hzxm | varchar(18) | 患者姓名 |
| zzh | varchar(20) | 主账号 |
| mmbz | char(1) | 密码标志 0 ：不需要密码，1：需要密码 |
| syzt | ut_bz | 使用状态 0 待用 1 正在使用 2 作废,一个社保卡同时只能有一个syzt = 1 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| snrjym | varchar(10) | snr信息校验码 |
| xtbz | ut_bz | 系统标志 0 门诊  1住院 |
| cardno | ut_cardno | 卡号 |

---

## YY_YSJBK

**用途**: 医生级别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 级别描述 |
| ygbz | ut_bz | 该级别是否为阅改级别 |
| memo | ut_memo | 备注 |

---

## YY_JQDPDMK

**用途**: (机器大屏代码库－逻辑大屏)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc16 | - |
| lb | ut_bz | 类别：0发药,1预检,2收费,3医技 |
| 🔗 ssdpdm | ut_dm2 | 所属物理大屏 |
| dylb | ut_bz | 对应类别：0对应科室1对应诊间2对应发药窗口; |
| fzpfybz | ut_bz | 分诊配发药标志：在[类别]为0时：0表示不需要配药,1表示需要配药，在[类别]为1时；0表示不分诊1表示分诊;在类别为2或3时，无实际意义。 |
| memo | ut_memo | - |

---

## YY_JQQYDYK

**用途**: (机器大屏对应库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 dydm | ut_ksdm | - |
| lb | ut_bz | - |
| create | index | - |

---

## YY_JJFPBLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 dxmdm | ut_kmdm | - |
| 🔑 ksdm | ut_kmdm | - |
| ksmc | ut_mc32 | - |
| kslb | ut_bz | 0:科室, 1:病区 |
| bl | numeric(12 | - |
| memo | ut_memo | - |
| create | index | - |
| create | index | - |

---

## YY_FORMDEFKEY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dllname | ut_mc32 | dll名称 |
| frmname | ut_mc32 | dll名称 |
| ctrlname | ut_mc32 | ctrl名称 |
| ctrlcaption | ut_mc32 | caption |
| isvisible | ut_bz | 0正常1不可见 |
| nwidth | int | 宽度 |
| method | ut_mc32 | 方法 |
| hotkey | integer | 热键 |
| keytext | ut_mc32 | 键值 |
| xgbz | ut_bz | - |
| ⚠️ jlzt | ut_bz | 记录状态 |
| czyh | ut_czyh | - |
| create | clustered | - |

---

## YY_YBMLFLK

**用途**: (医保用药目录分类)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc16 | 名称 |
| memo | ut_memo | 备注 |

---

## YY_ZFBLXXK

**用途**: (药品比例信息)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mlfl | ut_dm4 | 目录分类，与YY_YBFLK中的mlfl |
| 🔗 idm | ut_xh9 | 药品IDM，项目时为0 |
| 🔗 ypdm | ut_xmdm | 药品代码或项目代码 |
| jybs | ut_mc16 | 甲乙类标识 |
| zfbl | ut_zfbl | 自费比例 |
| syfw | ut_mc32 | 适应症范围描述 |

---

## YY_RTBWDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| lb | ut_bz | - |
| 🔗 sssjdm | ut_dm12 | - |
| sssjmc | ut_mc32 | - |
| memo | ut_memo | - |

---

## YY_CYZZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm5 | - |
| item | ut_mc32 | - |
| name | ut_mc64 | - |
| english | ut_mc64 | - |

---

## YY_YSCYMCK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔗 ysdm | ut_czyh | - |
| xtbz | ut_bz | - |
| xtfw | ut_bz | - |
| cymc | ut_mc64 | - |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | - |

---

## YY_FP_MBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fpmbid | ut_xh12 | 发票分类id |
| fpmbwjm | varchar(40) | 发票模板文件名 |
| fplx | ut_bz | 发票类型 1 挂号 2 门诊收费 3 住院结算 |
| mbmc | ut_mc32 | 模板名称 |
| tsprintname | ut_mc32 | 特殊打印机名称（为空时使用缺省打印机） |
| memo | varchar(200) | 说明 |
| tsfplx | int | 0 挂号，1收费，2出院结算，3入院预交金，4门诊预交金 5代币卡发票 |
| notprintbz | int | 0 按原来逻辑判断1 不打印但要走张发票2 不打印且不走发票 |
| primary | key | - |
| if | not | - |
| create | unique | - |
| if | not | - |

---

## YY_FP_YBDMFPMBDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码（医保代码为空时为缺省模板) |
| fplx | ut_bz | 发票类型 1 挂号 2 门诊收费 3 住院结算 |
| dylx | ut_bz | 打印类型 0：正常打印 1：重打 2 补打（打印发票副本） |
| fpmbid | ut_xh12 | 发票模板id |
| primary | key(ybdm | - |
| if | not | - |

---

## YY_FP_MBPZDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fpmbid | ut_xh12 | - |
| fppzid | ut_xh12 | - |
| primary | key(fpmbid | - |
| if | not | - |

---

## YY_FP_PZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fppzid | ut_xh12 | 发票配置id |
| ppname | ut_mc32 | 报表pppineline的name |
| ppusername | ut_mc32 | 报表pppineline的username |
| procname | ut_mc64 | 存储过程成名 |
| statofdsmode | ut_memo | 设计时使用的语句 |
| sql | varchar(1024) | 运行时语句 变量部分采用:必须的变量采用(<变量名>),可选的变量<变量名> |
| dfpgybz | ut_bz | 多发票公用标志 一次结算时如果有多张发票，该数据是否可以共用 0 不公用 1 公用 |
| djlms | ut_bz | 单记录模式（或者成为自由打和套打） 0 不做处理 1 如果返回多条记录将在前端拼为一条记录 2 自由打但固定位置 即：传出金额为0的项 |
| jls | ut_bz | 记录数（仅当djlms<>0 and fjzdm='' 时有效) |
| primary | key(fppzid | - |
| if | not | - |

---

## YY_FP_PZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fppzid | ut_xh12 | 发票配置id |
| ppitemname | ut_mc32 | 发票的数据源中的数据项名称 |
| fieldsize | smallint | 字段长度 |
| defaultvalue | varchar(100) | 缺省值 |
| 🔗 validybdm | varchar(1000) | 该项对哪些医保代码有效 |
| validpzlx | varchar(50) | 有效凭证类型 |
| formatstr | varchar(20) | 格式字符串 |
| emptyvalue | varchar(100) | 为空时的替换值 |
| primary | key(fppzid | - |

---

## YY_JELXSMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lx | ut_dm5 | 金额类型 |
| mc | ut_memo | 金额名称 |
| bhlx | varchar(100) | 包含类型(包含的类型的金额相加) |
| qdlx | varchar(100) | 去掉类型(减去去掉的金额类型) |
| xtbz | ut_bz | 系统标志 (0 门诊 1 住院) |
| primary | key(lx | - |
| if | not | - |
| create | unique | - |

---

## YY_JBZDSZK

**用途**: 基本字段设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| szlb | ut_bz | 设置类别(0药品质量2字典设置定价权限...便于扩展) |
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | - |
| if | not | - |
| insert | into | - |
| insert | into | - |

---

## YY_NBZDDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zddm | varchar(255) | 编码 |
| zdmc | varchar(255) | 诊断名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| primary | key | - |

---

## YY_CRBDMK

**用途**: 传染病代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 传染病代码() |
| name | ut_mc64 | 传染病名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| crlb | ut_bz | 0其他1甲类2乙类3丙类 |
| ⚠️ jlzt | ut_bz | 记录状态(0：使用，1：停用) |
| memo | ut_memo | 备注 |
| 🔗 crbdm | ut_zddm | 传染病代码 |
| crbmc | ut_mc64 | 传染病名称 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_YBJKDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ybjkid | ut_bz | 医保接口id |
| jkcomname | ut_mc64 | 接口对象名 （文件名+对象名） |
| memo | ut_memo | 说明 |
| dllname | ut_bz | 接口DLL名称 |

---

## YY_YBJYLXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ybjkid | ut_bz | 医保接口id |
| jylx | ut_bz | 交易类型 |
| zcbz | ut_bz | 0 不支持要忽略 1 支持 2 不支持报错 |

---

## YY_YBJYLXSMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jylx | ut_bz | 交易类型 |
| jylxsm | varchar(64) | 交易说明 |
| inputparakeys | varchar(300) | - |
| outputparakeys | varchar(300) | - |

---

## YY_YPXMBLTZD

**用途**: 药品项目比例调整单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 调整操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 tzrq | ut_rq16 | 调整日期 |
| tzsm | ut_mc64 | 调整说明 |
| tzlb | ut_bz | 调整类别0：立即，1:定时 |
| tzbz | ut_bz | 调整标志0：录入，1:审核, 2:调整(调整成功), 3:作废 |
| memo | ut_memo | 备注 |

---

## YY_YPXMBLTZMX

**用途**: 药品项目调整明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm(项目时为0) |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmgg | ut_mc32 | 项目规格 |
| xmdw | ut_unit | 项目单位 |
| qyhbl | ut_zfbl | 优惠比例(前) |
| xyhbl | ut_zfbl | 优惠比例(新) |
| qtxbl | ut_zfbl | 特需比例(前) |
| xtxbl | ut_zfbl | 特需比例(新) |
| qmzzfbz | ut_bz | 门诊自费标志(前) |
| xmzzfbz | ut_bz | 门诊自费标志(新) |
| qmzzfbl | ut_zfbl | 门诊自费比例(前) |
| xmzzfbl | ut_zfbl | 门诊自费比例(新) |
| qzyzfbz | ut_bz | 住院自费标志(前) |
| xzyzfbz | ut_bz | 住院自费标志(新) |
| qzyzfbl | ut_zfbl | 住院自费比例(前) |
| xzyzfbl | ut_zfbl | 住院自费比例(新) |
| qflzfbz | ut_bz | 门诊分类自负标志(前) |
| xflzfbz | ut_bz | 门诊分类自负标志(新) |
| qzyflzfbz | ut_bz | 住院分类自负标志(前) |
| xzyflzfbz | ut_bz | 住院分类自负标志(新) |
| qsxjg | ut_money | 上限价格(前) |
| xsxjg | ut_money | 上限价格(新) |
| memo | ut_memo | memo |

---

## YY_HSKSK

**用途**: 核算科室库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 核算科室编码 |
| name | ut_mc32 | 核算科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_SHQYQKB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类型(0:磁卡，1:保障卡) |
| ⚠️ jlzt | ut_bz | 记录状态(0:有效，1:无效) |
| czlb | ut_bz | 操作类别(0:在线登记,1:在线撤销,2:离线登记,3:离线续约,4:离线撤销) |
| 📅 qyrq | ut_rq16 | 签约日期 |
| czyh | ut_czyh | 操作员 |
| memo | ut_memo | 备注 |
| hzxm | ut_name | 患者姓名 |
| sfzh | ut_sfzh | 身份证号 |
| zhbz | ut_zhbz | 帐户标志 |
| sex | ut_sex | 性别 |
| 📅 csrq | ut_rq8 | 出生日期 |
| yyid | ut_dm2 | - |
| yyid | ut_dm2 | - |

---

## YY_LXQYQKB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jylx | varchar(20) | 交易类型 |
| 🔗 yydm | varchar(20) | 社区服务中心代码 |
| yymc | varchar(60) | 社区服务中心名称 |
| cardno | ut_cardno | 卡号 |
| Nkh | ut_cardno | 内卡号 |
| shzh | ut_sfzh | 身份证号 |
| hzxm | ut_name | 姓名 |
| sex | ut_dm2 | 性别 |
| birth | ut_rq16 | 出生日期 |
| 🔗 mzdm | ut_dm2 | 民族 |
| lxdh | ut_mc16 | 联系电话 |
| lxdz | varchar(256) | 联系地址 |
| yzbm | ut_dm12 | 邮编 |
| 📅 qyrq | ut_rq16 | 签约日期 |
| 🔗 zzyydm | varchar(20) | 转诊的二三级医院代码 |
| czyh | ut_czyh | 操作员 |
| memo | ut_memo | 备注 |
| yyid | ut_dm2 | - |
| yyid | ut_dm2 | - |

---

## YY_FRMDEFMENU


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| code | ut_mc32 | 菜单code |
| dllname | ut_mc32 | dll名称 |
| type | ut_bz | 菜单类型 |
| name | ut_mc32 | 菜单名称 |
| dll | ut_mc32 | 调用dll |
| func | ut_mc32 | 调用函数 |
| free | ut_mc32 | 释放函数 |
| params | ut_mc32 | 参数以;分割 |
| level | ut_bz | 级别 |
| parentxh | ut_mc32 | 上级菜单 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| create | clustered | - |

---

## YY_SMS_FLSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 短信分类代码 |
| name | ut_mc64 | 短信分类名称 |
| ⚠️ jlzt | ut_bz | 记录状态(0-使用，1-不使用) |
| memo | ut_memo | 备注 |

---

## YY_SMS_MBSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 短信模板代码 |
| name | ut_mc64 | 短信模板名称 |
| notes | ut_mc64 | 短信内容 |
| 🔗 fldm | ut_dm4 | 短信分类 |
| 📅 mrfsrq | ut_rq16 | 短信默认时间 |
| ⚠️ jlzt | ut_bz | 记录状态(0-使用，1-不使用) |
| memo | ut_memo | 备注 |

---

## YY_SMS_RQSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 发送人群代码 |
| name | ut_mc64 | 发送人群名称 |
| sz_sql | varchar(1000) | 查询设置sql |
| ⚠️ jlzt | ut_bz | 记录状态(0-使用，1-不使用) |
| memo | ut_memo | 备注 |

---

## YY_YLJGDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yydm | ut_dm12 | 医院代码 |
| yymc | ut_mc32 | 医院名称 |
| yydj | ut_bz | 医院等级 |
| py | ut_py | 拼音 |
| wb | ut_py | 无笔 |

---

## YY_BAKSDYK_MZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| baks | ut_ksdm | 病案科室 |
| hisks | ut_ksdm | 科室编码 |
| hisksmc | ut_mc32 | 科室名称 |

---

## YY_REPORTDATABASE_VIEW


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| table_name | ut_mc64 | - |
| table_title | ut_mc32 | - |

---

## YY_YBDMDYDEK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码,从YY_YBFLK.ybdm选择 |
| ybsm | ut_mc32 | 医保说明从YY_YBFLK.ybsm读取 |
| zycs | int | 病人住院的次数: 直接录入 |
| deje | ut_money | 定额金额: 直接录入 |
| memo | varchar(50) | 备注 :直接录入 |

---

## YY_JMQYBRK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | numeric(12 | 序号 |
| FWBH | varchar(32) | 服务编号 |
| SSQX | varchar(8) | 所属区县 |
| QXMC | varchar(64) | 区县名称 |
| JFDM | varchar(8) | 甲方代码（社区卫生服务中心） |
| JFMC | varchar(64) | 甲方名称（社区卫生服务中心） |
| YFXM | varchar(32) | 乙方姓名（患者姓名） |
| RYLX | varchar(8) | 人员类型 1．  社保（城保） |
| SBKH | varchar(64) | 社保卡号，如果没有社保卡填医保卡号 |
| YBKH | varchar(32) | 医保卡号 |
| XXDZ | varchar(64) | 详细地址（居住地） |
| QYRQ | varchar(8) | 签约日期（YYYYMMDD） |
| FWQS | varchar(8) | 服务起始日期（YYYYMMDD） |
| FWZZ | varchar(8) | 服务终止日期（YYYYMMDD） |
| SFZH | varchar(20) | 身份证号 |
| XM | varchar(20) | 姓名 |
| XB | varchar(20) | 性别 |
| CSRQ | varchar(8) | 出生日期（YYYYMMDD） |
| MZ | varchar(20) | 民族 |
| LXDH | varchar(20) | 联系电话 |
| LXDZ | varchar(64) | 联系地址 |
| YB | varchar(20) | 邮编 |
| ZZYY | varchar(60) | 转诊医院代码 |
| CZR | varchar(20) | 操作人 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1无效 |
| create | clustered | - |

---

## YYBB_BBFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 fldm | ut_dm2 | 分类代码 |
| flsm | ut_mc32 | 分类说明 |
| memo | varchar(100) | 备注 |

### 索引

`pk_fldm`(fldm)

---

## YYBB_BBSJWJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 sjdm | ut_dm4 | 数据源代码 |
| 🔗 fldm | ut_dm4 | 分类代码 |
| sjsm | ut_mc32 | 数据说明 |
| sql | varchar(100) | 数据来源 sql语句,其中<>部分需要用参数替换 |
| wjmgz | varchar(100) | 文件名规则 |
| hbfs | ut_bz | 0 追加 1 合并 |
| hbgroupfields | varchar(400) | 合并关键字段 |
| hbsumfields | varchar(400) | 需要合并的字段 |
| hballnumericbz | ut_bz | 0 不合并 1 合并所有数字型 |
| memo | varchar(100) | 备注 |

### 索引

`pk_sjdm`(sjdm)

---

## YYBB_BBCOLUMNS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 sjdm | ut_dm4 | 数据源代码 |
| colname | ut_mc32 | 列名 |
| coltype | ut_mc16 | 列类型 |
| colsize | tinyint | 列长度 |
| colpresition | tinyint | 列精度 |
| colorder | tinyint | 列序 |

### 索引

`pk_sjdm_colname`(sjdm,colname)

---

## YYBB_BBMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 sjdm | ut_dm4 | 数据源代码 |
| selectsql | varchar(1000) | 从dbf提取数据的语句，为空时 相当于" select * " |
| 🔗 fjsjdm | ut_dm4 | 附加数据代码(打印凭证时需要用到两个数据源) |
| bblx | ut_bz | 报表类型 0 A表  1 B表  2 凭证 |
| bblxsm | ut_mc64 | 报表类型说明 |
| bbmbwjm | ut_mc64 | 报表模板文件名 |
| hzselect | varchar(2000) | 汇总信息语句 |
| myhs | tinyint | 每页行数 -1 不填充明细 0 将自动改为20行 明细不足时用空白填充 |
| dybyhj | ut_bz | 打印本页合计	0 不打印 1 打印 |
| dybqhj | ut_bz | 打印本期合计  0 不打印 1 打印 |
| fjhzselect | varchar(2000) | 附加汇总信息语句 |
| pzbz | ut_bz | 凭证标志 0 非凭证 1 凭证 |

### 索引

`pk_sjdm`(sjdm,bblx)

---

## YY_BRLJXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cardno | ut_cardno | 病人卡号 |
| cardtype | ut_dm2 | 卡类型 |
| mzpatid | ut_xh12 | 门诊Patid |
| tcljje | ut_money | 统筹累计金额 |
| deje | ut_money | 定额金额 |
| deljje | ut_money | 定额累计金额 |
| zycs | int | 住院次数 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| xtbz | ut_bz | 系统标志 0门诊住院 1门诊 2住院 |

---

## YY_BRLJJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | int | 序号 |
| cardno | ut_cardno | 病人卡号 |
| cardtype | ut_dm2 | 卡类型 |
| mzpatid | ut_xh12 | 门诊Patid |
| tcljje | ut_money | 统筹累计金额 -变化值 |
| deje | ut_money | 定额金额      -变化值 |
| deljje | ut_money | 定额累计金额 -变化值 |
| zycs | int | 住院次数       -变化值 |
| ltcljje | ut_money | 统筹累计金额 -变化后最终值 |
| ldeje | ut_money | 定额金额      -变化后最终值 |
| ldeljje | ut_money | 定额累计金额 -变化后最终值 |
| lzycs | int | 住院次数       -变化后最终值 |
| czyh | ut_czyh | - |
| 📅 lrrq | ut_rq16 | - |
| czlb | ut_bz | 操作类别 |
| xtbz | ut_bz | 系统标志 0门诊住院 1门诊 2住院 |

---

## YY_YBDMDYDEK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码,从YY_YBFLK.ybdm选择 |
| zycs | int | 病人住院的次数: 直接录入 |
| ybsm | ut_mc32 | - |
| deje | ut_money | 定额金额: 直接录入 |
| memo | varchar(50) | 备注 :直接录入 |

---

## YY_FPLXSMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fplx | ut_bz | 发票类型(0 挂号，1 收费，2 出院结算，3 入院预交金，4 门诊预交金,5 代币卡预交金 实际意义见说明 特殊需求的发票类型请设置为10以上，10以下保留兼容以前的发票管理) |
| sm | ut_memo | 说明 |
| xtbz | ut_bz | 系统标志0:门诊，：住院 |
| if | not | - |

---

## YYBB_BBSJJY

**用途**: 病人年龄单位对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 sjdm | ut_dm4 | 数据代码 YYBB_BBSJWJ.sjdm |
| jytj | varchar(400) | 校验条件 |
| memo | varchar(400) | 备注信息提示信息 |
| if | not | - |

---

## YY_BRNLDWDYK

**用途**: 病人年龄单位对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtlb | ut_bz | 系统类别(0:门诊1:住院) |
| 🔑 id | ut_dm2 | 代码 |
| nlxx | ut_sl10 | 年龄下限（单位：天） |
| nlsx | ut_sl10 | 年龄上限（单位：天）nlsx>nlxx |
| brnldw1 | ut_name | 病人年龄单位1(YY_NLDWK.name) |
| brnldw2 | ut_name | 病人年龄单位2(YY_NLDWK.name) |
| memo | ut_memo | 备注 |

---

## YY_DBYPDYK

**用途**: 大病药品对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | integer | 系统类别0：全院1：门诊2：住院 |
| 🔗 dbdm | ut_dm2 | 大病代码 |
| ypbz | ut_bz | 药品标志(VW_YPXMFLK.ypbz:0否1是) |
| 🔗 fldm | ut_fldm | 分类代码(VW_YPXMFLK.id) |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |

---

## YY_ZCJBDYK

**用途**: 职称药品对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | integer | 系统类别0：全院1：门诊2：住院 |
| 🔗 zcdm | ut_dm2 | 职称代码 |
| jbid | ut_dm2 | 药品标志(YY_JBZDSZK.id:0否1是) |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |

---

## YY_KSSYJJL

**用途**: 抗生素越级记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | int | 系统标志0：门诊；1住院 |
| ghxh | ut_syxh | 门诊：ghxh；住院：syxh |
| 🔑 patid | ut_syxh | - |
| 🔗 idm | ut_xh9 | - |
| 🔗 ysdm | ut_czyh | 医生代码 |
| yszc | ut_dm2 | 医生职称 |
| ypjb | int | 药品级别 |
| 📅 lrrq | ut_rq16 | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YY_NKSSYJJL

**用途**: 抗生素越级记录年表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xtbz | int | 系统标志0：门诊；1住院 |
| ghxh | ut_syxh | 门诊：ghxh；住院：syxh |
| 🔑 patid | ut_syxh | - |
| 🔗 idm | ut_xh9 | - |
| 🔗 ysdm | ut_czyh | 医生代码 |
| yszc | ut_dm2 | 医生职称 |
| ypjb | int | 药品级别 |
| 📅 lrrq | ut_rq16 | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YY_BLSLZTK

**用途**: 病人的病理生理状态库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 病理生理代码 |
| name | ut_mc64 | 病理生理名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_YBBRZHXX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 病人内码 |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类别 |
| hzxm | ut_name | 姓名 |
| sfzh | ut_sfzh | 身份证号 |
| zhbz | ut_zhbz | 账户标志 |
| dnzhye | ut_money | 当年账户余额 |
| lnzhye | ut_money | 历年账户余额 |
| deje | ut_money | 定额金额 |
| deljje | ut_money | 定额累计金额 |
| tcje | ut_money | 统筹金额 |
| tcljje | ut_money | 统筹累计金额 |
| 📅 lrrq | ut_rq16 | - |
| 📅 xgrq | ut_rq16 | - |

---

## YY_BRYBDMSZK

**用途**: 病人对应医保代码设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zhbz | ut_zhbz | 帐户标志 |
| zhsm | ut_mc64 | 帐户说明 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| 🔗 ybdm | ut_ybdm | 默认医保代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| xtbz | ut_bz | 系统标志(1门诊2住院) |
| create | clustered | - |
| create | index | - |
| create | index | - |

---

## YY_BRYBDMSZMXK

**用途**: 病人对应医保代码设置明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dyxh | ut_xmdm | 对应医保代码设置库序号YY_BRYBDMSZK.xh |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| memo | ut_memo | 备注 |

---

## YY_GBXXK

**用途**: 干保信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| XXLX | char(1) | 信息类型 |
| YLZBH | char(10) | 保健号 |
| YLZZT | char(2) | 医疗证状态 |
| SBCARD | char(9) | 社保卡号 |
| TXM | char(20) | 条形码 |
| SFZH | char(18) | 身份证号码 |
| XM | char(32)not | 病人姓名 |
| XB | char(1)not | 性别 |
| CSNY | ut_rq8 | 出生日期 |
| FYID | char(3) | 费用性质代码 |
| FFXZID | char(3) | 付费性质代码 |
| RZID | char(3) | 职退情况 |
| JBID | char(3) | 职级代码 |
| BZNY | ut_rq8 | 办证日期 |
| YYDH | char(2) | 选定医院代码 |
| DWDM | char(8) | 单位代码 |
| DWXZDM | char(2) | 单位性质 |
| DWMC | char(100) | 单位名称 |
| DWDZ | char(200) | 单位地址 |
| DWDH | char(30) | 单位电话 |
| DWYB | char(6) | 单位邮编 |
| JTZZ | char(200) | 家庭地址 |
| ZZDH | char(20) | 家庭电话 |
| ZZYB | char(6) | 家庭邮编 |
| ⚠️ jlzt | ut_bz | 记录状态 0 使用 1 停用 |
| yxq | varchar(20) | 有效期，截至这个日期失效（字符型） |

---

## YY_TBDMK

**用途**: 同步代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tbid | int | - |
| tbmc | ut_mc32 | - |
| memo | ut_mc64 | - |

---

## YY_JZYQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| name | ut_mc64 | - |
| py | ut_py | - |
| wb | ut_py | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## YY_SQDNODEK

**用途**: 申请单项目维护分层


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 代码 |
| name | ut_mc32 | 目录名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| subid | ut_xh9 | 上级 |
| sqdlb | ut_bz | 申请单类别(0,检验 1,检查) |
| node | ut_bz | 目录级别(0,1,2..n) |
| memo | ut_memo | 备注 |
| jcfw | ut_bz | - |
| mrks | ut_ksdm | - |
| zxksjh | varchar(255) | 执行科室集合 |
| create | index | - |
| create | index | - |

---

## YY_SQDMXNODEK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 代码 |
| name | ut_mc32 | 目录名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| xmdj | ut_money | 项目单价 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| node_id | ut_xh9 | 所属目录id ，用于区别层次关系 |
| sqdlb | ut_bz | 申请单类别 |
| syfw | ut_bz | 使用范围(0,全院1,门诊 2,住院) |
| czyh | ut_czyh | 操作员 |
| memo | ut_memo | 备注 |
| bzxx | smallint | 自定义备注类别：0不选，1单选，2多选 |
| memo_yz | ut_memo | 申请单节点对应医嘱规则 |
| pxbz | int | 排序标志 |
| create | index | - |
| create | index | - |

---

## gzgwqxlog


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| create | index | - |
| create | index | - |

---

## czryklog


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| create | index | - |
| create | index | - |

---

## YY_BRXXK

**用途**: 病人信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | numeric(20 | 病人序号 |
| brxh | ut_xh12 | 病人序号(门诊:SF_BRXXK.patid,住院:syxh,体检:ryxh) |
| brlb | ut_bz | 病人类别(0-门诊，1-住院，3-体检) |
| ⚠️ jlzt | ut_bz | 状态 0:有效，1:作废 |
| memo | ut_memo | 备注 |

---

## YY_TBBFZDY

**用途**: 特病与并发症对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybzddm | ut_zddm | 特病诊断代码 |
| 🔗 zddm | ut_zddm | 并发症诊断代码 |
| bfzmc | ut_mc32 | 并发症名称 |

---

## YY_ZJLXK

**用途**: 证件类型库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| zjlx | ut_name | 证件类型名称 |
| ⚠️ jlzt | ut_bz | 记录状态（0使用1不使用） |
| memo | ut_memo | 备注 |

---

## YY_DWBXDMK

**用途**: 单位保险码设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| bxid | ut_dm4 | 保险代码 |
| bxmc | ut_mc16 | 保险名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## YY_ZDDMDLK

**用途**: 诊断代码大类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 诊断代码(icd9) |
| name | ut_mc64 | 诊断名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YY_YLFWXMJGB

**用途**: 医疗服务项目价格表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_mc16 | 编码 |
| name | ut_mc64 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| mxnr | varchar(200) | 项目内涵 |
| cynr | ut_mc64 | 除外内容 |
| unit | ut_mc32 | 计价单位 |
| price | money | 价格 |
| memo | ut_memo | 备注 |

---

## YY_JTDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jtid | ut_mc32 | 集团代码 |
| jtmc | ut_mc64 | 集团名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效,1：停用) |
| memo | ut_memo | 备注 |

---

## YY_XGJLCX_MZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| czyh | ut_czyh | - |
| 📅 czrq | ut_rq16 | - |
| hzxm | varchar(32) | - |
| 🔑 patid | ut_xh12 | - |
| 📅 cznrq | varchar(1000) | - |
| cznrh | varchar(1000) | - |
| create | index | - |

---

## WZ_KSCLDYK

**用途**: 科室卫生材料对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| kslb | ut_bz | 科室病区标志(0 病区 1科室) |
| 🔑 ksdm | ut_ksdm | 科室病区代码( 0 ZY_BQDMK.id  1 YY_KSBMK.id) |
| 🔗 idm | ut_xmdm | 项目代码(YY_SFXXMK.id) |
| name | ut_mc64 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| wzxh | ut_xh12 | 材料序号(WZ_WZPMDMK.wzxh) |
| xxh | ut_xh12 | 物资信息号(WZ_WZGGDMK.xxh) |
| 🔗 wzdm | ut_wzdm | 材料代码 |
| wzmc | ut_mc64 | 材料名称 |
| zxdw | ut_unit | 最小单位 |
| dysl | ut_sl10 | 对应数量 |
| sybz | ut_bz | 使用标志(0：停用,1：使用) |
| memo | ut_memo | 备注 |

---

## YY_LCXMGXK

**用途**: 临床项目更新库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yxmdm | ut_xmdm | 原项目代码 |
| yxmmc | ut_mc64 | 原项目名称 |
| 🔗 ydxmdm | ut_kmdm | 原大项目代码 |
| 🔗 thxmdm | ut_xmdm | 替换项目代码 |
| thxmmc | ut_mc64 | 替换项目名称 |
| 🔗 thdxmdm | ut_kmdm | 原大项目代码 |

---

## YY_YHBMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | 代码 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0=有效，1=作废) |
| memo | ut_memo | 备注 |

---

## YY_YFFYDD

**用途**: 药房发药地点设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cfid | int | - |
| cfmc | ut_mc32 | - |

---

## YY_SFYBDMDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ybsm | ut_mc32 | 医保说明 |
| 🔗 dyybdm | ut_ybdm | 对应自费收费医保代码 |
| dyybsm | ut_mc32 | 对应自费收费医保说明 |
| dybz1 | ut_bz | 挂号是否使用0不使用1使用 |
| dybz2 | ut_bz | 收费是否使用0不使用1使用 |
| dybz3 | ut_bz | 医生站收费接口是否使用 0不使用1使用 |

---

## TJ_RYZTYSDYK

**用途**: 人员状态颜色对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc64 | 显示名称 |
| color | varchar(20) | 颜色 |
| memo | varchar(100) | 备注 |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## MZ_QK_JKGNK

**用途**: 全科医生站接口功能库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 代码 |
| name | ut_mc32 | 功能名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 jkdm | varchar(32) | 接口功能代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0使用1停用） |
| memo | ut_memo | 备注 |

---

## MZ_QK_KSJKGNDYK

**用途**: 全科医生站科室接口功能对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_xh12 | 科室代码 |
| 🔗 jkdm | ut_mc32 | 接口功能代码 |
| syzt | ut_bz | 使用状态(0-使用，1-禁用) |
| lb | ut_bz | 类别(0-科室，1-人员) |
| memo | ut_memo | 备注 |

---

## TJ_TJYYLCK

**用途**: (体检)体检预订楼层库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 楼层代码 |
| name | ut_mc16 | 楼层名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## SF_YS_ZQYFDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zqdm | ut_ksdm | 诊区代码 |
| 🔑 ksdm | ut_ksdm | 药房代码 |
| kssj | ut_rq8 | 开始时间 |
| jssj | ut_rq8 | 结束时间 |

---

## YF_SFPQYDMK

**用途**: 收发配区域代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 区域代码 |
| name | ut_mc16 | 区域名称 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| yfmc | ut_mc32 | 药房名称 |
| memo | ut_memo | 备注 |
| zcbz | ut_bz | 照顾窗口标志0:普通1:照顾窗口 2:专门用来处理包含自费药品的处方 |
| tsckbz | ut_bz | 特殊窗口标志0:普通2:急诊专窗 |
| 📅 fprq | ut_rq16 | 该窗口最后一个病人收费的时间 |
| 🔗 def_pyckdm | ut_dm2 | 区域默认配药窗口代码 |
| 🔗 def_fyckdm | ut_dm2 | 区域默认发药窗口代码 |
| qymodel | ut_bz | 区域均衡模式 0单独均衡 1成组均衡 |

---

## SS_SSPBK

**用途**: 手术专家名称排班库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 医生或手术代码 |
| lb | ut_bz | 类别	(0:专家，1:手术) |
| name | ut_name | 姓名或手术名称 |
| xhs | int | 限号数(当天限号数) |
| yzxhs | ut_mc64 | 一周限号数[A]5[B]5[C]0    (周1 - 周日 A-G) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| cbsj | ut_mc64 | 缺省出班时间 1a2b |
| tscbsj | ut_mc64 | 特殊出班时间 |
| 📅 zzrq | ut_rq16 | 有效期至 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效记录   1：停用记录 |
| memo | ut_memo | 备注 |
| amxhs | int | 上午限号数(暂不用) |
| pmxhs | int | 下午限号数（暂不用） |
| zmxhs | int | 中午限号数（暂不用） |
| lryh | ut_czyh | 录入员号 |

---

## SS_MZSSYYDJK

**用途**: 门诊手术预约登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| cardno | ut_cardno | 卡号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 主刀医生 |
| ysxm | ut_name | 主刀姓名 |
| 📅 aprq | ut_rq16 | 安排日期 |
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssmc | ut_mc32 | 手术名称 |
| 🔗 zddm | ut_xmdm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| mzmc | ut_mc32 | 麻醉名称 |
| 📅 djrq | ut_rq16 | 登记日期 |
| djczyh | ut_czyh | 登记操作员 |
| memo | ut_memo | 备注 |
| cfxh | ut_xh12 | 处方序号 |
| ⚠️ jlzt | ut_bz | 记录状态(1正常，2撤销) |
| apbz | ut_bz | 安排标志(0 未安排 1已安排) |
| brAddress | varchar(50) | 增加病人联系地址 |
| brTelephone1 | varchar(20) | 增加病人联系电话1 |
| brTelephone2 | varchar(20) | 增加病人联系电话2 |
| ssbz | ut_bz | 手术标志（从手术1主手术） |
| zssxh | ut_xh12 | 对应主手术序号 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YY_DJCZRYK

**用途**: (单据操作人员库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| czyh | ut_czyh | 人员代码 |
| name | ut_name | 人员姓名 |
| cztype | ut_bz | 操作类型 1 药库退货人员 |
| memo | ut_memo | - |

---

## BQ_YS_BLDMMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| frmcode | ut_xh9 | 所属病历标单代码BQ_YS_BLDMK.id |
| tabname | ut_mc32 | 原始库表 |
| tabname2 | ut_mc32 | 对应的历史库表 |
| memo | ut_memo | 对应的备注 |
| ⚠️ jlzt | ut_bz | 记录状态 |

---

## TJ_HYBMK

**用途**: 行业编码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| ⚠️ jlzt | ut_bz | 0:有效,1:作废 |
| memo | ut_memo | - |
| create | nonclustered | - |
| create | nonclustered | - |

---

## TJ_QYLBDMK

**用途**: 企业类别代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| ⚠️ jlzt | ut_bz | 0:有效,1:作废 |
| memo | ut_memo | - |
| create | nonclustered | - |
| create | nonclustered | - |

---

## YY_ZGSSZFLK

**用途**: (职工所属组分类)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo) | 备注 |

---

## BQ_YZYFDYK

**用途**: 医嘱药房对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | idm |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| yzbz | ut_bz | 医嘱标志 0：临时   1：长期 |
| 🔑 ksdm | ut_ksdm | 药房代码 |
| memo | ut_memo | 备注 |

---

## YY_NYBJYMX

**用途**: 上海医保交易明细_年表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zxlsh | ut_lsh | 中心交易流水号 交易确认应答返回的流水号 |
| 🔗 yydm | varchar(11) | 医疗机构代码 |
| cardno | ut_cardno | 社保卡（医保卡）卡号 |
| zhbz | ut_zhbz | 帐户标志 |
| brlx | ut_dm2 | 病人类型	0：一般病人  1：工伤  2：职业病 |
| jzcs | numeric(10 | 就诊次数或本次结算住院天数 |
| 📅 jsrq | ut_rq16 | 结帐中心端返回时间	格式：“yyyymmdd/hhnnss/”，中心交易的时间 |
| jslx | ut_dm4 | 结算类型标志110=门诊挂号120=门诊结算210=急诊挂号220=急诊结算410=家床结算510=急观结算610=住院结算 |
| zje | ut_je10 | 交易费用总额 |
| dnzhzf | ut_je10 | 当年帐户支付数：门急诊 |
| lnzhzf | ut_je10 | 历年帐户支付数：门急诊 |
| zfdxjzf | ut_je10 | 自负段现金支付数：门急诊 |
| qfdxjzf | ut_je10 | 起付段现金支付数：住院、急观 |
| qfdzhzf | ut_je10 | 起付段帐户支付数：住院、急观 |
| tcxjzf | ut_je10 | 统筹段现金支付数：住院、急观、家床、大病、个保门急诊 |
| tczhzf | ut_je10 | 统筹段帐户支付数：住院、急观、家床、大病 |
| tczf | ut_je10 | 统筹支付数：住院、急观、家床、大病、个保门急诊 |
| fjxjzf | ut_je10 | 附加段现金支付数：除个保外 |
| fjzhzf | ut_je10 | 附加段帐户支付数：除门急诊、个保外 |
| fjzf | ut_je10 | 地方附加支付数：除个保外 |
| ybjsje | ut_je10 | 医保结算范围费用总额 |
| fybjsje | ut_je10 | 非医保结算范围个人自费 |
| yblx | varchar(1) | 适用医保办法 	0：城保、1：个保 |
| fph | ut_mc32 | 打印发票编号 |
| tfbz | ut_bz | 收费、退费标志	1：收费   2：退费 |
| 📅 ksrq | ut_rq8 | 结算开始日期：门急诊、门诊大病为处方日期；家床为建床开始日期；住院(急观)为入院（观）结算开始日期	格式：YYYYMMDD |
| jssjh | ut_sjh | 结算收据号SF_BRJSK.sjh |
| 🔑 jsxh | ut_xh12 | 结算序号ZY_BRJSK.xh |
| jslsh | ut_lsh | 计算流水号 |
| ybjszt | ut_bz | 1预结算,2结算 |
| ghf | ut_je10 | 挂号费 |
| zyf | ut_je10 | 住院费 |
| zlf | ut_je10 | 诊疗费 |
| zlf1 | ut_je10 | 治疗费 |
| hlf | ut_je10 | 护理费 |
| ssclf | ut_je10 | 手术材料费 |
| jcf | ut_je10 | 检查费 |
| hyf | ut_je10 | 化验费 |
| spf | ut_je10 | 摄片费 |
| tsf | ut_je10 | 透视费 |
| sxf | ut_je10 | 输血费 |
| syf | ut_je10 | 输氧费 |
| xyf | ut_je10 | 西药费 |
| zcyf | ut_je10 | 中成药费 |
| cyf | ut_je10 | 中草药费 |
| qtf | ut_je10 | 其他费 |
| gbbz | ut_bz | 干保标志 |
| pzh | ut_pzh | 干保保健号 |
| gbfwje | ut_money | 干保范围金额(自费1) |
| gbfwwje | ut_money | 干保范围外金额(自费2) |
| gbfwgrzf | ut_money | 干保范围内个人现金支付 |
| gbfwgbzf | ut_money | 干保范围内干保支付 |
| jmjsbz | ut_bz | 减免标志(0-正常结算，1-医保减免，2-财政减免) |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_YS_NRYJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 firstzddm | ut_zddm | 主治医师第一次查房诊断ICD |
| firstzdmc | ut_mc64 | 主治医师第一次查房诊断 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| bscs | ut_mc32 | 病史陈述者 |
| zsnr | ut_mc64 | 主诉 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| fbjq | varchar(12) | 发病节气 |
| yexh | ut_syxh | 增加婴儿序号 |
| bcxh | ut_xh12 | - |

---

## BQ_YS_NRYJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别 0现病史，1过去史，2个人史，3家族史，4婚姻史，5体格检查，6专科检查，7实验室及辅助检查，9处理原则  11望诊12闻诊13切诊14四诊摘要15辨证分析16治则17煎服法18调护19方药说明 10月经史 20过敏史 21生育史 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_NSCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| yexh | ut_syxh | 增加婴儿序号 |
| bcxh | ut_xh12 | - |

---

## BQ_YS_NSCJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别0病史记录,1检查情况,2实验室及辅助诊断,3初步诊断,4诊断依据,5鉴别诊断,6诊疗计划7:病史加体格检查,8诊断依据,9诊断计划,10煎服法,11一般资料与流行病学史 |
| notes | text | - |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_NBCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 病程录时间 |
| bcmc | ut_mc32 | 病程名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysxm | ut_name | 医生姓名 |
| 🔗 xgysdm | ut_czyh | 修改医生代码 |
| xgysxm | ut_name | 修改医生姓名 |
| xgxh | varchar(16) | 相关序号 |
| memo | ut_memo | 备注 |
| notes | text | 病程录内容 |
| ssbz | ut_bz | 手术标志 0 普通病程记录 1 术后病程开始记录(作为打印分页使用) |
| yexh | ut_syxh | 增加婴儿序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zyysdm | ut_czyh | - |
| zyysxm | ut_name | - |
| bclb | ut_bz | - |
| dybz | ut_bz | - |
| styhead | text | - |
| pageno | ut_xh9 | - |
| rownum | ut_xh9 | - |
| create | clustered | - |

---

## BQ_YS_NHZJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔗 qqksdm | ut_ksdm | 请求科室 |
| 🔗 qqysdm | ut_czyh | 请求医生 |
| 📅 jlrq | ut_rq16 | 会诊时间 |
| 🔗 hzksdm | ut_ksdm | 会诊科室 |
| 🔗 hzysdm | ut_czyh | 会诊医生 |
| ⚠️ jlzt | ut_bz | 记录状态0请求，1会诊，2作废 |
| memo | ut_memo | 备注 |
| qqnr | text | 请求内容 |
| hznr | text | 会诊内容 |
| hzdno | ut_xh12 | 会诊单号 BQ_YS_HZJLDJ.xh |
| tzczy | ut_czyh | 通知操作员 |
| ddczy | ut_czyh | 签到操作员 |
| tztime | ut_rq16 | 通知时间 |
| ddtime | ut_rq16 | 签到时间 |
| 🔗 qqbqdm | ut_ksdm | 病区代码 |
| scczy | ut_czyh | 删除时间 |
| sctime | ut_rq16 | 删除时间 |
| 🔗 hzbqdm | ut_ksdm | 会诊病区 |
| blzy | text | - |
| jcjg | text | - |
| hzyj | text | - |
| create | clustered | - |

---

## BQ_YS_NSSJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ssxh | ut_xh12 | 手术序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| memo | ut_memo | 备注 |
| notes | text | 手术经过 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| sqtl | varchar(255) | 术前讨论 |
| sqzb | varchar(255) | 术前准备 |
| sqxj | varchar(255) | 术前小结 |
| create | index | - |

---

## BQ_YS_NSSXYS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| ssxh | ut_xh12 | 手术序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 xyrq | ut_rq16 | 协议日期 |
| jsxm | ut_name | 家属签名 |
| ⚠️ jlzt | ut_bz | 记录状态0未签，1已签，2作废 |
| memo | ut_memo | 备注 |
| note1 | text | 手术的必要性及可能性： |
| note2 | text | 不利于手术的因素： |
| note3 | text | 麻醉和手术中的可能意外： |
| note4 | text | 可能发生的主要并发症： |
| ssqk | varchar(100) | 手术情况 |
| qmr | ut_name | 签名人 |
| qmrgx | ut_mc16 | 签名关系 |
| create | index | - |

---

## BQ_YS_NCYXJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| zlxg | ut_dm2 | 出院情况BQ_YS_CYQK.id |
| cyfs | ut_dm2 | 出院方式ZYB_CYFSK.id |
| 🔗 ysdm | ut_czyh | 主治医生代码 |
| ysdm1 | ut_czyh | 住院医生代码 |
| ysdm2 | ut_czyh | 实习医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| memo | ut_memo | 备注 |
| ryqk | text | 入院情况 |
| zyqk | text | 住院情况 |
| cyqk | text | 出院情况 |
| cyyz | text | 出院医嘱 |
| zlqk | text | 治疗情况   panlian 2004-01-09 |
| zysx | text | 出院注意事项 panlian 2004-01-09 |
| mzzd | text | 门诊诊断 |
| hbz | text | 合并症 |
| hbz2 | text | 合并症2 |
| yexh | ut_syxh | - |
| ryzd | text | - |
| cyzd | text | - |
| zytz | text | - |
| zyhyjg | text | - |
| tshyjg | text | - |
| blzljg | text | - |
| zljg | text | - |
| bcxh | ut_xh12 | - |

---

## BQ_YS_NZZYSCF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| yexh | ut_syxh | - |

---

## BQ_YS_NZZYSCFMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_YS_ZZYSCF.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别 1目前诊断，2诊断依据，3鉴别诊断,必要的实验室检查，4中医辨证分析5治疗计划(原则)，6诊疗过程中应注意的问题，7向下级医生介绍治疗上的新进展 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| yexh | ut_syxh | - |

---

## BQ_YS_NZRYSCF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| yexh | ut_syxh | - |

---

## BQ_YS_NZRYSCFMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_YS_ZRYSCF.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别 (1)目前诊断;(2)诊断依据;(3)鉴别诊断,(必须鉴别的，三种以上);(4)中医辨证分析;(5)治疗方案(原则);(6)诊疗过程中应注意问题;(7)中医药学术进展及国内外医学新进展。 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| yexh | ut_syxh | - |

---

## BQ_YS_N24CRYJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zs | text | 主诉、 |
| ryqk | text | 入院情况、 |
| zljg | text | 诊疗经过、 |
| cyqk | text | 出院情况、 |
| cyyz | text | 出院医嘱、 |
| 🔗 ysdm | ut_czyh | 医师签名 |
| ysxm | ut_name | 医师签名 |
| yexh | ut_syxh | - |

---

## BQ_YS_NSWBLTL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 tlrq | ut_rq16 | 讨论日期 |
| zcr | ut_czyh | 主持人， |
| cjry | text | 及参加人员姓名，专业技术职务 |
| tlyj | text | 讨论内容 |
| yexh | ut_syxh | - |

---

## BQ_YS_NQJJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 📅 qjrq | ut_rq16 | 讨论日期 |
| zcr | ut_czyh | 主持人， |
| cjry | text | 及抢救人员姓名，专业技术职务 |
| bqbh | text | 病情变化情况 |
| qjcs | text | 抢救措施 |
| yexh | ut_syxh | - |

---

## BQ_YS_NSQTLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| sqzbqk | text | 术前准备情况 |
| sszz | text | 手术指征 |
| ssfa | text | 手术方案 |
| ffcs | text | 可能出现的意外及防范措施 |
| cjtlz | text | 参加讨论者的姓名 |
| zyjszw | text | 专业技术职务 |
| 📅 tlrq | ut_rq16 | 讨论日期 |
| jlz | ut_czyh | 记录者的签名 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_NSSTYS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| sqzd | ut_mc32 | 术前诊断名称 |
| ssmc | ut_mc32 | 手术名称 |
| bfz | text | 术前或术后可能出现的并发症 |
| ssfx | text | 手术风险 |
| hzqm | ut_name | 患者签名 |
| czyh | ut_czyh | 医生签名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_NTSJCZLTYS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| tsjc | ut_mc32 | 特殊检查项目 |
| tszl | ut_mc32 | 特殊治疗项目 |
| zlmd | text | 治疗目的 |
| bfz | text | 可能出现的并发症及风险 |
| hzqm | ut_name | 患者签名 |
| czyh | ut_czyh | 医生签名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_NSWJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 ryrq | ut_rq16 | 入院、日期 |
| swsj | ut_rq16 | 死亡时间 |
| ryqk | text | 入院清框 |
| ryzd | ut_mc32 | 入院诊断 |
| zljg | text | 诊疗经过（重点记录病情演变、抢救经过） |
| swyy | text | 死亡原因 |
| swzd | ut_mc32 | 死亡诊断 |
| yexh | ut_syxh | - |

---

## BQ_YS_NSSBLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 ssrq | ut_rq16 | 手术日期 |
| sqzd | ut_mc32 | 术前诊断 |
| szzd | ut_mc32 | 术中诊断 |
| ssmc | ut_mc32 | 手术名称 |
| ssz | text | 手术者及其助手 |
| mzff | text | 麻醉方法 |
| ssjg | text | 手术经过 |
| szqk | text | 术中出现情况及处理 |
| yexh | ut_syxh | 增加婴儿序号 |
| nxss | ut_mc16 | 拟行手术标志 1为'有';2为'无' |
| yjss | ut_mc16 | 有菌手术标志 1为'有';2为'无' |
| xzsshs | ut_czyh | 协助手术护士 |
| xhhs | ut_czyh | 巡回护士 |

---

## BQ_YS_NWZBRZRCF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| dqzymd | text | 当前主要矛盾 |
| jjmdff | text | 解决矛盾的方法 |
| czyh | ut_czyh | 操作员号 |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_NSHBCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| sssj | ut_rq16 | 手术时间 |
| szzd | ut_mc32 | 术中诊断 |
| mzfs | text | 麻醉方式 |
| ssfs | text | 手术方式 |
| ssjyjg | text | 手术简要经过 |
| shclcs | text | 术后处理措施 |
| shzysx | text | 术后应注意事项 |
| yexh | ut_syxh | 增加婴儿序号 |

---

## ZY_BZDMK

**用途**: (住院)住院病种代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 bzdm | int | - |
| bzmc | ut_mc64 | - |
| py | ut_py | - |
| wb | ut_py | - |
| pricelimit | ut_money | - |

---

## ZY_BZZDZJK

**用途**: (住院)住院病种诊断中间库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | - |
| 🔗 bzdm | int | - |
| 🔗 zddm | ut_zddm | - |

---

## BQ_HSYZHD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| yzlb | ut_bz | 0临时1长期 |
| 📅 hdrq | ut_rq8 | 核对日期 |
| hdhs | ut_czyh | 核对护士 |
| hdsj | varchar(5) | 核对时间 |

---

## YY_PWJJTSK

**用途**: 合理用药提示信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 patid | ut_xh12 | 病人patid |
| cfmxxh | ut_xh12 | SF_HJCFMXK.xh |
| tsbz | ut_bz | 0:没问题，1：一般问题，2：严重问题 |
| xtbz | ut_bz | 0:门诊，1：住院 |
| create | index | - |
| create | index | - |

---

## YY_NPWJJTSK

**用途**: 合理用药提示信息年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 patid | ut_xh12 | 病人patid |
| cfmxxh | ut_xh12 | SF_HJCFMXK.xh |
| tsbz | ut_bz | 0:没问题，1：一般问题，2：严重问题 |
| xtbz | ut_bz | 0:门诊，1：住院 |
| create | index | - |
| create | index | - |

---

## BQ_JLHXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fyxh | ut_xh12 | zy_brfymxk序号 |
| fzh | ut_xh12 | 分组号 |
| 🔑 patid | ut_syxh | 病人标识 |
| cth | varchar(20) | CT号 |
| xxh | varchar(20) | X线号 |
| mrih | varchar(20) | MRI号 |
| bch | varchar(20) | B超号 |

---

## SS_SSBWK

**用途**: (手术)手术部位表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 手术部位id |
| name | ut_mc64 | 手术部位名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | varchar(100) | 备注 |

---

## SS_SSFLK

**用途**: (手术)手术分类表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 手术分类id |
| name | ut_mc64 | 手术分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | varchar(100) | 备注 |

---

## SS_SSKSSDYK

**用途**: (手术)手术抗生素对应表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 手术分类id |
| ypmc | ut_mc64 | 药品名称 |
| bwid | ut_dm2 | 手术部位id SS_SSBWK.id |
| flid | ut_dm2 | 手术分类id SS_SSFLK.id |
| qkid | ut_dm2 | 手术切口id SS_QKDJK.id |
| memo | varchar(100) | 备注 |
| create | index | - |

---

## BQ_QFYZ_TMP

**用途**: 保存医嘱确费时的临时数据，用于材料执行的存储过程


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| nbxh | ut_xh12 | 自增列 |
| 🔑 xh | ut_xh12 | 用于更新的序号 |
| yexh | ut_xh12 | - |
| fzxh | ut_xh12 | 用于执行成功以后的更新 |
| djfl | ut_dm4 | - |
| zxsxh | int | - |
| zxlb | ut_bz | 0 BQ_FYQQK 1 BQ_SYCFXXK  2 BQ_YJQQK 3 联动材料  4直接确费项目 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| zjls | int | 成组记录数 |
| isqfkz | ut_bz | 是否欠费控制 |
| 🔗 ysdm | ut_czyh | - |
| 🔗 idm | ut_xh9 | - |
| 🔗 ypdm | ut_xmdm | - |
| 🔗 yfdm | ut_ksdm | - |
| qqlx | ut_bz | - |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl10 | 药品数量 |
| 🔑 yzxh | ut_xh12 | - |
| ybshbz | ut_bz | - |
| ybspbh | ut_mc32 | - |
| 🔗 lcxmdm | ut_xmdm | - |
| lcxmmc | ut_mc64 | - |
| ⚠️ jlzt | ut_bz | - |
| 📅 zxrq | ut_rq16 | - |
| ispreqf | ut_bz | - |
| 🔑 syxh | ut_syxh | - |
| crsj | char(16) | - |

---

## BQ_YZ_TMP

**用途**: 保存医嘱的临时数据，用于材料执行的存储过程


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 yzxh | ut_xh12 | - |
| fzxh | ut_xh12 | - |
| djfl | ut_dm4 | 单据分类 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc32 | 药品名称 |
| yznr | ut_mc64 | 医嘱内容 |
| ztnr | ut_mc64 | 嘱托内容 |
| ypgg | ut_mc32 | 药品规格 |
| ypsl | ut_sl10 | 药品数量 |
| ypdw | ut_unit | 药品单位 |
| zdydj | ut_money | 自定义单价 |
| ypyf | ut_dm2 | 药品用法 |
| yzlb | ut_bz | 医嘱类别（0:药品，1治疗，3膳食，4输血，5护理，6检查，7检验，8输液） |
| yjqrbz | ut_bz | 医技确认标志 |
| qqlx | ut_bz | 请求类型（0临时医嘱，1长期医嘱） |
| zbybz | ut_bz | 自备药品标志 0：非自备 1：自备 |
| yexh | ut_syxh | 婴儿序号，Add by Wang Yi, 2003.03.04 |
| hzxm | ut_name | 患者姓名 |
| 🔑 syxh | ut_syxh | - |
| mcsl | ut_sl10 | 每次数量 |
| mcjl | numeric(12 | 每次剂量 |
| sldw | ut_unit | 每次数量 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| pcmc | ut_mc32 | 频次名称 |
| yfmc | ut_mc32 | 用法名称 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| dqzxsj | ut_rq16 | 当前执行时间 |
| 📅 yzxrq | ut_rq8 | 预执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| zxcs | int | 执行次数 |
| zxzq | int | 执行周期 |
| zxzqdw | ut_bz | 执行周期时间单位(-1:不规则周期，0：天,1：小时,2：分钟) |
| 🔗 zdm | char(7) | 周代码 |
| zxsj | ut_mc64 | 执行时间 |
| ljlybz | ut_bz | 累计领药标志 |
| dwxs | ut_dwxs | 单位系数  agg 2008.11.02 增加门诊单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，1药库单位，2门诊单位，3住院单位，4进货单位) |
| ykxs | ut_dwxs | 药库系数 |
| xmdj | ut_money | 项目单价 |
| 🔗 jxdm | ut_jxdm | 剂型代码 |
| cgyzbz | ut_bz | 常规医嘱标志 |
| xdfh | ut_xh12 | 协定方号 |
| ⚠️ jlzt | ut_bz | - |
| tylx | ut_mc64 | - |
| tysm | ut_mc64 | - |
| ldxm | ut_bz | 是否联动项目 |
| yzzt | ut_bz | - |
| ybshbz | ut_bz | - |
| ybspbh | ut_mc32 | - |
| 🔗 lcxmdm | ut_xmdm | agg 2004.09.10 临床项目代码 |
| lcxmmc | ut_mc64 | agg 2004.09.10 临床项目名称 |
| sqdxh | ut_xh12 | - |
| 📅 lrrq | ut_rq16 | tony 2005.07.08 录入日期 |
| memo2 | ut_memo | tony 2005.07.08 医嘱校验字段 |
| yzdjfl | ut_dm4 | Koala 2005.08.11 医嘱执行单据 |
| zxsxh | int | Koala 2005.08.11 执行顺序号 |
| isqfkz | ut_bz | Koaal   2005.08.12 是否欠费控制 |
| zxmemo | ut_memo | cll 2005.10.09 执行的memo |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| jybz | ut_bz | - |
| blzbz | ut_bz | 补临嘱标志 |
| dmjsbz | ut_bz | - |
| dmjsxx | varchar(200) | 毒麻精神类药品显示信息 zsb added. |
| crsj | char(16) | - |

---

## BQ_YZZX_TMP

**用途**: 保存医嘱执行的临时数据，用于材料执行的存储过程


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 yzxh | ut_xh12 | - |
| 📅 zxrq | ut_rq8 | 执行日期 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| ⚠️ jlzt | ut_bz | - |
| fzxh | ut_xh12 | - |
| 🔑 syxh | ut_xh12 | - |
| crsj | char(16) | - |

---

## BL_NLSYZZXJL

**用途**: 年临时医嘱执行记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lsyzxh | ut_xh12 | 临时医嘱序号(BL_LSYZHC.lsyzxh) |
| hissyxh | ut_syxh | HIS首页序号(BL_BRSYK.hissyxh) |
| jhzxsj | char(19) | 计划执行时间 |
| zxsj | char(19) | (实际)执行时间 |
| zxhs | ut_czyh | 执行护士(YY_ZGDMK.zgdm) |
| jhscsj | char(19) | 计划生成时间 |
| yxjl | ut_bz | 有效记录(YY_SJLBMXK.mxbh lbbh = 0) |
| create | index | - |

---

## BL_NCQYZZXJL

**用途**: 年长期医嘱执行记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cqyzxh | ut_xh12 | 长期医嘱序号(BL_CQYZHC.cqyzxh) |
| hissyxh | ut_syxh | HIS首页序号(BL_BRSYK.hissyxh) |
| jhzxsj | char(19) | 计划执行时间 |
| zxsj | char(19) | (实际)执行时间 |
| zxhs | ut_czyh | 执行护士(YY_ZGDMK.zgdm) |
| jhscsj | char(19) | 计划生成时间 |
| yxjl | ut_bz | 有效记录(YY_SJLBMXK.mxbh lbbh = 0) |
| create | index | - |

---

## BQ_SJBPDYK

**用途**: 时间编批对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sj | ut_rq16 | 时间 |
| bph | varchar(12) | 编批号 |
| memo | ut_memo | 备注 |

---

## YY_KSFMQKDYK

**用途**: 科室默认分娩情况对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 fmqkdm | ut_xh12 | 分娩情况代码 |
| memo | ut_memo | 备注 |

---

## YY_YEDJYEZK

**用途**: 婴儿状况库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| mrbz | ut_bz | 默认科室标志 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_YEDJYCQK

**用途**: 异常情况库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| mrbz | ut_bz | 默认科室标志 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YY_YEDJHYQK

**用途**: 会阴切开代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| mrbz | ut_bz | 默认科室标志 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_SYTSK

**用途**: 输液提示库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| tsnr | varchar(1000) | 提示内容 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_CQZHYY

**用途**: 出区召回原因


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| zhyy | varchar(1000) | 召回原因 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BL_TMYZDYK_TMP

**用途**: 条码医嘱对应临时库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 自增序号，用于标记默认顺序 |
| yztm | ut_mc32 | 医嘱条码 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| kfbz | ut_bz | 口服标志 |
| 🔗 yfdm | varchar(2) | 用法代码(YY_YPYFK.yfdm) |
| hissyxh | ut_syxh | HIS首页序号(BL_BRSYK.hissyxh) |
| 📅 scrq | char(19) | 生成日期 |
| dzxsj | char(19) | 待执行时间 |
| cqlsbz | ut_bz | 长期临时标志 |
| yxjl | ut_bz | 有效记录 |

---

## BQ_XMBJSSZ

**用途**: 项目背景色设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_mc32 | 医保代码 |
| ypbz | ut_bz | 药品标识，0药品，1非药品 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 xmdm | ut_xmdm | 收费项目代码 |
| color | ut_mc32 | 颜色 |

---

## BQ_FYQQYZYTJL

**用途**: 发药请求停止记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| fzxh | ut_xh12 | 分组序号 |
| czyh | ut_czyh | 操作员号 |

---

## BQ_CQYZDJDY

**用途**: 长期医嘱单据打印


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 syxh | ut_syxh | - |
| qqlx | ut_bz | 请求类型（0临时医嘱，1长期医嘱） |
| 🔑 yzxh | ut_xh12 | - |
| 🔗 idm | ut_xh9 | 药品idm |
| ypmc | ut_mc32 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| ypyf | ut_dm2 | 药品用法 |
| yfmc | ut_mc32 | 用法名称 |
| 🔗 pcdm | ut_dm2 | 频次 |
| pcmc | ut_mc32 | 频次名称 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| zxcs | int | 执行次数 |
| zxzq | int | 执行周期 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| zxzqdw | ut_bz | 执行周期时间单位(-1:不规则周期，0：天,1：小时,2：分钟) |
| 🔗 zdm | char(7) | 周代码 |
| 📅 dyrq | ut_rq8 | 打印日期 |
| zxsj | ut_mc64 | 执行时间 |
| fzxh | ut_xh12 | 分组序号 |
| psbz | ut_bz | 皮试标志 |
| zh | ut_xh12 | 组号 |
| ztnr | ut_mc64 | - |
| lrczy | ut_mc32 | - |
| shczy | ut_mc32 | - |

---

## BQ_LSYZDJDY

**用途**: 临时医嘱单据打印


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 syxh | ut_syxh | - |
| qqlx | ut_bz | 请求类型（0临时医嘱，1长期医嘱） |
| 🔑 yzxh | ut_xh12 | - |
| 🔗 idm | ut_xh9 | 药品idm |
| ypmc | ut_mc32 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| ypyf | ut_dm2 | 药品用法 |
| yfmc | ut_mc32 | 用法名称 |
| 🔗 pcdm | ut_dm2 | 频次 |
| pcmc | ut_mc32 | 频次名称 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| zxcs | int | 执行次数 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| 📅 dyrq | ut_rq8 | 打印日期 |
| zxsj | ut_mc64 | 执行时间 |
| fzxh | ut_xh12 | 分组序号 |
| psbz | ut_bz | 皮试标志 |
| zh | ut_xh12 | 组号 |
| ztnr | ut_mc64 | - |
| lrczy | ut_mc32 | - |
| shczy | ut_mc32 | - |

---

## TJ_YXPGDWK

**用途**: 优先评估单位


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dw_id | ut_ybdwdm | 单位代码(= YY_YBDWBMK.id) |
| dw_mc | ut_mc64 | 单位名称(= YY_YBDWBMK.name) |
| 📅 yxpgrq | ut_rq16 | 优先评估日期 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| create | index | - |

---

## YF_SYBRHJK

**用途**: (药房输液病人呼叫库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | int | 序号 |
| 🔑 ksdm | ut_ksdm | 输液科室代码YF_SYKSDMK.id |
| 🔗 zwdm | ut_cwdm | 座位代码 |
| 📅 hjrq | ut_rq16 | 呼叫日期 |
| czyh | ut_czyh | 应答操作员 |
| ⚠️ zt | ut_bz | 标志(0 呼叫 1已应答) |

---

## BQ_YPQXDYK

**用途**: 药品去向对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 idm | ut_xh9 | 产地idm |
| qxlx | ut_bz | 去向类型 0:未设置， 1:一定不进静配中心，2:一定进静配中心 |
| czyh | ut_czyh | 操作员号 |
| 📅 czrq | ut_rq16 | 操作日期 |

---

## YY_CZYJZPZXX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sjjhid | int | 数据集合id |
| sjjhmc | varchar(64) | 数据集合名称 |
| proc_name | varchar(120) | 运行时存储过程 |

---

## BQ_YPQXDYK

**用途**: 药品去向对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 idm | ut_xh9 | 产地idm |
| qxlx | ut_bz | 去向类型 0:未设置， 1:一定不进静配中心，2:一定进静配中心 |
| czyh | ut_czyh | 操作员号 |
| 📅 czrq | ut_rq16 | 操作日期 |

---

## YY_KSYSJS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 科室医生代码 |
| name | ut_mc32 | 科室医生名称 |
| lb | ut_bz | 0医生 1科室 |
| photo | IMAGE | 照片 |
| jsnr | ut_memo | 备注 |

---

## SB_SBFKD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| fkpzh | ut_mc32 | 付款凭证号 |
| fkje | ut_je14 | 付款金额 |
| fkgys | ut_dm12 | 付款供应商ID（付款给哪个代理商） |
| 📅 fkrq | ut_rq16 | 付款日期 |
| fkr | ut_czyh | 付款人 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(0:未记帐 1:已记帐) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效 1：作废) |
| memo | ut_memo | 备注 |

---

## SB_SBFKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 付款明细序号 |
| zd_xh | ut_xh9 | 付款单序号 |
| rkdxh | ut_xh9 | 入库单序号 |
| rkmxlx | ut_bz | 入库明细类型  1 设备  2 附件 |
| rkdmxsbxh | ut_xh9 | 入库单明细设备序号  rkmxlx=1时取SB_SBRKMX.sbxh rkmxlx=2取SB_SBRKFJMX.sbxh |
| rkdmxfjxh | ut_xh12 | 入库单明细设备附件序号 rkmxlx=1时取0 rkmxlx=2取SB_SBRKFJMX.xh |
| rkdmxbcje | ut_je14 | 入库单明细本次金额 |
| memo | ut_memo | 备注 |

---

## BQ_YS_SYJBK_log

**用途**: 首页基本库备份log


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 yydm | ut_dm12 | 医院代码 |
| bahm | ut_name | 病案号 |
| zyhm | ut_blh | 住院号码 |
| brxm | ut_name | 病人姓名 |
| py | ut_py | 拼音（病人姓名缩写） |
| wb | ut_py | 五笔（病人姓名缩写） |
| brxz | ut_dm4 | 病人性质（即 医疗付款方式）（BQ_YS_DMZDK.id, lb = 1） |
| brly | ut_dm4 | 病人来源（BQ_YS_DMZDK.id, lb = 2） |
| rycs | int | 入院次数 |
| brxb | ut_sex | 病人性别(性别都直接保存中文 男、女、未知，但保留对应的代码字典)（BQ_YS_DMZDK.id, lb = 3） |
| csny | ut_rq8 | 出生年月日 |
| brnl | int | 病人年龄（实际的年龄，格式为YYYYMMDD，YYYY表示年的数值，MM表示月的数值，DD表示日的数值） |
| xsnl | ut_name | 显示年龄（根据实际情况显示的年龄，如XXX年，XX月XX天，XX天） |
| sfzh | ut_sfzh | 身份证号 |
| hyzk | ut_dm4 | 婚姻状况（BQ_YS_DMZDK.id, lb = 4） |
| 🔗 zydm | ut_dm4 | 职业代码（YY_ZYDMK.id） |
| 🔗 sfdm | ut_dqdm | 省(市)代码(YY_DQDMK.id, lb = 0) |
| 🔗 qxdm | ut_dqdm | 区(县)代码(YY_DQDMK.id, lb = 1) |
| 🔗 mzdm | ut_dm4 | 民族代码(YY_MZDMK.id) |
| 🔗 gjdm | ut_dm4 | 国籍代码(YY_GJDMK.id) |
| gzdw | ut_ybdwdm | 工作单位(YY_YBDWBMK.id) |
| dwdz | ut_mc64 | 单位地址 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| hkdz | ut_mc64 | 户口地址 |
| hkdh | ut_mc16 | 户口电话 |
| hkyb | ut_mc16 | 户口邮编 |
| lxrm | ut_name | 联系人名 |
| lxgx | ut_dm4 | 联系关系(YY_SHGXK.id) |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| sbkh | ut_cardno | 社保卡号 |
| bxkh | ut_cardno | 保险卡号 |
| qtkh | ut_cardno | 其他卡号 |
| ryqk | ut_dm4 | 入院时病情（BQ_YS_DMZDK.id, lb = 5） |
| ryks | ut_ksdm | 入院科室(YY_KSBMK.id) |
| rybq | ut_ksdm | 入院病区(ZY_BQDMK.id) |
| rych | ut_cwdm | 入院床号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| zkcs | int | 转科次数 |
| zkks | ut_ksdm | 转科科室(YY_KSBMK.id) |
| zkbq | ut_ksdm | 转科病区(ZY_BQDMK.id) |
| zkch | ut_cwdm | 转科床号 |
| 📅 zkrq | ut_rq16 | 转科日期 |
| cyks | ut_ksdm | 出院科室(YY_KSBMK.id) |
| cybq | ut_ksdm | 出院病区(ZY_BQDMK.id) |
| cych | ut_cwdm | 出院床号 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| zyts | int | 住院天数 |
| sqts | int | 术前天数 |
| shts | int | 术后天数 |
| mzzd | ut_zddm | 门诊诊断 BQ_YS_YYZDK.id) |
| ryzd | ut_zddm | 入院诊断 BQ_YS_YYZDK.id) |
| 📅 qzrq | ut_rq8 | 确诊日期 |
| qzts | int | 确诊天数 |
| qzlx | ut_bz | 确诊类型（BQ_YS_DMZDK.id, lb = 7） |
| zyzd | ut_zddm | 主要诊断 BQ_YS_YYZDK.id) |
| zljg | ut_dm4 | 主诊断治疗结果（BQ_YS_DMZDK.id, lb = 8） |
| bfz | ut_zddm | 并发症  BQ_YS_YYZDK.id) |
| bfjg | ut_dm4 | 并发症结果（BQ_YS_DMZDK.id, lb = 8） |
| yndygr | ut_zddm | 院内第一感染 BQ_YS_YYZDK.id) |
| dygrjg | ut_dm4 | 第一感染结果（BQ_YS_DMZDK.id, lb = 8） |
| yndegr | ut_zddm | 院内第二感染 BQ_YS_YYZDK.id) |
| degrjg | ut_dm4 | 第二感染结果（BQ_YS_DMZDK.id, lb = 8） |
| sszd | ut_zddm | 损伤中毒 BQ_YS_SSZDK.id) |
| zlbm | ut_zddm | 肿瘤编码 BQ_YS_ZLK.id) |
| blzd | ut_zddm | 病理诊断（BQ_YS_YYZDK.id） |
| blbh | ut_name | 病理编号（直接输入） |
| gmyw | ut_mc64 | 过敏药物（BQ_YS_DMZDK.id, lb = 10）（内容多选，最多3个，代码加','隔开） |
| 🔗 xxdm | ut_dm4 | 血型代码(YY_XXDMK.id) |
| qjcs | int | 抢救次数 |
| cgcs | int | 成功次数 |
| grcs | int | 感染次数 |
| szqk | int | 随诊情况(1：有随诊；2：否) |
| szqx | int | 随诊期限(随诊的时间长度) |
| szdw | ut_dm4 | 随诊单位（BQ_YS_DMZDK.id, lb = 11） |
| sjbl | ut_bz | 示教病历（1：有；2：否） |
| kybl | ut_bz | 科研病历（1：有；2：否） |
| crbg | ut_bz | 传染报告(1：有；2：否) |
| zlbg | ut_bz | 肿瘤报告（1：有；2：否） |
| xssw | ut_bz | 新生死亡（新生儿死亡报告）（1：是；2：否） |
| cfsw | ut_bz | 产妇死亡（孕产妇死亡报告）（1：是；2：否） |
| bazl | ut_dm4 | 病案质量（BQ_YS_DMZDK.id, lb = 16） |
| tbsy | ut_dm12 | 特别索引（最多选两个，用“,”隔开）（BQ_YS_DMZDK.id, lb = 9） |
| mcfh | ut_dm4 | 门出符合（BQ_YS_DMZDK.id, lb = 12）(1-符合,2-不符合,3-未知) |
| rcfh | ut_dm4 | 入出符合（BQ_YS_DMZDK.id, lb = 12） |
| qhfh | ut_dm4 | 手术前后符合（BQ_YS_DMZDK.id, lb = 12） |
| blfh | ut_dm4 | 病理符合（BQ_YS_DMZDK.id, lb = 12） |
| fsfh | ut_dm4 | 放射符合（BQ_YS_DMZDK.id, lb = 12） |
| ctfh | ut_dm4 | CT符合（BQ_YS_DMZDK.id, lb = 12） |
| sjqk | ut_bz | 尸检情况（1：有；2：否） |
| zlff | ut_mc32 | 治疗方法（BQ_YS_DMZDK.id, lb = 13）（内容多选，最多4个，' ' 加代码加','隔开） |
| qjff | ut_dm4 | 抢救方法（BQ_YS_DMZDK.id, lb = 14） |
| cyfs | ut_dm4 | 出院方式（BQ_YS_DMZDK.id, lb = 15） |
| sxqk | ut_bz | 输血情况（1：是；2：否） |
| sxfy | ut_bz | 输血反应（1：有；2：无） |
| sxpz1 | int | 输血品种1（红细胞，单位） |
| sxpz2 | int | 输血品种2（血小板，袋） |
| sxpz3 | int | 输血品种3（血浆，ml） |
| sxpz4 | int | 输血品种4（全血,ml） |
| sxpz5 | int | 输血品种5（其他,ml） |
| sycs | int | 输液次数 |
| syfy | int | 输液反应（1：有；2：无） |
| rsmdsc | ut_bz | 妊娠梅毒筛查（1：有；2：无） |
| mzys | ut_czyh | 门诊医生(VW_YSK.id, 除操作人员，医生等都从VW_YSK走) |
| zyys | ut_czyh | 住院医生 |
| zzys | ut_czyh | 主治医生 |
| zrys | ut_czyh | 主任医生 |
| kzr | ut_czyh | 科主任 |
| jxys | ut_czyh | 进修医师 |
| sxys1 | ut_czyh | 研究生实习医师 |
| sxys2 | ut_czyh | 实习医师 |
| bmy | ut_czyh | 编码员 |
| zkys | ut_czyh | 质控医师 |
| zkhs | ut_czyh | 质控护士 |
| 📅 barq | ut_rq8 | 质控日期 |
| zlry | ut_czyh | 整理人员 |
| hsz | ut_czyh | 护士长 |
| ssbz | ut_bz | 手术标志（1：是；2：否） |
| sfbrbz | ut_bz | 是否病人标志（1：是；2：否） |
| hy1 | ut_dm4 | 化验1(HBsAg)（BQ_YS_DMZDK.id, lb = 17） |
| hy2 | ut_dm4 | 化验2(HCV-Ab)（BQ_YS_DMZDK.id, lb = 17） |
| hy3 | ut_dm4 | 化验3(HIV-Ab)（BQ_YS_DMZDK.id, lb = 17） |
| rhjy | ut_dm4 | Rh检验（BQ_YS_DMZDK.id, lb = 17） |
| dyczl | ut_bz | 手术、治疗、检查、诊断本院第一例（1：是；2：否） |
| wysfzl | ut_bz | 入院前是否经外院治疗(1：有；2：无） |
| rytj | ut_dm4 | 入院途径（BQ_YS_DMZDK.id, lb = 6） |
| cyfs_zy | ut_dm4 | 出院方式（BQ_YS_DMZDK.id, lb = 19）(1.常规2.自动3.转院) |
| zllb | ut_dm4 | 治疗类别（BQ_YS_DMZDK.id, lb = 20）( 1.中2.西3.中西) |
| zzzyzj | ut_dm4 | 自制中药制剂（1：有；2：无） |
| mzzd_zy | ut_zddm | 门诊诊断(中医) BQ_YS_ZYZDK.id) |
| mzzh_zy | ut_zddm | 门诊症候（中医） BQ_YS_ZYZDK.id) |
| ryzd_zy | ut_zddm | 入院诊断（中医） BQ_YS_ZYZDK.id) |
| ryzh_zy | ut_zddm | 入院症候（中医） BQ_YS_ZYZDK.id) |
| zyzd_zy | ut_zddm | 主要诊断（中医）－主病 BQ_YS_ZYZDK.id) |
| zyzz_zy | ut_zddm | 主要主证（中医） BQ_YS_ZYZDK.id) |
| zgqk_zy | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |
| mcfh_zy | ut_dm4 | 门出符合情况(中医)（BQ_YS_DMZDK.id, lb = 12） |
| rcfh_zy | ut_dm4 | 入出符合情况(中医)（BQ_YS_DMZDK.id, lb = 12） |
| qjff_zy | ut_dm4 | 抢救方法（中医）（BQ_YS_DMZDK.id, lb = 20）(1.中2.西3.中西) |
| zywz | ut_bz | 住院危重（住院期间出现危重）(1：是；2：否) |
| zyjz | ut_bz | 住院急症（住院期间出现急症）(1：是；2：否) |
| zyyn | ut_bz | 住院疑难（住院期间出现疑难情况）(1.是2.否) |
| swzd | ut_zddm | 死亡诊断（中医专用）（BQ_YS_YYZDK.id） |
| zfy | ut_money | 总费用(住院费) |
| cwf | ut_money | 床位费 |
| xyf | ut_money | 西药费 |
| chengyf | ut_money | （中）成药费 |
| caoyf | ut_money | （中）草药费 |
| jcf | ut_money | 检查费 |
| zhilf | ut_money | 治疗费 |
| zhenlf | ut_money | 诊疗费 |
| fsf | ut_money | 放射费 |
| ssf | ut_money | 手术费 |
| hyf | ut_money | 化验费 |
| hlf | ut_money | 护理费 |
| sxf | ut_money | 输血费 |
| syf | ut_money | 输氧费 |
| jsf | ut_money | 接生费 |
| pcf | ut_money | 陪床费 |
| mzf | ut_money | 麻醉费 |
| yef | ut_money | 婴儿费 |
| qtf1 | ut_money | 其他费1 |
| qtf2 | ut_money | 其他费2 |
| qtf3 | ut_money | 其他费3 |
| gsrxm | ut_name | 供史人姓名 |
| gsrgx | ut_dm4 | 供史人关系(YY_SHGXK.id) |
| xjkkcd | ut_dm4 | 详尽可靠程度（BQ_YS_DMZDK.id, lb = 21） |
| whcd | ut_dm4 | 文化程度（精神专用）（BQ_YS_DMZDK.id, lb = 25） |
| jsyc | ut_zddm | 精神遗传（BQ_YS_JSYCK.id） |
| qbyy | ut_mc32 | 起病诱因（BQ_YS_DMZDK.id, lb = 22）（内容多选，最多3个，代码加','隔开） |
| lczz | ut_mc32 | 临床症状（BQ_YS_DMZDK.id, lb = 23）（内容多选，最多5个，代码加','隔开） |
| cyyy | ut_dm4 | 出院原因（BQ_YS_DMZDK.id, lb = 24） |
| cyzz | ut_mc64 | 出院症状（BQ_YS_DMZDK.id, lb = 23）（内容多选，最多5个，代码加','隔开） |
| swyy | ut_dm4 | 死亡原因（精神专用）（BQ_YS_DMZDK.id, lb = 36） |
| jccs | int | 检查次数(孕妇产前) |
| chcx | int | 产后出血(出血量，单位 毫升) |
| yebz | ut_bz | 婴儿标志（1：是；2：否） |
| yetb | ut_bz | 婴儿胎别(本次生产是几胞胎) |
| yetc | ut_bz | 婴儿胎次(本次生产是产妇第几次怀孕) |
| cfcc | ut_bz | 产妇产次（本次生产是产妇第几次生产） |
| plqk | ut_dm4 | 破裂情况（BQ_YS_DMZDK.id, lb = 31） |
| cfys | ut_dm4 | 产妇羊水（BQ_YS_DMZDK.id, lb = 37） |
| cfxy | ut_dm4 | 产妇血压（BQ_YS_DMZDK.id, lb = 38） |
| cfyz | int | 产妇孕周（单位周） |
| jsys | ut_czyh | 接生医生 |
| jbxz | ut_dm4 | 疾病性质 （BQ_YS_DMZDK.id, lb = 40） |
| ynzd | ut_dm4 | 院内诊断 （BQ_YS_DMZDK.id, lb = 99） |
| ⚠️ jlzt | ut_bz | 记录状态（0：正常；1：停用；2：已审核） |
| 📅 srrq | ut_rq16 | 输入病案日期 |
| czyid | ut_czyh | 操作员id号 |
| shry | ut_czyh | 审核人员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| qybah | ut_name | 前一病案号 |
| scqz | ut_dm2 | 首次确诊(1：是；2：否) |
| ckbz | ut_dm2 | 产科标志(1：是；2：否) |
| srss | ut_bz | 三日手术标志（1：是；2：否） |
| ctph | ut_dm12 | CT片号 |
| xph | ut_dm12 | X片号 |
| sbbz | integer | 上报标志,1:未上报；2：已上报 |
| his_syxh | ut_syxh | HIS系统病人syxh |
| qt01 | ut_memo | 其他补充字段qt01-qt10 |
| qt02 | ut_memo | - |
| qt03 | ut_memo | - |
| qt04 | ut_memo | - |
| qt05 | ut_memo | - |
| qt06 | ut_memo | - |
| qt07 | ut_memo | - |
| qt08 | ut_memo | - |
| qt09 | ut_memo | - |
| qt10 | ut_memo | - |
| bfzjg | ut_memo | 并发症结果 |
| qt0 | ut_money | 备用金额字段qt0 |
| qt1 | ut_money | 备用金额字段qt1 |
| qt2 | ut_money | 备用金额字段qt2 |
| qt3 | ut_money | 备用金额字段qt3 |
| qt4 | ut_money | 备用金额字段qt4 |
| qt5 | ut_money | 备用金额字段qt5 |
| qt6 | ut_money | 备用金额字段qt6 |
| qt7 | ut_money | 备用金额字段qt7 |
| qt8 | ut_money | 备用金额字段qt8 |
| qt9 | ut_money | 备用金额字段qt9 |
| zyzdmc | ut_mc64 | 住院诊断名称 |
| tjbz | ut_bz | - |
| sqys | ut_czyh | 申请医生 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_SFXMQRK

**用途**: 病区-收费项目确认库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| hzxm | ut_name | 患者姓名 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 BQ_LSYZK.xh or BQ_CQYZK.xh |
| yzlb | ut_bz | 医嘱类别 0：临时，1：长期 |
| qqxh | ut_xh12 | BQ_YJQQK.xh |
| 🔗 cd_idm | ut_xh9 | - |
| 🔗 gg_idm | ut_xh9 | - |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 药品数量 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| lcxmmc | ut_mc64 | 临床项目名称 |
| memo | ut_memo | - |
| qrsl | ut_sl10 | 确认数量 |
| jjsl | ut_sl10 | 拒绝数量 |

### 索引

`idx_lrrq`(lrrq), `idx_syxh`(syxh)

---

## BQ_SFXMQRMXK

**用途**: 病区-收费项目确认明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| qrxh | ut_xh12 | BQ_SFXMQRK.xh |
| 📅 qrrq | ut_rq16 | 确认日期 |
| qrczy | ut_czyh | 确认操作员 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| qrsl | ut_sl10 | 确认数量 |
| ⚠️ jlzt | ut_bz | 状态（0,确认 1,拒绝） |
| zlxg | ut_memo | 资料效果 |
| memo | ut_memo | 备注 |
| qxczy | ut_czyh | 取消操作员 |
| 📅 qxrq | ut_rq16 | 取消日期 |

### 索引

`idx_qrrq`(qrrq), `idx_qrxh`(qrxh)

---

## BQ_XYQRXMK

**用途**: 病区-需要确认项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | - |
| 🔗 ypdm | ut_xmdm | - |
| ypmc | ut_mc64 | - |
| 🔗 lcxmdm | ut_xmdm | - |
| lcxmmc | ut_mc64 | - |
| yxbz | ut_bz | - |

---

## BQ_HS_HZFYQQK

**用途**: 病区-护士-汇总发药请求库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 qqrq | ut_rq16 | 请求日期，记录生成日期 |
| 🔗 qqksdm | ut_ksdm | 请求科室代码 |
| 🔗 qqbqdm | ut_ksdm | 请求病区代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| qqczy | ut_czyh | 请求操作员 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 药品单价 |
| qqsl | ut_sl10 | 请求数量，BQ_FYQQK中的count（） |
| sjsl | ut_sl10 | 实际请领数量 |
| ⚠️ jlzt | ut_bz | jlzt 0：录入，1：确认，2：已生成科室发药请求 |
| 📅 qrrq | ut_rq16 | 实际请领数量确认日期 |
| qrczy | ut_czyh | 实际请领数量确认操作员 |
| 📅 hzrq | ut_rq16 | 生成科室发药请求日期 |
| hzczy | ut_czyh | 生成科室要发请求的操作员 |
| memo | ut_memo | - |

---

## BQ_YS_CYLRFS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| sqlcon | varchar(255) | 条件，录入字符串 |
| ⚠️ jlzt | ut_bz | 记录状态(0：使用，1：停用) |
| hcbz | ut_bz | 互斥标志(0：不互斥，1：互斥) |
| memo | ut_memo | 备注 |

---

## SB_SBLBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | ABC分类代码 |
| name | ut_mc32 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## YF_SYRYK

**用途**: (输液人员库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | ut_dm2 | 类别(1配置人员 , 2 核对人员) |
| czyh | ut_czyh | 人员代码 |
| name | ut_name | 人员姓名 |
| dbbz | ut_bz | 当班标志 0未当班 1当班 |
| memo | ut_memo | - |

---

## WZ_XDFSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 消毒方式代码 |
| name | ut_mc32 | 消毒方式名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0在用1停用) |

---

## SS_SSXHK

**用途**: 门诊手术预约限号库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 xhrq | ut_rq8 | 日期(YYYYMMDD) |
| xhxq | ut_mc16 | 星期日(1-7) |
| xhs | int | 限号数 |
| czy | ut_czyh | 操作员号 |

---

## SS_SSAPSJK

**用途**: 门诊手术安排时间库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| apsj | ut_rq8 | 时间 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效记录   1：停用记录 |

---

## SS_MZSSYYMXK

**用途**: 门诊手术预约明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yyxh | ut_xh12 | 预约序号 <SS_MZSSYYDJK.xh> |
| cfmxxh | ut_xh12 | 处方明细序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| bw | varchar(10) | 部位 |

---

## SS_MZSSYYDJK

**用途**: 门诊手术预约登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yylsh | ut_xh12 | 预约流水号 |
| 🔑 patid | ut_syxh | 病人标识 |
| cardno | ut_cardno | 卡号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 📅 aprq | ut_rq16 | 安排日期 |
| 🔗 zddm | ut_xmdm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| 📅 djrq | ut_rq16 | 登记日期 |
| djczyh | ut_czyh | 登记操作员 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态(1正常，2撤销) |
| apbz | ut_bz | 安排标志(0 未安排 1已安排) |
| brAddress | varchar(50) | 增加病人联系地址 |
| brTelephone1 | varchar(20) | 增加病人联系电话1 |
| brTelephone2 | varchar(20) | 增加病人联系电话2 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## SB_HTSPQKK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| htxh | ut_xh9 | 合同序号 |
| spyy | TEXT | 索赔原因 |
| spjg | TEXT | 索赔结果 |
| jr | TEXT | 结论 |

---

## SB_HTFJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xh_fj | ut_xh9 | 附件序号 |
| 🔑 xh | ut_xh9 | 序号 |
| sbid | ut_xh12 | 设备ID |
| fjmc | ut_mc64 | 附件名称 |
| fjxh | ut_mc64 | 型号 |
| sl | ut_sl10 | 数量 |
| dj | ut_money | 单价 |
| ze | ut_je14 | 总额 |

---

## SB_CRKFSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| crkbz | ut_bz | 出入库标志(0:入库　1:出库) |
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| tsbz | ut_bz | 特殊标志(特殊标志：主要是对于一些可能的出入库方式，进行特别的处理) |
| memo | ut_memo | 备注 |

---

## SB_YFKDZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| htxh | ut_xh9 | 合同序号 |
| czyh | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| pzh | ut_sjh | 票证号 |
| fph | ut_sjh | 发票号 |
| fkfs | ut_dm5 | 付款方式 |
| bfl | ut_kl | 百分率 |
| fkr | ut_name | 付款人 |
| fksj | ut_rq16 | 付款时间 |
| bcfkje | ut_je14 | 本次付款金额 |
| ye | ut_je14 | 余额 |
| memo | ut_memo | 备注 |

---

## SB_KFTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 台帐序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 🔗 jfksdm | ut_dm5 | 计费科室代码 |
| ny | ut_ny | 年月 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| lb | ut_bz | 类别(0:设备操作1：期初 2：期末 3：调整) |
| kxh | ut_xh9 | 卡序号 |
| czyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| sl | ut_sl10 | 数量 |
| dj | ut_money | 单价 |
| je | ut_je14 | 金额 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| memo | ut_memo | 备注 |

---

## SB_SBCKFJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| sbxh | ut_xh9 | 设备序号 |
| sbid | ut_xh9 | 设备ID(如果取自设备品名库；存放ID,如果取自备件库，存0) |
| sbmc | ut_mc64 | 设备名称 |
| ggxh | ut_mc64 | 规格型号 |
| sl | ut_sl10 | 数量 |
| jldw | ut_unit | 计量单位 |
| dj | ut_je14 | 单价 |
| memo | ut_memo | 备注 |

---

## SB_WMGSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm12 | 代码 |
| mc | ut_mc32 | 名称 |
| jc | ut_mc16 | 简称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lxr | ut_name | 联系人 |
| dz | ut_mc64 | 地址 |
| khyh | ut_mc32 | 开户银行 |
| zh | ut_mc16 | 帐号 |
| sh | ut_mc16 | 税号 |
| yb | ut_mc16 | 邮编 |
| dh | ut_mc16 | 电话 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| jrzt | ut_bz | 记录状态 |
| khyx | ut_mc64 | 开户银行 |

---

## SB_SBZZCSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm12 | 代码 |
| mc | ut_mc32 | 名称 |
| jc | ut_mc16 | 简称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lxr | ut_name | 联系人 |
| dz | ut_mc32 | 地址 |
| khyx | ut_mc16 | 开户银行 |
| zh | ut_dm12 | 帐号 |
| sh | ut_dm12 | 税号 |
| yb | ut_mc16 | 邮编 |
| dh | ut_mc16 | 电话 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| ⚠️ jlzt | ut_zt | 记录状态 |
| yyzz | ut_mc64 | 营业执照 |
| xq | ut_rq8 | 有效期 |
| scxkz | ut_mc64 | 生产许可证 |
| scxq | ut_rq8 | 生产有效期 |
| wsxkz | ut_mc64 | 卫生许可证 |
| wsxq | ut_rq8 | 卫生有效期 |

---

## SB_DLCSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm12 | 代码 |
| mc | ut_mc32 | 名称 |
| jc | ut_mc16 | 简称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lxr | ut_name | 联系人 |
| dz | ut_mc64 | 地址 |
| khyh | ut_mc32 | 开户银行 |
| zh | ut_mc16 | 帐号 |
| sh | ut_mc16 | 税号 |
| yb | ut_mc16 | 邮编 |
| dh | ut_mc16 | 电话 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| jrzt | ut_bz | 记录状态 |
| yyzz | ut_mc64 | 营业执照 |
| yyxq | ut_rq8 | 营业有效期 |
| jyxkz | ut_mc64 | 经营许可证 |
| jyxq | ut_rq8 | 经营有效期 |

---

## SB_WXDWDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm12 | 代码 |
| mc | ut_mc32 | 名称 |
| jc | ut_mc16 | 简称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lxr | ut_name | 联系人 |
| dz | ut_mc32 | 地址 |
| khyx | ut_mc16 | 开户银行 |
| zh | ut_dm12 | 帐号 |
| sh | ut_dm12 | 税号 |
| yb | ut_dm12 | 邮编 |
| dh | ut_mc16 | 电话 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| ⚠️ jlzt | ut_zt | 记录状态 |

---

## SB_SLTJD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_SLTJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| kxh | ut_xh9 | 卡序号 |
| syl | ut_hl | 使用率 |
| zjl | ut_hl | 折旧率 |
| sfwh | ut_bz | 是否完好(0:否 1:是) |
| ysrje | ut_je14 | 月收入金额 |
| yhcfy | ut_je14 | 月耗材费用 |
| ywxfy | ut_je14 | 月维修费用 |
| ysdfy | ut_je14 | 月水电费用 |
| yzjje | ut_je14 | 月折旧金额 |
| yqtfy | ut_je14 | 月其他费用 |
| memo | ut_memo | 备注 |

---

## SB_ZRZSZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| lx | ut_bz | 类型(0 转让 1 赠送) |
| wbdw | ut_mc64 | 外部单位(存放转让、赠送、调拨的对方单位名称) |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| fzr | ut_name | 负责人 |
| jbr | ut_name | 经办人 |
| ldps | ut_mc32 | 领导批示 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_ZRZSMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| zrje | ut_je14 | 转让金额 |
| cz | ut_je14 | 残值 |
| memo | ut_memo | 备注 |

---

## SB_XSDWK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ghdwdm | 销售单位编码 |
| name | ut_mc64 | 销售单位名称 |
| mcsx | ut_mc32 | 名称缩写 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| lxr | ut_name | 联系人 |
| dz | ut_mc64 | 地址 |
| khyh | ut_mc32 | 开户银行 |
| zh | ut_mc16 | 帐号 |
| sh | ut_mc16 | 税号 |
| yb | ut_mc16 | 邮编 |
| dh | ut_mc16 | 电话 |
| 🔗 dqdm | ut_dqdm | 地区代码 |
| yyzz | ut_mc64 | 营业执照 |
| yyxq | ut_rq8 | 营业有效期 |
| jyxkz | ut_mc64 | 经营许可证 |
| jyxq | ut_rq8 | 经营有效期 |

---

## SB_PZGLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| pzxh | ut_xh12 | 票证序号 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| ny | ut_ny | 年月 |
| sfysk | ut_bz | 是否预收款(0 : 否； 1 ： 是) |
| glbz | ut_bz | 管理标志(0:合同1:入库单) |
| htxh | ut_xh9 | 合同序号或入库序号 |
| hth | ut_dm12 | 合同号或入库单号 |
| pzh | ut_sjh | 票证号 |
| 📅 pzrq | ut_rq16 | 票证日期 |
| zje | ut_je14 | 总金额 |
| czyh | ut_czyh | 操作员号 |
| jzbz | ut_bz | 记帐标志(0未记账，1已记账) |
| memo | ut_memo | 备注 |
| yzfje | ut_je14 | 已支付金额 |

---

## SB_PZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| pzxh | ut_xh12 | 票证序号 |
| kxh | ut_xh9 | 卡序号 |
| sbid | ut_xh9 | 设备ID |
| ggxh | ut_mc64 | 规格型号 |
| fph | ut_sjh | 发票号 |
| sl | ut_sl10 | 数量 |
| je | ut_je14 | 金额 |
| xsgs | ut_mc64 | 销售公司 |
| sfrk | ut_bz | 是否入库 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| jzbz | ut_bz | 记帐标志(0未记账，1已记账) |
| memo | ut_memo | 备注 |

---

## SB_SBZJFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zjfldm | ut_dm2 | 折旧分类代码 |
| name | ut_mc32 | 折旧分类名称 |
| py | ut_py | 拼音 |
| zjnx | ut_sl10 | 折旧年限 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## SB_BMZYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_YZTZZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| tzje | ut_je14 | 调整金额 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_SBDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| kxh | ut_xh9 | 卡序号 |
| cardno | ut_cardno | 卡片号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 🔗 jfksdm | ut_dm5 | 计费科室代码 |
| sbid | ut_xh9 | 设备ID |
| sbmc | ut_mc64 | 设备名称(取自品名库) |
| ggxh | ut_mc64 | 规格型号(取自入库单明细) |
| wmgs | ut_mc64 | 外贸公司 |
| dlcs | ut_mc64 | 代理厂商 |
| csmc | ut_mc64 | 制造厂商 |
| gjdmmc | ut_mc64 | 厂商国别 |
| scbh | ut_mc64 | 生产编号 |
| ccny | ut_ny | 出厂年月 |
| ly | ut_zt | 来源(一般指经费来源，现全默认为0自购 1调拔 2赠送 3自制 4科研) |
| xsdw | ut_mc64 | 销售单位 |
| 📅 rq | ut_rq16 | 日期(购入日期，后来加了购入时间，此字段已多余) |
| zcbh | ut_dm12 | 资产编号 |
| sbbh | ut_mc16 | 设备编号(取自出库单明细) |
| lyr | ut_name | 领用人 |
| jgr | ut_name | 经管人 |
| csje | ut_je14 | 初始金额 |
| cz | ut_je14 | 残值 |
| zldj | ut_bz | 整体质量等级(1-9) |
| ljzjje | ut_je14 | 累计折旧金额 |
| ljwxfy | ut_je14 | 累计维修费用 |
| ljqtfy | ut_je14 | 累计其他费用 |
| ljbyfy | ut_je14 | 累计保养费用 |
| ljzysj | ut_sl10 | 累计租用时间（单位：月） |
| ljzyje | ut_je14 | 累计租用金额 |
| sbzt | ut_bz | 设备状态(0 正常 1 报损 2 退役 3 暂借 4 转让 5 赠送 6 退库 7 作废) |
| memo | varchar(300) | 备注 |
| grsj | ut_rq16 | 购入时间 |
| tqnx | ut_sl10 | 提取年限 |
| 📅 syrq | ut_rq16 | 使用日期(即领用日期) |
| dah | ut_mc16 | 档案号 |
| 📅 tyrq | ut_rq16 | 退役日期 |
| tymemo | ut_memo | 退役备注 |
| cfdd | ut_mc32 | 存放地点 |
| sbpp | ut_mc64 | 设备品牌 |
| 📅 sbbxrq | ut_rq16 | 设备保修日期 |

### 索引

`idx_kxh`(kxh)

---

## SB_SBZJDJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| kxh | ut_xh9 | 卡序号 |
| 📅 rq | ut_rq16 | 日期时间 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| jcr | ut_mc16 | 借出人 |
| cjr | ut_mc16 | 承借人 |
| 📅 jhghrq | ut_rq8 | 计划还回日期 |
| sfyjgh | ut_bz | 是否已经归还 |
| 📅 ghrq | ut_rq8 | 归还日期 |
| jsr | ut_mc16 | 接收人 |
| ms | ut_mc64 | 描述 |
| memo | ut_memo | 备注 |

---

## SB_BYGZSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| kxh | ut_xh9 | 卡序号 |
| bybw | ut_mc64 | 保养部位 |
| bymc | ut_mc16 | 保养名称(主要填写如下字样：某某部位加润滑油等，保养部位+保养动作) |
| bylb | ut_bz | 保养类别(0:日常 1:一级 2:二级) |
| byzq | ut_sl10 | 保养周期(按天计算，依据设备的轴承转速的高低、负载的大小、温度等情况制定合理的周期) |
| 📅 byksrq | ut_rq8 | 保养开始日期 |
| clmc | ut_mc64 | 材料名称(保养使用材料名称，例如5号油等) |
| clsyl | ut_sl10 | 材料使用量(材料使用量，例如200毫升) |
| bxts | ut_sl10 | 累计保养次数(这是一个累计数字) |
| 📅 xcbyrq | ut_rq8 | 下次保养日期 |
| yxzt | ut_bz | 有效状态(0 有效 1 无效，区分该保养是否仍然继续) |
| byty | ut_mc64 | 保养提要(这是一个说明性文字) |
| zrr | ut_mc16 | 责任人(写明负责人) |
| memo | ut_memo | 备注 |

---

## SB_JDGZSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| kxh | ut_xh9 | 卡序号 |
| jlxm | ut_mc64 | 计量项目 |
| jdzq | ut_sl10 | 检定周期 |
| 📅 ksrq | ut_rq8 | 开始日期 |
| 📅 xcjdrq | ut_rq8 | 下次检定日期 |
| jddw | ut_mc64 | 检定单位 |
| lxr | ut_mc32 | 联系人 |
| dh | ut_mc32 | 电话 |
| zrbm | ut_dm5 | 责任部门 |
| zrr | ut_name | 责任人 |
| yxzt | ut_bz | 有效状态(0:有效1：作废) |
| memo | ut_memo | 备注 |

---

## SB_QJDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 登记序号 |
| qjxh | ut_xh9 | 强检规则序号 |
| jddw | ut_mc64 | 检定单位 |
| dh | ut_mc16 | 电话 |
| lxr | ut_name | 联系人 |
| clfw | ut_mc16 | 测量范围 |
| fdz | ut_kl | 分度值 |
| zqddj | ut_bz | 准确度等级(0 A 1 B) |
| hgqk | ut_bz | 合格情况(0:合格) |
| qjfy | ut_je14 | 强检费用 |
| 📅 sjrq | ut_rq8 | 送检日期 |
| sjr | ut_name | 送检人 |
| ms | ut_mc64 | 描述 |
| memo | ut_memo | 备注 |

---

## SB_ZJGZSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| kxh | ut_xh9 | 卡序号 |
| zjff | ut_bz | 折旧方法0 自定折旧法；1 不折旧；2 原值直线法；3 双倍余额递减法；4 工作量法；5 年数总和法；6固定折旧率法 |
| zdsynx | ut_sl10 | 自定使用年限 |
| zdnzje | ut_je14 | 自定年折旧额(当用户不用可选折旧方法时，可自定每年折旧的金额。此金额/12即为月折旧金额) |
| zdzgzl | ut_sl10 | 自定总工作量(按天次计算) |
| ywcgzl | ut_sl10 | 已完成工作量(按天次计算) |
| yzjys | ut_sl10 | 已折旧月数 |
| jczl | ut_kl | 净残值率 |
| cz | ut_je14 | 折旧后余额(残值) |
| yzje | ut_je14 | 月折旧额 |
| isjtzj | ut_bz | 是否计提折旧 |
| ljzjje | ut_je14 | 累计折旧金额 |
| cssj | ut_rq16 | 产生时间 |
| 📅 zjksrq | ut_rq16 | 折旧开始日期 |
| sm | ut_mc64 | 说明 |
| yxzt | ut_bz | 有效状态(0 无效 1 有效) |
| ny | ut_ny | 最后一次折旧年月 |
| ygdzjl | ut_kl | 月固定折旧率 |
| memo | ut_memo | 备注 |

---

## SB_JSDAK_OTHER


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| daxh | ut_xh9 | 档案序号 |
| wjbh | ut_mc16 | 文件编号 |
| sm | ut_mc64 | 主题说明 |
| wjm | ut_mc64 | 文件名 |
| rqsj | ut_rq16 | 日期时间 |
| memo | ut_memo | 备注 |

---

## SB_BYDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| byxh | ut_xh9 | 序号 |
| bygzxh | ut_xh9 | 保养规则序号 |
| 📅 byrq | ut_rq8 | 保养日期 |
| byms | ut_mc64 | 保养描述 |
| clmc | ut_mc64 | 材料名称(保养使用材料名称，例如5号油等) |
| clsyl | ut_sl10 | 材料使用量(材料使用量，例如200毫升) |
| clfy | ut_je14 | 材料费用 |
| qtfy | ut_je14 | 其他费用 |
| wcr | ut_mc16 | 完成人 |
| memo | ut_memo | 备注 |

---

## SB_DJKFJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jgxh | ut_xh9 | 结构序号 |
| kxh | ut_xh9 | 卡序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| sbid | ut_xh9 | 设备ID(如果取自设备品名库；存放ID,如果取自备件库，存0) |
| fjmc | ut_mc64 | 附件名称(取自品名库) |
| ggxh | ut_mc64 | 规格型号(取自入库单明细) |
| sbbh | ut_mc16 | 设备编号 |
| zcbh | ut_dm12 | 资产编号 |
| 📅 rq | ut_rq16 | 日期(登记日期)(出库时自动建卡，即出库日期) |
| sl | ut_sl10 | 数量 |
| jldw | ut_unit | 计量单位 |
| dj | ut_money | 单价 |
| je | ut_je14 | 金额 |
| zldj | ut_bz | 质量等级 |
| fjlx | ut_bz | 附件类型(0 原配 1 维修领用) |
| fjzt | ut_bz | 附件状态(0 在用 1 备用 2 退役) |
| memo | ut_memo | 备注 |

---

## SB_ZJCLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| gzxh | ut_xh9 | 规则序号 |
| 📅 zjrq | ut_rq8 | 折旧日期 |
| bczjje | ut_je14 | 本次折旧金额 |
| czy | ut_czyh | 操作员 |
| memo | ut_memo | 备注 |

---

## SB_JSDAK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| kxh | ut_xh9 | 卡序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| rkdh | ut_sjh | 入库单号 |
| sbid | ut_dm12 | 设备ID |
| dah | ut_dm12 | 档案号 |
| sybz | ut_bz | 试用标志(取值: 1-2(正常使用设备、试用设备)) |
| sbgfmc | ut_mc64 | 设备规范名称(新增时取设备名称，但可以由用户改变) |
| gbm | ut_dm12 | 国标码 |
| dkqx | ut_sl10 | 贷款期限 |
| dkll | ut_hl | 贷款利率 |
| jfly | ut_mc16 | 经费来源(0 科研 1 赠送 2 医疗) |
| dj | ut_money | 单价(金额) |
| xbje | ut_je14 | 下拨金额 |
| xbjebz | ut_mc16 | 下拨金额币制(美元 RMB 欧元，使用选择编辑器) |
| xbjehl | ut_hl | 下拨金额汇率 |
| zcje | ut_je14 | 自筹金额 |
| zcjebz | ut_mc16 | 自筹金额币制 |
| zcjehl | ut_hl | 自筹金额汇率 |
| fjsl | ut_sl10 | 附件数量 |
| sydw | ut_mc32 | 使用单位(可以编辑，可以从医院部门中选取) |
| 📅 ccrq | ut_rq16 | 出厂日期 |
| 📅 rkrq | ut_rq16 | 入库日期 |
| 📅 ckrq | ut_rq16 | 出库日期 |
| 📅 qyrq | ut_rq16 | 启用日期 |
| sbbh | ut_dm12 | 设备编号 |
| zldj | ut_bz | 质量等级(取值:1-4(一级品、二级品、三级品、四级品)) |
| lb | ut_bz | 类别(ABC分类)(取值：1-3(A类、B类，C类)) |
| kcbz | ut_bz | 库存标识(取值: 1-4(库存设备、旧品-指科室退回库房的旧设备、已出库设备、已退役设备)) |
| jdbz | ut_bz | 建档标志(1-2(直接建档、库存建档)) |
| rrsjsj | ut_rq16 | 录入数据时间 |

---

## SB_WXJGDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| djxh | ut_xh12 | 登记序号 |
| wxxh | ut_xh9 | 维修序号(当维修类型为定期检修类型时存放维修规则序号) |
| wzlx | ut_bz | 维修类型(0 故障维修 1 检修登记) |
| kxh | ut_xh9 | 卡序号 |
| wxbw | ut_mc32 | 维修部位 |
| zsgz | ut_mc64 | 主诉故障(说明故障情况) |
| 📅 sxrq | ut_rq8 | 送修日期 |
| 📅 xfrq | ut_rq8 | 修复日期 |
| wxdj | ut_mc64 | 维修登记(对维修情况的描述) |
| wxr | ut_mc16 | 维修人 |
| wxdwmc | ut_mc32 | 外修单位名称 |
| wxdwdz | ut_mc32 | 外修单位地址 |
| wxdwdh | ut_mc16 | 外修单位电话 |
| wxdwcz | ut_mc16 | 外修单位传真 |
| wxdwlxr | ut_name | 外修单位联系人 |
| wxgs | ut_sl10 | 维修工时 |
| zxjf | ut_je14 | 自修经费 |
| wxjf | ut_je14 | 维修经费 |
| pjje | ut_je14 | 配件金额 |
| sfsybj | ut_bz | 是否使用备件 |
| bcdjbz | ut_bz | 本次登记标志(0:未完成登记，可以修改 1:已完成，不能再修改) |
| ysr | ut_name | 验收人 |
| fph | ut_sjh | 发票号 |

---

## SB_KFTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| tzxh | ut_xh12 | 台帐序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| jgxh | ut_xh9 | 结构序号(登记卡附件序号) |
| djh | ut_sjh | 单据号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc64 | 操作名称 |
| czry | ut_name | 操作员 |
| tab_name | ut_mc32 | 表名 |
| tab_xh | ut_xh12 | 记录序号 |
| rsl | ut_sl10 | 入数量 |
| csl | ut_sl10 | 出数量 |
| jcsl | ut_sl10 | 结存数量 |
| rje | ut_je14 | 入金额 |
| cje | ut_je14 | 出金额 |
| jcje | ut_je14 | 结存金额 |
| memo | ut_memo | 备注 |

---

## SB_SBTYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| tylx | ut_bz | 退役类型(0:正常 1:报损 2:退库) |
| fzr | ut_name | 负责人 |
| jbr | ut_name | 经办人 |
| ldps | ut_mc32 | 领导批示 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_ZLDJTZZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| memo | ut_memo | 备注 |

---

## SB_PMBMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sbid | ut_xh9 | 设备ID |
| 🔗 sbdm | ut_dm15 | 设备代码 |
| yqsbmc | ut_mc64 | 仪器设备名称 |
| wb | ut_py | 五笔 |
| py | ut_py | 拼音 |
| abcfl | ut_dm2 | ABC分类(A,B,C,用于生产维修的ABC等级制) |
| 🔗 jenxdm | ut_dm2 | 金额年限代码(对应SB_JENXK中的id) |
| flm | ut_dm12 | 分类码(使用分类代码表) |
| jldw | ut_unit | 计量单位 |
| gbm | ut_dm12 | 国标码 |
| synx | ut_sl10 | 使用年限 |
| sfjlsb | ut_bz | 是否计量设备(0 否 1 是) |
| ⚠️ jlzt | ut_zt | 记录状态 |
| memo | ut_memo | 备注 |

---

## SB_DQJXGZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| kxh | ut_xh9 | 卡序号 |
| jxxm | ut_mc16 | 检修项目 |
| jxlx | ut_bz | 检修类型(0 大修 1 中修 2 小修) |
| jxzq | ut_sl10 | 检修周期 |
| 📅 ksrq | ut_rq8 | 开始日期 |
| 📅 xcjxrq | ut_rq8 | 下次检修日期 |
| zrbm | ut_dm5 | 责任部门 |
| zrr | ut_name | 责任人 |
| yxzt | ut_bz | 有效状态(0:有效1：作废) |
| memo | ut_memo | 备注 |

---

## SB_SBFYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| fylb | ut_bz | 费用类别(0 保养 1 维修 2 折旧 3 计量 4 其他) |
| jxlx | ut_bz | 检修类型(维修时存放0 大修 1 中修 2 小修) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |
| wxdwmc | ut_mc32 | 维修单位名称 |
| fph | ut_sjh | 发票号 |
| fkbz | ut_bz | 付款标志 |

---

## SB_YZTZMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| jyz | ut_je14 | 旧原值 |
| xyz | ut_je14 | 新原值 |
| tzyy | ut_mc64 | 调整原因 |
| yztb | ut_bz | 原值与残值是否同步调整0否1是 |
| yyz | ut_je14 | 原来的原值 |
| memo | ut_memo | 备注 |

---

## SB_BMZYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| 🔗 jfksdm | ut_dm5 | 计费科室代码 |
| ybm | ut_dm5 | 原部门 |
| xbm | ut_dm5 | 新部门 |
| tzyy | ut_mc64 | 调整原因 |
| je | ut_je14 | 金额 |
| sl | ut_sl10 | 数量 |
| sbbh | ut_mc16 | 设备编号 |
| memo | ut_memo | 备注 |
| cfdd | ut_mc32 | 存放地点 |

---

## SB_ZLDJTZMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| yzldj | ut_bz | 原质量等级 |
| tzhzldj | ut_bz | 调整后质量等级 |
| tzyy | ut_mc64 | 调整原因 |
| memo | ut_memo | 备注 |

---

## SB_SBTYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| 📅 sqrq | ut_rq8 | 申请日期 |
| sqly | ut_mc64 | 申请理由 |
| 📅 jcrq | ut_rq8 | 检查日期 |
| jcyj | ut_mc64 | 检查意见 |
| jdks | ut_mc64 | 鉴定科室 |
| jdr | ut_name | 鉴定人 |
| cz | ut_je14 | 残值(取自登记卡的残值) |
| hsje | ut_je14 | 回收金额 |
| 📅 tyrq | ut_rq8 | 退役日期 |
| tyqx | ut_bz | 退役去向(非空，取值：1-4(报废、转让、价拨、卖出)) |
| memo | ut_memo | 备注 |

---

## SB_SBFYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| je | ut_je14 | 金额 |
| memo | ut_memo | 备注 |

---

## SB_SBRKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 🔑 ksdm | ut_dm5 | 科室代码(直销科室代码，可以为空) |
| djh | ut_sjh | 单据号 |
| cgjhzd_xh | ut_xh12 | 采购计划帐单序号 |
| rkfs | ut_dm2 | 入库方式 |
| fph | ut_mc16 | 发票号 |
| 📅 fprq | ut_rq16 | 发票日期 |
| fhs | ut_mc64 | 供货商(代理商) |
| htxh | ut_xh9 | 合同序号 |
| wmgs | ut_mc64 | 外贸公司 |
| cbr | ut_name | 承办人 |
| jsr | ut_name | 接收人 |
| zjly | ut_bz | 资金来源(0自购 1调拔 2赠送 3自制 4科研) |
| rkje | ut_je14 | 入库金额 |
| jjje | ut_je14 | 进价金额 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效 1：作废) |
| dzbz | ut_bz | 到账完成标志(0未完成1已完成) |
| thbz | ut_bz | 退货标志(0:正常记录	1:退货记录	2:退货完成) |
| fkbz | ut_bz | 付款标志(0 未付款 1 已付款 2 已付款完成) |
| memo | ut_memo | 备注 |
| jfsyr | ut_czyh | 经费所有人代码 |
| jfdjbh | ut_mc32 | 经费登记编号 |
| lyr_id | ut_czyh | 直销入库领用代码 |
| lyr | ut_name | 直销入库领用人 |

---

## SB_SBRKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zd_xh | ut_xh9 | 帐单序号 |
| sbxh | ut_xh9 | 设备序号 |
| sbid | ut_xh9 | 设备ID |
| fph | ut_mc16 | 发票号 |
| 📅 fprq | ut_rq16 | 发票日期 |
| ggxh | ut_mc64 | 规格型号 |
| sccj | ut_mc64 | 生产厂家 |
| 🔗 gjdm | ut_mc64 | 国家代码 |
| scbh | ut_mc64 | 生产编号 |
| ccny | ut_ny | 出厂年月 |
| sblx | ut_bz | 设备类型(0 正常 1 赠送) |
| sl | ut_sl10 | 数量 |
| cksl | ut_sl10 | 已出库数量 |
| dzsl | ut_sl10 | 已到账数量 |
| thsl | ut_sl10 | 退货数量 |
| dj | ut_je14 | 单价 |
| jj | ut_je14 | 进价 |
| memo | ut_memo | 备注 |
| 📅 bxrq | ut_rq16 | 保修日期 |
| yfkje | ut_je14 | 已付款金额,入库单fkbz<>2有效 |

---

## SB_SBRKFJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| sbxh | ut_xh9 | 设备序号 |
| sbid | ut_xh9 | 设备ID(如果取自设备品名库；存放ID,如果取自备件库，存0) |
| sbmc | ut_mc64 | 设备名称 |
| ggxh | ut_mc64 | 规格型号 |
| sl | ut_sl10 | 数量 |
| jldw | ut_unit | 计量单位 |
| dj | ut_je14 | 单价 |
| jj | ut_je14 | 进价 |
| memo | ut_memo | 备注 |
| yfkje | ut_je14 | 已付款金额,入库单fkbz<>2有效 |

---

## SB_ZLDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| zlmc | ut_mc32 | 帐类名称 |
| fndjhsc | ut_bz | 单据号自动生成(0：手工录入 1：自动 默认自动生成1) |

---

## SB_ZLSQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| czryh | ut_czyh | 操作人员代码 |
| gnlb | Text | 功能列表(具有查询权限) |

---

## SB_SBBWL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| kxh | ut_xh9 | 卡序号 |
| 🔗 djrdm | ut_czyh | 登记人代码 |
| djrmc | ut_mc16 | 登记人名称 |
| 📅 djrq | ut_rq16 | 登记日期 |
| bwnr | ut_mc64 | 备忘内容 |

---

## SB_SBCKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号(根据HIS单据号的递增算法实现(日期 + 序号)) |
| shf | ut_dm5 | 收货方(外部单位代码或者是科室代码) |
| lyr | ut_name | 领用人 |
| shfbz | ut_bz | 收货方标志(0 科室 1库房 2个人) |
| lrczy | ut_czyh | 录入操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| jzczy | ut_czyh | 记帐操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| je | ut_je14 | 金额 |
| jzbz | ut_bz | 记帐标志(0：未记帐 1：记帐 3：红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效 1：作废) |
| memo | ut_memo | 备注 |

---

## SB_SBCKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zd_xh | ut_xh9 | 帐单序号 |
| sbxh | ut_xh9 | 出库设备序号(出库设备序号) |
| rkzd_xh | ut_xh12 | 入库帐单序号 |
| rksbxh | ut_xh9 | 入库设备序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| cardno | ut_cardno | 卡片号 |
| sbbh | ut_mc16 | 设备编号 |
| sbid | ut_xh9 | 设备ID |
| ggxh | ut_mc64 | 规格型号 |
| jgr | ut_name | 经管人 |
| sl | ut_sl14 | 数量 |
| dj | ut_je14 | 单价 |
| memo | ut_memo | 备注 |
| tm | ut_mc64 | 条码 |
| cfdd | ut_mc32 | 存放地点 |
| grsj | ut_rq16 | - |
| 📅 syrq | ut_rq16 | - |
| 📅 bxrq | ut_rq16 | - |

---

## SB_SBZKC


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| zd_xh | ut_xh9 | 帐单序号 |
| rkxh | ut_xh9 | 入库序号 |
| rkdh | ut_sjh | 入库单据号 |
| 📅 rkrq | ut_rq16 | 入库日期 |
| sbid | ut_xh9 | 设备ID |
| ggxh | ut_mc64 | 规格型号 |
| sccj | ut_dm12 | 生产厂家 |
| 🔗 gjdm | ut_dm12 | 国家代码 |
| sblx | ut_bz | 设备类型(0 正常 1 赠送) |
| cbr | ut_name | 承办人 |
| jsr | ut_name | 接收人 |
| sl | ut_sl14 | 数量 |
| je | ut_je14 | 金额 |
| ycksl | ut_sl10 | 已出库数量 |
| yckje | ut_je14 | 已出库金额 |
| memo | ut_memo | 备注 |

---

## SB_SBFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_mc16 | 分类代码 |
| name | ut_mc32 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 zjfldm | ut_dm2 | 所属折旧分类 |
| memo | ut_memo | 备注 |

---

## SB_CZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 操作代码 |
| name | ut_mc16 | 操作名称 |
| tab_name | ut_mc32 | 操作表名 |
| zfbz | ut_bz | 正负标志((0：+，1-，2零)) |
| memo | ut_memo | 备注 |

---

## SB_SBGNJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zmc | ut_mc32 | 组名称 |
| xmmc | ut_mc64 | 项目名称 |
| gnmc | ut_mc64 | 功能名称 |
| gncx | ut_mc32 | 功能程序(DLL) |
| ychs | ut_mc32 | 引出函数 |
| cslx | ut_bz | 参数类型(0 无参数 1 序号) |
| sybz | ut_bz | 使用标志(0 停用 1 使用) |
| hslx | ut_bz | 函数类型(0 过程 1 函数(确定返回值为Boolean)) |
| ms | ut_mc64 | 描述 |
| bz | ut_memo | 备注 |

---

## SB_KFMCK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| kfmc | ut_mc64 | 库房名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## SB_TJQSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 年月 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志 |
| memo | ut_memo | 备注 |

---

## SB_FJTYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| tylx | ut_bz | 退役类型(0:正常 1:报损 2:退库) |
| fzr | ut_name | 负责人 |
| jbr | ut_name | 经办人 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_FJTYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| jgxh | ut_xh12 | 结构序号 |
| 📅 sqrq | ut_rq8 | 申请日期 |
| sqly | ut_mc64 | 申请理由 |
| 📅 jcrq | ut_rq8 | 检查日期 |
| jcyj | ut_mc64 | 检查意见 |
| je | ut_je14 | 金额(取自登记卡附件的金额) |
| hsje | ut_je14 | 回收金额 |
| 📅 tyrq | ut_rq8 | 退役日期 |
| tyqx | ut_bz | 退役去向(非空，取值：1-4(报废、转让、价拨、卖出)) |
| memo | ut_memo | 备注 |

---

## SB_FJLYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| fzr | ut_name | 负责人 |
| jbr | ut_name | 经办人 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| memo | ut_memo | 备注 |

---

## SB_FJLYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号 |
| sbid | ut_xh9 | 设备ID(如果取自设备品名库；存放ID,如果取自备件库，存0) |
| fjmc | ut_mc64 | 附件名称(取自品名库) |
| ggxh | ut_mc64 | 规格型号 |
| sl | ut_sl10 | 数量 |
| jldw | ut_unit | 计量单位 |
| dj | ut_je14 | 单价 |
| memo | ut_memo | 备注 |
| sbxh | ut_xh9 | 设备序号 |

---

## SB_SGZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| cgjhzd_xh | ut_xh12 | 采购计划帐单序号 |
| 🔗 sgksdm | ut_dm5 | 申购科室代码 |
| 🔗 syksdm | ut_dm5 | 使用科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 sprq | ut_rq16 | 审批日期 |
| spczy | ut_czyh | 审批操作员 |
| spr | ut_czyh | 审批人(职工编码库) |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 审批标志(0:录入 1:已审批但未汇总为采购计划单 2:已汇总为采购计划单) |
| ⚠️ jlzt | ut_bz | 记录状态(0:录入 1：作废) |
| memo | ut_memo | 备注 |
| xmglzd_xh | ut_xh12 | 对应于SB_XMGLSGHZD(项目管理设备申购汇总单)中的xh |

---

## SB_SGMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| fph | ut_sjh | 发票号(回写) |
| sbid | ut_xh9 | 设备ID |
| ggxh | ut_mc64 | 规格型号 |
| cgj | ut_money | 采购价(实际发生额度) |
| cgsl | ut_sl10 | 采购数量 |
| memo | ut_memo | 备注 |
| sgsl | ut_sl10 | 申购数量 |

---

## SB_CGJHZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记帐标志(0:录入 1：记账 2:已入库) |
| ⚠️ jlzt | ut_bz | 记录状态(0:录入 1：作废) |
| lybz | ut_bz | 来源标志(0:手工 1:由申购单生成) |
| memo | ut_memo | 备注 |

---

## SB_CGJHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| sbid | ut_xh9 | 设备ID |
| ggxh | ut_mc64 | 规格型号 |
| fph | ut_sjh | 发票号(回写) |
| cgj | ut_money | 采购价(实际发生额度) |
| cgsl | ut_sl10 | 采购数量 |
| kcsl | ut_sl10 | 库存数量(记录当前的库存数量，允许为空) |
| memo | ut_memo | 备注 |

---

## SB_HTK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| htxh | ut_xh9 | 合同序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| hth | ut_mc32 | 合同号 |
| ndjhh | ut_mc16 | 年度计划号 |
| zbh | ut_mc16 | 招标号 |
| sph | ut_dm12 | 审批号 |
| xmmc | ut_mc64 | 项目名称 |
| myxz | ut_bz | 贸易性质(0 内贸 1 外贸) |
| mffzr | ut_mc16 | 买方负责人 |
| xsgs | ut_mc32 | 销售公司 |
| xsgsgj | ut_mc32 | 销售公司国家 |
| xsgsdz | ut_mc32 | 销售公司地址 |
| xsgsfzr | ut_mc16 | 销售公司负责人 |
| dlgs | ut_mc16 | 代理公司 |
| dldz | ut_mc32 | 代理公司地址 |
| dlfzr | ut_mc16 | 代理公司负责人 |
| sccs | ut_mc64 | 生产厂商 |
| sccsgj | ut_mc32 | 生产厂商国家 |
| sccsdz | ut_mc64 | 生产厂商地址 |
| bjje | ut_je14 | 报价金额 |
| cjje | ut_je14 | 成交金额 |
| gs | ut_kl | 关税 |
| fjf | ut_je14 | 附加费 |
| hjje | ut_je14 | 合计金额 |
| 📅 qdrq | ut_rq8 | 签定日期 |
| sbxh | ut_mc64 | 设备型号 |
| zltk | TEXT | 质量条款 |
| mfbxq | ut_dm4 | 免费保修期 |
| nkjl | ut_kl | 年开机率 |
| lbjyhj | ut_kl | 零备件优惠率 |
| rgclf | ut_je14 | 人工差旅费 |
| fwtk | TEXT | 服务条款 |
| sjzl | TEXT | 随机资料 |
| ysfs | ut_mc16 | 运输方式 |
| dhsj | ut_mc16 | 到货时间 |
| dhdd | ut_mc16 | 到货地点 |
| azsj | ut_mc32 | 安装时间 |
| ywje | ut_je14 | 延误金额 |
| jhtk | TEXT | 交货条款 |
| zstk | TEXT | 赠送条款 |
| pxtk | TEXT | 培训条款 |
| qttk | TEXT | 其他条款 |
| bz | ut_bz | 标志(非空,取值:0-3(未履行、已履行、已入库、索赔)) |
| czy | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| fktk | text | 付款条款 |
| qddd | ut_mc64 | 签订地点 |

---

## SB_HTMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| htxh | ut_mc64 | 合同序号 |
| sbid | ut_xh12 | 设备ID |
| sqks | ut_dm5 | 申请科室 |
| dj | ut_money | 单价 |
| sbmc | ut_mc64 | 设备名称(有附件则为1) |
| yt | ut_mc64 | 用途 |
| sbgg | ut_mc16 | 规格 |
| dhsl | ut_sl10 | 订货数量 |
| je | ut_je14 | 金额 |
| 🔗 csdm | ut_mc64 | 制造厂商代码 |
| 🔗 gjdm | ut_mc32 | 国家代码 |
| zyka | ut_mc32 | 装运口岸 |
| mdka | ut_mc32 | 目的口岸 |
| ysfs | ut_bz | 运输方式(取值:1-3(空运、海运、陆运)) |
| 📅 zhrq | ut_rq8 | 装货日期 |
| 📅 dhrq | ut_rq8 | 到货日期 |
| 📅 sjdhrq | ut_rq8 | 实际到货日期 |
| 📅 ysrq | ut_rq8 | 验收日期 |
| yssm | ut_mc64 | 验收说明 |
| ysjr | ut_dm2 | 验收结论(取值:1-2(通过验收、未通过)) |

---

## SB_MPK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mpxh | ut_xh9 | 名片序号 |
| xm | ut_name | 姓名 |
| xb | ut_dm4 | 性别 |
| gb | ut_mc64 | 国别 |
| zw | ut_mc16 | 职务 |
| flm | ut_xh9 | 分类 |
| gsmc | ut_mc64 | 公司名称 |
| dz | ut_mc64 | 地址 |
| yb | ut_dm12 | 邮编 |
| bgdh | ut_mc16 | 办公电话 |
| cz | ut_mc16 | 传真 |
| sj | ut_mc16 | 手机 |
| ch | ut_mc16 | 传呼 |
| zd | ut_mc16 | 宅电 |
| dzyj | ut_mc16 | 电子邮件 |
| wz | ut_mc16 | 网址 |
| yxzt | ut_bz | 有效状态 |
| bz | ut_memo | 备注 |

---

## SB_MPFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| flxh | ut_xh9 | 分类序号 |
| flmc | ut_mc16 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| yxbz | ut_zt | 有效标志 |
| bz | ut_memo | 备注 |

---

## SB_PDZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| pdfs | ut_bz | 盘点方式(0:全部1:按科室2:按分类3:自由录入) |
| 🔗 fsdm | ut_mc64 | 盘点方式对应代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(非空，取值:1-2(数量入库、实际入库)) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效 1：作废) |
| memo | ut_memo | 备注 |

---

## SB_PDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号(新增卡片未记账时为空) |
| sbxh | ut_xh9 | 设备序号(kxh=0时使用) |
| cardno | ut_cardno | 卡片号 |
| 🔑 ksdm | ut_dm5 | *科室代码 |
| 🔗 jfksdm | ut_dm5 | *计费科室代码 |
| sbid | ut_xh9 | *设备ID |
| sbmc | ut_mc64 | *设备名称(取自品名库) |
| ggxh | ut_mc64 | *规格型号 |
| wmgs | ut_mc64 | *外贸公司 |
| csmc | ut_mc64 | *制造厂商 |
| gjdmmc | ut_mc64 | *厂商国别 |
| ly | ut_zt | 来源(一般指经费来源，现全默认为0自购 1调拔 2赠送 3自制  4科研) |
| xsdw | ut_mc64 | 销售单位 |
| zcbh | ut_dm12 | 资产编号 |
| sbbh | ut_mc16 | 设备编号 |
| csje | ut_je14 | *初始金额 |
| cz | ut_je14 | 残值 |
| zldj | ut_bz | 整体质量等级 |
| ljzjje | ut_je14 | *累计折旧金额 |
| ljwxfy | ut_je14 | *累计维修费用 |
| ljqtfy | ut_je14 | *累计其他费用 |
| ljbyfy | ut_je14 | *累计保养费用 |
| ysbzt | ut_bz | 原设备状态(0 正常 1 报损 2 退役 3 暂借 4 转让 5 赠送 6 退库) |
| xsbzt | ut_bz | 新设备状态(0 正常 1 报损 2 退役 3 暂借 4 转让 5 赠送 6 退库) |
| memo | ut_memo | 备注 |

---

## SB_PDFJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kxh | ut_xh9 | 卡序号(新增卡片未记账时为空) |
| sbxh | ut_xh9 | 设备序号(kxh=0时使用) |
| jgxh | ut_xh9 | 结构序号 |
| sbid | ut_xh9 | *设备ID |
| sbmc | ut_mc64 | *设备名称(取自品名库) |
| ggxh | ut_mc64 | *规格型号 |
| zcbh | ut_dm12 | 资产编号 |
| sbbh | ut_mc16 | 设备编号 |
| sl | ut_sl10 | *附件数量 |
| pdsl | ut_sl10 | *盘点数量 |
| jldw | ut_unit | *附件计量单位 |
| dj | ut_money | *附件单价 |
| je | ut_je14 | 金额 |
| zldj | ut_bz | 整体质量等级 |
| fjlx | ut_bz | 附件类型(0 原配 1 维修领用) |
| yfjzt | ut_bz | 原附件状态(0 在用 1 备用 2 退役) |
| xfjzt | ut_bz | 现附件状态(0 在用 1 备用 2 退役) |
| memo | ut_memo | 备注 |

---

## SB_ZJMBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| name | ut_mc16 | 名称 |
| czyh | ut_czyh | 操作员 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |

---

## SB_ZJMBMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| 🔑 xh | ut_xh9 | 明细序号 |
| kxh | ut_xh9 | 卡序号 |

---

## SB_JENXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| jesx | ut_je14 | 金额底线(元) |
| jexx | ut_je14 | 金额顶线(元) |
| synx | ut_sl10 | 使用年限(年) |
| memo | ut_memo | 备注 |

---

## SB_SBTHZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| fph | ut_mc16 | 发票号 |
| 📅 fprq | ut_rq16 | 发票日期 |
| fhs | ut_mc64 | 供货商(代理商) |
| wmgs | ut_mc64 | 外贸公司 |
| cbr | ut_name | 承办人 |
| jsr | ut_name | 接收人 |
| zjly | ut_bz | 资金来源(0自购 1调拔 2赠送 3自制 ) |
| thje | ut_je14 | 退货金额 |
| jjje | ut_je14 | 进价金额 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记帐标志(0:未记帐；1-2(数量入库、实际入库)) |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效 1：作废) |
| memo | ut_memo | 备注 |

---

## SB_SBTHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zd_xh | ut_xh9 | 帐单序号 |
| sbxh | ut_xh9 | 设备序号 |
| sbid | ut_xh9 | 设备ID |
| fph | ut_mc16 | 发票号 |
| 📅 fprq | ut_rq16 | 发票日期 |
| ggxh | ut_mc64 | 规格型号 |
| sccj | ut_mc64 | 生产厂家 |
| 🔗 gjdm | ut_mc64 | 国家代码 |
| scbh | ut_mc64 | 生产编号 |
| ccny | ut_ny | 出厂年月 |
| sblx | ut_bz | 设备类型(0 正常 1 赠送) |
| sl | ut_sl10 | 数量 |
| dj | ut_je14 | 单价 |
| jj | ut_je14 | 进价 |
| memo | ut_memo | 备注 |
| rkzd | ut_xh9 | 所对应的入库帐单序号 |

---

## SB_SBTHFJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh9 | 帐单序号 |
| sbxh | ut_xh9 | 设备序号 |
| sbid | ut_xh9 | 设备ID(如果取自设备品名库；存放ID,如果取自备件库，存0) |
| sbmc | ut_mc64 | 设备名称 |
| ggxh | ut_mc64 | 规格型号 |
| sl | ut_sl10 | 数量 |
| jldw | ut_unit | 计量单位 |
| dj | ut_je14 | 单价 |
| jj | ut_je14 | 进价 |
| memo | ut_memo | 备注 |

---

## SB_SPYJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## SB_SBSZGLK_DLCS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 dlsdm | ut_cjdm | 代理商代码 |
| wzxh | ut_xh12 | 物资序号 |
| 🔗 sqsdm | ut_mc64 | 授权书代码 |
| sqsxq | ut_rq8 | 授权书有效期 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_dlsdm`(dlsdm)

---

## SB_SBSZGLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 cjdm | ut_cjdm | 厂家代码 |
| wzxh | ut_xh12 | 物资序号(gllb=0) |
| 🔗 fldm | ut_dm12 | 分类代码(gllb=1) |
| cpxkz | ut_mc64 | 产品注册证(产品许可证) |
| cpxq | ut_rq8 | 产品有效期 |
| gllb | ut_bz | 管理类别(0单个物资1单个分类) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_cjdm`(cjdm)

---

## SB_GYSPJ_ZB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 内部代码 |
| name | ut_mc32 | 名称 |
| jb | ut_bz | 级别1一级2二级3三级 |
| cz | ut_je14 | 权重 |
| lb | ut_bz | 类别1基本资质2客观资料3主观总体 |
| sjsql | varchar(500) | 数据sql,指客资料取数据的sql |
| ⚠️ jlzt | ut_bz | 状态0有效1无效,对于xtbz=0系统拥有的记录不能停用 |

---

## SB_GYSPJ_DFBZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zbid | ut_dm12 | 指标代码 |
| qdid | ut_dm4 | 区段代码,对于区段的取值方式分为两种，一种是给一个指标值的区间段，在这区间段的给一分值，另一种是分为几种描述，每一描述给一分值。 |
| sm | ut_mc32 | 区段说明 |
| lower | ut_je14 | 区段下限,对于没有上下限的值为0 |
| upper | ut_je14 | 区段上限,对于没有上下限的值为0 |
| dfvalue | ut_je14 | 区段分值 |
| ⚠️ jlzt | ut_bz | 状态0有效1无效,对于xtbz=0系统拥有的记录不能停用 |

---

## SB_GYSPJ_JBXX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gysid | ut_dm12 | 供应商代码 |
| zbid | ut_dm12 | 指标代码 |
| qdid | ut_dm4 | 对应的区段 |
| zbvalue | ut_mc32 | 指标值,可能为区段的数值，也可能为指标中的说明(sm),至于这个指标的得分，要根据SB_GYSPJ_DFBZ的dfvalue得到 |

---

## SB_GYSPJ_PJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | integer | 内部代码 |
| gysid | ut_dm12 | 供应商代码 |
| gysname | ut_mc32 | 供应商名称 |
| ny | ut_ny | 年月,评价可能是年度，也可能为季度，也可能为月份 |
| pjczy | ut_czyh | 评价主持人 |
| dfvalue | ut_je14 | 得分 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| ⚠️ jlzt | ut_bz | 状态0有效1无效 |

---

## SB_GYSPJ_DFMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| pjid | ut_dm12 | 评价内部代码 |
| zbid | ut_dm12 | 指标内部代码 |
| yjzbcz | ut_je14 | 一级指标权重 |
| ejzbcz | ut_je14 | 二级指标权重 |
| sjzbcz | ut_je14 | 三级指标权重 |
| dfczy | ut_czyh | 打分操作员 |
| daifvalue | ut_je14 | 打分 |
| dfvalue | ut_je14 | 得分 |

---

## SB_XMFX_SJX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 内部代码 |
| name | ut_mc32 | 名称 |
| lb | ut_bz | 类别1首期投入、2参数数据、3直接收入、4材料收入、5直接支出、 |
| ly | ut_bz | 来源1临床科室数据、2每年调整数据、3医学工程部数据、4自动计算数据 |
| jsgs | varchar(300) | 计算公式 |
| ⚠️ jlzt | ut_bz | 状态0有效1无效,对于xtbz=0系统拥有的记录不能停用 |
| xtbz | ut_bz | 系统标志0为系统拥有1为用户新增,只有lb为3直接收入、4材料收入、 |

---

## SB_XMFX_CSSJXZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| year | char(4) | 年份 |
| sjxid | ut_dm4 | 数据项代码 |
| value | varchar(14) | 数值 |

---

## SB_XMFX_JGX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 内部代码 |
| name | ut_mc32 | 名称 |
| lb | ut_bz | 类别0针对整个项目1针对年份 |

---

## SB_XMFX_XMPG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | int | 内部代码 |
| 🔗 xmdm | ut_dm12 | 项目代码,外部为项目编的号码 |
| name | ut_mc32 | 名称 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| ⚠️ jlzt | ut_bz | 状态0有效1无效 |
| lb | ut_bz | 诊断设备，治疗设备，辅助设备，自已可以增加。 |

---

## SB_XMFX_XMPGSJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xmpgid | ut_dm12 | 项目评估内部代码 |
| sjxid | ut_dm4 | 数据项代码 |
| value | varchar(14) | 数值 |

---

## SB_XMFX_XMPGJG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xmpgid | ut_dm12 | 项目评估内部代码 |
| ndxh | char(2) | 年份,如果结果项中的类别是针对整个项目，那么值为’-1’ |
| jgxid | ut_dm4 | 结果项代码 |
| value | varchar(14) | 数值 |

---

## SB_XMFX_SJSJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xmpgid | ut_dm12 | 项目评估内部代码 |
| sjndxh | char(2) | 实际年度序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| ⚠️ jlzt | ut_bz | 状态0有效1无效 |

---

## SB_XMFX_SJSJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xmpgid | ut_dm12 | 项目评估内部代码 |
| sjndxh | char(2) | 实际年度序号 |
| sjxid | ut_dm4 | 数据项代码 |
| value | varchar(14) | 数值 |

---

## SB_XMFX_SJSJJG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xmpgid | ut_dm12 | 项目评估内部代码 |
| sjndxh | char(2) | 实际年度序号 |
| ndxh | char(2) | 年度序号 |
| jgxid | ut_dm4 | 结果项代码 |
| value | varchar(14) | 数值 |

---

## SB_PGCONFIG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 xtdm | int | 系统代码用来区分是0:项目评价 1:供应商评价 以后可以扩充 |
| 🔑 xh | int | 控件序号 |
| groupxh | int | 控件所在分组或者分类代码 |
| groupname | ut_mc32 | 控件所在分组或者分类名称 |
| ctrlcaption | ut_mc32 | 控件小标题(会为每个组件创建一个label显示标题) |
| ctrltype | int | 控件的类型 |
| n_left | int | 控件左坐标 |
| n_top | int | 控件顶点坐标 |
| n_width | int | 控件的宽度 |
| n_height | int | 控件的高度 |
| ⚠️ jlzt | int | 记录状态 0：正常 1：停用 |
| color | int | 颜色 |
| showorder | int | 窗口显示时的顺序号 |
| lb | int | 类别 |
| select_sql | text | 在控件里显示内容时用到的sql |
| show_sql | text | 在控件里showlist时用到的sql |
| table_name | ut_mc32 | 控件对应的表名 |
| isdy | int | 是否打印 |
| isshow | int | 是否显示[0显示1不显示 ] |
| istext | int | 是否是文本 0：文本 1：不是文本 |
| hint | int | 是否出现hint(提示) 0：是 1:否 |
| default_value | varchar | 控件显示的默认值 |
| isref | int | 是否立即刷新 |
| update_sql | text | 修改的sql语句 |
| isxb | int | 控件性别标志 0通用 1男性 2女性 |
| savelb | int | 保存类别 |
| fontname | ut_mc64 | 控件内容字体 |
| fontsize | int | 控件内容字的尺度 |
| fontbold | int | 是否为黑体 |
| lineswidth | int | 行的最大文字个数 |
| linesheight | int | 行间距 |

---

## SB_TMXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| kxh | ut_xh12 | 卡序号 |
| tmlx | ut_bz | 条码类型0为自制值型；1为EAN/UCC型；2为HIBC型 |
| tm | ut_mc64 | 条码 |
| xlhcol | ut_bz | 0没有序列号栏,1有序列号栏，对于HIBC型才有效，其他类型条码永为0 |

### 索引

`ind_tm`(tm)

---

## SB_XMGLSGHZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 内部序号 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 📅 sgrq | ut_rq16 | 申购日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员号 |
| ⚠️ jlzt | ut_bz | 记录状态 0:正常1:无效 |
| memo | ut_memo | 备注 |

---

## SB_XMGLSGHZMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zd_xh | ut_xh12 | 帐单序号SB_XMGLSGHZD.xh |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| sbnd | ut_ny | 申报年度 |
| 🔑 ksdm | ut_xmdm | 科室代码 |
| sbid | ut_xh9 | 设备ID |
| sbjsxyq | ut_mc64 | 设备技术性能要求 |
| sl | ut_sl10 | 数量 |
| gjje | ut_je14 | 估计金额 以万元为单位 |
| jhje | ut_je14 | 计划金额 以万元为单位 |
| cnshcbnx | float | 承诺收回成本年限 |
| jxcd | varchar(2) | 急需程度,现分为A、B、C、D |
| sglyid | ut_mc32 | 申购理由ID |
| sgly | varchar(200) | 申购理由 |
| sqtjid | ut_xmdm | 分为年度申报、现场办公、紧急申请 |
| jflyid | ut_xmdm | 分为行政经费、科研经费、专款等 |
| ptssyqid | ut_mc32 | 配套设施要求ID |
| ptssyq | ut_mc64 | 配套设施要求 试用、合作等 |
| xcbgyjid | ut_xmdm | 现场办公意见ID |
| xcbgyj | ut_mc64 | 现场办公意见 |
| 🔗 ksfgdm | ut_czyh | 科室分管人员代码 |
| ksfg | ut_czyh | 科室分管人员 |
| 📅 wcrq | ut_rq16 | 完成日期 |
| memo | varchar(2000) | 备注 |
| 🔗 tyzprdm | ut_mc16 | 调研指派人代码 |
| tyzpr | ut_mc32 | 调研指派人 |
| 📅 tyzprq | ut_rq16 | 调研指派时间 |
| 📅 tyyjwcrq | ut_rq16 | 调研预计完成日期 |
| tylsqkid | ut_xmdm | 调研落实情况ID |
| tylsqk | varchar(100) | 调研落实情况 |
| 🔗 cgzprdm | ut_mc16 | 采购指派人代码 |
| cgzpr | ut_mc32 | 采购指派人 |
| 📅 cgzprq | ut_rq16 | 采购指派时间 |
| 📅 cgyjwcrq | ut_rq16 | 采购预计完成日期 |
| cglsqkid | ut_xmdm | 采购落实情况ID |
| cglsqk | varchar(100) | 采购落实情况 |
| 📅 cgwcrq | ut_rq16 | 采购完成日期 |
| rkxh | ut_xh9 | 外部入库帐单序号SB_SBRKZD.xh |
| yqsbmc | ut_mc64 | 仪器设备名称 |
| myrs | ut_sl10 | - |
| mlfy | ut_je10 | - |
| cgfsid | ut_xmdm | 采购方式ID |
| cgfs | ut_mc32 | 采购方式 |
| yylsh | ut_xmdm | 医院流水号 |

---

## SB_XMGLSGXZLR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 lrdm | ut_xmdm | 录入代码 |
| lrmc | ut_mc64 | 录入名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dyzd | ut_mc16 | 对应字段 |

---

## SB_XMGLLSQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 内部代码 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| lb | ut_bz | 类别 0:调研落实1:采购落实 |
| 🔗 lsqkdm | ut_xmdm | 落实情况代码 |
| lsqksm | varchar(100) | 落实情况说明 |
| 📅 lrrq | ut_rq16 | 落实录入时间 |
| lrczy | ut_czyh | 落实录入操作员 |

---

## SB_XMGLHTCONFIG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | int | 控件序号 |
| ctrlcaption | ut_mc32 | 控件小标题(会为每个组件创建一个label显示标题) |
| ctrltype | int | 控件的类型 |
| n_left | int | 控件左坐标 |
| n_top | int | 控件顶点坐标 |
| n_width | int | 控件的宽度 |
| n_height | int | 控件的高度 |
| fontsize | int | 控件内容字的尺度 |
| fontbold | int | 是否为黑体 |
| def_value | varchar | 控件显示的默认值 |
| table_name | varchar | 控件对应的表名sql语句 |
| lb | ut_mc32 | 类别、说明 |
| color | int | 颜色 |
| ⚠️ jlzt | int | 记录状态 0：正常 1：停用 |
| fontname | ut_mc64 | 控件内容字体 |
| showorder | int | 窗口显示时的顺序号 |
| select_sql | text | 在控件里显示内容时用到的sql |
| show_sql | text | 在控件里showlist时用到的sql |
| isdy | int | 是否打印 |
| isshow | int | 是否显示[0显示1不显示 ] |
| istext | int | 是否是文本 0：文本 1：数字 |
| hint | int | 是否出现hint(提示) 0：是 1:否 |
| isref | int | 是否立即刷新 |
| update_sql | text | 修改的sql语句 |
| isxb | int | 控件性别标志 0通用 1男性 2女性 |
| savelb | int | 保存类别 |
| lineswidth | int | 行的最大文字个数 |
| linesheight | int | 行间距 |
| htgs | ut_bz | 合同格式 |

---

## SB_XMGLHTK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| htbh | ut_mc64 | 合同编号 |
| 🔗 xmdm | ut_dm12 | 项目代码 |
| htjf | ut_mc64 | 合同甲方 |
| htyf | ut_mc64 | 合同乙方 |
| htje | numeric(17 | 合同金额 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczy | ut_czyh | 审核操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| zfczy | ut_czyh | 作废操作员 |
| ⚠️ jlzt | ut_bz | 状态0:录入1:审核2:作废 |
| rkbz | ut_bz | 入库标志 |
| htgs | ut_bz | - |

---

## SB_XMGLHTMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| htbh | ut_mc64 | 合同编号 |
| htxxh | ut_dm12 | 合同项序号 SB_XMCONFIG.xh |
| value | varchar(300) | 合同项值 |

---

## SB_SBXMGLHTMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| htbh | ut_mc64 | 合同编号 |
| sbid | ut_xh9 | 设备id |
| sl | ut_sl10 | 数量 |
| je | ut_je14 | 金额 |
| ggxh | ut_mc32 | 规格型号 |
| dw | ut_unit | 单位 |

---

## SB_ZLDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 fldm | VARCHAR(3000) | 分类代码(以逗号隔开的分类代码) |

---

## SB_PZGLCK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| rkdh | ut_sjh | 入库单号 |
| fhs | ut_ghdwdm | 发货商(供货商代码)(外部单位代码或者是科室代码) |
| rkje | ut_je14 | 入库金额 |
| bcfkje | ut_je14 | 本次付款金额 |
| ye | ut_je14 | 余额 |
| fkpzh | ut_sjh | 付款凭证号 |
| fkr | ut_name | 付款人 |
| fksj | ut_rq16 | 付款时间 |
| czyh | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| wcbz | ut_bz | 付款完成标志(0:未完成　1:已完成) |
| fph | ut_sjh | 发票号 |
| fphly | ut_bz | 发票号来源	(0：设备外部入库单 1：其他) |
| yzd_xh | ut_xh12 | 增加原帐单序号 |
| fkbz | ut_bz | 付款标志 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## SB_KSBMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | char(8) | 科室编码 |
| name | ut_mc32 | 科室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |

---

## SB_SBWXSQ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 ksdm | ut_dm5 | 申请科室代码 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| sqr | ut_mc16 | 申请人 |
| kxh | ut_xh9 | 卡序号 |
| lxdh | ut_mc16 | 联系电话 |
| memo | ut_memo | 备注 |
| czy | ut_czyh | 操作员代码 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 wxksdm | ut_dm5 | 维修科室 |
| sbmc | ut_mc64 | 设备中文名字 |
| wxmemo | ut_mc64 | 维修反馈内容 |
| create | clustered | - |

---

## SB_SBLBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | ABC分类代码 |
| name | ut_mc32 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_HLBLCONFIG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| groupxh | int | 成组序号，如果相同则显示在一个Panel上 |
| 🔑 ksdm | ut_ksdm | 科室代码（-1为全院，否则为科室代码） |
| frmcode | ut_xh9 | 表单代码 例如，首程记录001，住院病例002，病程记录003 等与BQ_YS_BLDMK的id关联 |
| mbbz | ut_bz | 模版标志(是否调用模版0不调用1调用 ，是则显示调用和保存的Button) |
| mblb | ut_bz | 模版类别	（和动态模版之间的接口）例如 0病史记录,1检查情况,2实验室及辅助诊断,3初步诊断,4诊断依据,5鉴别诊断,6诊疗计划7:病史加体格检查,8诊断依据,9诊断计划,10煎服法,11一般资料与流行病学史 |
| showorder | ut_bz | 显示顺序号 |
| frmname | ut_mc32 | 表单名称(例如，首程记录，住院病例，病程记录 等) 与BQ_YS_BLDMK的name关联 |
| ctrlcaption | ut_mc32 | 控件小标题(会为每个组件创建一个labei显示标题) |
| ctrltype | ut_bz | 控件类型 (0:memo录入框,1:诊断录入框，2:日期输入框，3:普通输入框4:选择按钮5:下拉框控件6:显示数据用DBGRID7:标签控件，8:带下划线的输入框,9:RechEdit文本录入框,10:图片录入框) |
| field_name | ut_mc16 | 对应字段 |
| lb | ut_bz | 诊断类别 根据BQ_YS_ZDLBK.id |
| select_sql | text | 对应数据检索语句 |
| show_sql | text | 对应的Showlist语句（注意ShowList语句为特殊格式） |
| table_name | ut_mc32 | 对应表名 |
| isdy | ut_bz | 是否参与打印（0不打印1打印[如果打印则生成相应的打印记录]） |
| isbc | ut_bz | 是否生成到病程（如果为0则不生成到病程[也不合并Note]，为1生成到病程） |
| bcorder | ut_bz | 合成到病程Note的顺序 |
| isshow | ut_bz | 是否显示[0显示1不显示 ] |
| issave | ut_bz | 是否需要保存[0无需保存1需要保存] |
| istext | ut_bz | 是否是text类型字段[0不是1是]，这类型字段需要单个保存 |
| btzdbz | ut_bz | 必填字段标志[0不判断1表示必填]  （通用校验函数会检索） |
| n_left | int | 坐标 |
| n_top | int | 坐标 |
| n_width | int | 坐标 |
| n_height | int | 坐标 |
| isztyz | ut_bz | 是否自动延展 |
| ⚠️ jlzt | ut_bz | 记录状态		0在用	1停用 |
| hint | ut_mc32 | hint状态 |
| zxybz | ut_bz | 中西医标志 0通用 1西医 2中医 |
| default_value | varchar(255) | 组件默认值 |
| bcqz | ut_mc32 | 病程前缀 |
| bchz | ut_mc32 | 病程后缀 |
| isret | ut_bz | 是否立即刷新 1立即刷新 0不刷新 |
| update_sql | text | 修改语句 |
| isxb | ut_bz | 性别区分 0通用 1男性 2女性 |
| savelb | ut_bz | memo保存专用类别 |
| fontname | ut_mc64 | 病历录入字体名称 |
| fontsize | int | 病历录入默认字体大小 |
| fontbold | ut_bz | 0正常 1粗体 |
| lineswidth | int | 每行多少个汉字 |
| linesheight | int | 每行间距（作用于续打模式） |

---

## BQ_HLBLDYSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| ctrlcaption | ut_mc32 | 当前组件的打印名称 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| cfgxh | ut_xh9 | 对应的设置序号 |
| frmcode | ut_xh9 | 对应的表单 |
| repoert | ut_mc32 | 对应的报表文件（男） |
| repoert2 | ut_mc32 | 对应的报表文件（女） |
| showorder | ut_bz | 显示顺序号 |
| isshow | ut_bz | 是否显示[0显示1不显示 2显示但有内容才打印] |
| mydyhs | ut_bz | 每页打印行数 |
| mysfts | ut_bz | 满页是否提示[0不提示，1提示] |
| mhdyzs | ut_bz | 每行打印字数 |
| btqkzs | ut_bz | 标题前空的字数 |
| btnrzh | ut_bz | 标题后和内容是否需要换行显示[0不换行1换行] |
| nrqkzs | ut_bz | 内容前开始空的字数 |
| nrzh | ut_bz | 有多个内容如诊断是否需要折行[=0 折行 > 0 不折行用几个空格隔开] |
| prnorder | ut_bz | 打印顺序号 |
| zmxdybz | ut_bz | 主明细打印标志[0明细1主] |
| printmode | ut_bz | 明细数据提取模式 0字段方式 1SQL提取 |
| zyreport | ut_mc32 | 中医报表模版男 |
| zyreport2 | ut_mc32 | 中医报表模版女 |
| printsql1 | text | SQL脚本 |
| printsql2 | text | SQL脚本 |
| printsql3 | text | SQL脚本 |
| printsql4 | text | SQL脚本 |
| printsql5 | text | SQL脚本 |
| printsql6 | text | SQL脚本 |

---

## BQ_ZWHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| zd | ut_mc64 | - |
| shts | ut_mc32 | - |

---

## BQ_ZWHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| rowno | ut_xh9 | 序号 |
| 🔑 xh | ut_xh9 | BQ_ZWHLJLD.xh |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| lrczy | ut_czyh | 录入操作员 |
| t | ut_mc16 | T'C |
| p | ut_mc16 | P/次/分 |
| r | ut_mc16 | R/次/分 |
| bp | ut_mc16 | BP mmhg |
| sp | ut_mc16 | SPO2% |
| xyfs | ut_mc16 | 吸氧方式 |
| yll | ut_mc16 | 氧流量 |
| cvp | ut_mc16 | CVP cmH2 |
| xm | ut_mc16 | 项目 |
| ml | ut_mc16 | (ml) |
| js | ut_mc16 | 禁食 |
| tc | ut_mc16 | 通畅 |
| nl | ut_mc16 | 尿量 |
| db | ut_mc16 | 大便 |
| zl | ut_mc64 | 治疗（药名、剂量、用法） |
| hlpj | ut_mc64 | 病情护理评价 |
| temp1 | ut_mc16 | 备用1 |
| temp2 | ut_mc16 | 备用2 |
| temp3 | ut_mc16 | 备用3 |
| temp4 | ut_mc16 | 备用4 |
| temp5 | ut_mc16 | 备用5 |
| temp6 | ut_mc16 | 备用6 |

---

## BQ_SSHLJLDSY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 ssrq | ut_rq16 | 手术日期 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 ssdm | ut_zddm | 手术代码 |
| czyh | ut_czyh | 操作员号 |
| hszid | ut_czyh | 护士长签名 |
| bp | ut_mc16 | 备皮 |
| by1 | ut_mc16 | 空白 |
| plky | ut_mc16 | 普鲁卡因 |
| qms | ut_mc16 | 青霉素 |
| by2 | ut_mc16 | 空白 |
| kf | ut_mc16 | 口服 |
| gc | ut_mc16 | 灌肠 |
| js | ut_mc16 | 禁食 |
| jx | ut_mc16 | 禁水 |
| by3 | ut_mc16 | 空白 |
| by4 | ut_mc16 | 空白 |
| tw | ut_mc16 | 体温'C |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| sqyy | ut_mc64 | 术前用药 |
| gyk | ut_mc16 | 更衣裤 |
| qjy | ut_mc16 | 去假牙 |
| by5 | ut_mc16 | 空白 |
| gcsm | ut_bz | 观察生命体征（按常规及医嘱要求观察） |
| gcsz | ut_bz | 观察神志 |
| shgy | ut_bz | 术后给与 |
| gcqk | ut_bz | 观察切口辅料 |
| zhdg | ut_bz | 做好导管护理 |
| gcqktt | ut_bz | 观察切口疼痛 |
| zyzzq | ut_bz | 遵医嘱正确记录 |
| afjhl | ut_bz | 按分级护理规范 |
| glzqqc | ut_bz | 鼓励早期起床 |
| chk1 | ut_bz | 备用1 |
| chk2 | ut_bz | 备用2 |
| chk3 | ut_bz | 备用3 |
| chk4 | ut_bz | 备用4 |
| chktemp1 | ut_mc32 | 空白 |
| chktemp2 | ut_mc32 | 空白 |
| chktemp3 | ut_mc32 | 空白 |
| chktemp4 | ut_mc32 | 空白 |
| py | ut_py | - |
| wb | ut_py | - |

---

## BQ_SSHLJLDXY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| syid | ut_xh9 | 护理单首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| syid | ut_xh9 | 护理单首页序号 |

---

## BQ_SSHLJLDXYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| rowno | ut_xh9 | 序号 |
| 🔑 xh | ut_xh9 | BQ_ZWHLJLD.xh |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| t | ut_mc16 | T'C |
| p | ut_mc16 | P/次/分 |
| r | ut_mc16 | R/次/分 |
| bp | ut_mc16 | BP mmhg |
| sp | ut_mc16 | SPO2% |
| xyfs | ut_mc16 | 吸氧方式 |
| yll | ut_mc16 | 氧流量 |
| cvp | ut_mc16 | CVP cmH2 |
| xm | ut_mc16 | 项目 |
| ml | ut_mc16 | (ml) |
| js | ut_mc16 | 禁食 |
| tc | ut_mc16 | 通畅 |
| nl | ut_mc16 | 尿量 |
| db | ut_mc16 | 大便 |
| zl | ut_mc64 | 治疗（药名、剂量、用法） |
| hlpj | ut_mc64 | 病情护理评价 |
| temp1 | ut_mc16 | 备用1 |
| temp2 | ut_mc16 | 备用2 |
| temp3 | ut_mc16 | 备用3 |
| temp4 | ut_mc16 | 备用4 |
| temp5 | ut_mc16 | 备用5 |
| temp6 | ut_mc16 | 备用6 |
| lrczy | ut_czyh | 录入操作员 |

---

## BQ_HLRYJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 firstzddm | ut_zddm | 主治医师第一次查房诊断ICD |
| firstzdmc | ut_mc64 | 主治医师第一次查房诊断 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| lrczy | ut_czyh | 录入操作员 |
| bscs | ut_mc32 | 病史陈述者 |
| zsnr | ut_mc64 | 主诉 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| 🔗 hszdm | ut_czyh | 护士长代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| fbjq | varchar(12) | 发病节气 |
| whcd | ut_mc64 | 文化程度 |
| zjxy | ut_mc64 | 宗教信仰 |
| rysl | ut_mc64 | 入院时令 |

---

## BQ_HLRYJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| lb | ut_bz | 类别 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| lrczy | ut_czyh | 录入操作员 |

---

## BQ_HLSCHCL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 zghsdm | ut_czyh | 主管护士代码 |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| lrczy | ut_czyh | 录入操作员 |

---

## BQ_HLSCHCMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| lb | ut_bz | - |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| lrczy | ut_czyh | 录入操作员 |

---

## BQ_YBHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | - |
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| 📅 lrrq | ut_rq16 | 录入日期时间 |
| lrczy | ut_czyh | 录入操作员 |

---

## BQ_YBHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| rowno | ut_xh9 | - |
| 🔑 xh | ut_xh9 | - |
| 📅 lrrq | ut_rq16 | - |
| lrsj | ut_rq16 | - |
| hljl | ut_mc64 | - |
| qm | ut_mc16 | - |
| lrczy | ut_czyh | 录入操作员 |

---

## BQ_HS_BCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 病程录时间 |
| bcmc | ut_mc32 | 病程名称 |
| 🔗 hsdm | ut_czyh | 医生代码 |
| hsxm | ut_name | 医生姓名 |
| 🔗 xghsdm | ut_czyh | 修改医生代码 |
| xghsxm | ut_name | 修改医生姓名 |
| xgxh | varchar(16) | 相关序号 |
| memo | ut_memo | 备注 |
| notes | text | 病程录内容 |
| ssbz | ut_bz | 手术标志(暂不用) |
| yexh | ut_syxh | 增加婴儿序号 |
| create | clustered | - |

---

## BQ_HS_HLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_HLJLD.xh  注意必须和主表同名 |
| hlinfo | text | 护理明细信息内容 |

---

## BQ_HS_HLPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| mz | ut_mc32 | 民族 |
| zy | ut_mc32 | 职业 |
| hy | ut_mc16 | 婚姻 |
| gjmc | ut_mc32 | 国家名称 |
| whcd | ut_mc16 | 文化程度 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| sjzlsj | ut_rq16 | 收集资料时间 |
| ryfs | ut_mc16 | 入院方式 |
| 🔗 ryzddm | ut_zddm | 入院诊断代码 |
| ryzdmc | ut_mc32 | 入院诊断名称 |
| jws | text | 既望史 |
| jzs | text | 家族史 |
| gms | text | 过敏史 |
| gmy | text | 过敏源 |
| hltj | text | 护理体检 |
| hltj_node | text | 护理体检(节点信息) |
| shzk | text | 生活状况 |
| shzk_node | text | 生活状况(节点信息) |
| xlshpg | text | 心理社会评估 |
| xlshpg_node | text | 心理社会评估(节点信息) |
| jyxqpg | text | 教育需求评估 |
| jyxqpg_node | text | 教育需求评估(节点信息) |
| yxzlms | text | 阳性资料描述 |
| zkjc | text | 专科检查 |
| cypj | ut_mc64 | 出院评价 |
| pgz | ut_name | 评估者 |
| cysj | ut_rq16 | 出院时间 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| xcwt | ut_bz | 现存问题 |
| cyzd | ut_bz | 出院指导 |
| qx | ut_mc32 | 去向 |
| hs | ut_name | 护士签名 |
| hsz | ut_name | 护士长签名 |

---

## BQ_HS_HLWS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 hsdm | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| wsmc | ut_mc64 | 标题 |
| wsnr | text | 文书内容 |

---

## BQ_HS_HLCFJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| lrczyh | ut_czyh | 录入操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| title | ut_mc64 | 标题 |
| note | text | 文书内容 |

---

## BQ_HS_HLJHD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| hlzd | text | 护理诊断 |
| xgys | text | 相关因素 |
| yqmb | text | 预期目标 |
| lrczyh | ut_czyh | 录入操作员号 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 hszdm | ut_czyh | 护士长代码 |
| hszxm | ut_name | 护士长姓名 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLJHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| subxh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| note | text | 计划内容 |

---

## GH_JZBRDJK

**用途**: 记账病人登记库(包括家床病人)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| zhbz | ut_zhbz | 帐户标志 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jsbz | ut_bz | 结算标志  0未结帐,1结帐 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| ccfs | ut_dm2 | 撤床方式代码 |

### 索引

`idx_patid`(patid)

---

## GH_JZBRYJK

**用途**: 记账病人预交金信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fpjxh | ut_xh12 | 收据卷序号 |
| fph | int | 收据号(发票号) |
| jzxh | ut_xh12 | 首页序号 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| jje | ut_money | 借金额 |
| dje | ut_money | 贷金额 |
| yje | ut_money | 余额 |
| zffs | ut_dm2 | 支付方式 |
| khyh | ut_mc32 | 开户银行 |
| zph | ut_mc32 | 支票号 |
| czlb | ut_bz | 操作类别(	0：预交金收 |
| hcxh | ut_xh12 | 红冲序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1被红冲) |
| jszt | ut_bz | 结算状态(0正常状态，1已结算) |
| memo | ut_memo | 备注 |
| sfzdclbz | ut_bz | 收费自动处理标志 0 非家床收费自动产生 1 家床收费自动产生 |
| jssjh | ut_sjh | 结算收据号 |
| 📅 sfrq | ut_rq16 | 收费日期 |

### 索引

`idx_jzxh`(jzxh)

---

## GH_CZRYRZD

**用途**: 挂号操作员日帐单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| kssjh | ut_sjh | 开始收据号 |
| jssjh | ut_sjh | 结束收据号 |
| czs | int | 操作数 |
| xjje | ut_money | 现金金额 |
| zpje | ut_money | 支票金额 |
| jzje | ut_money | 记账金额 |
| qkje | ut_money | 欠款金额 |
| ths | int | 退号数 |
| grjzsj | ut_rq16 | 个人结帐时间 |
| qbjzsj | ut_rq16 | 全班结帐时间 |
| jzbz | ut_bz | 结帐标志(0:未结帐，1:个人结帐，2:全班结帐) |
| cwqrbz | smallint | 财务确认标志（0：未确认，1：已确认） |
| memo | ut_memo | 备注 |
| 🔑 ksdm | ut_ksdm | 结帐科室代码 |
| bdyhkje | ut_money | 绑定银行卡支付金额 |
| jmje | ut_money | 减免金额 |
| yhje | ut_money | - |

### 索引

`idx_grjzsj`(grjzsj), `idx_czyh`(czyh,jzbz)

---

## GH_SJQZK

**用途**: 挂号收据起止库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jzxh | ut_xh12 | 结帐序号	GH_CZRYRZD.xh |
| sjxh | ut_xh9 | 收据卷序号 |
| ksxh | int | 开始序号 |
| 🔑 jsxh | int | 结束序号 |
| jzje | ut_money | 结账金额 |
| fpzs | int | 发票张数 |
| sjzs | int | 发票实际张数 |
| memo | ut_memo | 备注 |

---

## GH_JZKMK

**用途**: 挂号操作员结账科目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zdxh | ut_xh12 | 帐单序号	GH_CZRYRZD.xh |
| 🔗 dxmdm | ut_kmdm | 项目代码 |
| dxmmc | ut_mc32 | 科目名称 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| xmje | ut_money | 项目金额(包含支票金额) |
| xjje | ut_money | 现金金额 |
| yhje | ut_money | 优惠金额 |
| qkje | ut_money | 欠款金额 |
| memo | ut_memo | 备注 |
| jmje | ut_money | 减免金额 |

---

## GH_QBJZZD

**用途**: 挂号全班结帐帐单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 jzrq | ut_rq16 | 结帐日期 |
| czyh | ut_czyh | 操作员 |
| 🔑 ksdm | ut_ksdm | 结帐科室 |
| memo | ut_memo | 备注 |

### 索引

`idx_jzrq`(jzrq)

---

## GH_QBJZMX

**用途**: 挂号全班结帐明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| qbxh | ut_xh12 | 全班序号(GH_QBJZZD.xh) |
| grxh | ut_xh12 | 个人序号(gh_czryrzd.xh) |
| memo | ut_memo | 备注 |

---

## GH_GHZDK

**用途**: 挂号帐单库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| blh | ut_blh | 病历号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| cardno | ut_cardno | 卡号 |
| yyxh | ut_xh12 | 预约序号 |
| hzxm | ut_name | 病人姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 📅 ghrq | ut_rq16 | 挂号日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysmc | ut_mc32 | 医生名称 |
| ghhx | smallint | 挂号号序 |
| cfzbz | ut_bz | 初复诊标志(0 |
| lybz | ut_bz | 挂号来源标志(0 |
| ghlb | ut_bz | 挂号类别 |
| sfcs | int | 收费次数 |
| txh | ut_xh12 | 退挂号序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0:正常，1:退号，2:红冲，9：预算) |
| fzbz | ut_bz | 分诊标志 医生工作站用(0:未分诊，1分诊，2就诊，3结束就诊 ４:结束就诊（其它）5:结束中（其它) |
| sdbz | ut_bz | 锁定标志(0未锁定 1正在开处方，状态锁定,2正在输病历，状态锁定) |
| 🔗 jzysdm | ut_czyh | 就诊医生代码 |
| 📅 fzrq | ut_rq16 | 分诊日期 |
| fzczyh | ut_czyh | 分诊操作员 |
| 🔗 zjdm | ut_ksdm | 诊间代码 |
| jsbz | ut_bz | 结算标志(0:未结算，1：结算) |
| memo | ut_memo | 备注 |
| 🔗 zmdm | ut_ksdm | 诊名代码 |
| zm | ut_mc32 | 诊名 |
| hl | ut_bz | 号类： 0普通号1急诊号2专家号 |
| 🔗 zqdm | ut_ksdm | 诊区代码 |
| fzxh | float | 分诊序号 |
| fjfzbz | ut_bz | 附加分诊标志(fzbz= 0时有效，0正常，1处于检查状态，2错过就诊) |
| djzbz | ut_bz | 待就诊标志(fzbz= 1时有效) |
| gfbz | ut_bz | 膏方标志 |
| 🔗 jzysdm | ut_czyh | 就诊医生代码 |
| 🔗 ghysdm | ut_czyh | 挂号医生代码，用来产生挂号号序 |
| 🔗 ghksdm | ut_ksdm | 挂号科室代码，用来产生挂号号序 |
| 🔗 scjzysdm | ut_czyh | GH_GHZDK 首次就诊医生代码 |
| zdghbz | ut_bz | 自动挂号标志(0 非自动挂号 1医生站自动挂号) |
| 🔗 tsbzdm | ut_zddm | 特殊诊断代码 |
| jzsj | ut_rq16 | 医生结束就诊时间 |
| cdbz | ut_bz | 插队标志 1为插队 H213='是'时有效 |
| mfghyy | ut_dm2 | 免费挂号原因 |
| yjbz | ut_bz | 0未预检,1-预检完成 |
| hsfzbz | ut_bz | 护士分诊标志 |
| dzxh | ut_dm12 | 到诊序号 |
| dzsj | ut_rq16 | 到诊时间 |
| pbmxxh | ut_xh12 | 排班明细序号 |
| pbmxxh | ut_xh12 | - |
| ghjzsj | varchar(8) | 挂号后预约就诊时间 |

### 索引

`idx_jssjh`(jssjh), `idx_patid`(patid), `idx_ybdm`(ybdm), `idx_ghrq`(ghrq,ghlb,jlzt), `idx_ysdm`(ysdm)

---

## GH_NGHZDK

**用途**: 年挂号帐单库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| blh | ut_blh | 病历号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| cardno | ut_cardno | 卡号 |
| yyxh | ut_xh12 | 预约序号 |
| hzxm | ut_name | 病人姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 📅 ghrq | ut_rq16 | 挂号日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysmc | ut_mc32 | 医生名称 |
| ghhx | smallint | 挂号号序 |
| cfzbz | ut_bz | 初复诊标志(0 |
| lybz | ut_bz | 挂号来源标志(0 |
| ghlb | ut_bz | 挂号类别 |
| sfcs | int | 收费次数 |
| txh | ut_xh12 | 退挂号序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0:正常，1:退号，2:红冲，9：预算) |
| fzbz | ut_bz | 分诊标志 医生工作站用(0:未分诊，1分诊，2就诊，3结束就诊) |
| sdbz | ut_bz | 锁定标志(0未锁定 1正在开处方，状态锁定,2正在输病历，状态锁定) |
| 📅 fzrq | ut_rq16 | 分诊日期 |
| fzczyh | ut_czyh | 分诊操作员 |
| 🔗 zjdm | ut_ksdm | 诊间代码 |
| jsbz | ut_bz | 结算标志(0:未结算，1：结算) |
| memo | ut_memo | 备注 |
| 🔗 zmdm | ut_ksdm | 诊名代码 |
| zm | ut_mc32 | 诊名 |
| hl | ut_bz | 号类： 0普通号1急诊号2专家号 |
| 🔗 zqdm | ut_ksdm | 诊区代码 |
| fzxh | float | 分诊序号 |
| fjfzbz | ut_bz | 附加分诊标志(fzbz= 0时有效，0正常，1处于检查状态，2错过就诊) |
| djzbz | ut_bz | 待就诊标志(fzbz= 1时有效) |
| gfbz | ut_bz | 膏方标志 |
| 🔗 jzysdm | ut_czyh | 就诊医生代码 |
| 🔗 ghysdm | ut_czyh | 挂号医生代码，用来产生挂号号序 |
| 🔗 ghksdm | ut_ksdm | 挂号科室代码，用来产生挂号号序 |
| 🔗 scjzysdm | ut_czyh | GH_GHZDK 首次就诊医生代码 |
| zdghbz | ut_bz | 自动挂号标志(0 非自动挂号 1医生站自动挂号) |
| 🔗 tsbzdm | ut_zddm | 特殊诊断代码 |
| cdbz | ut_bz | 插队标志 1为插队 H213='是'时有效 |
| mfghyy | ut_dm2 | 免费挂号原因 |
| yjbz | ut_bz | 0未预检,1-预检完成 |
| hsfzbz | ut_bz | 护士分诊标志 |
| dzxh | ut_dm12 | 到诊序号 |
| dzdj | ut_rq16 | 到诊时间 |
| pbmxxh | ut_xh12 | 排班明细序号 |
| ghjzsj | varchar(8) | - |

### 索引

`idx_jssjh`(jssjh), `idx_patid`(patid), `idx_ghrq`(ghrq)

---

## GH_GHMXK

**用途**: 挂号明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ghxh | ut_xh12 | 挂号序号(gh_ghmxk.xh) |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc64 | 项目名称 |
| xmdj | ut_money | 单价 |
| xmsl | ut_sl10 | 数量 |
| 🔗 dxmdm | ut_kmdm | 所属科目代码 |
| dxmmc | ut_mc32 | 科目名称 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| memo | ut_memo | 备注 |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| gbtsbl | ut_zfbl | 干保特殊自负比例 |
| isghf | ut_bz | 0 工本费 1 挂号费 2 诊疗费 |

### 索引

`idx_ghxh`(ghxh)

---

## GH_NGHMXK

**用途**: 年挂号明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ghxh | ut_xh12 | 挂号序号(gh_ghmxk.xh) |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc64 | 项目名称 |
| xmdj | ut_money | 单价 |
| xmsl | ut_sl10 | 数量 |
| 🔗 dxmdm | ut_kmdm | 所属科目代码 |
| dxmmc | ut_mc32 | 科目名称 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| memo | ut_memo | 备注 |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| gbtsbl | ut_zfbl | 干保特殊自负比例 |
| isghf | ut_bz | 0 工本费 1 挂号费 2 诊疗费 |

### 索引

`idx_ghxh`(ghxh)

---

## GH_GHPBK

**用途**: 专家科室排班库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 医生或科室代码 |
| lb | ut_bz | 类别	(0:专家，1:科室) |
| name | ut_name | 姓名或科室名称 |
| xhs | int | 限号数(当天限号数) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| cbsj | ut_mc64 | 缺省出班时间 1a2b |
| tscbsj | ut_mc64 | 特殊出班时间 |
| 📅 zzrq | ut_rq16 | 有效期至 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效记录   1：停用记录 |
| memo | ut_memo | 备注 |
| amxhs | int | 上午限号数 |
| pmxhs | int | 下午限号数 |
| zmxhs | int | 中午限号数 |
| lryh | ut_czyh | 录入员号 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## GH_GHLDK

**用途**: 挂号联动库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 科室或医生代码 |
| 🔗 idm | ut_xh9 | 药品产地idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| lb | ut_bz | 类别(0:专家，1：科室) |
| ypmc | ut_mc64 | 药品或项目名称 |
| xmdw | ut_unit | 单位 |
| xmsl | ut_sl10 | 数量 |
| memo | ut_memo | 备注 |

---

## GH_GHYYK

**用途**: 挂号预约库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 预约序号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 姓名 |
| 📅 yyrq | ut_rq16 | 预约日期 |
| 🔗 ysdm | ut_czyh | 预约医生代码 |
| 🔑 ksdm | ut_ksdm | 预约科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认，2作废) |
| memo | ut_memo | - |
| 🔑 patid | ut_xh12 | 病人标识 |
| xhlb | ut_bz | 类别（0：全天 1：上午 2：下午） |
| yyxh | varchar(4) | 预约序号 |
| zjxh | ut_xh12 | 预约专家记录表序号 |
| gfbz | ut_bz | - |
| sjd | ut_mc32 | 时间段 |
| zje | ut_money | 挂号费金额 |
| djje | ut_money | 冻结金额 |
| djbz | ut_bz | 冻结标志0 未冻结1 冻结 |
| dybz | ut_bz | 打印标志 0 未打印  1已经打印 |
| yybz | ut_bz | 使用标志 0 门诊挂号预约处预约记录  1门诊医生站处预约 |
| qrczyh | ut_czyh | 确认操作员号 |
| 📅 qrrq | ut_rq16 | 确认日期 |

---

## GH_DMZJK

**用途**: 点名专家库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 医生代码 |
| name | ut_name | 医生姓名 |
| ghfdm1 | ut_xmdm | 挂号费代码1 |
| ghfmc1 | ut_mc32 | 挂号费名称1 |
| ghfdm2 | ut_xmdm | 挂号费代码2(预留) |
| ghfmc2 | ut_mc32 | 挂号费名称2 |
| 🔗 zlfdm | ut_xmdm | 诊疗费代码 |
| zlfmc | ut_mc32 | 诊疗费名称 |
| xhs | int | 限号数 |
| memo | ut_memo | 备注 |
| amxhs | int | 上午限号数 |
| pmxhs | int | 下午限号数 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |

---

## GH_CARD

**用途**: 卡号库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类型 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| grybh | ut_mc32 | 个人医保号 |
| dwybh | ut_mc32 | 单位医保号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员号 |
| 📅 cbrq | ut_czyh | 参保日期 |
| 📅 bgrq | ut_rq8 | 变更日期 |
| ⚠️ jlzt | ut_bz | 记录状态(0=有效，1=作废，3:=挂失) |
| memo | ut_memo | 备注 |

### 索引

`idx_patid`(patid)

---

## SF_YBPZK

**用途**: 门诊医保凭证库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| pzh | ut_pzh | 凭证号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 病人姓名 |
| blh | ut_blh | 病历号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| 📅 ksrq | ut_rq8 | 开始日期 |
| 📅 jsrq | ut_rq8 | 结束日期 |
| dwbm | ut_ybdwdm | 单位编码 |
| ylxm | ut_dm2 | 医疗项目 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| pzlx | ut_dm2 | 凭证类型 |
| zhje | ut_money | 帐户金额 |
| ljje | ut_money | 本期累计金额 |
| 📅 zhszrq | ut_rq16 | 帐户设置时间 |
| ⚠️ jlzt | ut_bz | 记录状态	(0:正常，1:注销) |
| memo | ut_memo | 备注 |

### 索引

`idx_patid`(patid)

---

## SF_SFDMK

**用途**: 收费科室或病区代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| name | ut_mc32 | 科室名称 |
| kslb | ut_bz | 类别0：收费科室 1：病区 |
| memo | ut_memo | 备注 |

---

## SF_YFDYK

**用途**: 收费药房对应库 和SF_SFDMK为MASTER-DETAIL关系


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| yfmc | ut_mc32 | 对应药房名称(可以和实际药房名称不一致) |
| sql | varchar(255) | sql内容 |
| kssj | ut_rq8 | 开始时间 |
| jssj | ut_rq8 | 结束时间 |
| kslb | ut_bz | 类别：0：收费科室 1：病区 |
| memo | ut_memo | 备注 |
| 🔗 mryfdm | ut_ksdm | 默认药房代码 |

---

## SF_XDCFK

**用途**: 协定处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfmc | ut_mc32 | 协定处方名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| yplh | ut_kmdm | 药品类号 |
| mbbz | ut_bz | 模板标志	0:私有模板，1:公有模板 |
| ⚠️ jlzt | ut_bz | 记录状态      	0:有效，1:无效 |
| memo | ut_memo | 备注 |
| mfbz | ut_bz | 保密方标志 |
| 🔗 ypdm | ut_xmdm | 增加药品代码 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## SF_XDCFMXK

**用途**: 协定处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 药品数量 |
| memo | ut_memo | 备注 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |

### 索引

`idx_cfxh`(cfxh)

---

## SF_HJCFK

**用途**: 划价处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 sfksdm | ut_ksdm | 收费科室代码 |
| qrczyh | ut_czyh | 确认操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| cfts | smallint | 处方贴数 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| cflx | ut_bz | 处方类型 |
| sycfbz | ut_bz | 0:普通处方，1:输液处方 |
| tscfbz | ut_bz | 0:普通处方，1：尿毒症处方 |
| ghxh | ut_xh12 | 挂号序号 |
| shbz1 | ut_bz | 审方标志(老师)      0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shbz2 | ut_bz | 审方标志(门诊办公室) 0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shbz3 | ut_bz | 审方标志(审方处)     0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shczyh1 | ut_czyh | 审方人(老师) |
| shczyh2 | ut_czyh | 审方人(门诊办公室) |
| shczyh3 | ut_czyh | 审方人(审方处) |
| memo | ut_memo | 备注 |
| ybbz | ut_bz | 医保标志0未交易，1已交易 |
| ybshbz | ut_bz | 医保审核标志 0未审核，1已审核 |
| zfcfbz | ut_bz | 自费处方标志0：否，1：是 |
| djbz | ut_bz | 冻结标志0：否，1：是 |
| djje | ut_money | 冻结金额 |
| jzbz | ut_bz | 记帐标志，标识该处方是否修改过记账病人库的押金余额，0：否 1：是 |
| tjtdxh | ut_xh12 | 体检团队序号(=TJ_TJTDK.xh)，用于体检系统 |
| yscfbz | ut_bz | 医生站处方保存标志  0 普通 1 确认保存 |
| shbz4 | ut_bz | 审方标志(药房)0:不需要审方，1:未审方，2:审方通过, 3:审方不通过 |
| shczyh4 | ut_czyh | 审方人(药房) |
| shbz4memo | ut_memo | 不通过说明(药房) |
| zjbz | ut_bz | 增加标志(0:收费处保存，1：医技保存，2：医生站保存)； |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| qxczyh | ut_czyh | 取消操作员 |
| 📅 qxrq | ut_rq16 | 取消日期 |
| qxjlzt | ut_bz | 取消记录状态 |
| jsdjfbz | ut_bz | 加收代煎费标志 |
| sqdxh | ut_xh12 | 申请单序号 |
| shbz5 | ut_bz | 审方标志(皮试)0:不需要审方，1:未审方，2:审方通过, 3:审方不通过 |
| shczyh5 | ut_czyh | 审方人(皮试) |
| ekbz | ut_bz | 儿科标志 |
| tz | varchar(16) | 儿科体重 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1毒2麻3精神) |
| lyrxm | ut_name | 毒麻药品领药人姓名 |
| lyrsfz | ut_sfzh | 毒麻\精神领药人身份证 |
| lyrdh | ut_mc32 | 毒麻\精神领药人电话 |
| eknlsm | ut_mc32 | 儿科年龄说明 |
| cfh | ut_sjh | 划价处方号 |
| 🔗 ejygksdm | ut_ksdm | 二级药柜科室代码 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| xdfxh | ut_xh12 | 协定方序号 |
| xdfmc | ut_mc32 | - |
| pskssj | varchar(8) | - |
| cfzdmc | ut_mc32 | 处方诊断名称 |
| cfypyf | ut_dm2 | 处方用法 |
| shczyh6 | ut_czyh | 审核人 |
| medtype | ut_dm4 | 医疗类别 |
| ybbfz | ut_mc32 | 并发症 |
| brsfzh | ut_sfzh | 毒麻药品病人身份证号 |
| wsftsbz | ut_bz | 未收费提示标志 |
| sqdid | int | 申请单id |
| 🔗 zfdm | ut_dm2 | 制法代码 |
| ryjs | smallint | 日用剂数 |
| ismxb | ut_bz | 是否慢性病（0正常，1慢性病） |
| islnb | ut_bz | 是否老年病（0正常，1老年病） |
| cymemo | varchar(255) | 草药处方嘱托 |
| 🔗 bzdm | ut_zddm | - |
| bzmc | ut_mc32 | - |
| zxczyh | ut_czyh | - |
| zxczyxm | ut_name | - |
| zxsj | ut_rq16 | - |
| cffzxh | ut_xh12 | 处方分组序号 |

### 索引

`idx_patid`(patid), `idx_lrrq`(lrrq), `idx_ghxh`(ghxh)

---

## SF_NHJCFK

**用途**: 年划价处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 sfksdm | ut_ksdm | 收费科室代码 |
| qrczyh | ut_czyh | 确认操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| cfts | smallint | 处方贴数 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| cflx | ut_bz | 处方类型 |
| sycfbz | ut_bz | 0:普通处方，1:输液处方 |
| tscfbz | ut_bz | 0:普通处方，1：尿毒症处方 |
| ghxh | ut_xh12 | 挂号序号 |
| shbz1 | ut_bz | 审方标志(老师)      0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shbz2 | ut_bz | 审方标志(门诊办公室) 0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shbz3 | ut_bz | 审方标志(审方处)     0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shczyh1 | ut_czyh | 审方人(老师) |
| shczyh2 | ut_czyh | 审方人(门诊办公室) |
| shczyh3 | ut_czyh | 审方人(审方处) |
| memo | ut_memo | 备注 |
| ybbz | ut_bz | 医保标志0未交易，1已交易 |
| ybshbz | ut_bz | 医保审核标志 0未审核，1已审核 |
| zfcfbz | ut_bz | 自费处方标志0：否，1：是 |
| djbz | ut_bz | 冻结标志0：否，1：是 |
| djje | ut_money | 冻结金额 |
| jzbz | ut_bz | 记帐标志，标识该处方是否修改过记账病人库的押金余额，0：否 1：是 |
| tjtdxh | ut_xh12 | 体检团队序号(=TJ_TJTDK.xh)，用于体检系统 |
| yscfbz | ut_bz | 医生站处方保存标志  0 普通 1 确认保存 |
| shbz4 | ut_bz | 审方标志(药房)0:不需要审方，1:未审方，2:审方通过, 3:审方不通过 |
| shczyh4 | ut_czyh | 审方人(药房) |
| shbz4memo | ut_memo | 不通过说明(药房) |
| zjbz | ut_bz | 增加标志0:普通1:医技增加 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| qxczyh | ut_czyh | 取消操作员 |
| 📅 qxrq | ut_rq16 | 取消日期 |
| qxjlzt | ut_bz | 取消记录状态 |
| jsdjfbz | ut_bz | 加收代煎费标志 |
| sqdxh | ut_xh12 | 申请单序号 |
| shbz5 | ut_bz | 审方标志(皮试)0:不需要审方，1:未审方，2:审方通过, 3:审方不通过 |
| shczyh5 | ut_czyh | 审方人(皮试) |
| ekbz | ut_bz | 儿科标志 |
| tz | varchar(16) | 儿科体重 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1毒2麻3精神) |
| lyrxm | ut_name | 毒麻药品领药人姓名 |
| lyrsfz | ut_sfzh | 毒麻\精神领药人身份证 |
| lyrdh | ut_mc32 | 毒麻\精神领药人电话 |
| eknlsm | ut_mc32 | 儿科年龄说明 |
| cfh | ut_sjh | 划价处方号 |
| 🔗 ejygksdm | ut_ksdm | 二级药柜科室代码 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| xdfxh | ut_xh12 | 协定方序号 |
| xdfmc | ut_mc32 | - |
| pskssj | varchar(8) | - |
| cfzdmc | ut_mc32 | 处方诊断名称 |
| cfypyf | ut_dm2 | 处方用法 |
| shczyh6 | ut_czyh | 审核人 |
| medtype | ut_dm4 | 医疗类别 |
| ybbfz | ut_mc32 | 并发症 |
| brsfzh | ut_sfzh | 毒麻药品病人身份证号 |
| wsftsbz | ut_bz | 未收费提示标志 |
| sqdid | int | 申请单id |
| 🔗 zfdm | ut_dm2 | 制法代码 |
| ryjs | smallint | 日用剂数 |
| ismxb | ut_bz | 是否慢性病（0正常，1慢性病） |
| islnb | ut_bz | 是否老年病（0正常，1老年病） |
| cymemo | varchar(255) | 草药处方嘱托 |
| 🔗 bzdm | ut_zddm | - |
| bzmc | ut_mc32 | - |
| zxczyh | ut_czyh | - |
| zxczyxm | ut_name | - |
| zxsj | ut_rq16 | - |
| cffzxh | ut_xh12 | 处方分组序号 |

### 索引

`idx_patid`(patid), `idx_lrrq`(lrrq), `idx_ghxh`(ghxh)

---

## SF_HJCFMXK

**用途**: 划价处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypdw | ut_unit | 药品单位 |
| ypxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| yhdj | ut_money | 优惠单价 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，2门诊单位) |
| ts | smallint | 天数 |
| ypsl | ut_sl10 | 数量 |
| cfts | smallint | 处方贴数 |
| shbz | ut_bz | 审核标志 |
| memo | ut_memo | 备注 |
| zbz | ut_bz | 组标志 1开始 >1 中间 -1 结束 0未分组 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| ypmc | ut_mc64 | 药品名称 |
| ybspbz | ut_bz | 医保审批标志 |
| fzxh | ut_xh12 | 分组序号 |
| psbz | ut_bz | 皮试标志 |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| bglx | varchar(20) | 报告类型 |
| bgdh | varchar(32) | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| ybjzbz | ut_bz | 急诊标志  0 普通 1 急诊 |
| mzypzyk | ut_cardno | 麻醉药品专用卡(取自SF_BRXXK.mzzyk) |
| ekbz | ut_bz | 儿科标志 |
| zdfq | ut_bz | 自动放弃标志（0：正常1：自动放弃） |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1:无效 |
| sbid | ut_xh9 | 设备id |
| lcsbid | varchar(500) | 临床设备id |

### 索引

`idx_cfxh`(cfxh), `idx_bgdh`(bgdh,bglx)

---

## SF_NHJCFMXK

**用途**: 年划价处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypdw | ut_unit | 药品单位 |
| ypxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| yhdj | ut_money | 优惠单价 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，2门诊单位) |
| ts | smallint | 天数 |
| ypsl | ut_sl10 | 数量 |
| cfts | smallint | 处方贴数 |
| shbz | ut_bz | 审核标志 |
| memo | ut_memo | 备注 |
| zbz | ut_bz | 组标志 1开始 >1 中间 -1 结束 0未分组 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| ypmc | ut_mc64 | 药品名称 |
| ybspbz | ut_bz | 医保审批标志 |
| fzxh | ut_xh12 | 分组序号 |
| psbz | ut_bz | 皮试标志 |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| bglx | varchar(20) | 报告类型 |
| bgdh | varchar(32) | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| ybjzbz | ut_bz | 急诊标志  0 普通 1 急诊 |
| mzypzyk | ut_cardno | 麻醉药品专用卡(取自SF_BRXXK.mzzyk) |
| ekbz | ut_bz | 儿科标志 |
| zdfq | ut_bz | 自动放弃标志（0：正常1：自动放弃） |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1:无效 |
| sbid | ut_xh9 | 设备id |
| lcsbid | varchar(500) | 临床设备id |

### 索引

`idx_cfxh`(cfxh), `idx_bgdh`(bgdh,bglx)

---

## SF_XMLDK

**用途**: 项目联动库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品代码 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| 🔗 ldidm | ut_xh9 | 联动idm |
| 🔗 ldxmdm | ut_xmdm | 联动项目代码 |
| 🔗 lddxmdm | ut_kmdm | 联动所属大项目 |
| ldxmsl | ut_sl10 | 联动项目数量 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |

---

## SF_CZRYRZD

**用途**: 收费操作员日帐单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| kssjh | ut_sjh | 开始收据号 |
| jssjh | ut_sjh | 结束收据号 |
| czs | int | 操作数 |
| xjje | ut_money | 现金金额 |
| zpje | ut_money | 支票金额 |
| jzje | ut_money | 记账金额 |
| qkje | ut_money | 欠款金额 |
| tfs | int | 退方数 |
| grjzsj | ut_rq16 | 个人结帐时间 |
| qbjzsj | ut_rq16 | 全班结帐时间 |
| jzbz | ut_bz | 结帐标志(0:未结帐，1:个人结帐，2:全班结帐) |
| lb | ut_bz | 类别(0:收费1:草药划价) |
| memo | ut_memo | 备注 |
| jkzt | ut_bz | 缴款状态（0未缴款，1已缴款） |
| jksj | ut_rq16 | 缴款时间 |
| skczy | ut_czyh | 收款操作员号 |
| cwqrbz | smallint | 财务确认标志（0：未确认，1：已确认） |
| dbkje | ut_money | 代币卡金额 |
| 🔑 ksdm | ut_ksdm | 结帐科室代码 |
| bdyhkje | ut_money | 绑定银行卡支付金额 |
| jcyjje | ut_money | 家床押金金额 |

### 索引

`idx_grjzsj`(grjzsj), `idx_czyh`(czyh,jzbz,lb)

---

## SF_JZKMK

**用途**: 收费操作员结账科目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zdxh | ut_xh12 | 帐单序号 |
| 🔗 dxmdm | ut_kmdm | 项目代码 |
| dxmmc | ut_mc32 | 科目名称 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| xmje | ut_money | 项目金额 |
| xjje | ut_money | 现金金额 |
| yhje | ut_money | 优惠金额 |
| qkje | ut_money | 欠款金额 |
| memo | ut_memo | 备注 |
| txmje | ut_money | - |
| jmje | ut_money | 减免金额 |
| yktje | ut_money | - |

---

## SF_QBJZZD

**用途**: 收费全班结帐帐单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 jzrq | ut_rq16 | 结帐日期 |
| czyh | ut_czyh | 操作员 |
| 🔑 ksdm | ut_ksdm | 结帐科室 |
| memo | ut_memo | 备注 |

### 索引

`idx_jzrq`(jzrq)

---

## SF_QBJZMX

**用途**: 收费全班结帐明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| qbxh | ut_xh12 | 全班序号 |
| grxh | ut_xh12 | 个人序号 |
| memo | ut_memo | 备注 |

---

## SF_YJJJZK

**用途**: (收费)预交金结帐


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jzrq | ut_rq16 | 结帐日期 |
| ksxh | ut_xh12 | 开始序号 |
| 🔑 jsxh | ut_xh12 | 结束序号 |
| sjzs | int | 收据张数 |
| hczs | int | 红冲张数 |
| jje | ut_money | 借金额 |
| dje | ut_money | 贷金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0未结帐，1个人结帐) |
| memo | ut_memo | 备注 |

### 索引

`idx_jzrq`(jzrq)

---

## SF_SJQZK

**用途**: 收费收据起止库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jzxh | ut_xh12 | 结帐序号 |
| sjxh | ut_xh9 | 收据序号 |
| ksxh | int | 开始序号 |
| 🔑 jsxh | int | 结束序号 |
| jzje | ut_money | 结账金额 |
| fpzs | int | 发票张数 |
| sjzs | int | 发票实际张数 |
| memo | ut_memo | 备注 |
| delfphs | varchar(1000) | 作废发票号 |

---

## SF_FPDJK

**用途**: 收费发票登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| lyry | ut_czyh | 领用人员 |
| fpqz | char(4) | 发票前缀 |
| fpks | int | 开始发票号 |
| fpjs | int | 结束发票号 |
| fpxz | int | 现在发票 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| xtlb | ut_bz | 系统类别 |
| memo | ut_memo | 备注 |
| gybz | ut_bz | 公用标志（0私用，1全院公用,2科室公用） |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 公用科室代码（对应于gybz=2的情况） |

### 索引

`idx_lyry`(lyry)

---

## SF_BRJSK

**用途**: 门诊病人结算库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sjh | ut_sjh | 结算收据号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| ghsjh | ut_sjh | 挂号收据号 |
| ghxh | ut_xh12 | 挂号序号 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| czyh | ut_czyh | 操作员 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| 🔗 sfksdm | ut_ksdm | 收费科室代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| hzxm | ut_name | 病人姓名 |
| blh | ut_blh | 病历号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| pzh | ut_pzh | 凭证号 |
| sfzh | ut_sfzh | 身份证号 |
| ylxm | ut_dm2 | 医疗项目 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| dnzhye | ut_money | 当年账户余额 |
| lnzhye | ut_money | 当年账户余额 |
| dwbm | ut_ybdwdm | 单位代码 |
| brlx | ut_dm2 | 病人类型 |
| zje | ut_money | 总金额 |
| zfyje | ut_money | 自费药品金额 |
| yhje | ut_money | 优惠金额 |
| deje | ut_money | 定额金额 |
| zfje | ut_money | 自负金额 |
| zpje | ut_money | 支票金额 |
| zph | varchar(32) | 支票号 |
| xjje | ut_money | 现金金额 |
| srje | ut_money | 舍入金额 |
| qkbz | ut_bz | 欠款标志(0：未欠款 1：记账 2：欠款 3：扣充值卡 5：医院减免) |
| qkje | ut_money | 欠款金额 |
| zxlsh | ut_lsh | 中心流水号 |
| jslsh | ut_lsh | 计算流水号 |
| ybjszt | ut_bz | 医保结算状态(0：未结算，1：结算1，2：结算2) |
| zhbz | ut_zhbz | 帐户标志 |
| tsjh | ut_sjh | 退收据号 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常，1：退费，2：红冲) 红冲类似退费 |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类别 |
| ghsfbz | ut_bz | 挂号收费标志 0:挂号，1:收费，2：家床 |
| mjzbz | ut_bz | 门急诊标志 1:门诊，2：急诊，3：家床 |
| jcxh | ut_xh12 | 家床序号 |
| tcljje | ut_money | 统筹累计金额 |
| zytcljje | ut_money | 住院统筹累计金额 |
| centerid | ut_lsh | 医保中心编号(外地医保) |
| qfbsje | ut_money | 欠款补收金额 |
| memo | ut_memo | 备注 |
| tjbz | ut_bz | 统计标志 |
| flzfje | ut_money | 分类自负金额 |
| qrbz | ut_bz | 确认标志0:不需确认,1未确认,2已确认,3自助挂号未确认 |
| qrczyh | ut_czyh | 确认操作员 |
| 📅 qrrq | ut_rq16 | 确认时间 |
| tcljbz | ut_bz | 门诊统筹累计标志 |
| fzghbz | ut_bz | 分诊挂号标志  0 普通 1 分诊挂号 |
| tsghyhje | ut_money | 特殊挂号优惠金额 |
| tszlyhje | ut_money | 特殊诊疗优惠金额 |
| yflsh | integer | 药房流水号 |
| tsyhje | ut_money | 特殊优惠金额 |
| gbje | ut_money | 干保金额 |
| gbbz | ut_bz | 干保标志 |
| gbtsbz | ut_bz | 干保特殊医疗费用标志 |
| gbfwwje | ut_money | 干保范围外金额 |
| bdyhkje | ut_money | 绑定银行卡支付金额 |
| bdyhklsh | ut_lsh | 绑定银行卡流水号 |
| ffpbz | ut_bz | 分发票标志 0 未分发票 1 自动分发票 2 手动分发票 |
| zlje | ut_money | 找零金额 |
| jmje | ut_money | 减免金额 |
| tjmfbz | ut_bz | 免费体检标志 |
| yzje | ut_money | 原总金额，根据SF_BRJSMXK.yxmje来算 |
| khyh | ut_mc32 | 开户银行 |

### 索引

`idx_sfrq`(sfrq), `idx_fph`(fph), `idx_tsjh`(tsjh), `idx_patid`(patid), `idx_ghsjh`(ghsjh)

---

## SF_NBRJSK

**用途**: 年门诊病人结算库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sjh | ut_sjh | 结算收据号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| ghsjh | ut_sjh | 挂号收据号 |
| ghxh | ut_xh12 | 挂号序号 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| czyh | ut_czyh | 操作员 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| 🔗 sfksdm | ut_ksdm | 收费科室代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| hzxm | ut_name | 病人姓名 |
| blh | ut_blh | 病历号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| pzh | ut_pzh | 凭证号 |
| sfzh | ut_sfzh | 身份证号 |
| ylxm | ut_dm2 | 医疗项目 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| dnzhye | ut_money | 当年账户余额 |
| lnzhye | ut_money | 当年账户余额 |
| dwbm | ut_ybdwdm | 单位代码 |
| brlx | ut_dm2 | 病人类型 |
| zje | ut_money | 总金额 |
| zfyje | ut_money | 自费药品金额 |
| yhje | ut_money | 优惠金额 |
| deje | ut_money | 定额金额 |
| zfje | ut_money | 自负金额 |
| zpje | ut_money | 支票金额 |
| zph | varchar(32) | 支票号 |
| xjje | ut_money | 现金金额 |
| srje | ut_money | 舍入金额 |
| qkbz | ut_bz | 欠款标志(0：未欠款 1：记账 2：欠款 3：扣充值卡 5：医院减免) |
| qkje | ut_money | 欠款金额 |
| zxlsh | ut_lsh | 中心流水号 |
| jslsh | ut_lsh | 计算流水号 |
| ybjszt | ut_bz | 医保结算状态(0：未结算，1：结算1，2：结算2) |
| zhbz | ut_zhbz | 帐户标志 |
| tsjh | ut_sjh | 退收据号 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常，1：退费，2：红冲) |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类别 |
| ghsfbz | ut_bz | 挂号收费标志 0:挂号，1:收费，2：家床 |
| mjzbz | ut_bz | 门急诊标志 1:门诊，2：急诊，3：家床 |
| jcxh | ut_xh12 | 家床序号 |
| tcljje | ut_money | 统筹累计金额 |
| zytcljje | ut_money | 住院统筹累计金额 |
| centerid | ut_lsh | 医保中心编号(外地医保) |
| qfbsje | ut_money | 欠款补收金额 |
| memo | ut_memo | 备注 |
| tjbz | ut_bz | 统计标志 |
| flzfje | ut_money | 分类自负金额 |
| qrbz | ut_bz | 确认标志0:不需确认,1未确认,2已确认 |
| qrczyh | ut_czyh | 确认操作员 |
| 📅 qrrq | ut_rq16 | 确认时间 |
| tcljbz | ut_bz | 门诊统筹累计标志 |
| fzghbz | ut_bz | 分诊挂号标志  0 普通 1 分诊挂号 |
| gbje | ut_money | 干保金额 |
| gbbz | ut_bz | 干保标志 |
| gbtsbz | ut_bz | 干保特殊医疗费用标志 |
| gbfwwje | ut_money | 干保范围外金额 |
| bdyhkje | ut_money | 绑定银行卡支付金额 |
| bdyhklsh | ut_lsh | 绑定银行卡流水号 |
| ffpbz | ut_bz | 分发票标志 0 未分发票 1 自动分发票 2 手动分发票 |
| zlje | ut_money | 找零金额 |
| jmje | ut_money | 减免金额 |
| tjmfbz | ut_bz | 免费体检标志 |
| yzje | ut_money | 原总金额，根据SF_BRJSMXK.yxmje来算 |
| khyh | ut_mc32 | 开户银行 |

### 索引

`idx_sfrq`(sfrq), `idx_fph`(fph), `idx_patid`(patid), `idx_ghsjh`(ghsjh), `idx_qrrq`(qrrq)

---

## SF_JEMXK

**用途**: 金额明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jssjh | ut_sjh | 结算收据号 |
| lx | ut_dm4 | 金额类型 |
| mc | ut_mc32 | 金额名称 |
| je | ut_money | 金额 |
| memo | ut_memo | 备注 |

---

## SF_NJEMXK

**用途**: 年金额明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jssjh | ut_sjh | 结算收据号 |
| lx | ut_dm4 | 金额类型 |
| mc | ut_mc32 | 金额名称 |
| je | ut_money | 金额 |
| memo | ut_memo | 备注 |

---

## SF_JSXXK

**用途**: 医保结算信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cardno | ut_cardno | IC卡号/手册号/参见标准BAC002 |
| jylsh | ut_lsh | 交易流水号 |
| yllb | ut_dm4 | 医疗类别/参见标准AKA130 |
| 🔗 ybdm | ut_ybdm | 医疗参保人员类别/参见标准AKC021 |
| gwybz | ut_dm4 | 公务员待遇标识/0-享受；1-不享受。 |
| gwydy | ut_dm4 | 公务员待遇/参见标准BKA037 |
| tsbz | ut_dm4 | 特殊病标识/1-肾渗析，2-恶性肿瘤放化疗，4-肾移植抗排异药， |
| 📅 tsrq | ut_rq8 | 特殊病审批截止日期/特殊病审批截止日期 |
| fynd | char(4) | 费用年度/累计费用的年度 |
| bnmzzje | ut_je14 | 本年门诊医保内费用总金额/年累计门诊医保内费用总金额 |
| bnmzdeje | ut_je14 | 本年门诊大额支付费用总金额/年累计门诊大额支付费用总金额 |
| bntcje | ut_je14 | 本年统筹支付费用累计/年累计统筹支付总金额 |
| bnzydeje | ut_je14 | 本年住院大额(公务员)费用累计/非公务员-年累计住院、家庭病床、特殊病大额支付总金额公务员-统筹封顶后医保内总金额 |
| bnjycs | int | 本年住院，家庭病床，门诊特殊病次数累计次数/年累计住院、家庭病床、特殊病就医次数 |
| 📅 bqtsksrq | ut_rq8 | 本周期特殊病诊疗起始日期/本周期特殊病起始日期(未进行过特殊病就诊为空) |
| bqtsjyh | ut_lsh | 本周期门诊特殊病交易号/本周期特殊病第一次就医的交易流水号(可空) |
| bqtszje | ut_je10 | 本周期特殊病医保内费用总金额/本周期累计特殊病医保内费用总金额 |
| bqtstcje | ut_je10 | 本周期特殊病统筹支付费用总金额/本周期累计特殊病统筹支付总金额 |
| bqtsdeje | ut_je10 | 本周期特殊病大额(公务员)支付费用累计/本周期累计特殊病大额(公务员)支付总金额 |
| zynd | char(4) | 住院/家庭病床年度/住院/家庭病床累计费用的年度 |
| bczybz | char(1) | 本次住院(家庭病床)标识/0 - 住院，1 - 家庭病床 |
| bczyjyh | ut_lsh | 本次住院(家庭病床)交易号/住院 - 入院登记号；家庭病床 - 本周期家庭病床第一次就医的交易流水号(可空) |
| 📅 bczyksrq | ut_rq8 | 本次住院(家庭病床)起始日期/住院 - 入院日期；家庭病床 - 本周期家庭病床的起始日期(可空) |
| bczyzje | ut_je10 | 本次住院(家庭病床)医保内费用总金额/住院 - 本次住院费用医保内总金额；家庭病床 - 本周期家庭病床医保内费用总金额 |
| bczytcje | ut_je10 | 本次住院(家庭病床)统筹支付费用总金额/住院 - 本次住院统筹支付总金额；家庭病床 - 本周期家庭病床统筹支付总金额 |
| bczydeje | ut_je10 | 本次住院(家庭病床)大额(公务员)支付费用/住院 - 本次住院大额(公务员)支付总金额；家庭病床 - 本周期家庭病床大额(公务员)支付总金额 |
| memo | ut_memo | 备注 |

### 索引

`idx_jssjh`(jssjh)

---

## SF_NJSXXK

**用途**: 医保结算信息年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cardno | ut_cardno | IC卡号/手册号/参见标准BAC002 |
| jylsh | ut_lsh | 交易流水号 |
| yllb | ut_dm4 | 医疗类别/参见标准AKA130 |
| 🔗 ybdm | ut_ybdm | 医疗参保人员类别/参见标准AKC021 |
| gwybz | ut_dm4 | 公务员待遇标识/0-享受；1-不享受。 |
| gwydy | ut_dm4 | 公务员待遇/参见标准BKA037 |
| tsbz | ut_dm4 | 特殊病标识/1-肾渗析，2-恶性肿瘤放化疗，4-肾移植抗排异药， |
| 📅 tsrq | ut_rq8 | 特殊病审批截止日期/特殊病审批截止日期 |
| fynd | char(4) | 费用年度/累计费用的年度 |
| bnmzzje | ut_je14 | 本年门诊医保内费用总金额/年累计门诊医保内费用总金额 |
| bnmzdeje | ut_je14 | 本年门诊大额支付费用总金额/年累计门诊大额支付费用总金额 |
| bntcje | ut_je14 | 本年统筹支付费用累计/年累计统筹支付总金额 |
| bnzydeje | ut_je14 | 本年住院大额(公务员)费用累计/非公务员-年累计住院、家庭病床、特殊病大额支付总金额公务员-统筹封顶后医保内总金额 |
| bnjycs | int | 本年住院，家庭病床，门诊特殊病次数累计次数/年累计住院、家庭病床、特殊病就医次数 |
| 📅 bqtsksrq | ut_rq8 | 本周期特殊病诊疗起始日期/本周期特殊病起始日期(未进行过特殊病就诊为空) |
| bqtsjyh | ut_lsh | 本周期门诊特殊病交易号/本周期特殊病第一次就医的交易流水号(可空) |
| bqtszje | ut_je10 | 本周期特殊病医保内费用总金额/本周期累计特殊病医保内费用总金额 |
| bqtstcje | ut_je10 | 本周期特殊病统筹支付费用总金额/本周期累计特殊病统筹支付总金额 |
| bqtsdeje | ut_je10 | 本周期特殊病大额(公务员)支付费用累计/本周期累计特殊病大额(公务员)支付总金额 |
| zynd | char(4) | 住院/家庭病床年度/住院/家庭病床累计费用的年度 |
| bczybz | char(1) | 本次住院(家庭病床)标识/0 - 住院，1 - 家庭病床 |
| bczyjyh | ut_lsh | 本次住院(家庭病床)交易号/住院 - 入院登记号；家庭病床 - 本周期家庭病床第一次就医的交易流水号(可空) |
| 📅 bczyksrq | ut_rq8 | 本次住院(家庭病床)起始日期/住院 - 入院日期；家庭病床 - 本周期家庭病床的起始日期(可空) |
| bczyzje | ut_je10 | 本次住院(家庭病床)医保内费用总金额/住院 - 本次住院费用医保内总金额；家庭病床 - 本周期家庭病床医保内费用总金额 |
| bczytcje | ut_je10 | 本次住院(家庭病床)统筹支付费用总金额/住院 - 本次住院统筹支付总金额；家庭病床 - 本周期家庭病床统筹支付总金额 |
| bczydeje | ut_je10 | 本次住院(家庭病床)大额(公务员)支付费用/住院 - 本次住院大额(公务员)支付总金额；家庭病床 - 本周期家庭病床大额(公务员)支付总金额 |
| memo | ut_memo | 备注 |

### 索引

`idx_jssjh`(jssjh)

---

## SF_BRJSMXK

**用途**: 门诊病人结算明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jssjh | ut_sjh | 结算收据号 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| dxmmc | ut_mc16 | 大项名称 |
| 🔗 fpxmdm | ut_kmdm | 发票项目代码 |
| fpxmmc | ut_mc16 | 发票项目名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自负金额 |
| zfyje | ut_money | 自费药金额 |
| yhje | ut_money | 优惠金额 |
| memo | ut_memo | 备注 |
| flzfje | ut_money | 分类自负金额 |
| tsyhje | ut_money | 特殊优惠金额 |
| gbzfje | ut_money | 干保支付金额 |
| gbfwje | ut_money | 干保自费1范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsfwje | ut_money | 干保特殊费用范围金额 |
| gbtsfwwje | ut_money | 干保特殊费用范围外金额 |
| gbtszfje | ut_money | 干保特殊费用支付金额 |
| jmje | ut_money | 减免金额 |
| yxmje | ut_money | 原项目金额，根据SF_CFMXK.yylsj来算 |
| sbid | ut_xh9 | 设备id |

---

## SF_NBRJSMXK

**用途**: 年门诊病人结算明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jssjh | ut_sjh | 结算收据号 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| dxmmc | ut_mc16 | 大项名称 |
| 🔗 fpxmdm | ut_kmdm | 发票项目代码 |
| fpxmmc | ut_mc16 | 发票项目名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自负金额 |
| zfyje | ut_money | 自费药金额 |
| yhje | ut_money | 优惠金额 |
| memo | ut_memo | 备注 |
| flzfje | ut_money | 分类自负金额 |
| tsyhje | ut_money | 特殊优惠金额 |
| gbzfje | ut_money | 干保支付金额 |
| gbfwje | ut_money | 干保自费1范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsfwje | ut_money | 干保特殊费用范围金额 |
| gbtsfwwje | ut_money | 干保特殊费用范围外金额 |
| gbtszfje | ut_money | 干保特殊费用支付金额 |
| jmje | ut_money | 减免金额 |
| yxmje | ut_money | 原项目金额，根据SF_CFMXK.yylsj来算 |

---

## SF_MZCFK

**用途**: 门诊处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| hjxh | ut_xh12 | 划价序号 |
| cfxh | int | 处方序号 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| py | ut_czyh | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| qrczyh | ut_czyh | 确认(发药)操作员 |
| 📅 qrrq | ut_rq16 | 确认(发药)日期 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| pyczyh | ut_czyh | 配药操作员 |
| 📅 pyrq | ut_rq16 | 配药日期 |
| cfts | smallint | 处方贴数 |
| txh | ut_xh12 | 退处方序号 |
| 🔗 sfckdm | ut_dm2 | 收费窗口代码 |
| 🔗 pyckdm | ut_dm2 | 配药窗口代码 |
| 🔗 fyckdm | ut_dm2 | 发药窗口代码 |
| jsbz | ut_bz | 结算标志 0:未结算，1:结算 |
| ⚠️ jlzt | ut_bz | 记录状态 0:正常，1:退方,2红冲,3:家床取消,4：家床取消红冲,9预算 |
| fybz | ut_bz | 发药标志 (0未发药，1已发药或医技确认 2中间状态3090) |
| cflx | ut_bz | 处方类型 |
| sycfbz | ut_bz | 0:普通处方，1:输液处方 |
| tscfbz | ut_bz | 0:普通处方，1：尿毒症处方 |
| pybz | ut_bz | 配药标志 (0未配药 1已配药 2中间状态3090) |
| jcxh | ut_xh12 | 家床序号 |
| memo | ut_memo | 备注 |
| zje | ut_money | 总金额 |
| zfyje | ut_money | 自费药品金额 |
| yhje | ut_money | 优惠金额 |
| zfje | ut_money | 自负金额 |
| srje | ut_money | 舍入金额 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| tfbz | ut_bz | 退费标志 |
| tfje | ut_money | 退费金额 |
| xzks_id | ut_ksdm | 行政科室编码 |
| spzfbl | ut_zfbl | 审批自负比例 |
| spzfce | ut_money | 审批自负金额差额 |
| pyqr | ut_bz | 配药确认标志, 广州 |
| sqdxh | ut_xh12 | 申请单序号 |
| yflsh | integer | 药房流水号 |
| 🔗 ejygksdm | ut_ksdm | 二级药柜科室代码 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| ksfyzd_xh | ut_xh12 | 科室发药帐单序号(YF_KSFYZD.xh) |
| fyckxh | INTEGER | 发药窗口序号 |
| sqdxh | ut_xh12 | 申请单序号 |
| dpxsbz | ut_bz | 大屏显示标志(0不显示1开始显示2显示结束3拿药超时) |
| zpwzbh | ut_dm18 | 转盘位置编号 |
| zpbh | ut_dm18 | 转盘编号 |
| ylxzbh | ut_xh9 | 医疗小组编号 |

### 索引

`idx_jssjh`(jssjh), `idx_patid`(patid), `idx_lrrq`(lrrq, yfdm, fyckdm, fybz), `idx_hjxh`(hjxh), `idx_fph`(fph), `idx_yfdm`(yfdm,pyckdm,pybz)

---

## SF_NMZCFK

**用途**: 年门诊处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| hjxh | ut_xh12 | 划价序号 |
| cfxh | int | 处方序号 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| py | ut_czyh | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| qrczyh | ut_czyh | 确认(发药)操作员 |
| 📅 qrrq | ut_rq16 | 确认(发药)日期 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| pyczyh | ut_czyh | 配药操作员 |
| 📅 pyrq | ut_rq16 | 配药日期 |
| cfts | smallint | 处方贴数 |
| txh | ut_xh12 | 退处方序号 |
| 🔗 sfckdm | ut_dm2 | 收费窗口代码 |
| 🔗 pyckdm | ut_dm2 | 配药窗口代码 |
| 🔗 fyckdm | ut_dm2 | 发药窗口代码 |
| jsbz | ut_bz | 结算标志 0:未结算，1:结算 |
| ⚠️ jlzt | ut_bz | 记录状态 0:正常，1:退方,2红冲,3:家床取消,4：家床取消红冲,9预算 |
| fybz | ut_bz | 发药标志 |
| cflx | ut_bz | 处方类型 |
| sycfbz | ut_bz | 0:普通处方，1:输液处方 |
| tscfbz | ut_bz | 0:普通处方，1：尿毒症处方 |
| pybz | ut_bz | 配药标志 |
| jcxh | ut_xh12 | 家床序号 |
| memo | ut_memo | 备注 |
| zje | ut_money | 总金额 |
| zfyje | ut_money | 自费药品金额 |
| yhje | ut_money | 优惠金额 |
| zfje | ut_money | 自负金额 |
| srje | ut_money | 舍入金额 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| tfbz | ut_bz | 退费标志 |
| tfje | ut_money | 退费金额 |
| xzks_id | ut_ksdm | 行政科室编码 |
| spzfbl | ut_zfbl | 审批自负比例 |
| spzfce | ut_money | 审批自负金额差额 |
| pyqr | ut_bz | 配药确认标志, 广州 |
| yflsh | integer | 药房流水号 |
| 🔗 ejygksdm | ut_ksdm | 二级药柜科室代码 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| ksfyzd_xh | ut_xh12 | 科室发药帐单序号(YF_KSFYZD.xh) |
| fyckxh | INTEGER | 发药窗口序号 |
| sqdxh | ut_xh12 | 申请单序号 |
| dpxsbz | ut_bz | 大屏显示标志(0不显示1开始显示2显示结束) |
| zpwzbh | ut_dm18 | 转盘位置编号 |
| zpbh | ut_dm18 | 转盘编号 |
| ylxzbh | ut_xh9 | 医疗小组编号 |

### 索引

`idx_jssjh`(jssjh), `idx_patid`(patid), `idx_lrrq`(lrrq), `idx_hjxh`(hjxh), `idx_pyrq`(pyrq), `idx_qrrq`(qrrq), `idx_fph`(fph)

---

## SF_CFMXK

**用途**: 处方明细库 ,联动的项目应该成为一张处方


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 数量 |
| ts | smallint | 天数 |
| cfts | smallint | 处方贴数 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| shbz | ut_bz | 审核标志 |
| memo | ut_memo | 备注 |
| flzfdj | ut_money | 分类自负金额 |
| txbl | ut_zfbl | 特需比例 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| lcxmmc | ut_mc64 | 临床项目名称 |
| zbz | ut_bz | 主标志1不是0是 对于一临床项目对应一个或多个收费项目，收费项目有一个项目是主项目，这条记录在SF_MZCFMXK中就是主记录zbz为0 这里是历史原因导致zbz为0是主标记，大家要劳记 |
| yjqrbz | ut_bz | 医技确认收费标志0没有确认收费1已确认收费2退费 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| hjmxxh | ut_xh12 | 划价明细序号 |
| 🔗 hy_idm | ut_xh9 | 换药idm |
| hy_pdxh | ut_xh9 | 换药由CFMXK的xh生成的盘点帐单的zd_xh |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| btsbl | ut_zfbl | 干保特殊自负比例 |
| hzlybz | ut_bz | 汇总领药标志，等同于住院的zy_brfymxk.hzlybz ，在植入材料取数据后会置为2 |
| bgdh | varchar(32) | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| bglx | varchar(20) | 报告类型 |
| fpzh | smallint | - |
| lcxmsl | ut_sl10 | 临床项目数量 |
| 🔗 dydm | varchar(32) | 医保系统中药品与小项目的代码 |
| 📅 yyrq | ut_rq16 | 预约日期 |
| yydd | ut_mc64 | 预约执行地点 |
| zysx | varchar(100) | 注意事项 |
| yylsj | ut_money | 原药零售价，存YK_YPCDMLK.ylsj(ylsj存lcjsdj) |
| yjspbz | ut_bz | 增加SF_CFMXK.yjspbz 0：未审批，1：医技主任审批，2：财务主任审批 |

### 索引

`idx_cfxh`(cfxh), `idx_bgdh`(bgdh,bglx)

---

## SF_NCFMXK

**用途**: 年处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 数量 |
| ts | smallint | 天数 |
| cfts | smallint | 处方贴数 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| shbz | ut_bz | 审核标志 |
| memo | ut_memo | 备注 |
| flzfdj | ut_money | 分类自负金额 |
| txbl | ut_zfbl | 特需比例 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| lcxmmc | ut_mc64 | 临床项目名称 |
| zbz | ut_bz | 主标志0不是1是 对于一临床项目对应一个或多个收费项目，收费项目有一个项目是主项目，这条记录在SF_MZCFMXK中就是主记录zbz为1 |
| yjqrbz | ut_bz | 医技确认收费标志0没有确认收费1已确认收费 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| hjmxxh | ut_xh12 | 划价明细序号 |
| 🔗 hy_idm | ut_xh9 | 换药idm |
| hy_pdxh | ut_xh9 | 换药由CFMXK的xh生成的盘点帐单的zd_xh |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| gbtsbl | ut_zfbl | 干保特殊自负比例 |
| hzlybz | ut_bz | 汇总领药标志，等同于住院的zy_brfymxk.hzlybz ，在植入材料取数据后会置为2 |
| bgdh | varchar(32) | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| bglx | varchar(20) | 报告类型 |
| fpzh | smallint | - |
| lcxmsl | ut_sl10 | 临床项目数量 |
| 🔗 dydm | varchar(32) | 医保系统中药品与小项目的代码 |
| 📅 yyrq | ut_rq16 | 预约日期 |
| yydd | ut_mc64 | 预约执行地点 |
| zysx | varchar(100) | 注意事项 |
| yylsj | ut_money | 原药零售价，存YK_YPCDMLK.ylsj(ylsj存lcjsdj) |
| yjspbz | ut_bz | 0：未审批，1：医技主任审批，2：财务主任审批 |
| sbid | ut_xh9 | 设备id |

### 索引

`idx_cfxh`(cfxh), `idx_bgdh`(bgdh,bglx)

---

## SF_SFPDYK

**用途**: 收发配对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 sfckdm | ut_dm2 | 收费窗口代码 |
| 🔗 yfdm | ut_ksdm | 药房代码(每个药房可以对应一组) |
| 🔗 pyckdm | ut_dm2 | 配药窗口代码 |
| 🔗 fyckdm | ut_dm2 | 发药窗口代码 |
| memo | ut_memo | 备注 |

---

## SF_SFCKDMK

**用途**: 收费窗口代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | - |
| name | ut_mc16 | - |
| tsckbz | ut_bz | 特殊窗口标志	0：普通,1特殊 |
| delaytime | ut_sl10 | 收费处到药房的延时时间(分钟) |
| memo | ut_memo | - |
| qy_id | ut_dm2 | 区域代码 |

---

## SF_YPTJMB

**用途**: 门诊药品统计模板


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 模板序号 |
| name | ut_mc16 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码(操作员所在) |
| memo | ut_memo | - |

---

## SF_YPTJMBMX

**用途**: 门诊药品统计模板明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| 🔗 idm | ut_xh9 | 产地idm码(对于SFXXMK idm=0) |
| 🔗 ypdm | ut_xmdm | 药品代码或项目代码 |
| ypmc | ut_mc64 | 药品名称 |

---

## SF_BGHSFXMK

**用途**: 不挂号收费项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm(小项目时为0) |
| 🔗 ypdm | ut_xmdm | 药品代码或项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 lcxmdm | ut_xmdm | - |

---

## SF_YS_YSPBK

**用途**: 门诊医生排班


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zjdm | ut_ksdm | 诊间代码 |
| 📅 cbrq | ut_rq8 | 出班日期 |
| cbzt | ut_bz | 出班状态0：出班 1：不出班 |
| memo | ut_memo | 备注 |
| swcbzt | ut_bz | 上午出班状态0：出班 1：不出班 |
| xwcbzt | ut_bz | 下午出班状态0：出班 1：不出班 |
| wscbzt | ut_bz | 晚上出班状态0：出班 1：不出班 |

### 索引

`idx_ksdm`(ksdm), `idx_zjdm`(zjdm)

---

## SF_YS_NYSPBK

**用途**: 门诊医生排班历史


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zjdm | ut_ksdm | 诊间代码 |
| 📅 cbrq | ut_rq8 | 出班时间 |
| cbzt | ut_bz | 出班状态0：出班 1：不出班 |
| memo | ut_memo | 备注 |
| swcbzt | ut_bz | 上午出班状态0：出班 1：不出班 |
| xwcbzt | ut_bz | 下午出班状态0：出班 1：不出班 |
| wscbzt | ut_bz | 晚上出班状态0：出班 1：不出班 |

### 索引

`idx_cbrq`(cbrq)

---

## SF_YS_MZXDF

**用途**: 门诊协定方


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfmc | ut_mc32 | 协定处方名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| yplh | ut_kmdm | 药品类号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| mbbz | ut_bz | 模板标志 0:个人，1:科室, 2:解决方案， 3：全院 |
| cfts | smallint | 处方贴数 |
| 🔗 lrdm | ut_xmdm | 协定方录入代码 |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1:无效 |
| tsbz | ut_bz | 提示标志(0 |
| memo | ut_memo | 备注 |
| ylmfl | ut_xmdm | 协定方药理码 |
| zxks | ut_ksdm | 默认执行科室 |
| sqdmbxh | ut_xh9 | 申请单模板序号 |
| 🔗 ypdm | ut_xmdm | 增加药品代码 |
| ypbz | ut_bz | 新开医嘱对应标志 |
| jdcfbz | ut_bz | 门诊经典处方标志 |

### 索引

`idx_py`(py), `idx_wb`(wb), `idx_czyh`(czyh), `idx_ksdm`(ksdm)

---

## SF_YS_MZXDFMX

**用途**: 门诊协定方明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| yplh | ut_kmdm | 药品类号 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，2门诊单位) |
| ts | smallint | 天数 |
| ypsl | ut_sl10 | 药品数量 |
| cfts | smallint | 处方贴数 |
| memo | ut_memo | 备注 |
| ypbz | ut_xh12 | - |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| pxxh | ut_xh9 | 排序字段 |
| zxks | ut_ksdm | 执行科室 |
| ypjl | ut_sl14_3 | - |
| ekdw | ut_unit | 儿科单位 |
| ekxs | ut_dwxs | 儿科系数 |
| ekbz | ut_bz | 儿科标志 |

### 索引

`idx_cfxh`(cfxh)

---

## SF_YS_YZPCK

**用途**: 门诊处方频次


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 频次代码 |
| name | ut_mc32 | 频次名称 |
| xsmc | ut_mc32 | 显示名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zxcs | int | 执行次数(每天执行的次数) |
| zxzq | int | 执行周期 |
| zxzqdw | ut_bz | 执行周期时间单位(-1:不规则周期，0：天，1：小时，2：分钟) |
| zbz | char(7) | 周标志 |
| zxsj | ut_mc64 | 执行时间 |
| ⚠️ jlzt | ut_bz | 记录标志(0有效，1无效) |
| memo | ut_memo | 备注 |

---

## SF_YS_MZCYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| 🔗 rydm | ut_czyh | 人员代码 |
| sylb | ut_bz | 使用类别(0科室1人员) |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |

---

## SF_YS_MZCYXM


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 rydm | ut_czyh | 人员代码 |
| sylb | ut_bz | 使用类别(0科室1人员) |
| 🔗 idm | ut_xh9 | 药品cd_idm(项目=0) |
| 🔗 ypdm | ut_xmdm | 药品代码或项目代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |

---

## SF_YS_MZFZKS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| ⚠️ jlzt | ut_bz | 记录状态0分诊，1不分诊 |
| zdfz | ut_bz | 自动分诊标志（0不自动分诊，1自动分诊) |
| fzzt | ut_bz | 分诊状态(0开始分诊,1结束分诊) |

---

## SF_YS_MZZJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 诊间代码 |
| name | ut_mc32 | 诊间名称 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |
| 🔗 zqdm | ut_ksdm | 诊区代码 |

---

## SF_YS_ZJKSDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zjdm | ut_ksdm | 诊间代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |

### 索引

`idx_ksdm`(ksdm)

---

## SF_YS_HSFZSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 hsdm | ut_czyh | 护士代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |

---

## SF_YS_MZBLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ghxh | ut_xh12 | 挂号序号 |
| 🔑 patid | ut_xh12 | 门诊病人唯一标识 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zsnr | ut_mc64 | 主诉 |
| csz | ut_mc32 | 陈述者 |
| gms | text | 过敏史 |
| xbs | text | 现病史 |
| tgjc | text | 体格检查 |
| clyj | text | 处理意见 |
| memo | ut_memo | 注释 |
| xy1 | ut_sl10 | 血压1（单位mmHg） |
| xy2 | ut_sl10 | 血压2（单位mmHg） |
| mb | ut_sl10 | 脉搏（单位次/分） |
| tw | ut_sl10 | 体温（单位C） |
| hx | ut_sl10 | 呼吸（单位次/分） |
| bzfx | text | 辩证分析 |
| gxycbcs | ut_bz | 高血压累计次数 |
| gxyszbz | ut_bz | 首诊标志 0普通1首诊高血压2社区已抽取 |
| zybz | ut_bz | 中医标志 |
| jws | text | 既往史、个人史、家族史 |
| fzjc | text | 辅助检查 |
| zysl | ut_mc16 | 左眼视力 |
| yysl | ut_mc16 | 右眼视力 |
| gxybz | ut_bz | 高血压标志0正常 1血压偏高 |
| jsdybz | ut_bz | 家属带药标志0 正常 1家属带药 |
| tz | ut_mc16 | 体重 |
| zzjc | text | 症状 |
| xbs_node | text | 现病史 |
| tgjc_node | text | 体格检查 |
| jws_node | text | 既往史 |
| fzjc_node | text | 辅助检查 |
| gms_node | text | 过敏史 |
| clyj_node | text | 诊疗意见 |
| shbz | ut_bz | 审核标志 0-未审核，1-审核，2-审核未通过 |
| 📅 jzrq | ut_rq8 | 就诊日期 |

### 索引

`idx_lrrq`(lrrq)

---

## SF_YS_NMZBLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ghxh | ut_xh12 | 挂号序号 |
| 🔑 patid | ut_xh12 | 门诊病人唯一标识 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zsnr | ut_mc64 | 主诉 |
| csz | ut_mc32 | 陈述者 |
| gms | text | 过敏史 |
| xbs | text | 现病史 |
| tgjc | text | 体格检查 |
| clyj | text | 处理意见 |
| memo | ut_memo | 注释 |
| xy1 | ut_sl10 | 血压1（单位mmHg） |
| xy2 | ut_sl10 | 血压2（单位mmHg） |
| mb | ut_sl10 | 脉搏（单位次/分） |
| tw | ut_sl10 | 体温（单位C） |
| hx | ut_sl10 | 呼吸（单位次/分） |
| bzfx | text | 辩证分析 |
| gxycbcs | ut_bz | 高血压累计次数 |
| gxyszbz | ut_bz | 首诊标志 0普通1首诊高血压2社区已抽取 |
| zybz | ut_bz | 中医标志 |
| jws | text | 既往史、个人史、家族史 |
| fzjc | text | 辅助检查 |
| zysl | ut_mc16 | 左眼视力 |
| yysl | ut_mc16 | 右眼视力 |
| gxybz | ut_bz | 高血压标志0正常 1血压偏高 |
| jsdybz | ut_bz | 家属带药标志0 正常 1家属带药 |
| tz | ut_mc16 | 体重 |
| zzjc | text | 症状 |
| xbs_node | text | 现病史 |
| tgjc_node | text | 体格检查 |
| jws_node | text | 既往史 |
| fzjc_node | text | 辅助检查 |
| gms_node | text | 过敏史 |
| clyj_node | text | 诊疗意见 |
| shbz | ut_bz | 审核标志 0-未审核，1-审核，2-审核未通过 |
| 📅 jzrq | ut_rq8 | 就诊日期 |

### 索引

`idx_lrrq`(lrrq)

---

## SF_YS_MZBLZDK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ghxh | ut_xh12 | 挂号序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| zdlx | ut_bz | 诊断类型(0：主要诊断，1：第一辅诊，2：第二辅诊。。。) |
| zdsx | ut_dm4 | 诊断属性 |
| memo | ut_mc64 | 备注 |
| cfzbz | ut_bz | 初复诊标志(0 |
| zdlb | ut_bz | 诊断类别0诊断1中医诊断 |
| 📅 fbrq | ut_rq8 | 发病日期 |
| 📅 lrrq | ut_rq16 | - |
| 🔗 bsdm | ut_zddm | 门诊诊断录入是否保存病理生理状态 |

---

## SF_YS_NMZBLZDK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ghxh | ut_xh12 | 挂号序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| zdlx | ut_bz | 诊断类型(0：主要诊断，1：第一辅诊，2：第二辅诊。。。) |
| zdsx | ut_dm4 | 诊断属性 |
| memo | ut_mc64 | 备注 |
| cfzbz | ut_bz | 初复诊标志(0 |
| zdlb | ut_bz | 诊断类别0诊断1中医诊断 |
| 📅 fbrq | ut_rq8 | 发病日期 |
| 📅 lrrq | ut_rq16 | - |

---

## SF_YS_REPORT


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 流水号 |
| repno | ut_xh12 | 报告单申请号 |
| reqno | ut_xh12 | 原始申请号 |
| 🔑 syxh | ut_xh12 | 首页序号 |
| 🔑 patid | ut_xh12 | 病人内码 |
| blh | ut_blh | 病历号 |
| cardno | ut_cardno | 卡号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_sex | 性别 |
| age | varchar(10) | 年龄 |
| 🔗 sjksdm | ut_ksdm | 送检科室 |
| sjksmc | ut_mc32 | 送检科室名称 |
| 🔗 bqdm | ut_ksdm | 病区编码 |
| bqmc | ut_mc32 | 病区名称 |
| 🔗 cwdm | ut_cwdm | 床位号 |
| 🔗 sjysdm | ut_czyh | 送检医生 |
| sjysxm | ut_name | 送检医生姓名 |
| 📅 sjrq | ut_rq16 | 送检日期 |
| replb | ut_dm4 | 报告单类别编码 |
| replbmc | ut_mc64 | 报告单类别名称 |
| 📅 reprq | ut_rq16 | 报告单日期 |
| xtbz | char(1) | '0'门诊，'1'病区 |
| jcbw | varchar(200) | 检查部位或样本 |
| 🔗 jcysdm | ut_czyh | 检查医生 |
| jcysxm | ut_name | 检查医生姓名 |
| 🔗 jcksdm | ut_ksdm | 检查科室 |
| jcksmc | ut_mc32 | 检查科室名称 |
| isly | char(1) | 是否已经浏览'0'未浏览，'1'已浏览 |
| pubtime | ut_rq16 | 发布时间 |
| fph | int | 发票号 |
| wjbz | ut_bz | 危机标志 0-正常,1-危机 |
| djczyh | ut_czyh | 报告第一次点击的操作员号 |
| djsj | ut_rq16 | 报告第一次点击的时间 |
| bgpjnr | varchar(1000) | 报告评价内容 |
| 🔗 bgpjysdm | ut_czyh | 报告评价医生代码 |
| bgpjsj | ut_rq16 | 报告评价时间 |
| crbz | ut_bz | 传染病报告 0非传染病 1 传染病报告 |

### 索引

`idx_patid`(patid), `idx_repno`(repno), `idx_reqno`(reqno), `idx_blh`(blh), `idx_syxh`(syxh)

---

## SF_YS_REPORT_CLASS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 序号 |
| name | ut_mc64 | 类别名称 |
| type | ut_bz | 类别类型LIS、RIS (0:RIS 1:LIS) |
| strconnect | varchar(200) | 数据库连接代码字符串，该内容为表SF_YS_REPORT_CONFIG中的id字段，形式为：1，2，3 |
| procname | varchar(200) | 存储过程名称 |
| htmlfile | varchar(200) | 网页模版文件路径 |
| 🔑 xh | ut_xh12 | 增加唯一主键 |
| qylb | ut_bz | 启用类别(0-报告数据在医技这时显示由对方显示，1-数据存储在结果数据库,报告数据由HIS来显示) |
| dyfs | ut_bz | 前台调用方式0:web 1:dll 2:exe (dll/exe名称放在htmlfile中) |
| IP | varchar(255) | 连接IP |
| company | varchar(100) | 公司名称 |
| ⚠️ tybz | ut_bz | 停用标志-使用，-停用 |
| memo | varchar(255) | 报告调用说明 |

---

## SF_YS_REPORT_USER


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | char(20) | 用户ID |
| name | char(20) | 用户名字 |
| pass | char(30) | 用户登录密码 |
| ward | char(10) | 所在病区 |
| depart | char(10) | 所在科室 |

---

## SF_YS_REPORT_ITEM


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| itemid | char | 项目代码 |
| itemname | varchar | 项目名称 |
| itemtype | char | 项目类型 |
| ime | char(8) | 输入法首拼 |

---

## SF_YS_REPORT_ACCEPTITEMS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 流水号 |
| applyno | int | 检验申请号 |
| hisapplyno | varchar | 医嘱申请号(处方大序号) |
| hisitemcode | varchar | 医嘱项目代号 |
| hisitemname | varchar | 医嘱项目名称 |
| replb | ut_dm4 | 报告单类别编码(1生化,2临检,CT) |
| replbmc | ut_mc64 | 报告单类别名称(生化，临检，CT) |

### 索引

`IX_SF_YS_REPORT_ACCEPTITEMS_APPLYNO`(applyno), `IX_SF_YS_REPORT_ACCEPTITEMS_HIS`(hisapplyno,hisitemcode)

---

## SF_YS_ZZSQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 转诊流水号 |
| ghxh | ut_xh12 | 序号 |
| 🔗 yksdm | ut_ksdm | 原科室代码 |
| 🔗 yysdm | ut_czyh | 原医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ⚠️ jlzt | ut_bz | 记录状态0申请，1接受，2拒绝 |
| memo | ut_memo | 备注 |

### 索引

`idx_ysdm`(ysdm)

---

## SF_YS_SFYPK

**用途**: (医生站)审方药品库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm(this4.0) |
| lb | ut_bz | 审方类别0普通，1特殊 |
| yfdmjh | varchar(1024) | 对应药房代码集合. |

---

## SF_YS_SFJEK

**用途**: (医生站)审方金额库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 费别(this4.0) |
| je | ut_je10 | 金额 |
| kzlb | ut_mc16 | 控制类别(dfje-单张处方金额，zje |
| kzbz | ut_bz | 控制标志(0-不控制,1-提示,2-控制) |
| tsxx | ut_mc64 | 提示信息 |
| kzxx | ut_mc64 | 控制提示信息 |
| yxts | int | 总金额有效天数（配合控制类别为9的使用） |

---

## SF_YS_MZCYXM_GR

**用途**: 门诊个人常用药品项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 idm | ut_xh9 | 产地idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |

---

## SF_YS_MZCFXZ

**用途**: 门诊处方限制


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 费别 |
| limit | int | 限制数 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |

---

## SF_YS_YSKSDY

**用途**: 医生科室对应表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |

---

## SF_YS_YSDQKS

**用途**: 医生当前科室


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zjdm | ut_ksdm | - |

---

## SF_YS_BLZMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zmbxh | ut_xh9 | 模板序号 |
| zmbmc | ut_mc32 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 输入人 |
| 🔗 zddm | ut_zddm | 所属的诊断序号，为""则不属于任何诊断 |
| memo | ut_memo | 注释 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## SF_YS_BLMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| mbmc | ut_mc32 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| notes | text | 模板内容 |
| lb | ut_bz | 类别 0:主述 1:现病史 2:体格检查 3:处理意见 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 输入人 |
| zmbxh | ut_xh9 | 总模板序号，为0则不属于任何总模板 |
| memo | ut_memo | 注释 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## SF_YS_BLMBZDK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 挂号序号 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| zdlx | ut_bz | 诊断类型(0：主要诊断，1：第一辅诊，2：第二辅诊。。。) |
| zdsx | ut_dm4 | 诊断属性 |
| zmbxh | ut_xh9 | 所属的总模板序号 |
| memo | ut_mc64 | 备注 |
| cfzbz | ut_bz | 初复诊标志(0 |
| zdlb | ut_bz | 诊断类别0诊断1中医诊断 |

---

## SF_YS_MZBLZDSX

**用途**: 门诊病历诊断属性


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 注释 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## SF_YS_ZT

**用途**: 门诊嘱托


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ztxh | ut_xh9 | 代码 |
| ztmc | ut_mc64 | 名称 |
| 🔗 ysdm | ut_czyh | - |
| 🔑 ksdm | ut_ksdm | - |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 注释 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## SF_YS_PWJJ

**用途**: 配伍禁忌


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lc_idm1 | ut_xh9 | 临床idm 1 |
| lc_idm2 | ut_xh9 | 临床idm 2 |
| jjyy | varchar(256) | 禁忌原因 |

---

## SF_YS_CLSZ

**用途**: 超量设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 gg_idm | ut_xh9 | 规格idm |
| slsx | ut_sl10 | 数量上限 |
| tssx | smallint | 天数上限 |
| jlsx | ut_sl10 | 剂量上限 |
| pcsx | ut_dm2 | 频次上限 |

---

## SF_YS_REPORT_ACCEPTITEMS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 流水号 |
| applyno | int | 检验申请号 |
| hisapplyno | ut_xh12 | 医嘱申请号(处方大序号) |
| hisitemcode | varchar | 医嘱项目代号 |
| hisitemname | varchar | 医嘱项目名称 |
| replb | ut_dm4 | 报告单类别编码(1生化,2临检,CT) |
| replbmc | ut_mc64 | 报告单类别名称(生化，临检，CT) |
| create | index | - |
| create | index | - |

---

## SF_BRFZTJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 统计期 |
| fzbl | numeric(5 | 复诊统计 |
| ⚠️ jlzt | ut_bz | 记录状态(0:有效1：作废) |

---

## SF_YBBFTFJKK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sjh | ut_sjh | 原收据号 |
| newsjh | ut_sjh | 新收据号 |
| qtbz | smallint | 全退标志0=部分，1=全退 |
| zxlsh_tf | ut_lsh | 退费返回的中心流水号 |
| zhbz | ut_zhbz | 账户标志 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zxlsh | ut_lsh | 中心流水号 |
| jslsh | ut_lsh | 计算流水号 |
| xmlb | ut_dm2 | 大病项目 |
| 📅 jsrq | ut_rq16 | 结算日期 |
| jsrq_tf | ut_rq16 | 结算日期(退费) |
| ⚠️ jlzt | ut_bz | 0:预算，1:结算 |

---

## SF_YS_GRBJH

**用途**: 门诊社区个人保健库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 病人ID |
| grbjh | varchar(50) | 个人保健号 |

---

## sys1_AutoInc

**用途**: 门诊社区系统参数表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| curValue | int | 字段值 |
| bz | varchar(100) | 备注 |

---

## KW_ActionList

**用途**: 门诊社区操作动作表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ActionID | ut_xh12 | - |
| TableName | varchar | 表名 |
| KeyNames | varchar | 主键名，逗号分隔 |
| KeyValues | varchar | 主键值，逗号分隔 |
| TransactionID | int | 由存储过程sp_Action_GetTransactionID生成 |
| ActionType | char | 操作类型 1 insert, 2 update, 3 delete |
| Receiver | varchar | 发送模式 0 外网, 1 内网 |
| Priority | int | 优先级 |
| GenerateDate | datetime | 生成时间 |
| PC | varchar | PC域 |
| HC | varchar | HC域 |
| SC | varchar | SC域 |
| SS | varchar | SS域 |

---

## ZZ_Zzjlk

**用途**: 门诊社区转诊记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Lsh | varchar | 流水号 |
| Grbjh | varchar | 个人保健号 |
| Jws | text | 既往史 |
| Zs | varchar | 主诉 |
| Jc | text | 检查 |
| Zd | text | 诊断 |
| Zl | text | 治疗 |
| Jzyy | varchar | 就诊医院名称 |
| Jzsj | varchar | 就诊时间 |
| Fqyy | varchar | 发起机构名称 |
| Yyjb | varchar | 医院级别 |
| Sfbz | int | 收发标志 |
| Jsyy | varchar | 接收医院代码 |
| 📅 Zzrq | datetime | 转诊日期 |
| 📅 Hdrq | datetime | 回单日期 |
| Zzys | varchar | 转诊医生 |
| 📅 Yxrq | datetime | 有效日期 |
| Zzpc | varchar | 转诊批次 |
| Jwslsh | varchar | 既往史流水号 |
| Xzbz | char | 选中标志 |
| Zdys | varchar | 诊断医生 |
| Zdks | varchar | 诊断科室 |
| Zfy | money | 就诊总费用 |
| Ypfy | money | 其中药品费用 |
| Ybfy | money | 其中医保费用 |

---

## DE_ActionList

**用途**: 门诊社区操作动作表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ActionID | ut_xh12 | 流水号 |
| TableName | varchar | 表名 |
| KeyValues | varchar | 字段值 |
| TransactionID | int | TransactionID |
| ActionType | char | 操作类型 |
| Receiver | varchar | 发送方式 |
| Priority | int | 优先级 |
| Source | char | 来源 |
| GenerateDate | datetime | 生成日期 |
| DoDate | datetime | 处理日期 |
| Status | char | 状态 |
| Remark | varchar | 备注 |
| MsgID | int | 消息号域 |
| PC | varchar | PC域 |
| SC | varchar | SC域 |
| SS | varchar | SS域 |
| HC | varchar | HC域 |

---

## DE_InMsgBox

**用途**: 门诊社区收件箱表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| MsgID | ut_xh12 | 流水号 |
| ReceiveTime | datetime | 接收时间 |
| DoTime | datetime | 操作时间 |
| Sender | varchar | 发送者 |
| Status | char | 状态 |
| Remark | varchar | 标志 |
| Content | text | 内容 |

---

## DE_OutMsgBox

**用途**: 门诊社区发件箱表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| MsgID | ut_xh12 | 流水号 |
| Receiver | varchar | 接收者 |
| GenerateTime | datetime | 生成时间 |
| SendTime | datetime | 发送日期 |
| Status | char | 状态 |
| Remark | varchar | 标志 |
| Content | text | 内容 |
| Priority | int | 优先级 |

---

## sys1_register

**用途**: 门诊社区注册表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | tinyint | 编号 |
| name | varchar | 名称 |
| value | varchar | 值 |
| bz | varchar | 备注 |

---

## DE_User

**用途**: 门诊社区用户表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| UserId | ut_xh12 | 用户编号 |
| UserName | char | 用户名 |
| LoginName | char | 登录名 |
| PassWord | char | 密码 |
| UserType | char | 用户类别 |
| Status | char | 状态 |

---

## SYS2_GXSQ

**用途**: 门诊社区管辖社区表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jgbm | varchar | 机构编码 |
| sqbm | varchar | 社区编码 |
| sqzt | char | 社区状态 |

---

## ZZ_Jbxxb

**用途**: 门诊社区基本信息表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Grbjh | varchar | 个人保健号 |
| Zdbm | varchar | 诊断编码 |
| Xm | varchar | 姓名 |
| Xb | varchar | 性别 |
| 📅 Csrq | varchar | 出生日期 |
| Jtdz | varchar | 家庭地址 |
| Zdlx | char | 站点类型 |
| Fslx | char | 发送类型 |

---

## YY_JZBRK

**用途**: 记账病人库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 姓名 add |
| cardno | ut_cardno | 卡号 add  sf_brxxk.cardno要改吗？ |
| cardtype | ut_dm2 | 卡类型 1磁卡，2保障卡，3IC卡，4银行卡 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |
| passwd | ut_mc32 | 密码 |
| yjlj | ut_money | 押金累计 |
| yjye | ut_money | 押金余额 |
| wb | ut_py | 五笔  	add |
| py | ut_py | 拼音 	add |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| djje | ut_money | 冻结金额 |
| 🔗 kdm | ut_dm2 | 卡代码(YY_CARDFLK代码) |
| yxq | ut_rq8 | 有效期 |
| yhxq | ut_rq8 | 优惠有效期 |
| bjje | ut_je14 | 报警金额0表示不控制 |
| 📅 bjrq | ut_rq8 | 报警日期 |
| fpbz | ut_bz | 发票标志0打印收据，1打印发票 |
| tjcs | integer | 体检次数 |
| gsbz | integer | 挂失标志0正常1挂失 |
| 📅 gsrq | ut_rq8 | 挂失日期 |
| zcbz | integer | 主从标志0主卡1从卡 |
| zkxh | ut_xh12 | 主卡序号 |
| 📅 sctjrq | ut_rq8 | 上次体检日期 |
| 🔗 yybdm | ut_ybdm | 原医保代码 |
| dwmc | ut_mc64 | 单位名称 |
| 📅 xkrq | ut_rq8 | 续卡日期 |

### 索引

`idx_patid`(patid)

---

## YY_JZBRKLOG

**用途**: 记账病人库操作日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| serialno | ut_xh12 | 流水号 |

### 索引

`idx_patid`(patid), `idx_sserialno`(sserialno), `idx_optime`(optime)

---

## YY_JZBRYJK

**用途**: 记账病人预交金信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fpjxh | ut_xh12 | 收据卷序号 |
| fph | int | 收据号(发票号) |
| jzxh | ut_xh12 | 首页序号 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| jje | ut_money | 借金额 |
| dje | ut_money | 贷金额 |
| yje | ut_money | 余额 |
| zffs | ut_dm2 | 支付方式 |
| khyh | ut_mc32 | 开户银行 |
| zph | ut_mc32 | 支票号 |
| czlb | ut_bz | 操作类别(	0：预交金收	1：预交金红冲  2：预交金退款 3：扣卡 4：扣卡取消) |
| hcxh | ut_xh12 | 红冲序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1被红冲) |
| dybz | ut_bz | 打印标志	0：未打印,1打印 |
| memo | ut_memo | 备注 |
| sjh | ut_sjh | - |
| hcsjh | ut_sjh | - |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| dybz | ut_bz | 打印标志，0未打印，1已打印 |

### 索引

`idx_jzxh`(jzxh)

---

## YY_CARDXXK

**用途**: 代币卡病人信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| kxh | ut_xh12 | 卡序号 |
| name | ut_name | 登记者姓名 |
| wb | ut_py | 五笔 |
| py | ut_py | 拼音 |
| cardno | ut_cardno | 卡号 |
| 🔗 kdm | ut_dm2 | 卡代码 |
| cardtype | ut_dm2 | 卡类型 1磁卡， 3IC卡 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |
| yxq | ut_rq8 | 有效期 |
| yhxq | ut_rq8 | 优惠有效期 |
| passwd | ut_mc32 | 密码 |
| yjlj | ut_money | 押金累计 |
| yjye | ut_money | 当前帐户余额 |
| 📅 zjrq | ut_rq8 | 最近使用日期 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1停用,2 作废 |

### 索引

`idx_cardno`(kdm,cardno)

---

## YY_CARDYJK

**用途**: 代币卡病人预交库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fpjxh | ut_xh12 | 收据卷序号 |
| fph | int | 收据号(发票号) |
| kxh | ut_xh12 | 卡序号 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| jje | ut_money | 借金额 |
| dje | ut_money | 贷金额 |
| yje | ut_money | 余额 |
| zffs | ut_dm2 | 支付方式 |
| khyh | ut_mc32 | 开户银行 |
| zph | ut_mc32 | 支票号 |
| czlb | ut_bz | 操作类别(	0：预交金收 1：预交金红冲  2：预交金退款) |
| hcxh | ut_xh12 | 红冲序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1被红冲) |
| memo | ut_memo | 备注 |

---

## YY_CARDJEK

**用途**: 代币卡病人交易金额库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| kxh | ut_xh12 | 卡序号 |
| jssjh | ut_sjh | 收费结算收据号 |
| yjjxh | ut_sjh | 预交金序号 |
| 🔗 kdm | ut_dm2 | 卡代码 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| zje | ut_money | 总金额 |
| zhye | ut_money | 帐户余额 |
| yhje | ut_money | 优惠金额 |
| yhje_zje | ut_money | 优惠金额(总金额) |
| yhje_mx | ut_money | 优惠明细金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1被红冲) |
| xtbz | ut_bz | 系统标志 0-门诊 1-住院 |
| memo | ut_memo | 备注 |

---

## SF_YS_KSXZYP

**用途**: 科室限制药品


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 idm | ut_xh9 | 药品cd_idm(项目=0) |
| 🔗 ypdm | ut_xmdm | 药品代码或项目代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |
| if | not | - |

---

## SF_YS_YPFZ

**用途**: 科室限制药品


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Fzh | int | 分组号 |
| 🔗 Idm | ut_xh9 | 药品产地idm |
| 🔗 Ypdm | ut_xmdm | 药品代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |

---

## SF_YS_YPFZDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Fzh | ut_xh9 | 分组号 |
| Fzmc | ut_mc32 | 分组名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| Fzms | ut_mc64 | 分组描述 |

---

## SF_YS_FLGHDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Fzh | int | 分组号 |
| ghlb | ut_bz | 挂号类别 |

---

## SF_YS_FLBRDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Fzh | int | 分组号 |
| 🔗 ybdm | int | 病人费别 |

---

## SF_YS_FLYSDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| Fzh | int | 分组号 |
| zc_id | ut_dm2 | 职称编码 |

---

## SF_YS_YBGH


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 对应的医保类型 |
| zlf | ut_bz | 诊疗费 0要交 1不交 |
| ghf | ut_bz | 挂号费 0要交 1不交 |
| if | not | - |

---

## SF_YS_ZDFADY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| 🔗 zlfadm | ut_xh12 | 诊疗方案代码 |
| memo | ut_memo | - |
| if | not | - |

---

## SF_HBJZZDK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 合并结帐序号 |
| czyh | ut_czyh | 结账操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| ghjzxh | ut_xh12 | 挂号结帐单据号 |
| sfjzxh | ut_xh12 | 收费结帐单据号 |
| kssjh | ut_sjh | 开始收据号 |
| jssjh | ut_sjh | 结束收据号 |
| czs | int | 操作数 |
| xjje | ut_money | 现金金额 |
| zpje | ut_money | 支票金额 |
| jzje | ut_money | 记账金额 |
| qkje | ut_money | 欠款金额 |
| tfs | int | 退方数 |
| grjzsj | ut_rq16 | 结帐日期 |
| jzbz | ut_bz | 结帐标志(0:未结帐，1:个人结帐) |
| memo | ut_memo | 备注 |
| bdyhkje | ut_money | 绑定银行卡支付金额 |
| jmje | ut_money | 减免金额 |
| ksfph | int | 开始发票号 |
| jsfph | int | 结束发票号 |

### 索引

`IDX_SF_HBJZZDK_xh`(xh)

---

## GH_ZMDMK

**用途**: 诊名代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 诊名编码 |
| name | ut_mc32 | 诊名名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ks_id | ut_ksdm | 所属科室代码 |
| ks_mc | ut_mc32 | 所属科室名称 |
| zj_id | ut_ksdm | 所属诊间代码 |
| zj_mc | ut_mc32 | 所属诊间名称 |
| memo | ut_memo | 备注 |
| lc | varchar(20) | 楼层 |
| create | index | - |
| create | index | - |

---

## SF_YJJGK

**用途**: 医技结果库（用于和医技部门的接口）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| cflb | ut_bz | 处方类别 0 门诊处方库,3体检系统 |
| 🔗 xmlbdm | varchar(20) | 项目类别代码 |
| xmlbmc | varchar(20) | 项目类别,生化 免疫 临检 |
| 🔗 xmdm | varchar(20) | 医技项目代码 |
| xmmc | varchar(40) | 医技项目名称 |
| xmjg | varchar(20) | 项目结果 |
| xmdw | varchar(8) | 项目单位 |
| jglx | ut_bz | 结果类型, 0字符,1数值 |
| gdbz | tinyint | 高低标志,0正常,1偏低,2偏高 |
| jgckz | varchar(100) | 参考值 |
| 🔗 ysdm | ut_czyh | 检验医生代码 |
| jysj | ut_rq16 | 检验时间 |
| dyxh | varchar(5) | 打印序号 |
| 🔑 patid | ut_xh12 | patid |
| applyno | varchar(20) | 报告号 |
| xjbz | varchar(2) | 细菌项目标志 |
| xjmc | varchar(64) | 细菌名称 |
| kssmc | varchar(64) | 抗生素名称 |
| gmjg | varchar(255) | 药敏结果(是否过敏) |
| jgxh | varchar(10) | 结果序号 |
| crbz | ut_bz | 传染病报告 0非传染病 1 传染病报告 |
| create | clustered | - |
| create | index | - |
| create | index | - |

---

## SF_JCJGK

**用途**: 检查结果库（用于和医技检查部门的接口）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人内码 (=SF_BRXXK.patid) |
| cflb | ut_bz | 处方类别 0 门诊处方库,3体检系统 |
| bgdh | ut_xh12 | 报告单号 |
| bglx | varchar(20) | 报告类型	(=SF_YS_REPORT_CLASS.id) |
| bglxmc | ut_mc64 | 报告类型名称 |
| 🔗 xmdm | varchar(20) | 医技项目代码 |
| xmmc | varchar(40) | 医技项目名称 |
| xmjg | varchar(7000) | 项目结果 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 写报告医生代码 |
| wcsj | ut_rq16 | 完成时间 |
| xtbz | ut_bz | 系统标志(0：门诊 1：住院 3：体检系统) |
| crbz | ut_bz | 传染病报告 0非传染病 1 传染病报告 |
| create | clustered | - |
| create | index | - |

---

## SF_BRJSFPK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sjh | ut_sjh | 收据号 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| czyh | ut_czyh | 操作员 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| zje | ut_money | 总金额 |
| yhje | ut_money | 优惠金额 |
| zfje | ut_money | 自负金额 |
| zpje | ut_money | 支票金额 |
| xjje | ut_money | 现金金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常，1：退费，2：红冲) |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## SF_BRJSFPMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fpxh | ut_xh12 | 病人发票序号 |
| 🔗 fpxmdm | ut_kmdm | 发票项目代码 |
| fpxmmc | ut_mc16 | 发票项目名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## GH_YYZJK

**用途**: 预约专家库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 id | ut_czyh | 医生代码 |
| name | ut_name | 医生姓名 |
| 📅 yyrq | ut_rq8 | 预约日期 |
| 🔗 ghfdm | ut_xmdm | 挂号费代码 |
| ghfmc | ut_mc32 | 挂号费名称 |
| 🔗 zlfdm | ut_xmdm | 诊疗费代码 |
| zlfmc | ut_mc32 | 诊疗费名称 |
| xhs | int | 限号数 |
| xhssy | int | 使用数 |
| zfs | int | 作废数 |
| xhlb | ut_bz | 限号类别（0：全天 1：上午 2：下午） |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效 1：作废） |
| memo | ut_memo | 备注 |
| gfbz | ut_bz | - |
| sjd | ut_mc32 | 时间段 |
| 🔑 ksdm | ut_name | 排班科室代码 |
| ksmc | ut_name | 排班科室名称 |
| create | index | - |
| create | index | - |

---

## YY_JBXXSZ

**用途**: 病人基本信息设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| kjmc | ut_mc32 | 控件名称 |
| kjsm | ut_mc32 | 控件说明 |
| nextkj | ut_mc32 | 对应控件的下一个 |
| lrbz | char(2) | 必须录入标志 0：不是必须录入，1：必须录入 |
| tgbz | char(2) | 跳过标志 0：不跳，1：跳 |
| yxbz | char(2) | 有效标志（是否允许录入） 	0：无效，1：有效 |
| xtbz | ut_bz | 系统标志 0：门诊 1：住院 |
| kjmrz | varchar(50) | 控件默认值 |
| memo | ut_memo | - |

### 索引

`idx_yy_jbxxszkjmc`(kjmc)

---

## YY_JBXXKJDY

**用途**: 病人基本信息控件对应


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| xtbz | varchar(10) | 系统分类，按模块分 例如1:挂号 2：收费....... |
| kjmc | ut_mc32 | 控件名称 |
| kjsm | ut_mc32 | 控件说明 |
| prevkj | ut_mc32 | 对应控件的前一个 |
| nextkj | ut_mc32 | 对应控件的下一个 |
| sjly | varchar(1000) | 数据来源 |
| kjlb | varchar(200) | 控件类别 |

### 索引

`idx_yy_jbxxkjdykjmc`(kjmc)

---

## SF_YPYFK

**用途**: (门诊)药品用法


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 用法代码 |
| name | ut_mc16 | 用法名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zbz | ut_bz | 组标志(0：普通，1：只用于成组医嘱) |
| lb | ut_bz | 用法类别(0普通，1口服，2输液, 3针剂) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## SF_YPYFXMK

**用途**: 用法项目库(选择一种用法时联动的项目和sf_ypyfk联动)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yfdm | ut_dm2 | 用法代码SF_YPYFK.id |
| 🔗 idm | ut_xh9 | 药品idm(对于sfxxmk,idm=0) |
| 🔗 xmdm | ut_xmdm | 对应sfxxmk.id |
| xmsl | smallint | 缺省的数量 |
| memo | ut_memo | 备注 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| zxks | ut_ksdm | 项目执行科室 |

---

## SF_YFLSHK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yfdm | ut_ksdm | - |
| 📅 rq | ut_rq8 | - |
| 🔑 xh | integer | - |

---

## SF_YS_MZZQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 诊区代码 |
| name | ut_mc32 | 诊区名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态0使用，1停用 |
| txbz | ut_bz | - |
| fzzt | ut_bz | 分诊状态(0自动分诊1手工分诊) |
| fzsx | ut_sl10 | 诊间分诊上限（按到诊序号分诊模式时有效） |
| create | index | - |
| create | index | - |

---

## SF_YS_ZQKSDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zqdm | ut_ksdm | 诊区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| fzms | ut_bz | 诊间分诊模式(0按挂号号序分诊1按到诊号序分诊) |

---

## SF_GYFPK

**用途**: 公用收费发票库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 领用人员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| fpxz | int | 发票号码 |
| xtlb | ut_bz | 系统类别 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## SF_YS_YPXMXZK

**用途**: 门诊药品&收费项目限制库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| pzlx | ut_dm2 | 凭证类型(-1全部,其它YY_PZLXK.id) |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| mrjl | ut_sl10 | 默认剂量 |
| dwlb | ut_bz | 单位标志(0剂量单位，2门诊单位) |
| bjjl | ut_sl10 | 报警剂量 |
| kzjl | ut_sl10 | 控制剂量 |
| mrts | ut_sl10 | 默认天数 |
| bjts | ut_sl10 | 报警天数 |
| kzts | ut_sl10 | 控制天数 |
| mrypsl | ut_sl10 | 默认累计用量 |
| bjypsl | ut_sl10 | 报警累计用量 |
| kzypsl | ut_sl10 | 控制累计用量 |
| mrjl1 | ut_sl10 | 默认剂量(急诊) |
| bjjl1 | ut_sl10 | 报警剂量(急诊) |
| kzjl1 | ut_sl10 | 控制剂量(急诊) |
| mrts1 | ut_sl10 | 默认天数(急诊) |
| bjts1 | ut_sl10 | 报警天数(急诊) |
| kzts1 | ut_sl10 | 控制天数(急诊) |
| mrypsl1 | ut_sl10 | 默认累计用量(急诊) |
| bjypsl1 | ut_sl10 | 报警累计用量(急诊) |
| kzypsl1 | ut_sl10 | 控制累计用量(急诊) |
| memo | ut_memo | 备注 |
| 🔗 ybdm | ut_ybdm | - |
| mryppc | ut_dm2 | 默认频次 |
| bjyppc | ut_dm2 | 报警频次 |
| kzyppc | ut_dm2 | 控制频次 |
| mrdcghsl | ut_sl10 | 默认单次挂号数量 |
| bjdcghsl | ut_sl10 | 报警单次挂号数量 |
| kzdcghsl | ut_sl10 | 控制单次挂号数量 |
| mryppc1 | ut_dm2 | 默认频次（急诊） |
| bjyppc1 | ut_dm2 | 报警频次（急诊） |
| kzyppc1 | ut_dm2 | 控制频次（急诊） |
| mrdcghsl1 | ut_sl10 | 默认单次挂号数量（急诊） |
| bjdcghsl1 | ut_sl10 | 报警单次挂号数量（急诊） |
| kzdcghsl1 | ut_sl10 | 控制单次挂号数量（急诊） |
| create | clustered | - |

---

## SF_MZSQD

**用途**: 门诊申请单库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 申请单序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| ghxh | ut_xh12 | 挂号序号（lb=3时，=体检人员序号TJ_TJRYK.xh） |
| mbxh | ut_xh9 | 模板序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| sqks | ut_ksdm | 申请科室 |
| zxks | ut_ksdm | 执行科室 |
| qrbz | ut_bz | 确认标志0:未确认1:已确认 |
| jszt | ut_bz | 0:未结算1:已结算 |
| lb | ut_bz | 类别 0门诊 3体检(和医技接口保持一致) |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| ghlb | ut_bz | 挂号类别(门诊有效) |
| mjzsm | ut_name | 门急诊说明 |
| hjcfbz | ut_bz | 划价处方标志(0划价库0处方库) |
| yjlb | ut_xmdm | 医技类别 |
| jzbz | ut_bz | 急诊标志 |
| zfczyh | ut_czyh | 作废操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| dybz | ut_bz | 打印标记 |
| fbbz | ut_bz | 发布标志 |
| sqdurl | ut_mc64 | - |
| pjxx | varchar(128) | 评价信息 |
| pjsj | ut_rq16 | 评价时间 |
| pjczy | ut_czyh | 评价操作员 |
| pjks | ut_ksdm | 评价科室代码 |
| kybz | ut_bz | 申请单科研标志（普通科研类申请单） |
| isschtml | ut_bz | html文件生成标志,0未检测，1检测过已经生成，2检测过并重新生成. |
| create | clustered | - |

---

## SF_NMZSQD

**用途**: 门诊申请单年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 申请单序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| ghxh | ut_xh12 | 挂号序号（lb=3时，=体检人员序号TJ_TJRYK.xh） |
| mbxh | ut_xh9 | 模板序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| sqks | ut_ksdm | 申请科室 |
| zxks | ut_ksdm | 执行科室 |
| qrbz | ut_bz | 确认标志0:未确认1:已确认 |
| jszt | ut_bz | 0:未结算1:已结算 |
| lb | ut_bz | 类别 0门诊 3体检(和医技接口保持一致) |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| ghlb | ut_bz | 挂号类别(门诊有效) |
| mjzsm | ut_name | 门急诊说明 |
| hjcfbz | ut_bz | 划价处方标志(0划价库0处方库) |
| yjlb | ut_xmdm | 医技类别 |
| jzbz | ut_bz | 急诊标志 |
| zfczyh | ut_czyh | 作废操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| dybz | ut_bz | 打印标记 |
| fbbz | ut_bz | 发布标志 |
| sqdurl | ut_mc64 | - |
| pjxx | varchar(128) | 评价信息 |
| pjsj | ut_rq16 | 评价时间 |
| pjczy | ut_czyh | 评价操作员 |
| pjks | ut_ksdm | 评价科室代码 |
| kybz | ut_bz | 申请单科研标志（普通科研类申请单） |
| isschtml | ut_bz | html文件生成标志,0未检测，1检测过已经生成，2检测过并重新生成. |
| create | clustered | - |

---

## SF_MZSQDMXK

**用途**: 门诊申请单明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sqdxh | ut_xh12 | 申请单序号(SF_MZSQD.xh) |
| zyxh | ut_xh9 | 值域序号(=YJ_SQDZYK.xh) |
| caption | ut_mc32 | 打印时显示名称 |
| 🔗 valuedm | varchar(200) | 值域内容代码  当zlx=3，4 时有效 |
| value | varchar(1000) | 值域内容 |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选,5文本,6模版文本 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |
| lrczyh | ut_czyh | 录入人员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kybz | ut_bz | 申请单明细科研标志（普通用于科研） |

### 索引

`idx_sqdxh`(sqdxh)

---

## SF_NMZSQDMXK

**用途**: 门诊年申请单明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sqdxh | ut_xh12 | 申请单序号（SF_NMZSQD.xh） |
| zyxh | ut_xh9 | 值域序号(=YJ_SQDZYK.xh) |
| caption | ut_mc32 | 打印时显示名称 |
| 🔗 valuedm | varchar(200) | 值域内容代码  当zlx=3，4 时有效 |
| value | varchar(1000) | 值域内容 |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选,5文本 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |
| lrczyh | ut_czyh | 录入人员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kybz | ut_bz | 申请单明细科研标志（普通用于科研） |

### 索引

`idx_sqdxh`(sqdxh)

---

## GH_ZHBRCZJL

**用途**: 账户病人冲值纪录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 🔗 ybdm | ut_ybdm | 病人类型 |
| zhfsje | ut_money | 账户发生金额 |
| zhye | ut_money | 账户余额 |
| czyh | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| memo | ut_memo | 备注 |

---

## YY_JQDPDMK

**用途**: (机器大屏代码库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc16 | - |
| lb | ut_bz | 类别：0发药,1预检,2收费,3医技 |
| 🔗 ssdpdm | ut_dm2 | - |
| dylb | ut_bz | 对应类别：0对应科室1对应诊间2对应发药窗口; |
| fzpfybz | ut_bz | 分诊配发药标志：在[类别]为0时：0表示不需要配药,1表示需要配药，在[类别]为1时；0表示不分诊1表示分诊;在类别为2或3时，无实际意义。 |
| memo | ut_memo | - |

---

## YY_JQQYDYK

**用途**: (机器大屏对应库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 dydm | ut_ksdm | - |
| lb | ut_bz | - |
| create | index | - |

---

## SF_YS_REPORT_CONFIG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | numeric(9 | 序号（自增） |
| name | varchar(50) | 连接名称 |
| connectstring | varchar(255) | 连接字符串 |

---

## SF_HJGFK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | primary key |
| cfxhs | varchar(400) | -5,6,7,8 |
| cfbh | int | 处方编号 |
| bzdw | int | 包装单位 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | - |
| hzxm | ut_name | - |
| cfts | ut_sl10 | - |
| yf | ut_je14 | - |
| flf | ut_je14 | - |
| jgf | ut_je14 | - |
| hjf | ut_je14 | - |
| gtf | ut_je14 | - |
| 🔗 ysdm | varchar(24) | - |
| state | ut_bz | - |

---

## SF_YS_MZFZSJSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | - |
| begintime | ut_mc16 | 开始时间 |
| endtime | ut_mc16 | 结束时间 |

---

## SF_JZDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| ghxh | ut_xh12 | 挂号号序 |
| 🔑 patid | ut_xh12 | 病人标识 |
| cardno | ut_cardno | 病人卡号 |
| blh | ut_blh | 病历号 |
| sex | ut_sex | 性别 |
| birth | ut_rq8 | 出生年月 |
| 🔗 ybdm | ut_ybdm | 费别 |
| lxdz | ut_mc64 | 联系地址 |
| dwbm | ut_ybdwdm | 单位代码 |
| dwmc | ut_mc64 | 单位名称 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| jzys | ut_czyh | 接诊医生 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| qxcode | ut_dm4 | 去向代码（0-入院,1-入观,2-ICU,3-转院,4-回家,5-死亡） |
| qxname | ut_mc16 | 去向名称 |
| 🔗 bqdm | ut_ksdm | 入院病区代码 |
| zyyy | ut_mc64 | 转院医院名称 |
| swsj | ut_rq16 | 死亡时间 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |

### 索引

`idx_patid`(patid)

---

## SF_ZGDJK

**用途**: 暂观病人登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 登记序号 |
| ghxh | ut_xh12 | 挂号号序 |
| 🔑 patid | ut_xh12 | 病人标识 |
| cardno | ut_cardno | 病人卡号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| jzys | ut_czyh | 接诊医生 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |
| ⚠️ jlzt | ut_bz | 暂观标志（0-入观,1-出观,2-作废） |

### 索引

`idx_patid`(patid)

---

## SF_YS_ZDDYWH


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zdid | ut_zddm | 诊断id |
| zdbz | text | 诊断标准 |
| zlff | text | 治疗方法 |

---

## SF_FPMXDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号（记录id) |
| jssjh | ut_sjh | 结算收据号 |
| zh | smallint | 组号 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| zje | ut_money | 总金额 |
| zfje | ut_money | 自费金额 |
| flzfje | ut_money | 分类自负金额 |
| yhje | ut_money | 优惠金额 |
| zfyje | ut_money | 自费药金额 |
| bcdbz | ut_bz | 不重打标志（与原记录的未退费标志对应） |
| wtpbz | ut_bz | 未退票标志（相应的明细没有退药，没有回收发票） |
| jcsfcfxhs | varchar(200) | - |

### 索引

`cdx_jssjh`(jssjh), `idx_fp`(fph,fpjxh)

---

## SF_NFPMXDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号（记录id) |
| jssjh | ut_sjh | 结算收据号 |
| zh | smallint | 组号 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| zje | ut_money | 总金额 |
| zfje | ut_money | 自费金额 |
| flzfje | ut_money | 分类自负金额 |
| yhje | ut_money | 优惠金额 |
| zfyje | ut_money | 自费药金额 |
| bcdbz | ut_bz | 不重打标志（与原记录的未退费标志对应） |
| wtpbz | ut_bz | 未退票标志（相应的明细没有退药，没有回收发票） |
| jcsfcfxhs | varchar(200) | - |

### 索引

`cdx_jssjh`(jssjh), `idx_fp`(fph,fpjxh)

---

## YY_GRIDTYXS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dllname | ut_mc32 | dll名称 |
| sjlb | ut_bz | 数据类别，同一个dll中的第几个表格显示 |
| newcaption | ut_mc16 | 标题 |
| fieldlen | ut_bz | 长度 |
| isxgbz | ut_bz | 是否修改 |
| tabstop | ut_bz | TabStop 0 有 1 无 |
| ordxh | ut_bz | 顺序 |
| istab | ut_bz | 是否TabStop |
| ishide | ut_bz | 是否隐藏 |

---

## SF_JCHJCFK

**用途**: 家床划价处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 sfksdm | ut_ksdm | 收费科室代码 |
| qrczyh | ut_czyh | 确认操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| cfts | smallint | 处方贴数 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| cflx | ut_bz | 处方类型 |
| sycfbz | ut_bz | 0:普通处方，1:输液处方 |
| tscfbz | ut_bz | 0:普通处方，1：尿毒症处方 |
| ghxh | ut_xh12 | 挂号序号(GH_JZBRDJK.xh) |
| shbz1 | ut_bz | 审方标志(老师)      0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shbz2 | ut_bz | 审方标志(门诊办公室) 0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shbz3 | ut_bz | 审方标志(审方处)     0不需要审方，1未审方，2审方通过, 3 审方不通过 |
| shczyh1 | ut_czyh | 审方人(老师) |
| shczyh2 | ut_czyh | 审方人(门诊办公室) |
| shczyh3 | ut_czyh | 审方人(审方处) |
| memo | ut_memo | 备注 |
| ybbz | ut_bz | 医保标志0未交易，1已交易 |
| ybshbz | ut_bz | 医保审核标志 0未审核，1已审核 |
| zfcfbz | ut_bz | 自费处方标志0：否，1：是 |
| djbz | ut_bz | 冻结标志0：否，1：是 |
| djje | ut_money | 冻结金额 |
| jzbz | ut_bz | 记帐标志，标识该处方是否修改过记账病人库的押金余额，0：否 1：是 |
| tjtdxh | ut_xh12 | 体检团队序号(=TJ_TJTDK.xh)，用于体检系统 |
| shbz4 | ut_bz | 审方标志(药房)0:不需要审方，1:未审方，2:审方通过, 3:审方不通过 |
| shbz4memo | ut_memo | 不通过说明(药房) |
| zjbz | ut_bz | 增加标志0:普通1:医技增加 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| qxczyh | ut_czyh | 取消操作员 |
| 📅 qxrq | ut_rq16 | 取消日期 |
| qxjlzt | ut_bz | 取消记录状态 |
| jsdjfbz | ut_bz | 加收代煎费标志 |
| sqdxh | ut_xh12 | 申请单序号 |
| shbz5 | ut_bz | 审方标志(皮试)0:不需要审方，1:未审方，2:审方通过, 3:审方不通过 |
| shczyh5 | ut_czyh | 审方人(皮试) |
| ekbz | ut_bz | 儿科标志 |
| tz | varchar(16) | 儿科体重 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1毒2麻3精神) |
| lyrsfz | ut_sfzh | 毒麻\精神领药人身份证 |
| lyrdh | ut_mc32 | 毒麻\精神领药人电话 |
| eknlsm | ut_mc32 | 儿科年龄说明 |
| cfh | ut_sjh | 划价处方号 |
| 🔗 ejygksdm | ut_ksdm | 二级药柜科室代码 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| xdfxh | ut_xh12 | 协定方序号 |
| xdfmc | ut_mc32 | - |
| pskssj | varchar(8) | - |
| cfzdmc | ut_mc32 | 处方诊断名称 |
| cfypyf | ut_dm2 | 处方用法 |
| shczyh6 | ut_czyh | 审核人 |
| pdacfxh | ut_xh12 | PDA的处方序号 |

### 索引

`idx_jcpatid`(patid), `idx_jclrrq`(lrrq), `idx_jcghxh`(ghxh), `idx_pdacfxh`(pdacfxh)

---

## SF_JCHJCFMXK

**用途**: 家床划价处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypdw | ut_unit | 药品单位 |
| ypxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| yhdj | ut_money | 优惠单价 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，2门诊单位) |
| ts | smallint | 天数 |
| ypsl | ut_sl10 | 数量 |
| cfts | smallint | 处方贴数 |
| shbz | ut_bz | 审核标志 |
| memo | ut_memo | 备注 |
| zbz | ut_bz | 组标志 1开始 >1 中间 -1 结束 0未分组 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| ypmc | ut_mc64 | 药品名称 |
| ybspbz | ut_bz | 医保审批标志 |
| fzxh | ut_xh12 | 分组序号 |
| psbz | ut_bz | 皮试标志 |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| bglx | varchar(20) | 报告类型 |
| bgdh | ut_xh12 | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| pdacfxh | ut_xh12 | PDA的处方序号 |
| pdamxxh | ut_xh12 | PDA的处方明细序号 |

### 索引

`idx_jccfxh`(cfxh), `idx_pdacfxh`(pdacfxh), `idx_pdamxxh`(pdamxxh)

---

## GH_HYHFGL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| hfkssj | ut_rq16 | 回访时间 |
| hfjssj | ut_rq16 | 回访结束时间（暂时不用） |
| hfhycardno | varchar(32) | 回访会员卡号 |
| hfhyxm | varchar(20) | 回访会员姓名 |
| hfnr | varchar(2000) | 回访内容 |
| 📅 lrrq | ut_rq16 | 回访内容的录入日期 |
| 🔗 hfysdm | varchar(20) | 回访医生代码 |
| hfysxm | varchar(20) | 回访医生姓名 |
| ⚠️ jlzt | ut_bz | 0 有效；1 无效 |

---

## GH_ZDGHJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 🔗 ghksdm | ut_ksdm | 挂号科室代码 |
| 🔗 ghysdm | ut_czyh | 挂号医生代码 |
| 📅 ghrq | ut_rq16 | 挂号日期 |
| ghsjh | ut_sjh | 挂号收据号 |
| ⚠️ jlzt | ut_bz | 记录状态 0:自助挂号未在挂号处收费，1:已在挂号处收费，2:作废记录 |
| ghhx | smallint | 挂号号序 |
| memo | ut_memo | 备注 |
| ghlb | ut_bz | 挂号类别（与GH_GHZDK一致） |

---

## SF_YS_CYLRFS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| sqlcon | varchar(255) | 条件，录入字符串 |
| ⚠️ jlzt | ut_bz | 记录状态(0：使用，1：停用) |
| hcbz | ut_bz | 互斥标志(0：不互斥，1：互斥) |
| memo | ut_memo | 备注 |

---

## GH_JMSHBX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jmrq | ut_rq16 | 事后报销日期 |
| jssjh | ut_sjh | - |
| nhjmje | ut_money | 农村合作医疗减免金额 |
| qtjmje | ut_money | 其它合作医疗减免金额 |
| fph | int | - |
| czyh | ut_czyh | - |
| cardno | ut_cardno | 新卡号 |
| yyid | ut_dm2 | - |
| yyid | ut_dm2 | - |

### 索引

`idx_jmrq`(jmrq)

---

## epi_sf_cfk


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fslsh | ut_lsh | 流水号 |
| fssbm | varchar | 磁卡、条形码卡号 |
| grbjh | varchar | 个人保健好 计免使用 |
| fsjbxx | varchar | 基本信息 |
| fszt | char | 收费状态 |
| 📅 fdrq | datetime | 日期 |
| ffzje | decimal(8 | 总金额 |
| fstklsh | ut_lsh | 退款流水号 |
| fsbz | varchar | 备注 |

---

## epi_sf_cfmx


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fslsh | ut_lsh | 流水号 |
| fnxh | smallint | 序号 |
| fsymbm | varchar | 疫苗编码  计免试用 |
| fsswzpbm | varchar | 生物制品编码  计免试用 |
| ffdj | decimal(18 | 单价 |
| fnsl | tinyint | 数量 |
| fnsysl | tinyint | 剩余数量  计免使用，对于一次交费多针次使用 |
| 🔗 fshisdm | varchar | 状态 |
| fszt | char | - |

---

## GH_ZZBRDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | int | 序号 |
| 🔑 patid | ut_xh12 | - |
| zzdjh | varchar(100) | 转诊单据号 |
| 📅 zzrq | ut_rq16 | 转诊有效开始日期 |
| 🔗 zcyydm | varchar(100) | 转出医院代码 |
| zcyymc | varchar(100) | 转出医院名称 |
| ⚠️ jlzt | ut_bz | 转诊状态 0 未用  1 已经使用 |

---

## GH_ZZBRJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zzdjh | varchar(100) | ZZBRDJK.zzdjh |
| czyh | ut_czyh | 操作员号 |
| 📅 czrq | ut_rq16 | 录入日期 |
| jmghf | ut_money | 减免挂号费 |
| jmzlf | ut_money | 减免诊疗费 |
| fjzfbl | numeric(10 | 附加支付比例=  附加支付数/（附加支付数+附加段现金支付数） |
| jssjh | ut_sjh | SF_BRJSK.sjh |
| jszt | ut_bz | 结算状态 0 未用  1 预结算  2结算完成 |
| ⚠️ jlzt | ut_bz | 记录状态 0 正常 1退费 2红冲 |

---

## SF_JCCCFSK

**用途**: 门诊家床病人撤床方式库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 撤床方式 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## GH_ZZDXX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 转诊单序号 |
| 🔑 patid | ut_xh12 | 患者id |
| zzdh | ut_cardno | 转诊单号 |
| 🔗 zryydm | ut_dm12 | 转入医院代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| lrry | ut_czyh | 录入人员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| zfry | ut_czyh | 作废操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| ⚠️ jlzt | ut_bz | 记录状态 0 正常 1 作废 |
| yyid | ut_dm2 | - |
| yyid | ut_dm2 | - |

---

## SF_FPDJK_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| czry | ut_czyh | 操作人员 |
| czlb | tinyint | 操作类别 0 停用 1 启用 2 提前 |
| tqczqfpjs | int | 提前操作前发票终止号 |
| tqczhfpjs | int | 提前操作后发票终止号 |
| 📅 czrq | ut_rq16 | 操作日期 |

---

## SF_YS_JXYFDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 jxdm | ut_jxdm | 剂型代码 |
| yfjh | varchar(1000) | 该剂型对应下的用法集合 |
| memo | ut_memo | - |

---

## MZ_YS_BLSCJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 唯一标识号 |
| 🔑 patid | ut_xh12 | 病人唯一号 |
| ghxh | ut_xh12 | 挂号序号 |
| blid | ut_xh9 | 表单代码 （例如，首程记录001，住院病例002，等与BQ_YS_BLDMK的id） |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czlb | ut_bz | 最新操作类别 |
| sdbz | ut_bz | 锁定标志（0正常1锁定） |
| sdczy | ut_czyh | 当前锁定操作员 |
| 📅 sdrq | ut_rq16 | 当前锁定日期 |
| ygjs | ut_xh9 | 阅改级数 |
| memo | ut_memo | 备注 |
| sxid | ut_dm4 | 时限代码 |
| sxmc | ut_mc32 | 时限名称 |
| 📅 sxksrq | ut_rq16 | 时限开始日期 |
| kssj | ut_rq16 | 开始录入时间 |
| jssj | ut_rq16 | 结束录入时间 |
| create | unique | - |

---

## GH_NBZG_DWDL

**用途**: (内部职工单位大类)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 0有效1作废 |

---

## GH_NBZG_DW

**用途**: (内部职工单位）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm4 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 dldm | ut_dm2 | 所属大类 |
| 🔗 mrfldm | ut_fldm | 默认费用类别 |
| lxr | ut_name | 联系人 |
| lxdh | ut_mc16 | 联系电话 |
| addr | ut_mc64 | 地址 |
| zip | ut_mc16 | 邮编 |
| ⚠️ jlzt | ut_bz | 0有效1作废 |

---

## GH_NBZG_ZG

**用途**: (内部职工职工信息）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | ID代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 dwdm | ut_dm4 | 所属单位代码 |
| pzh | ut_pzh | 凭证号   是不是一定不能为空??? |
| 🔗 fldm | ut_fldm | 费用类别 |
| birth | ut_rq16 | 出生日期 |
| sex | ut_sex | 性别 |
| sfzh | ut_sfzh | 身份证号  是不是一定不能为空 |
| ztlb | ut_dm2 | 职退类别 |
| dnljyh | ut_je10 | 当年累计优惠 |
| dnbyljyh | ut_je10 | 当年本院累计优惠 |
| ljyhsx | ut_je10 | 累计优惠上限 |
| ⚠️ jlzt | ut_bz | 0有效1作废 |
| 🔑 patid | ut_xh12 | 对应sf_brxxk中的patid |
| lrczyh | ut_czyh | 录入操作员 |

### 索引

`idx_sfzh`(sfzh)

---

## GH_NBZG_ZG_LOG

**用途**: (内部职工变更日志)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | ID代码 |
| 📅 rq | ut_rq16 | 日期 |
| lb | ut_bz | 类别1新增2修改 |
| czyh | ut_czyh | 操作员 |
| name | ut_mc32 | 名称 |
| dwdm1 | ut_dm4 | 所属单位代码 |
| dwdm2 | ut_dm4 | 所属单位代码 |
| pzh1 | ut_pzh | 凭证号 |
| pzh2 | ut_pzh | 凭证号 |
| fldm1 | ut_fldm | 费用类别（旧） |
| fldm2 | ut_fldm | 费用类别（新） |
| birth1 | ut_rq16 | 出生日期（旧） |
| birth2 | ut_rq16 | 出生日期（新） |
| sex1 | ut_sex | 性别（旧） |
| sex2 | ut_sex | 性别（新） |
| sfzh1 | ut_sfzh | 身份证号（旧） |
| sfzh2 | ut_sfzh | 身份证号（新） |
| ztlb1 | ut_dm2 | 职退类别（旧） |
| ztlb2 | ut_dm2 | 职退类别（新） |
| dnljyh1 | ut_je10 | 当年累计优惠（旧） |
| dnljyh2 | ut_je10 | 当年累计优惠（新） |
| dnbyljyh1 | ut_je10 | 当年本院累计优惠（旧） |
| dnbyljyh2 | ut_je10 | 当年本院累计优惠（新） |
| ljyhsx1 | ut_je10 | 累计优惠上限（旧） |
| ljyhsx2 | ut_je10 | 累计优惠上限（新） |

---

## GH_MFGHYY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| ⚠️ jlzt | ut_bz | 记录状态 0 有效  1 作废 |

---

## GH_NBZG_YBDM_ZH


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zgybdm | ut_ybdm | 职工医保 |
| 🔗 ptybdm | ut_ybdm | 普通医保 |

---

## SF_MZBLJYLOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | - |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| action | ut_bz | 病历卡去向 |
| jyrcode | ut_czyh | 借阅人 |
| jyrname | ut_name | 借阅人姓名 |
| czyh | ut_czyh | 操作员号 |
| czsj | ut_rq16 | 操作时间 |
| ghlb | ut_bz | 挂号类别 0:普通挂号1:急诊挂号2:专家挂号3:点名专家4:特殊挂号5:义诊6:外宾挂号 |
| ghxh | ut_xh12 | GHZDK的xh |
| ghhx | smallint | 挂号号序 |
| 🔗 ghysdm | ut_czyh | 挂号医生代码 |
| ghysmc | ut_mc32 | 挂号医生名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ghksdm | ut_ksdm | - |
| ghksmc | ut_mc32 | - |
| 📅 ghrq | ut_rq16 | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## SF_MZBLJY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | - |
| blh | ut_blh | - |
| hzxm | ut_name | - |
| action | ut_bz | 病历卡去向 |
| jyrcode | ut_czyh | 借阅人 |
| jyrname | ut_name | 借阅人姓名 |
| czyh | ut_czyh | 操作员号 |
| czsj | ut_rq16 | 操作时间 |
| ghlb | ut_bz | 挂号类别 0:普通挂号1:急诊挂号2:专家挂号3:点名专家4:特殊挂号5:义诊6:外宾挂号 |
| ghxh | ut_xh12 | GHZDK的xh |
| ghhx | smallint | 挂号号序 |
| 🔗 ghysdm | ut_czyh | 挂号医生代码 |
| ghysmc | ut_mc32 | 挂号医生名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ghksdm | ut_ksdm | - |
| ghksmc | ut_mc32 | - |
| 📅 ghrq | ut_rq16 | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## SF_BLKJYQXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_bz | 去向ID |
| note | ut_mc16 | 去向名称 |
| ⚠️ tybz | ut_bz | 停用标志（0使用 1停用） |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |

---

## SF_BLKJYR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 借阅人编号 |
| name | ut_name | 借阅人姓名 |
| py | ut_py | - |
| wb | ut_py | - |

---

## MZ_SH_SHBGK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| ghxh | ut_xh12 | 挂号序号 |
| 🔑 patid | ut_xh12 | 病人代码 |
| mzh | ut_blh | 门(急)诊号 |
| hzxm | ut_name | 姓名 |
| sex | ut_mc16 | 性别 |
| birth | ut_rq16 | 出生年月 |
| zy | ut_mc64 | 职业 |
| hj | varchar(4) | 户籍 |
| hj_bswqx | ut_mc64 | 本市外区(县) |
| jzdz | ut_mc64 | 居住地址 |
| jzsj | ut_mc32 | 患者就诊时间 |
| fssj | ut_mc32 | 伤害发生时间 |
| sfjz | varchar(8) | 是否就诊过 |
| sfjz_s | ut_mc64 | 是否就诊时选是时 |
| shyt | ut_mc16 | 伤害意图 |
| shfsdd | ut_mc32 | 伤害发生地点 |
| shfsdd_qt | ut_mc64 | 伤害发生地点_其他 |
| shfsshd | ut_mc16 | 伤害发生时活动 |
| shfsshd_qt | ut_mc64 | 伤害发生时活动_其他 |
| shyy | ut_mc64 | 伤害原因 |
| shyy_qt | ut_mc64 | 伤害原因_其他 |
| shbw | ut_mc16 | 伤害部位 |
| shbw_qt | ut_mc64 | 伤害部位_其他 |
| shxz | ut_mc64 | 伤害性质 |
| shxz_qt | ut_mc64 | 伤害性质_其他 |
| shcd | ut_mc32 | 伤害程度 |
| 🔗 zddm | ut_zddm | 临床诊断代码 |
| lczd | varchar(300) | 临床诊断名称 |
| tbdw | ut_mc64 | 填报单位 |
| tbr | ut_mc32 | 填报人 |
| 📅 tbrq | ut_mc32 | 填报日期 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_czyh | 操作日期 |
| shbz | ut_bz | 审核标志0-未审核，1-审核 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| memo | ut_memo | 备注 |

---

## GH_TSGHFZLF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | - |
| ghlb | ut_bz | - |
| isghf | ut_bz | 1 挂号费 2 诊疗费 |
| 🔗 xmdm | ut_xmdm | 为空则不收 |

---

## GH_GHHXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 ghrq | ut_rq8 | 挂号日期，8位 |
| 🔑 ksdm | ut_czyh | 科室代码或者医生代码 |
| ksbz | ut_bz | 0科室，1医生 |
| ghhx | ut_int | 挂号号序 |

---

## MZ_YS_MZBLFZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 复诊序号 |
| ghxh | ut_xh12 | 挂号序号 |
| 🔑 patid | ut_xh12 | 门诊病人唯一标识 |
| ysxm | ut_name | 医生姓名 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| hzxm | ut_name | 患者姓名 |
| ⚠️ jlzt | ut_bz | - |
| qk | text | 情况 |
| qk_node | text | 情况 |
| fzjc | text | 辅助检查 |
| fzjc_node | text | 辅助检查 |
| zlyj | text | 诊疗意见 |
| zlyj_node | text | 诊疗意见 |

### 索引

`idx_lrrq`(lrrq), `idx_ysxm`(ysxm)

---

## MZ_YS_NMZBLFZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 复诊序号 |
| ghxh | ut_xh12 | 挂号序号 |
| 🔑 patid | ut_xh12 | 门诊病人唯一标识 |
| ysxm | ut_name | 医生姓名 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| hzxm | ut_name | 患者姓名 |
| ⚠️ jlzt | ut_bz | - |
| qk | text | 情况 |
| qk_node | text | 情况 |
| fzjc | text | 辅助检查 |
| fzjc_node | text | 辅助检查 |
| zlyj | text | 诊疗意见 |
| zlyj_node | text | 诊疗意见 |

### 索引

`idx_lrrq`(lrrq), `idx_ysxm`(ysxm)

---

## YY_YSHTSSFSJD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| kssj | ut_rq16 | 开始时间 |
| jssj | ut_rq16 | 结束时间 |

---

## GH_YYSJDK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sjd | ut_mc32 | 时间段 |
| memo | ut_memo | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| IF | NOT | - |

---

## SF_BRXXK_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 patid | ut_xh12 | - |
| oldcardno | ut_cardno | - |
| changetime | ut_rq16 | - |
| changeoper | ut_czyh | - |

---

## GH_YYLBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | ut_bz | 类别代码(从1开始，0为以前使用的状态) |
| lbmc | ut_name | 类别名称 |
| xhs | ut_bz | 默认限号数（设置医生限号数时使用） |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效 1：作废） |

---

## SF_PYQQK

**用途**: 门诊配药请求库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| hjxh | ut_xh12 | 划价序号 |
| cfxh | int | 处方序号 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 patid | ut_xh12 | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| py | ut_czyh | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| qrczyh | ut_czyh | 确认(发药)操作员 |
| 📅 qrrq | ut_rq16 | 确认(发药)日期 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| pyczyh | ut_czyh | 配药操作员 |
| 📅 pyrq | ut_rq16 | 配药日期 |
| cfts | smallint | 处方贴数 |
| txh | ut_xh12 | 退处方序号 |
| 🔗 sfckdm | ut_dm2 | 收费窗口代码 |
| 🔗 pyckdm | ut_dm2 | 配药窗口代码 |
| 🔗 fyckdm | ut_dm2 | 发药窗口代码 |
| jsbz | ut_bz | 结算标志 0:未结算，1:结算 |
| ⚠️ jlzt | ut_bz | 记录状态 0:正常，1:退方,2红冲,3:家床取消,4：家床取消红冲,9预算 |
| fybz | ut_bz | 发药标志 (0未发药，1已发药或医技确认 2中间状态3090) |
| cflx | ut_bz | 处方类型 |
| sycfbz | ut_bz | 0:普通处方，1:输液处方 |
| tscfbz | ut_bz | 0:普通处方，1：尿毒症处方 |
| pybz | ut_bz | 配药标志 (0未配药 1已配药 2中间状态3090) |
| jcxh | ut_xh12 | 家床序号 |
| memo | ut_memo | 备注 |
| zje | ut_money | 总金额 |
| zfyje | ut_money | 自费药品金额 |
| yhje | ut_money | 优惠金额 |
| zfje | ut_money | 自负金额 |
| srje | ut_money | 舍入金额 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| tfbz | ut_bz | 退费标志 |
| tfje | ut_money | 退费金额 |
| xzks_id | ut_ksdm | 行政科室编码 |
| spzfbl | ut_zfbl | 审批自负比例 |
| spzfce | ut_money | 审批自负金额差额 |
| pyqr | ut_bz | 配药确认标志, 广州 |
| sqdxh | ut_xh12 | 申请单序号 |
| yflsh | integer | 药房流水号 |
| 🔗 ejygksdm | ut_ksdm | 二级药柜科室代码 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| ksfyzd_xh | ut_xh12 | 科室发药帐单序号(YF_KSFYZD.xh) |
| fyckxh | INTEGER | 发药窗口序号 |
| sqdxh | ut_xh12 | 申请单序号 |
| dpxsbz | ut_bz | 大屏显示标志(0不显示1开始显示2显示结束3拿药超时) |
| zpwzbh | ut_dm18 | 转盘位置编号 |
| zpbh | ut_dm18 | 转盘编号 |

### 索引

`idx_jssjh`(jssjh), `idx_patid`(patid), `idx_lrrq`(lrrq, yfdm, fyckdm, fybz), `idx_hjxh`(hjxh), `idx_fph`(fph), `idx_yfdm`(yfdm,pyckdm,pybz)

---

## SF_PYMXK

**用途**: 处方明细库 ,联动的项目应该成为一张处方


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 数量 |
| ts | smallint | 天数 |
| cfts | smallint | 处方贴数 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| shbz | ut_bz | 审核标志 |
| memo | ut_memo | 备注 |
| flzfdj | ut_money | 分类自负金额 |
| txbl | ut_zfbl | 特需比例 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| lcxmmc | ut_mc64 | 临床项目名称 |
| zbz | ut_bz | 主标志1不是0是 对于一临床项目对应一个或多个收费项目，收费项目有一个项目是主项目，这条记录在SF_MZCFMXK中就是主记录zbz为0 这里是历史原因导致zbz为0是主标记，大家要劳记 |
| yjqrbz | ut_bz | 医技确认收费标志0没有确认收费1已确认收费2退费 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| hjmxxh | ut_xh12 | 划价明细序号 |
| 🔗 hy_idm | ut_xh9 | 换药idm |
| hy_pdxh | ut_xh9 | 换药由CFMXK的xh生成的盘点帐单的zd_xh |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| btsbl | ut_zfbl | 干保特殊自负比例 |
| hzlybz | ut_bz | 汇总领药标志，等同于住院的zy_brfymxk.hzlybz ，在植入材料取数据后会置为2 |
| bgdh | varchar(32) | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| bglx | varchar(20) | 报告类型 |
| fpzh | smallint | - |
| lcxmsl | ut_sl10 | 临床项目数量 |
| 🔗 dydm | varchar(32) | 医保系统中药品与小项目的代码 |
| 📅 yyrq | ut_rq16 | 预约日期 |
| yydd | ut_mc64 | 预约执行地点 |
| zysx | varchar(100) | 注意事项 |
| yylsj | ut_money | 原药零售价，存YK_YPCDMLK.ylsj(ylsj存lcjsdj) |
| yjspbz | ut_bz | 增加SF_CFMXK.yjspbz 0：未审批，1：医技主任审批，2：财务主任审批 |

### 索引

`idx_cfxh`(cfxh), `idx_bgdh`(bgdh,bglx)

---

## SF_YS_CFYPSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | - |
| ypmc | ut_mc64 | - |
| ypgg | ut_mc32 | - |
| mzlb | ut_bz | 0 门诊 1 急诊 |
| cfbz | ut_bz | 重复标志 0 允许重复，1不允许重复 |
| memo | ut_memo | 备注 |

---

## SF_BRCARD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 患者唯一标识 |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类型 |
| cardlb | ut_bz | 卡类别		0 院内主要流通卡1 医保卡（和病人医保类型相关的卡） |
| ⚠️ jlzt | ut_bz | 记录状态0=有效，1=作废，2=挂失 |

### 索引

`idx_patid`(patid)

---

## SF_BRCARD_XGLOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | - |
| oldcardno | ut_cardno | - |
| oldcardtype | ut_dm2 | - |
| oldcardlb | ut_bz | - |
| newcardno | ut_cardno | - |
| newcardtype | ut_dm2 | - |
| newcardlb | ut_bz | - |
| czyh | ut_czyh | - |
| czlb | ut_bz | 0 修改（不明原因）1发卡2 挂失3 封存4 启用5 凭证修改6 停用 |
| czsj | ut_rq16 | - |

### 索引

`idx_patid`(patid)

---

## SF_YS_SFYBFLK

**用途**: (医生站)审方医保分类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码 |
| ybsm | ut_mc32 | 医保说明 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| lb | ut_bz | 审方类别0普通，1特殊 |

---

## SF_YS_SFKSJEK

**用途**: (医生站)审方科室金额库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 ksdm | ut_ksdm | 科室 |
| je | ut_je10 | 金额 |
| kzlb | ut_mc16 | 控制类别 |
| kzbz | ut_bz | 控制标志(0-不控制,1-提示,2-控制) |
| tsxx | ut_mc64 | 提示信息 |
| kzxx | ut_mc64 | 控制提示信息 |
| zhbz | ut_zhbz | 账户标志，现在只保存一位（第12位） |

---

## SF_SFXMQRK

**用途**: 收费项目确认库 ,临床项目只作为一条处理


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| hzxm | ut_name | 患者姓名 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| cfmxxh | ut_xh12 | 处方明细序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 dxmdm | ut_kmdm | 大项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 数量 |
| memo | ut_memo | 备注 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| lcxmmc | ut_mc64 | 临床项目名称 |
| lcxmsl | ut_sl10 | 临床项目数量 |
| qrsl | ut_sl10 | 确认数量 |
| create | clustered | - |

---

## SF_SFXMQRMXK

**用途**: 收费项目确认明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| qrxh | ut_xh12 | 确认序号(SF_XMQRK.xh) |
| qrczyh | ut_czyh | 确认操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| 🔗 qrksdm | ut_ksdm | 确认科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态 0:确认，1:撤销 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## SF_CYCFZFK

**用途**: (门诊)草药处方制法库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 制法代码 |
| name | ut_mc16 | 制法名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## GH_GHPBK_LOG

**用途**: 病人分诊登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_bz | - |
| 📅 lrrq | ut_rq16 | - |
| lrzt | ut_bz | - |
| pb_id | ut_czyh | - |
| pb_lb | ut_bz | - |
| pb_name | ut_name | - |
| pb_xhs1 | int | - |
| pb_xhs2 | int | - |
| pb_cbsj1 | ut_mc64 | - |
| pb_cbsj2 | ut_mc64 | - |
| pb_tscbsj1 | ut_mc64 | - |
| pb_tscbsj2 | ut_mc64 | - |
| pb_zzrq1 | ut_rq16 | - |
| pb_zzrq2 | ut_rq16 | - |
| pb_jlzt1 | ut_bz | - |
| pb_jlzt2 | ut_bz | - |
| pb_amxhs1 | int | - |
| pb_amxhs2 | int | - |
| pb_pmxhs1 | int | - |
| pb_pmxhs2 | int | - |
| pb_zmxhs1 | int | - |
| pb_zmxhs2 | int | - |
| lryh | ut_czyh | 录入员号 |
| if | not | - |

---

## MZ_FZDJK

**用途**: 病人分诊登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| brxh | ut_xh12 | 病人序号(门诊:SF_BRXXK.patid) |
| djsj | ut_rq16 | 登记日期 |
| zs | varchar(200) | 主诉 |
| 🔗 zddm | ut_zddm | 诊断代码(YY_ZDDMK.id) |
| zsid | ut_ksdm | 诊室(SF_YS_MZZQK.id) |
| djys | ut_czyh | 登记医生(YY_ZGBMK.id) |
| xy | ut_sl10 | 血压（单位mmHg） |
| mb | ut_sl10 | 脉搏（单位次/分） |
| tw | ut_sl10 | 体温（单位C） |
| brcl | ut_memo | 处理 |
| brqx | ut_memo | 去向 |
| memo | ut_memo | 备注 |
| isby | ut_bz | 是否报疫标志（0否1是） |
| ssfl | ut_ksdm | - |

---

## MZ_CFYPFLSLSZ

**用途**: 处方药品分类种类数量设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_fldm | 代码（YK_YPFLK.id） |
| ⚠️ jlzt | ut_bz | 记录状态（0不控制1提示2控制） |
| sl | ut_sl10 | 单张处方药品分类的种类数量 |
| memo | ut_memo | 提示或控制信息（jlzt＝1，则为提示信息，可选择是否继续，jlzt＝2为控制信息，确定后强制控制） |

---

## SF_YS_MZBL_SOAP


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ghxh | ut_xh12 | 挂号序号 |
| 🔑 patid | ut_xh12 | 病人ID |
| ssy | smallint | 收缩压 |
| szy | smallint | 舒张压 |
| kfxt | numeric(12 | 空腹血糖 |
| sjxt | numeric(12 | 随机血糖 |
| chxt | numeric(12 | 餐后血糖 |
| sg | numeric(12 | 身高 |
| tz | numeric(12 | 体重 |
| yw | smallint | 腰围 |
| tw | smallint | 臀围 |
| wt | text | 问题 |
| jh | text | 计划 |
| isdp | ut_bz | 是否家属代配药 |
| czjg | varchar(10) | 处置结果(配药\门补\住院\转院\其他) |

---

## SF_YS_NREPORT


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 流水号 |
| repno | ut_xh12 | 报告单申请号 |
| reqno | ut_xh12 | 原始申请号 |
| 🔑 syxh | ut_xh12 | 首页序号 |
| 🔑 patid | ut_xh12 | 病人内码 |
| blh | ut_blh | 病历号 |
| cardno | ut_cardno | 卡号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_sex | 性别 |
| age | varchar(10) | 年龄 |
| 🔗 sjksdm | ut_ksdm | 送检科室 |
| sjksmc | ut_mc32 | 送检科室名称 |
| 🔗 bqdm | ut_ksdm | 病区编码 |
| bqmc | ut_mc32 | 病区名称 |
| 🔗 cwdm | ut_cwdm | 床位号 |
| 🔗 sjysdm | ut_czyh | 送检医生 |
| sjysxm | ut_name | 送检医生姓名 |
| 📅 sjrq | ut_rq16 | 送检日期 |
| replb | ut_dm4 | 报告单类别编码 |
| replbmc | ut_mc64 | 报告单类别名称 |
| 📅 reprq | ut_rq16 | 报告单日期 |
| xtbz | char(1) | '0'门诊，'1'病区 |
| jcbw | varchar(200) | 检查部位或样本 |
| 🔗 jcysdm | ut_czyh | 检查医生 |
| jcysxm | ut_name | 检查医生姓名 |
| 🔗 jcksdm | ut_ksdm | 检查科室 |
| jcksmc | ut_mc32 | 检查科室名称 |
| isly | char(1) | 是否已经浏览'0'未浏览，'1'已浏览 |
| pubtime | ut_rq16 | 发布时间 |
| fph | int | 发票号 |
| wjbz | ut_bz | 危机标志 0-正常,1-危机 |
| crbz | ut_bz | 传染病报告 0非传染病 1 传染病报告 |
| create | clustered | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## SF_NJCJGK

**用途**: 检查结果库（用于和医技检查部门的接口）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人内码 (=SF_BRXXK.patid) |
| cflb | ut_bz | 处方类别 0 门诊处方库,3体检系统 |
| bgdh | ut_xh12 | 报告单号 |
| bglx | varchar(20) | 报告类型 (=SF_YS_REPORT_CLASS.id) |
| bglxmc | ut_mc64 | 报告类型名称 |
| 🔗 xmdm | varchar(20) | 医技项目代码 |
| xmmc | varchar(40) | 医技项目名称 |
| xmjg | varchar(7000) | 项目结果 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 写报告医生代码 |
| wcsj | ut_rq16 | 完成时间 |
| xtbz | ut_bz | 系统标志(0：门诊 1：住院 3：体检系统) |
| tpbz | ut_bz | - |
| crbz | ut_bz | 传染病报告 0非传染病 1 传染病报告 |
| create | clustered | - |
| create | index | - |

---

## SF_YS_BRGMJLK

**用途**: (门诊医生站)病人过敏记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| hjmxxh | ut_xh12 | 划价明细序号(统计用) |
| hjxh | ut_xh12 | 划价序号(统计用) |
| 🔑 patid | ut_syxh | 病人标识 |
| 🔗 cd_idm | ut_xh9 | - |
| czyh | ut_czyh | 测试操作员 |
| 📅 csrq | ut_rq16 | 测试日期 |
| gmlx | ut_bz | 过敏类型(0：阴性,1阳性) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## MZ_YS_DPJXWBR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| ghxh | ut_xh12 | 挂号序号 |
| ⚠️ ztbz | ut_bz | 状态标志0：表示已叫号1：表示未叫号 |
| 📅 jhrq | ut_rq16 | 叫号日期 |

---

## GH_SJDPBK

**用途**: 专家科室排班库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysmc | ut_name | 医生名称 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| lb | ut_bz | 类别	(0:专家，1:科室 ,2普通医生) |
| 📅 pbrq | ut_rq8 | 排班日期 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效记录   1：停用记录 |
| memo | ut_memo | 备注 |
| lryh | ut_czyh | 录入员号 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## GH_PBMXK

**用途**: 排班明细号序库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| pbxh | ut_xh12 | 排班序号GH_SJDPBK.xh |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效记录   1：停用记录 |
| xhs | int | 限号数 |
| ghs | int | 挂号数 |
| ths | int | 退号数 |
| yyxhs | int | 预约限号数 |
| sjd | ut_mc32 | 时间段 |
| kssj | varchar(8) | 开始时间 |
| jssj | varchar(8) | 结束时间 |
| memo | ut_memo | 备注 |
| dmzjbz | ut_bz | 点名专家标志 |
| create | index | - |

---

## GH_SJDMBMXK_KS

**用途**: 挂号时间段模版明细库(科室）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| weekday | varchar(1) | 星期几 |
| sjd | ut_mc32 | 时间段 |
| xhs | int | 限号数 |
| yyxhs | int | 预约限号数 |
| kssj | varchar(8) | 开始时间 |
| jssj | varchar(8) | 结束时间 |
| memo | ut_memo | 备注信息 |

---

## GH_SJDMBMXK_ZJ

**用途**: 挂号时间段模版明细库(专家)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| weekday | varchar(1) | 星期几 |
| sjd | ut_mc32 | 时间段 |
| xhs | int | 限号数 |
| yyxhs | int | 预约限号数 |
| kssj | varchar(8) | 开始时间 |
| jssj | varchar(8) | 结束时间 |
| memo | ut_memo | 备注信息 |
| dmzjbz | ut_bz | 点名专家标志 |

---

## GH_ZJTZXXDJB

**用途**: 专家停诊信息登记表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysxm | varchar(32) | 医生姓名 |
| tzkssj | varchar(16) | 开始时间 |
| tzjssj | varchar(16) | 结束时间 |
| tzyy | varchar(255) | 停诊原因 |
| sqsj | varchar(16) | 申请时间 |
| spzt | ut_bz | 审批状态 |
| spr | ut_czyh | 审批人 |
| 📅 sprq | varchar(16) | 申批日期 |
| memo | varchar(800) | 备注信息 |

---

## MZ_YS_ZDDYAPP

**用途**: 诊断对应APP设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dyapp | varchar(64) | 对应app |
| xtbz | ut_bz | 系统标志 |
| memo | ut_memo | 提示内容 |
| ⚠️ jlzt | ut_bz | 记录状态 |

### 索引

`idx_zddm`(zddm), `idx_dyapp`(dyapp)

---

## MZ_YS_APPSZ

**用途**: APP基础设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 类别0传染1死亡2院感3伤害 4糖尿病 5肿瘤 6 脑卒中 |
| name | ut_mc64 | 报告卡名称 |
| dyapp | ut_mc64 | 对应app |
| dytable | ut_mc64 | 对应表 |
| dymb | ut_mc64 | 对应打印模板 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| xtbz | ut_bz | 系统标志0门诊 1住院 -1通用 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 提示内容 |

### 索引

`idx_zddm`(id), `idx_dyapp`(dyapp)

---

## YY_JZBRK_GSLOG

**用途**: APP基础设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | int | - |
| 📅 czrq | ut_rq8 | - |
| czyh | ut_czyh | - |
| cardno | ut_cardno | - |
| gsbz | ut_dm2 | 挂失标志 1挂失 2挂失补卡 |
| 🔑 patid | ut_xh12 | - |
| ykh | ut_cardno | 补卡后原卡号 |

### 索引

`idx_cardno`(cardno), `idx_patid`(patid)

---

## MZ_YS_CFJJGZSZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| zqbz | ut_bz | 周期标志 0 每月 1 每周 2两周 |
| qybz | ut_bz | 签约标志 0未签约 1 已签约 |
| mcyl | ut_sl10 | -每次用量 |
| kzyl | ut_sl10 | 控制量 |
| kzdw | ut_unit | 单位 |
| kzlb | ut_bz | 控制类别 0使用1停用 |
| create | clustered | - |

---

## MZ_YS_YPZDDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 zddm | ut_zddm | 诊断代码 |
| create | clustered | - |

---

## GH_YY_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 主键 |
| yyid | ut_xh12 | 预约专家ID |
| 🔑 patid | ut_xh12 | 病人标识 |
| yyrq_old | ut_rq16 | 预约日期(old) |
| yyrq_new | ut_rq16 | 预约日期(new) |
| xhlb | ut_bz | 类别（0：全天 1：上午 2：下午） |
| ysdm_from | ut_czyh | 被修改的预约医生代码 |
| ksdm_from | ut_ksdm | 被修改的预约科室代码 |
| ysdm_to | ut_czyh | 修改后的预约医生代码 |
| ksdm_to | ut_ksdm | 修改后的预约科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认，2作废) |
| gfbz | ut_bz | 膏方标志 |
| lxdh | ut_mc16 | 联系电话 |
| djbz | ut_bz | 冻结标志0 未冻结1 冻结 |
| zje | ut_money | 总金额(挂号费+诊疗费) |
| yyxh | varchar(4) | 预约序号 |
| hhxh | ut_xh12 | 被换号的预约xh |
| yylx | ut_bz | - |
| yybz | ut_bz | 使用标志 0 门诊挂号预约处预约记录  1门诊医生站处预约 2网上预约 |
| memo | ut_memo | - |

---

## YF_SYKSDMK

**用途**: 输液科室代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 输液科室代码 |
| name | ut_mc32 | 输液科室名称 |
| ypyfjh | varchar(255) | 用法集合(默认为空表示全部，格式为："01","02") |
| brcfyxts | ut_sl10 | 选座时病人的处方有效天数(不能为空，选座登记时判断) |
| memo | ut_memo | memo |
| dyyfdmjh | varchar(255) | 对应药房代码集合(默认为空表示全部，格式为：“01”,“02”) |
| usetype | ut_bz | 输液科室类型(0普通排座模式 1非排座模式) |
| pqdybz | ut_bz | 瓶签打印标志(0-核对后自动打印，-核对后不自动打印) |
| jlddybz | ut_bz | 记录单打印标志(0-核对后自动打印，-核对后不自动打印) |
| syddybz | ut_bz | 病人输液单打印标志(在不排座模式下，-核对后自动打印，-核对后不自动打印) |

---

## YF_SYKSDYKSK

**用途**: 输液科室对应科室库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 输液科室代码YF_SYKSDMK.id |
| 🔑 ksdm | ut_ksdm | 对应科室代码 |
| memo | ut_memo | memo |

---

## YF_SYKSZWK

**用途**: 输液科室座位库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_cwdm | 座位代码 |
| 🔑 ksdm | ut_ksdm | 输液科室代码YF_SYKSDMK.id |
| ksmc | ut_mc32 | 科室名称 |
| jzbz | ut_bz | 加座标志(0普通，1加座) |
| zybz | ut_bz | 占用标志(0空座，1占用) |
| ekbz | ut_bz | 儿科标志(0否，1是) |
| tsbz | ut_bz | 特殊标志(0座位，1床位，2沙发) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | memo |

---

## YF_SYBRK

**用途**: 输液病人库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 输液病人序号 |
| pdlsh | ut_xh12 | 排队流水号(根据syxh比较当天最小产生) |
| 🔑 ksdm | ut_ksdm | 输液科室代码YF_SYKSDMK.id |
| 🔑 patid | ut_syxh | 病人标识 |
| 🔗 zwdm | ut_cwdm | 座位代码 |
| blh | ut_blh | 住院号 |
| hzxm | ut_name | 姓名 |
| wb | ut_py | 五笔 |
| py | ut_py | 拼音 |
| cardno | ut_cardno | 卡号 |
| 📅 djrq | ut_rq16 | 登记日期 |
| djczyh | ut_czyh | 登记操作员 |
| 📅 cxrq | ut_rq16 | 撤消日期(登记撤消或完成撤消) |
| cxczyh | ut_czyh | 撤消操作员(登记撤消或完成撤消) |
| 📅 hdrq | ut_rq16 | 核对日期 |
| hdczyh | ut_czyh | 核对操作员 |
| 📅 sypzrq | ut_rq16 | 输液配置日期 |
| sypzczyh | ut_czyh | 输液配置操作员 |
| 📅 syksrq | ut_rq16 | 输液开始日期 |
| syksczyh | ut_czyh | 输液开始操作员 |
| 📅 syjsrq | ut_rq16 | 输液结束日期 |
| syjsczyh | ut_czyh | 输液结束操作员 |
| ekbz | ut_bz | 儿科标志(0否，1是) |
| jzbz | ut_bz | 急诊标志(0否，1是) |
| brzt | ut_bz | 病人状态(	0：登记，分座) |
| memo | ut_memo | memo |
| cfxh | ut_xh12 | 处方序号(简易模式下使用SF_MZCFK.xh) |
| tsyp | ut_bz | 输液病人特殊用药标志 -1 无 0红色 1黄色 |
| wydy | ut_bz | 外院带药 0本院 1外院 |
| ypyf | ut_dm2 | 药品用法，数据来自于YF_SYBRCFMXK |
| sex | ut_sex | 性别 |
| nl | ut_mc16 | 年龄 |
| djh | ut_sjh | 收据号 |
| ds | varchar(4) | 滴速 |
| create | index | - |
| create | index | - |

---

## YF_SYBRCFMXK

**用途**: 输液病人处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 输液病人序号YF_SYBRK.syxh |
| cfmxxh | ut_xh12 | 处方明细序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| sysl | ut_sl10 | 输液数量 |
| zbz | ut_bz | 组标志 1开始 >1 中间 -1 结束 0未分组 |
| fzxh | ut_xh12 | 分组序号 |
| memo | ut_memo | 备注 |
| yscz | ut_bz | 医生成组标志 0 否 1是 |
| zxcs | ut_sl10 | 执行次数 |
| create | index | - |
| create | index | - |

---

## YF_SYCFDRK

**用途**: 输液处方导入库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| cfxh | ut_xh12 | 处方序号 |
| cfmxxh | ut_xh12 | 处方明细序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 数量 |
| zsysl | ut_sl10 | 总输液数量 |
| ypjl | ut_sl14_3 | 药品剂量 |
| jldw | ut_unit | 剂量单位 |
| zbz | ut_bz | 组标志 1开始 >1 中间 -1 结束 0未分组 |
| fzxh | ut_xh12 | 分组序号 |
| ypyf | ut_dm2 | 药品用法 |
| ⚠️ jlzt | ut_bz | 处方记录状态 0:正常，-1 作废的处方 2可用输液数量为零的处方 |
| cfzt | ut_bz | 处方状态 同SF_MZCFK.jlzt 0:正常，1:退方,2红冲 |
| memo | ut_memo | 备注 |
| ts | smallint | 天数 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| yscz | ut_bz | 医生成组标志 0 否 1是 |
| yfmc | ut_mc16 | 药品用法名称 |
| pcmc | ut_mc32 | 药品频次名称 |
| pczxcs | int | 执行次数(每天执行的次数) |
| dwlb | ut_bz | 单位标志(0剂量单位，2最小单位) |
| selected | ut_bz | 默认选中标志(0未选中 1选中) .net 中为拆分标志(0 未拆分 1已拆分) |
| 🔗 ysdm | ut_czyh | 医生代码 |
| yszcf | ut_bz | 医生站处方标志 0 非医生站处方 1Winning医生站处方 |
| shr | ut_mc16 | 皮试人 |
| psjg | ut_mc16 | 皮试结果 |
| shsj | ut_rq16 | 皮试时间 |
| 🔗 cfksdm | ut_ksdm | 拆分科室代码 |
| zbybz | ut_bz | - |
| create | index | - |
| create | index | - |

---

## YY_SFXMJHK

**用途**: 公共－收费项目集合库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 功能代码('01'输液核对的收费项目集合) |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| name | ut_mc64 | 项目名称 |
| memo | ut_memo | 备注 |
| 🔑 ksdm | ut_ksdm | 对应科室代码 |

---

## YF_SYBRZWTZJLK

**用途**: 输液病人座位调整记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 输液病人序号YF_SYBRK.syxh |
| 🔗 yzwdm | ut_cwdm | 原座位代码 |
| 🔗 xzwdm | ut_cwdm | 新座位代码 |
| czyh | ut_czyh | 操作员号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| memo | ut_memo | memo |

---

## YF_SYXMDRK

**用途**: 输液项目导入库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| cfmxxh | ut_xh12 | 处方明细序号 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypdw | ut_unit | 药品单位 |
| ylsj | ut_money | 零售价 |
| lsje | ut_money | 零售金额 |
| ypsl | ut_sl10 | 已用数量 |
| zsysl | ut_sl10 | 总数量 |
| ⚠️ jlzt | ut_bz | 处方记录状态 0:正常，-1 作废的处方 2可用输液数量为零的处方 |
| memo | ut_memo | 备注 |
| 🔑 ksdm | ut_ksdm | 对应科室代码 |
| create | index | - |
| create | index | - |

---

## YF_SYCFDRMXK

**用途**: 输液处方导入明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 🔑 syxh | ut_syxh | 输液病人序号YF_SYBRK.syxh (核对完成后才写入) |
| dr_xh | ut_xh12 | 导入序号 YF_SYCFDRK.xh |
| cfxh | ut_xh12 | 处方序号 |
| cfmxxh | ut_xh12 | 处方明细序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ypsl | ut_sl10 | 数量 |
| ypjl | ut_sl14_3 | 药品剂量 |
| jldw | ut_unit | 剂量单位 |
| zbzmc | varchar(2) | 组名字 |
| fzxh | ut_xh12 | 分组序号 |
| drfzxh | ut_mc32 | 导入分组序号 = fzxh + '-' +(1,2,3,4,5....) |
| ⚠️ jlzt | ut_bz | 处方记录状态 0:未核对，-1 作废的处方 1 已审核 |
| 📅 cfrq | ut_rq16 | 拆分日期 |
| cfczyh | ut_czyh | 拆分操作员 |
| 📅 cxrq | ut_rq16 | 撤消日期 |
| cxczyh | ut_czyh | 撤消操作员 |
| 📅 hdrq | ut_rq16 | 核对日期 |
| hdczyh | ut_czyh | 核对操作员 |
| tmbh | ut_mc32 | 条码编号 jlzt = 1 后产生唯一条码，条码号为(输液病人序号 + '-' + drfzxh) |
| momo | ut_memo | 备注 |
| orderTs | int | 记录该处方拆分后的第几贴 |
| numsTs | int | 记录该处方拆分后的总帖数 |
| 📅 syksrq | ut_rq16 | 输液开始日期 |
| syksczyh | ut_czyh | 输液开始操作员 |
| 📅 syjsrq | ut_rq16 | 输液结束日期 |
| syjsczyh | ut_czyh | 输液结束操作员 |
| zbybz | ut_bz | - |
| create | index | - |

---

## YF_SYRYK

**用途**: (输液人员库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | ut_dm2 | 类别(1配置人员,2核对人员) |
| czyh | ut_czyh | 人员代码 |
| name | ut_name | 人员姓名 |
| dbbz | ut_bz | 当班标志 0未当班 1当班 |
| memo | ut_memo | - |

---

## TJ_XMK

**用途**: 体检项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 项目代码 |
| name | ut_mc32 | 项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dw | ut_unit | 单位 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_XMDLK

**用途**: 体检项目大类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 项目大类代码 |
| name | ut_mc32 | 项目大类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zxks | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| dbbz | ut_bz | 对比标志 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_DLXMDYK

**用途**: 体检大类项目对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dl_id | ut_xmdm | 项目大类代码(TJ_XMDLK.id) |
| tj_id | ut_xmdm | 体检项目代码(TJ_XMK.id) |

---

## TJ_DLKSDYK

**用途**: 体检大类科室对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dl_id | ut_xmdm | 项目大类代码(TJ_XMDLK.id) |
| 🔑 ksdm | ut_ksdm | 执行科室 |

---

## TJ_ZXKSSZK

**用途**: 体检大类收费对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lrks | ut_xmdm | 录入科室 |
| zxks | ut_ksdm | 执行科室 |

---

## TJ_DLSFDYK

**用途**: 体检大类收费对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dl_id | ut_xmdm | 项目大类代码(TJ_XMDLK.id) |
| sf_id | ut_xmdm | 收费小项目代码(YY_SFXXMK.id) |
| lc_id | ut_xmdm | 临床项目代码 |

---

## TJ_CTTJK

**用途**: 成套体检库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sf_id | ut_xmdm | 收费小项目库中的ID |
| mc | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dj | ut_money | 单价 |
| tjxz | text | 体检须知 |
| tjlc | text | 体检流程 |
| ⚠️ jlzt | ut_bz | 记录状态  0:有效，1:无效 |
| memo | ut_memo | 备注 |
| pxxh | ut_xh12 | 排序序号 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_CTTJMXK

**用途**: 成套体检明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ct_id | ut_xmdm | 成套体检的收费项目代码 |
| sf_id | ut_xmdm | 收费项目代码 |
| sl | ut_sl10 | 数量 |
| ⚠️ jlzt | ut_bz | 记录状态  0:有效，1:无效 |
| memo | ut_memo | 备注 |
| 🔑 xh | ut_xh12 | 增加自增序号 |
| dl_id | ut_xmdm | 体检大类代码 |
| lc_id | ut_xmdm | 临床项目代码 |

---

## TJ_TDQTFYLBK

**用途**: 团队其他费用类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| 🔗 sfdm | ut_xmdm | 所对应的小项目代码 |
| sfmc | ut_mc32 | 所对应的小项目名称 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_DMZDLBK

**用途**: 体检代码字典类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_DMZDK

**用途**: 体检代码字典库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | varchar(1000) | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |
| mc | varchar(40) | 名称 |
| no | numeric(4 | 排列顺序 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_JLMBLBK

**用途**: 体检结论模板类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_JLMBK

**用途**: 体检结论模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | varchar(4000) | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| jbbm | ut_dm12 | 相应的疾病编码 |
| 🔗 cfdm | ut_dm4 | 保健处方代码(TJ_BJCFMBK.id) |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |
| title | ut_mc64 | 模板标题 |
| tjlbjh | varchar(255) | 体检类别集合 |
| whysjh | varchar(255) | 危害因素集合 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_GRZLLBK

**用途**: 体检个人资料类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_GRZLXMK

**用途**: 体检个人资料项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_ZYK

**用途**: 值域库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dl_id | ut_xmdm | lb = 0体检项目大类代码(TJ_XMDJK.id),lb = 1时为个人资料类类别代码(TJ_GRZLLBK.id) |
| tj_id | ut_xmdm | lb = 0时为体检项目代码(TJ_XMK.id),lb = 1时为个人资料类代码(TJ_GRZLXMK.id) |
| name | ut_mc32 | 值域的名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| caption | ut_mc32 | 显示的名称 |
| dymc | ut_mc32 | 打印时显示名称 |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选 |
| zdlb | ut_dm4 | 项目字典类别 (=TJ_DMZDK.id) |
| defval | varchar(1000) | 缺省值(zlx<>0时有效) |
| minval | ut_mc64 | 最小值(zlx=1,2时有效) |
| maxval | ut_mc64 | 最大值(zlx=1,2时有效) |
| jsgs | ut_mc64 | 计算公式(zlx=1,2时有效) |
| dw | ut_unit | 单位(cm,kg,mmHg等,zlx=1,2时有效) |
| sjxh | ut_xh9 | 上级体检项目内容的序号(null:表示该体检项目内容可以直接填入，否则由上级体检项目内容的值来决定是否有效,且上级体检项目内容的zlx必须=3) |
| sjval | varchar(255) | 使自己有效的上级体检项目内容的值 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| btbz | ut_bz | 必填标志：0该值域可以不填，1该值域必须填 |
| xbbz | ut_bz | 性别标志(0男女都可使用，1仅男性可用，2仅女性可用) |
| ⚠️ jlzt | ut_bz | 使用标志(0使用,1不使用) |
| lb | ut_bz | 类别 :0体检项目值域,1个人资料值域 |
| memo | ut_memo | 备注 |
| zylb | ut_bz | 诊断类别(0:一般1:职防2:公用) |
| xgbz | ut_bz | 是否允许修改（当zlx为4时有效） |
| dllname | varchar(40) | dll名称 |
| ychs | ut_mc64 | dll引出函数 |
| jgdy | varchar(100) | dll返回传参 |
| fhjdbz | varchar(20) | dll返回参数的字符截断标志 |

### 索引

`idx_tj_id`(tj_id), `idx_py`(py), `idx_wb`(wb)

---

## TJ_LRMBK

**用途**: 体检录入模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dl_id | ut_xmdm | lb = 0体检项目大类代码(TJ_XMDJK.id),lb = 1时为个人资料类类别代码(TJ_GRZLLBK.id) |
| height | int | panel在屏幕上的高度 |
| caption | ut_mc32 | 显示的名称 |
| taborder | ut_bz | TabOrder属性(>=0, 属于同一父控件时不能重复) |
| cbyjbz | ut_bz | lb=0时有效,0需要初步意见，1不需要初步意见 |
| wblb | ut_dm4 | cbyjbz=1时有效，初步意见的录入的文本模板类别 |
| lb | ut_bz | 类别 :0体检项目录入模板,1个人资料录入模板 |

---

## TJ_LRMBMXK

**用途**: 体检录入模板明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号(TJ_XMMBK.xh) |
| zyxh | ut_xh9 | 值域序号(TJ_XMZYK.xh) |
| classtype | ut_mc32 | 控件的类型(TdxEdit等等) |
| nleft | int | 在panel上的左上方的x坐标 |
| ntop | int | 在panel上的左上方的y坐标 |
| height | int | 在panel上的高度 |
| width | int | 在panel上的宽度 |
| taborder | ut_bz | TabOrder属性(>=0, 属于同一父控件时不能重复) |
| lb | ut_bz | 1：标题，2：值，3单位 |

### 索引

`idx_mbxh`(mbxh), `idx_zyxh`(zyxh)

---

## TJ_BJCFMBK

**用途**: 保健处方模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 名称 |
| nl | text | 模板内容 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |
| zddmjh | varchar(100) | 对应的诊断代码集合 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_JBLBK

**用途**: 体检疾病类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_JBBMK

**用途**: 体检疾病代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 代码 |
| name | ut_mc64 | 名称 |
| ms | text | 描述（疾病解释） |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| hfts | int | 回访天数 |
| xbbz | ut_bz | 性别标志(0男女都可使用，1仅男性可用，2仅女性可用) |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_FTJSFXMK

**用途**: 非体检收费项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sf_id | ut_xmdm | 收费小项目代码(YY_SFXXMK.id) |
| sf_mc | ut_mc32 | 收费小项目名称(YY_SFXXMK.name) |

---

## TJ_TJKSK

**用途**: 体检科室库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 可以体检的临床科室 |
| mrlj | smallint | 体检时默认的体检顺序，越小表示体检时越早体检，从1开始排 |
| xtjbz | ut_bz | 先体检标志，=1时表示该科室的体检必须早于比其他xtjbz=0的科室 |
| dyxh | smallint | 打印序号 |

---

## TJ_ZJK

**用途**: 体检诊间库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 诊间代码 |
| name | ut_mc32 | 诊间名称 |
| xbbz | ut_bz | 性别标志(0男女都可使用，1仅男性可用，2仅女性可用) |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |

---

## TJ_ZJKSDYK

**用途**: 体检诊间科室对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 zjdm | ut_ksdm | 诊间代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| tjsj | numeric(5 | 该科室在该诊间平均体检一个病人所需要的时间（单位为分钟） |

---

## TJ_DDK

**用途**: 体检调度库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 体检人员序号 |
| 🔑 patid | ut_xh12 | 体检人员信息表 |
| 🔑 ksdm | ut_ksdm | 体检科室代码 |
| 🔗 zjdm | ut_ksdm | 诊间代码(=TJ_ZJK.id) |
| ddsj | ut_rq16 | 调度时间，根据调度时间可以确定体检人员的在科室中的体检顺序 |
| kstjsj | ut_rq16 | 科室体检开始时间 |
| jstjsj | ut_rq16 | 科室体检结束时间 |
| ⚠️ jlzt | ut_bz | 记录状态  0未体检,1待体检,2体检中,3体检完成，同一个ryxh，只允许一个状态为(1或2)； |
| memo | ut_memo | 上一体检科室给出的信息 |
| create | clustered | - |
| create | index | - |

---

## TJ_TJZNSZK

**用途**: 体检智能设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| name | ut_mc32 | 名称(lb=2时，名称也用于检查结论的模糊查询) |
| lb | ut_bz | 类别(0通过体检结果得到结构化初步意见，1通过检验结果得到体检结论，2通过检查结果得到体检结论) |
| mbxh | ut_xh9 | 体检录入模板序号(TJ_LRMBK.xh),lb=0时有效 |
| jllb | ut_dm4 | 体检结论类别(TJ_JLMBLBK.id) |
| 🔗 jldm | ut_dm4 | 体检结论代码(TJ_JLMBK.id) |
| 🔗 cbyjdm | ut_dm12 | 初步意见代码(TJ_CBJYBMK.id) |
| jcbglx | varchar(20) | 报告类型	(=SF_YS_REPORT_CLASS.id,lb=2时有效) |
| cxyj | text | 所生成的查询语句 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zyjb | varchar(8) | 重要级别 |
| 🔗 zddm | ut_dm12 | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| ifcrbz | ut_bz | 是否传染标志 0：非传染标志 1：传染标志 |
| sfxs | ut_bz | 是否显示（0显示，1不显示） |
| yxjb | ut_bz | 阳性级别标志。(0-阴性，1-阳性,2-重要阳性) |

---

## TJ_TJZNSZMXK

**用途**: 体检智能设置明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| znxh | ut_xh9 | 模板序号，TJ_TJZNSZK.xh |
| zyxh | varchar(20) | TJ_TJZNSZK.lb=0时为值域序号()TJ_ZYK.xh)，=1时为检验项目代码(-1：在树中占一个位置) |
| ljgx | ut_bz | 逻辑关系（0:and,1:or） |
| ysfh | varchar(6) | 运算符号（<、<=、=、>=、>、<>、like） |
| tj | varchar(30) | 条件 |
| xbbz | ut_bz | 性别标志(0男女都可使用，1仅男性可用，2仅女性可用) |
| nlbz | ut_bz | 年龄标志,0表示本记录跟年龄无关，1表示本记录跟年龄有关 |
| nlxx | ut_s110 | 年龄下限(nlbz=1有效) |
| nlsx | ut_s110 | 年龄上限(nlbz=1有效) |
| fjdxh | ut_xh9 | 条件节点所属的父亲节点的xh(等于0时表示此节点是根节点) |

---

## YY_JY_XMBMK

**用途**: 检验项目编码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | char(20) | 项目代码 |
| name | varchar(40) | 项目名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| jyfl | int | 检验分类 |
| zlx | ut_bz | 结果类型 1:数值型; 2:字符型; 3:阴阳型;4混合型 |
| dw | char | 单位 |
| scbz | ut_bz | 生成标志 |
| create | index | - |
| create | index | - |

---

## TJ_CBYJLBK

**用途**: 体检初步意见类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |
| 🔗 mrdm | ut_dm12 | 增加默认初步意见代码 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_CBJYBMK

**用途**: 体检初步意见编码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 代码 |
| name | varchar(1000) | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| jllb | ut_dm4 | 体检结论类别(TJ_JLMBLBK.id) |
| 🔗 jldm | ut_dm4 | 体检结论代码(TJ_JLMBK.id) |
| memo | ut_memo | 备注 |
| zyjb | varchar(8) | 重要级别 |
| sfxs | ut_bz | 是否显示（显示，不显示） |
| yxjb | ut_bz | 阳性级别标志。(0-阴性，1-阳性,2-重要阳性) |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_YYTDK

**用途**: 预约团队库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dw_id | ut_ybdwdm | 单位代码 |
| tjsj | ut_rq16 | 预约体检时间 |
| tjrs | ut_sl10 | 预约检查人数 |
| tjje | ut_money | 总预算 |
| sfje | ut_money | 实付金额 |
| qtje | ut_money | 其他费用 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |
| xmfzr | ut_czyh | 项目负责人 |
| ⚠️ jlzt | ut_bz | 记录状态  0:未签约，1:已签约 |
| memo | varchar(200) | 备注 |
| tdxz | ut_bz | (0:健康体检1:上岗前2:在岗期间3:离岗时4:应急5:复查) |

### 索引

`idx_tjsj`(tjsj)

---

## TJ_YYQTFYK

**用途**: 预约其他费用库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tdxh | ut_xh12 | 团队序号(TJ_TJTDK.xh) |
| fylb | ut_dm4 | 费用类别 |
| 🔗 sfdm | ut_xmdm | 收费小项目代码 |
| je | ut_money | 金额 |

### 索引

`idx_tdxh`(tdxh)

---

## TJ_YYRYK

**用途**: 预约人员库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号(= TJ_YYTDK.xh) |
| 🔑 patid | ut_xh12 | 病人内码 |
| tjbh | ut_mc32 | 体检号 |
| fzid | ut_dm4 | 分组代码 |
| tjlb_id | ut_ybdm | 对应人员体检分类 |

### 索引

`idx_tdxh`(tdxh)

---

## TJ_YYSFXMK

**用途**: 预约体检收费项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_YYRYK.xh) |
| sf_id | ut_xmdm | 体检项目或成套ID |
| sl | ut_sl10 | 数量(-1减，1加) |
| ctbz | ut_bz | 成套标志(0简单项目，1成套项目) |
| je | ut_money | 金额 |
| dzje | ut_money | 打折后金额 |
| memo | ut_memo | 备注 |
| jzbz | ut_bz | 记账标志 |
| dl_id | ut_xmdm | 体检大类代码 |
| lc_id | ut_xmdm | 临床项目代码 |

### 索引

`idx_ryxh`(ryxh)

---

## TJ_TJTDK

**用途**: 体检团队库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yyxh | ut_xh12 | 预约序号(= TJ_YYTDK.xh,无预约信息的为0) |
| dw_id | ut_ybdwdm | 单位代码(= YY_YBDWBMK.id) |
| tjsj | ut_rq16 | 体检时间 |
| tjrs | ut_sl10 | 检查人数 |
| tjje | ut_money | 体检金额 |
| sfje | ut_money | 实付金额 |
| qtje | ut_money | 其他费用 |
| 📅 djrq | ut_rq16 | 登记日期 |
| czyh | ut_czyh | 登记操作员 |
| xmfzr | ut_czyh | 项目负责人 |
| ⚠️ jlzt | ut_bz | 记录状态 团队：0:登记，1:开始体检，2:体检结束 |
| jfsj | ut_rq16 | 交费时间 |
| jfzt | ut_bz | 交费状态(0:未交费，1：待交费，2：已交费) |
| lb | ut_bz | 0散户，1团队 |
| memo | varchar(200) | 备注 |
| tdxz | ut_bz | (0:健康体检1:上岗前2:在岗期间3:离岗时4:应急5:复查) |
| sjtd | ut_xh12 | (上级团队序号(复查团队对应正常体检团队序号null为非复查团队)) |
| yyguid | uniqueidentifier | 保存当时预约GUID信息 |
| ystd | ut_xh12 | - |
| yxqkssj | ut_rq8 | 有效期开始时间 |
| yxqjssj | ut_rq8 | 有效期结束时间 |
| zffs | ut_dm2 | 支付方式 |
| jtid | ut_mc32 | 集团代码 |
| dzbzxx | ut_memo | 打折备注信息 |
| ffpjs | ut_bz | 分组收费标志 |

### 索引

`idx_tjsj`(tjsj), `idx_jfsj`(jfsj)

---

## TJ_TJQTFYK

**用途**: 体检其他费用用库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tdxh | ut_xh12 | 团队序号(TJ_TJTDK.xh) |
| fylb | ut_dm4 | 费用类别(TJ_TDQTFYLBK.id) |
| 🔗 sfdm | ut_xmdm | 收费小项目代码 |
| je | ut_money | 金额 |

### 索引

`idx_tdxh`(tdxh)

---

## TJ_TJRYK

**用途**: 体检人员库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号(=TJ_TJTDK.xh) |
| tjbh | ut_mc32 | 体检号 |
| 🔑 patid | ut_xh12 | 病人内码(SF_BRXXK.patid) |
| tjjl | text | 体检结论 |
| bjcf | varchar(255) | 保健处方序号集,格式 :　"01","02" |
| grxp | image | 个人的相片 |
| 🔗 ysdm | ut_czyh | 填写体检结论的医生代码 |
| pgsj | ut_rq16 | 填写体检结论的时间 |
| shys | ut_czyh | 体检评估审核的医生代码 |
| shsj | ut_rq16 | 体检评估审核的时间 |
| ⚠️ jlzt | ut_bz | 记录状态  0:未体检，1:体检中，2体检完成,3体检评估完成,4评估审核完成 |
| dybz | ut_bz | 打印标志:0未打印,1已打印 |
| sdzt | ut_bz | 人员锁定状态,0未锁定,1被锁定,除了锁定的医生其他医生不能修改 |
| sdys | ut_czyh | 锁定医生代码 |
| sdsj | ut_rq16 | 锁定时间 |
| grzlys | ut_czyh | 填写个人资料的医生 |
| grzlsj | ut_rq16 | 填写个人资料的时间 |
| kstjsj | ut_rq16 | 开始体检时间 |
| ffbz | ut_bz | 发放标志 |
| ffry | ut_czyh | 发放人员代码 |
| ffsj | ut_rq16 | 发放时间 |
| jsys | ut_czyh | 解说医生代码 |
| 📅 jsrq | ut_rq8 | 解说时间 |
| jsnl | text | 解说内容 |
| jslrry | ut_czyh | 解说录入人员 |
| jslrsj | ut_rq16 | 解说录入时间 |
| 📅 xchfrq | ut_rq8 | 下次回访时间 |
| shys | ut_czyh | 最后修改个人资料的医生 |
| shsj | ut_rq16 | 最后修改个人资料的时间 |
| jcjl | ut_bz | 正常体检0: 复查 1:正常  2:禁忌症3:其他疾病) |
| ffzq | ut_bz | 报告发放周期 |
| dzddybz | ut_bz | 导诊单打印标志 |
| dysj | ut_rq16 | 打印日期 |
| dyry | ut_czyh | 打印人员 |
| whjh | varchar(200) | 危害集合 |
| fzid | ut_dm12 | 分组代码 |
| tjlb_id | ut_ybdm | 对应人员体检分类 |
| dycs | ut_bz | 打印次数 |
| lxrxm | ut_name | 联系人姓名 |
| zs | text | - |
| djbz | ut_bz | 到检标志（0：未到检，1：到检，2：在检，3：离检） |
| djsj | ut_rq16 | 到检时间 |
| ljsj | ut_rq16 | 离检时间 |
| memo | varchar(32) | 增加memo字段 |
| zgl | numeric(10 | 总工龄 |
| jhgl | numeric(10 | 接害工龄 |
| whys | varchar(255) | 危害因素 |
| scbz | ut_bz | 上传标志 |
| tjjllb | ut_bz | 结论类别 |
| scbz | ut_bz | 上传标志(0-未上传，1-已上传) |
| jkzh | varchar(255) | 健康证号 |
| fcxh | ut_xh12 | 复查序号 |
| djlsh | ut_sjh | 体检人员到检的流水号 |
| 🔗 mdrdm | ut_czyh | 免单人（用于报表统计） |
| 🔗 shrdm | ut_czyh | 审核人（用于报表统计） |
| tjlsh | ut_sjh | 体检流水号（医保上传的中心流水号） |
| tjwcsj | ut_rq16 | 体检完成时间 |
| cffzxh | ut_xh12 | 处方分组序号 |

### 索引

`idx_tdxh`(tdxh), `idx_kstjsj`(kstjsj), `idx_patid`(patid), `idx_tjbh`(tjbh)

---

## TJ_TJGRZLK

**用途**: 体检个人资料库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号（TJ_TJRYK.xh） |
| grzl_id | ut_xmdm | 个人资料项目id ,TJ_GRZLXMK.id |
| zyxh | ut_xh9 | 值域序号(=TJ_ZYK.xh) |
| caption | ut_mc32 | 打印时显示的名称 |
| value | varchar(200) | 资料内容 |
| valuecap | varchar(200) | 资料内容的显示,zlx in[0,1,2]时，= value |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| memo | ut_memo | 备注 |

### 索引

`idx_ryxh`(ryxh)

---

## TJ_TJJBK

**用途**: 体检疾病库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| jbbm | ut_dm12 | 疾病编码(TJ_JBBMK.id) |

---

## TJ_HFJLK

**用途**: 体检回访记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| 📅 jhhfrq | ut_rq8 | 计划回访时间 |
| 📅 sjhfrq | ut_rq8 | 实际回访时间 |
| hfry | ut_czyh | 回访人员 |
| hfnl | text | 回访内容 |
| lrsj | ut_rq16 | 录入时间 |

### 索引

`idx_ryxh`(ryxh)

---

## TJ_TJSFXMK

**用途**: 体检收费项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号（=TJ_TJRYK.xh） |
| sf_id | ut_xmdm | 体检项目或成套ID |
| sl | ut_sl10 | 数量(-1减，1加) |
| ctbz | ut_bz | 成套标志(0简单项目，1成套项目) |
| jzbz | ut_bz | 记帐标志(0正常记录，1记帐记录（客人自己新增加的体检项目) |
| je | ut_money | 金额 |
| dzje | ut_money | 打折后金额 |
| ⚠️ jlzt | ut_bz | 记录状态  0:未体检，1:已体检 |
| memo | ut_memo | 备注 |
| czyh | ut_czyh | 操作员号，用来记录录入该项目的操作员 |
| dl_id | ut_xmdm | 体检大类代码 |
| lc_id | ut_xmdm | 临床项目代码 |
| zfbz | ut_bz | 自费标志 |
| fcbz | ut_bz | 复查标志 |

### 索引

`idx_ryxh`(ryxh)

---

## TJ_TJSFMXK

**用途**: 体检收费明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号（冗余字段，=TJ_TJTDK.xh） |
| ryxh | ut_xh12 | 人员序号（冗余字段，=TJ_TJRYK.xh） |
| tj_xh | ut_xh12 | 体检项目序号（含成套）(TJ_TJSFXMK.xh) |
| sf_id | ut_xmdm | 体检项目序号（分解到明细收费项目） |
| je | ut_money | 金额 |
| dzje | ut_money | 打折后金额 |
| zxks | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1负冲，2被负冲) |
| lb | ut_bz | 类别  0体检收费项目，1非体检收费项目 |
| hcxh | ut_xh12 | 红冲序号(TJ_TJSFMXK.xh) |
| cbyj | text | 初步意见 |
| cbyj2 | text | 用于保存结构化初步意见的文本 |
| 🔗 ysdm | ut_czyh | 写体检结果的医生代码,或者检验确认的操作员代码 |
| 📅 txrq | ut_rq16 | 写体检结果的日期 |
| tjbz | ut_bz | 体检标志 0未体检，1医技确认,2医技完成 |
| tjwclb | ut_bz | 体检完成类别 0普通，1医技，2强制结束,3自动放弃 |
| bgdh | ut_xh12 | 医技报告单号 |
| bglx | varchar(20) | 医技报告单类别 |
| sqdxh | ut_xh12 | 申请单序号 |
| memo | ut_memo | 备注 |
| shys | ut_czyh | 最后修改体检结果的医生 |
| shsj | ut_rq16 | 最后修改体检结果的时间 |
| bglx | varchar(20) | 报告类型 |
| bgdh | ut_xh12 | 报告单号 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| dl_id | ut_xmdm | 体检大类代码 |
| lc_id | ut_xmdm | 临床项目代码 |
| jzxmmc | text | 拒做项目 |
| lis_txm | varchar(32) | LIS系统中体检项目对应的条形码 |
| fqys | ut_czyh | 增加放弃医生字段 |
| txm | varchar(64) | 项目条形码 |
| tmdyys | ut_czyh | 条码打印医生字段 |
| txmdybz | ut_bz | 条形码打印标志，0-未打印，-1-已打印 |
| cxbz | ut_bz | 抽血确认标志，0-未确认，1-已确认 |
| cxsj | ut_rq16 | 抽血确认时间 |
| cxqrys | ut_czyh | 抽血确认人员 |

### 索引

`idx_ryxh`(ryxh), `idx_tj_xh`(tj_xh), `idx_tdxh`(tdxh), `idx_bgdh`(bgdh,bglx), `idx_hcxh`(hcxh)

---

## TJ_TJCBJYK

**用途**: 体检初步意见库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| sfmx_xh | ut_xh12 | 体检收费明细序号(= TJ_TJSFMXK.xh) |
| cbyjbm | ut_dm12 | 初步意见编码(TJ_JBBMK.id) |

### 索引

`idx_ryxh`(ryxh), `idx_sfmx_xh`(sfmx_xh)

---

## TJ_TJXMK

**用途**: 体检项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号（冗余字段，=TJ_TJTDK.xh） |
| ryxh | ut_xh12 | 人员序号（冗余字段，=TJ_TJRYK.xh） |
| sfmx_xh | ut_xh12 | 体检收费明细序号(= TJ_TJSFMXK.xh) |
| tjxm_id | ut_xmdm | 体检项目代码(= TJ_XMK.id) |
| 🔗 ysdm | ut_czyh | 体检医生代码 |
| ⚠️ jlzt | ut_bz | 记录状态 (0正常，1红冲，2被红冲) |
| tjbz | ut_bz | 体检标志 0未体检，1已体检 |
| memo | ut_memo | 备注 |

### 索引

`idx_ryxh`(ryxh), `idx_sfmx_xh`(sfmx_xh)

---

## TJ_TJXMJGK

**用途**: 体检项目结果库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号（冗余字段，=TJ_TJTDK.xh） |
| ryxh | ut_xh12 | 人员序号（冗余字段，=TJ_TJRYK.xh） |
| tjxm_xh | ut_xh12 | 体检项目序号(= TJ_TJXMK.xh) |
| zyxh | ut_xh9 | 值域序号(=TJ_ZYK.xh) |
| caption | ut_mc32 | 打印时显示名称 |
| value | varchar(200) | 体检结果 |
| valuecap | varchar(200) | 体检结果的显示名称，当zlx=0,1,2时，=value |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |

### 索引

`idx_ryxh`(ryxh), `idx_tjxm_xh`(tjxm_xh)

---

## TJ_RYLBK

**用途**: (体检人员类别库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 类别代码 |
| name | ut_mc32 | 类别名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |

---

## TJ_CZRYLBK

**用途**: (体检操作员类别库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 类别代码 |
| name | ut_mc32 | 类别名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| dyrylb | varchar(100) | 对应人员类别集合("001","002"...) |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |

---

## TJ_CZYK

**用途**: (体检操作人员库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 职工编码 |
| 🔗 lbdm | ut_dm4 | 类别代码 |

---

## TJ_TJXDF

**用途**: 体检协定方


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sf_id | ut_xmdm | id |
| mc | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态  0:有效，1:无效 |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## TJ_TJXDFMX

**用途**: 体检协定方明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ct_id | ut_xmdm | 协定方代码 |
| sf_id | ut_xmdm | 收费小项目代码 |
| sl | ut_sl10 | 数量 |
| ⚠️ jlzt | ut_bz | 记录状态  0:有效，1:无效 |
| memo | ut_memo | 备注 |

---

## TJ_JCJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_kmdm | id码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0:有效1：作废) |
| tdxz | ut_bz | 团队性质(0:健康体检1:上岗前2:在岗期间3:离岗时4:应急5:复查) |
| memo | ut_memo | - |
| fcbz | ut_bz | 复查标志0:不用复查 1：需要复查 |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## TJ_GZK

**用途**: (工种库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 工种代码 |
| name | ut_mc32 | 工种名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |

---

## TJ_GZZYWHDYK

**用途**: (工种职业危害对应库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 gzdm | ut_ksdm | 工种代码 |
| zywhys | ut_ksdm | 职业危害因素 |

---

## TJ_ZYWHLBK

**用途**: 职业危害类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

---

## TJ_ZYWHBMK

**用途**: 职业危害编码库库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | ut_dm4 | 类别(=TJ_ZYWHLB.lb) |
| 🔑 id | ut_dm12 | 代码 |
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

---

## TJ_CHECKJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 体检人员patid |
| 🔗 gzdm | ut_dm4 | 工种代码(TJ_GZK.id) |
| jlid | ut_dm4 | 检查结论代码id(TJ_JCJLK.id) |
| 🔗 whdm | ut_dm4 | 危害代码(TJ_ZYWHBMK.id) |
| memo | ut_memo | - |
| create | index | - |
| create | index | - |

---

## TJ_DWFZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fzid | ut_dm12 | 设置分组id |
| fzname | ut_mc32 | 设置分组名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dw_id | ut_ybdwdm | 单位id |
| sybz | ut_bz | 使用标志(0:自动分组使用1：手动分组使用) |
| ⚠️ jlzt | ut_bz | 纪录状态(0:有效1：作废) |
| fzsm | ut_mc64 | 分组说明 |
| memo | ut_memo | 备注 |
| cxyj | text | - |
| zyd_rtm | ut_memo64 | 增加指引单摸板文件设置 |
| whys | varchar(500) | 危害因素代码集合 |
| create | index | - |
| create | index | - |

---

## TJ_FZXMDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fz_xh | ut_xh12 | 分组序号 |
| fzid | ut_dm12 | 分组id |
| dw_id | ut_ybdwdm | 单位id |
| sf_id | ut_xmdm | 体检项目或成套ID |
| sl | ut_sl10 | 数量 |
| ctbz | ut_bz | 成套标志(0简单项目，1成套项目) |
| je | ut_money | 金额 |
| ⚠️ jlzt | ut_bz | 记录状态  0:有效，1:作废 |
| memo | ut_memo | 备注 |
| dl_id | ut_xmdm | 体检大类代码 |
| lc_id | ut_xmdm | 临床项目代码 |
| txh | ut_xh12 | 退序号 |

---

## TJ_TJFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| flmc | ut_mc64 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dllname | ut_mc64 | 对应的dll文件名称 |
| procname | ut_mc64 | 对应类别的引出函数 |
| ⚠️ jlzt | ut_bz | 0:有效 1：作废 |
| memo | ut_memo | 备注 |

---

## TJ_TLFLDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 fldm | ut_ybdm | 分类代码 |
| dl_id | ut_xmdm | 体检大类代码 |
| ⚠️ jlzt | ut_bz | 0:有效 1：作废 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## TJ_SUBMENU


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔗 subdm | ut_menu | 对应组菜单代码 |
| submc | ut_mc32 | 对应组菜单名称 |
| ⚠️ jlzt | ut_bz | 0有效 1：无效 |
| memo | ut_memo | - |
| if | not | - |

---

## TJ_SUBMENUMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| subxh | ut_xh12 | 上级菜单xh |
| caption | ut_mc32 | 菜单显示名称 |
| dllname | ut_mc32 | dll名称 |
| procname | ut_mc32 | 引出函数名 |
| ⚠️ jlzt | ut_bz | 0:有效 1：无效 |
| memo | ut_memo | - |
| if | not | - |

---

## TJ_MENUQXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| subxh | ut_xh12 | 对应菜单sub序号 |
| mxxh | ut_xh12 | 对应明细序号 |
| 🔗 zgdm | ut_czyh | 需要设置的操作员号 |
| enabled | ut_bz | 0:可以使用1：不能使用 |
| memo | ut_memo | 备注信息 |
| if | not | - |

---

## TJ_TSXMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sf_id | ut_xmdm | 收费对应项目代码 |
| sum_sl | int | 总限制数量 |
| memo | ut_memo | 备注说明 |

---

## TJ_YYDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| id_guid | uniqueidentifier | 本次预约的唯一码是一个guid类型 |
| dw_id | ut_ybdwdm | 单位代码 |
| dw_mc | ut_mc32 | 单位名称 |
| sf_id | ut_xmdm | 设置的套餐 |
| rs | ut_sl10 | 所选套餐人数 |
| viprs | ut_sl10 | 所选包含vip人数 |
| tsbz | ut_bz | 0:不含有特殊项目 1:本身含有特殊项目,2:单独加的特殊项目 |
| yylb | ut_bz | 0 指定日期预约 1:指定时间段预约 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 录入操作员 |
| sdbz | ut_bz | 并发问题,0:没有锁定 1:已经被锁定 |
| sdczyh | ut_czyh | 锁定操作员 |
| memo | ut_memo | 备注 |
| sjvalue | varchar(500) | 存储时间 |

---

## TJ_YYTSXMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yyxh | ut_xh12 | TJ_YYDJK.xh |
| sf_id | ut_xmdm | 设置的特殊项目代码 |
| rs | ut_sl10 | 人数 |
| memo | ut_memo | 备注 |
| tsbz | ut_bz | 1:本身含有特殊项目,2:单独添加的特殊项目 |

---

## TJ_YYAPK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yyxh | ut_xh12 | TJ_YYDJK.xh |
| 📅 yyrq | ut_rq8 | 预约日期 |
| sf_id | ut_xmdm | 项目代码 |
| aprs | ut_sl10 | 针对sf_id当前日期安排的人数 |
| apvip | ut_sl10 | 安排的Vip人数 |
| memo | ut_memo | 备注 |
| apzt | ut_bz | 1:预约测试,2:已预约安排 |
| yylcid | ut_dm2 | - |

---

## TJ_TJSJQKK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 rq | ut_rq8 | 日期 |
| dw_id | ut_ybdwdm | 单位 |
| zrs | ut_sl10 | 当天该单位安排总人数 |
| sjtjrs | ut_sl10 | 实际当天体检人数 |

---

## TJ_DWFWWHK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 dwdm | ut_ybdwdm | 单位代码 |
| tjsj | ut_rq16 | 体检时间 |
| zfy | ut_money | 总费用 |
| ifdz | ut_bz | 是否打折（0：否，1：是） |
| ifsmzx | ut_bz | 是否上门咨询 |
| ifysz | ut_bz | 是否已收账 |
| ifhz | ut_bz | 是否汇总 |
| hzmemo | varchar(100) | 汇总情况 |

---

## TJ_DWYLJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 单位序号(TJ_DWFWWHK.xh) |
| cwjzje | ut_money | 财务进账金额 |
| tjsyje | ut_money | 体检使用金额 |
| jlry | ut_name | 记录人员 |
| jlsj | ut_rq16 | 记录时间 |
| create | index | - |

---

## TJ_DWXMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 单位序号(TJ_DWFWWHK.xh) |
| 🔗 xmdm | ut_xmdm | 代码 |
| xmgs | ut_sl10 | 个数 |
| bz | ut_bz | - |
| create | index | - |

---

## TJ_TJJZXMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号（TJ_TJRYK.xh） |
| sfmx_xh | ut_xh12 | 体检收费明细库序号（TJ_TJSFMXK.xh） |
| jzxmxh | ut_xh12 | 拒做项目序号（TJ_ZYK.xh） |
| create | clustered | - |
| create | index | - |

---

## TJ_TDDMZJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 lbdm | ut_dm4 | 其他费用类别代码（TJ_TDQTFYLBK.id） |
| 🔗 zjdm | ut_dm4 | 专家代码 |
| zjmc | ut_name | 专家姓名 |
| ⚠️ jlzt | ut_bz | 记录状态（0有效 1停用） |
| py | ut_py | - |
| wb | ut_py | - |
| create | index | - |

---

## TJ_TJQTFYMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| tdxh | ut_xh12 | - |
| ryxh | ut_xh12 | - |
| 🔗 fylbdm | ut_dm4 | 其他费用类别代码（TJ_TDQTFYLBK.id） |
| 🔗 sfdm | ut_xmdm | 收费小项目代码 |
| 🔗 zjdm | ut_dm4 | 专家代码 |
| je | ut_money | 金额 |
| jfbz | ut_bz | 计费标志（0：普通 1：记账 2：自费） |
| create | index | - |
| create | index | - |
| create | index | - |

---

## TJ_YYQTFYMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| tdxh | ut_xh12 | - |
| ryxh | ut_xh12 | - |
| 🔗 fylbdm | ut_dm4 | 其他费用类别代码（TJ_TDQTFYLBK.id） |
| 🔗 sfdm | ut_xmdm | 收费小项目代码 |
| 🔗 zjdm | ut_dm4 | 专家代码 |
| je | ut_money | 金额 |
| jfbz | ut_bz | 计费标志（0：普通 1：记账 2：自费） |
| create | index | - |
| create | index | - |
| create | index | - |

---

## TJ_TJDWZNFZK

**用途**: 体检单位智能分组库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| znxh | ut_xh9 | 模板序号，TJ_DWFZK.xh |
| xbbz | ut_bz | 性别标志(0男女都可使用，1仅男性可用，2仅女性可用) |
| nlbz | ut_bz | 年龄标志,0表示本记录跟年龄无关，1表示本记录跟年龄有关 |
| nlxx | ut_bz | 年龄下限(nlbz=1有效) |
| nlsx | ut_bz | 年龄上限(nlbz=1有效) |
| hybz | ut_bz | 婚姻标志,0表示通用，1表示未婚，2表示已婚 |
| zlbz | ut_bz | 组类标志,0表示与组类无关，1-4分别表示1-4组 |
| create | index | - |

---

## TJ_BDZXMK

**用途**: 体检不打折项目设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xmid | ut_bz | 项目代码 |
| xmbz | ut_bz | 项目标志(0-收费小项目,1-临床项目) |
| ⚠️ jlzt | ut_bz | 记录状态(0-有效,1-停用) |
| memo | ut_bz | 备注 |

---

## TJ_TJJGDB

**用途**: 体检结论对比库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| tdxh | ut_xh9 | 团队序号 |
| ryxh | ut_xh9 | 人员序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| dl_id | ut_xmdm | 体检大类代码 |
| sf_id | ut_xmdm | 收费项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| tjjg_old | varchar(800) | 上次体检结果 |
| tjjg_new | varchar(800) | 本次体检结果 |

---

## TJ_TJRYXXK

**用途**: 体检人员信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| zgl | numeric(10 | 总工龄 |
| jhgl | numeric(10 | 接害工龄 |
| whys | varchar(255) | 危害因素 |

---

## TJ_TJBJCFK

**用途**: 体检人员保健处方库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| bjcf | varchar(255) | 保健处方编码(TJ_JBBMK.id) |
| nl | text | 内容 |

---

## TJ_WHYSK

**用途**: 危害因素库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| whid | ut_xmdm | 危害因素代码 |
| whmc | ut_mc16 | 危害因素名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |
| whflid | ut_dm4 | TJ_WHYSFLK.id |

---

## TJ_WHXMK

**用途**: 自定义组类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| whid | ut_xmdm | 危害因素代码 |
| sf_id | ut_xmdm | 收费项目 |
| lc_id | ut_xmdm | 临床项目 |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1:作废 |
| memo | ut_memo | 备注 |
| if | not | - |

---

## TJ_TJZLK

**用途**: 自定义组类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zlxh | ut_xh12 | 组类序号 |
| zlid | ut_xmdm | 组类代码 |
| zlmc | ut_mc64 | 组类名称 |
| dw_id | ut_ybdwdm | 单位代码 |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1:作废 |
| memo | ut_memo | 备注 |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## TJ_TJJLK

**用途**: 体检结论代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ryxh | ut_xh12 | 人员序号 |
| xmxh | ut_xh12 | 项目序号(0:TJ_TJSFMXK ,1: SF_YJJGK, 2:SF_JCJGK) |
| 🔗 jldm | varchar(20) | 结论代码 |
| jlmc | varchar(1000) | 结论名称 |
| lb | ut_bz | 系统标志(0：体检项目1：检验2：检查) |

---

## TJ_NTJGRZLK

**用途**: 体检个人资料年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号（TJ_TJRYK.xh） |
| grzl_id | ut_xmdm | 个人资料项目id ,TJ_GRZLXMK.id |
| zyxh | ut_xh9 | 值域序号(=TJ_ZYK.xh) |
| caption | ut_mc32 | 打印时显示的名称 |
| value | varchar(200) | 资料内容 |
| valuecap | varchar(200) | 资料内容的显示,zlx in[0,1,2]时，= value |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## TJ_NTJJBK

**用途**: 体检疾病年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| jbbm | ut_dm12 | 疾病编码(TJ_JBBMK.id) |

---

## TJ_NTJCBJYK

**用途**: 体检初步意见年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号(TJ_TJRYK.xh) |
| sfmx_xh | ut_xh12 | 体检收费明细序号(= TJ_TJSFMXK.xh) |
| cbyjbm | ut_dm12 | 初步意见编码(TJ_JBBMK.id) |
| create | clustered | - |
| create | index | - |

---

## TJ_NTJXMJGK

**用途**: 体检项目结果年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号（冗余字段，=TJ_TJTDK.xh） |
| ryxh | ut_xh12 | 人员序号（冗余字段，=TJ_TJRYK.xh） |
| tjxm_xh | ut_xh12 | 体检项目序号(= TJ_TJXMK.xh) |
| zyxh | ut_xh9 | 值域序号(=TJ_ZYK.xh) |
| caption | ut_mc32 | 打印时显示名称 |
| value | varchar(200) | 体检结果 |
| valuecap | varchar(200) | 体检结果的显示名称，当zlx=0,1,2时，=value |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |
| create | clustered | - |
| create | index | - |

---

## TJ_NTJXMK

**用途**: 体检项目年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号（冗余字段，=TJ_TJTDK.xh） |
| ryxh | ut_xh12 | 人员序号（冗余字段，=TJ_TJRYK.xh） |
| sfmx_xh | ut_xh12 | 体检收费明细序号(= TJ_TJSFMXK.xh) |
| tjxm_id | ut_xmdm | 体检项目代码(= TJ_XMK.id) |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，红冲，被红冲) |
| memo | ut_memo | 备注 |
| 🔗 ysdm | ut_czyh | 体检医生代码 |
| tjbz | ut_bz | 体检标志0未体检，已体检 |
| create | clustered | - |
| create | index | - |

---

## TJ_NTJSFXMK

**用途**: 体检收费项目年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号（=TJ_TJRYK.xh） |
| sf_id | ut_xmdm | 体检项目或成套ID |
| sl | ut_sl10 | 数量(-1减，加) |
| ctbz | ut_bz | 成套标志(0简单项目，成套项目) |
| je | ut_money | 金额 |
| dzje | ut_money | 打折后金额 |
| ⚠️ jlzt | ut_bz | 记录状态 0:未体检，:已体检 |
| memo | ut_memo | 备注 |
| jzbz | ut_bz | 记帐标志(0正常记录，记帐记录（客人自己新增加的体检项目) |
| dl_id | ut_xmdm | 体检大类代码 |
| lc_id | ut_xmdm | 临床项目代码 |
| czyh | ut_czyh | 操作员号，用来记录录入该项目的操作员 |
| zfbz | ut_bz | 自费标志 |
| fcbz | ut_bz | 复查标志 |
| create | clustered | - |

---

## TJ_NTJSFMXK

**用途**: 体检收费明细年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| tdxh | ut_xh12 | - |
| ryxh | ut_xh12 | - |
| tj_xh | ut_xh12 | - |
| sf_id | ut_xmdm | - |
| je | ut_money | - |
| dzje | ut_money | - |
| zxks | ut_ksdm | - |
| ⚠️ jlzt | ut_bz | - |
| hcxh | ut_xh12 | - |
| cbyj | text | - |
| 🔗 ysdm | ut_czyh | - |
| 📅 txrq | ut_rq16 | - |
| tjbz | ut_bz | - |
| tjwclb | ut_bz | - |
| memo | ut_memo | - |
| lb | ut_bz | - |
| bgdh | ut_xh12 | - |
| bglx | varchar | - |
| jcbz | ut_bz | - |
| cbyj2 | text | - |
| sqdxh | ut_xh12 | - |
| shys | ut_czyh | - |
| shsj | ut_rq16 | - |
| bgzt | ut_bz | - |
| txzt | ut_bz | - |
| dl_id | ut_xmdm | - |
| lc_id | ut_xmdm | - |
| jzxmmc | text | - |
| fqys | ut_czyh | - |
| txm | varchar | - |
| tmdyys | ut_czyh | 条码打印医生字段 |
| txmdybz | ut_bz | 条形码打印标志，0-未打印，-1-已打印 |
| cxbz | ut_bz | 抽血确认标志，0-未确认，1-已确认 |
| cxsj | ut_rq16 | 抽血确认时间 |
| cxqrys | ut_czyh | 抽血确认人员 |
| create | clustered | - |
| create | nonclustered | - |
| create | nonclustered | - |
| create | nonclustered | - |
| create | nonclustered | - |

---

## TJ_QYZTK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 ksrq | ut_rq16 | 迁移开始日期 |
| 📅 jsrq | ut_rq16 | 迁移结束日期 |
| ⚠️ jlzt | ut_bz | 记录状态(0：迁移开始,1：迁移结束) |

---

## TJ_WHYSFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| ⚠️ jlzt | ut_bz | 0:有效,1:作废 |
| memo | ut_memo | - |
| create | nonclustered | - |
| create | nonclustered | - |

---

## TJ_JLFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| ⚠️ jlzt | ut_bz | 0:有效,1:作废 |
| memo | ut_memo | - |
| create | nonclustered | - |
| create | nonclustered | - |

---

## TJ_TJRYJLK

**用途**: 体检人员记录库 用于维护人员结构化结论


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ryxh | ut_xh12 | 人员序号 |
| xmxh | ut_xh12 | 项目序号(0:TJ_TJSFMXK ,1: SF_YJJGK, 2:SF_JCJGK) |
| jldmjh | varchar(255) | 结论代码集合  （每个明细可能选择多个结论，因为可能有多个初步意见，为后面做自动生成结论用） |
| 🔗 jlfldm | ut_dm4 | 结论分类代码 |
| jlflmc | ut_mc64 | 结论分类名称 |
| jlmc | varchar(1000) | 结论名称 |
| whysjh | varchar(255) | 危害因素集合  （自己选择） |
| lb | ut_bz | 系统标志(0：体检项目1：检验2：检查) |

---

## TJ_ZPYJK

**用途**: 总评意见库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 意见代码 |
| title | ut_mc64 | 标题 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| nl | text | 内容 |
| lb | ut_bz | 类别 (0-问候语，1-结束语，2-健康建议) |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1:无效 |

---

## TJ_TJTDZPK

**用途**: 体检团队总评库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tdxh | ut_xh12 | 团队序号 |
| rylb | varchar(255) | 过滤掉的人员类别 |
| why | text | 问候语 |
| jsy | text | 结束语 |
| jkjy | text | 健康建议 |
| tjbz | ut_bz | 团检标志（报告生成标志）0-未生成，1-已生成 |
| create | clustered | - |

---

## YK_GHDWDMK

**用途**: 供货单位代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ghdwdm | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| khyh | ut_mc64 | 开户银行 |
| yhzh | ut_mc32 | 银行账号 |
| addr | ut_mc64 | 地址 |
| zip | ut_dm12 | 邮政编码 |
| lxr | ut_name | 联系人 |
| lxdh | ut_mc16 | 联系电话 |
| mail | ut_mc32 | 邮件地址 |
| ⚠️ jlzt | ut_bz | 0：有效记录 1:停用 |
| memo | ut_memo | memo |
| 🔗 cggsdm | ut_ghdwdm | YK_YPCGJKHZK.cggsdm |
| cgptid | ut_ksdm | YK_YPCGPTDMK.cgptid |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YK_CJDMK

**用途**: 厂家代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_cjdm | 厂家代码 |
| name | ut_mc32 | 厂家名称 |
| py | ut_py | - |
| wb | ut_py | - |
| dq_id | ut_dqdm | 地区 |
| dq_mc | ut_mc32 | 地区代码 |
| ⚠️ jlzt | ut_bz | 0:有效，1：停用 |
| memo | ut_memo | - |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YK_YPFLDLK

**用途**: (药品分类大类)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_fldm | 分类代码 |
| name | ut_mc32 | 分类名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| color | ut_color | color |
| memo | ut_memo | memo |
| ddl_id | ut_fldm | 大大类代码 YK_YPFLDDLK.id |

---

## YK_YPFLK

**用途**: (药品分类库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_fldm | 代码 |
| name | ut_mc32 | 名称 |
| fl_id | ut_fldm | 所属分类 |
| fl_mc | ut_mc16 | 所属分类名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| memo | ut_memo | memo |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YK_YPJXK

**用途**: (药品剂型库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_jxdm | 剂型代码 |
| name | ut_mc16 | 剂型名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| color | ut_color | color |
| bz | ut_bz | 标志  0：西药剂型 1：中药剂型 |
| memo | ut_memo | memo |
| fzbz | ut_bz | 剂型分组 |
| zxcbz | ut_bz | 中西草标志(0全部1西药2中药3草药) |

---

## YK_YPLYK

**用途**: (药品来源库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_fldm | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| memo | ut_memo | memo |

---

## YK_YPLCMLK

**用途**: (临床目录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | idm |
| ypmc | ut_mc64 | 药品名称 |
| xwmc | ut_mc32 | 英文名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| ypjx | ut_jxdm | 药品剂型 |
| ggdw | ut_unit | 规格单位 |
| ⚠️ jlzt | ut_bz | 0:有效，1：停用 |
| ylm | varchar(16) | 药理名 |
| memo | ut_memo | memo |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YK_YPGGMLK

**用途**: (规格目录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | idm |
| ypmc | ut_mc64 | 药品名称 |
| yplh | ut_kmdm | 归类科目(01,02,03) |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypdm1 | ut_xmdm | 药品代码1 |
| ypdm2 | ut_xmdm | 药品代码2 |
| py | ut_py | py |
| wb | ut_py | wb |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 lc_idm | ut_xh9 | 临床药品代码 |
| 🔗 jxdm | ut_jxdm | 剂型代码 |
| 🔗 fldm | ut_fldm | 分类代码 |
| zxdw | ut_unit | 最小单位 |
| kcsl | ut_sl14 | 库存数量 |
| ggdw | ut_unit | 规格单位 |
| ggxs | ut_dwxs | 规格系数 |
| kcsx | ut_sl10 | 库存上限 |
| kcxx | ut_sl10 | 库存下限 |
| ⚠️ tybz | ut_bz | 停用标志  0：在用 1：停用 |
| fysm | ut_memo | 服用说明 |
| cfsm | ut_memo | 存放说明 |
| memo | ut_memo | memo |

### 索引

`idx_ypdm`(ypdm), `idx_py`(py), `idx_wb`(wb), `idx_lc_idm`(lc_idm)

---

## YK_KCBJK

**用途**: (库存报警库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| kcsx | ut_sl10 | 库存上限 |
| kcxx | ut_sl10 | 库存下限 |
| sxbl | ut_sl10 | 生成库存上限的比例系数(日平均消耗量*sxbl) |
| xxbl | ut_sl10 | 生成库存下限的比例系数(日平均消耗量*xxbl) |
| zdbz | ut_bz | 自动生成高低储标志(0：不自动生成，1：自动生成) |
| zjcgsl | ut_sl10 | 最佳采购数量，用来生成采购单采购量 |
| memo | ut_memo | memo |
| zjqlsl | ut_sl10 | - |

---

## YK_YPCDMLK

**用途**: (产地目录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | idm |
| 🔗 gg_idm | ut_xh9 | gg_idm |
| 🔗 lc_idm | ut_xh9 | lc_idm |
| yplh | ut_kmdm | 药品类号(01,02,03) |
| ypmc | ut_mc64 | 药品名称(商品名) |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypdm1 | ut_xmdm | 药品代码1 |
| ypdm2 | ut_xmdm | 药品代码2 |
| py | ut_py | - |
| wb | ut_py | - |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 jxdm | ut_jxdm | 剂型代码 |
| 🔗 fldm | ut_fldm | 分类代码 |
| zxdw | ut_unit | 最小单位 |
| ggdw | ut_unit | 规格单位 |
| ggxs | ut_dwxs | 规格系数 |
| 🔗 cjdm | ut_cjdm | 厂家代码 |
| cjmc | ut_mc32 | 厂家名称 |
| yxq | int | 缺省有效期(月份为单位) |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| jhdw | ut_unit | 进货单位 |
| jhxs | ut_dwxs | 进货系数 |
| mzdw | ut_unit | 门诊单位 |
| mzxs | ut_dwxs | 门诊系数 |
| zydw | ut_unit | 住院单位 |
| zyxs | ut_dwxs | 住院系数 |
| ylsj | ut_money | 零售价(药库单位) |
| ypfj | ut_money | 批发价(药库单位) |
| mrjj | ut_money | 默认进价(药库单位) |
| sxjg | ut_money | 上限价格(药库单位) |
| zfbz | ut_bz | 自费标志     0：不自费 1：自费 |
| zfbl | ut_zfbl | 自费比例 |
| zyzfbz | ut_bz | 住院自费标志 0：不自费 1：自费 |
| zyzfbl | ut_zfbl | 住院自费比例 |
| gzbz | ut_bz | 贵重药品标志  0:普通1：贵重 |
| tsbz | ut_bz | 特殊药品标志  YK_TSBZK.id |
| ljlybz | ut_bz | 累计领药标志0:普通(按次取整 ) 1：当日累计(按天取整) 2：逐日累计(累计取药) 3：按实际发 |
| psbz | ut_bz | 皮试标志0：普通     1：皮试(有时间限制) 2：皮试(永久有效) |
| ⚠️ tybz | ut_bz | 停用标志 0:正常 1：停用 |
| qzbz | ut_bz | 取整标志 0：按次取整 1：按天取整 |
| ybxzbz | ut_bz | 医保限制标志 0：正常，1：限制使用 |
| ybkzbz | ut_bz | 医保控制标志 0：正常，1：控制使用 |
| ypkl | numeric(5 | 默认扣率 |
| zbbz | ut_bz | 招标标志0：不招标，1市招标，2区招标，3院招标, 4省招标 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| zmlb | ut_dm2 | 帐目类别YK_ZMLBK.id |
| ghdw_id | ut_ghdwdm | 供货单位代码 |
| ghdw_mc | ut_mc32 | 供货单位名称 |
| yply | ut_dm2 | 药品来源YK_YPLYK.id |
| pzwh | ut_mc64 | 批准文号 |
| gmpbz | ut_bz | GMP标志0不是1是 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| mrzbj | ut_money | 默认招标价 |
| zbqh | ut_mc32 | 招标期号 |
| zbdw | ut_mc64 | 招标单位 |
| ekdw | ut_unit | 儿科单位 |
| ekxs | ut_dwxs | 儿科系数 |
| flzfbz | ut_bz | 门诊分类自负标志 |
| zyflzfbz | ut_bz | 住院分类自负标志 |
| dffbz | ut_bz | 单复方标志(1处理单复方，其他不处理) |
| memo | varchar(200) | 医保适应症说明 |
| 🔗 dydm | varchar(32) | 对应代码 |
| isdy | ut_bz | 是否对应	0否,1是 |
| babz | ut_bz | 是否备案标志 0否,1是 |
| qjyybz | ut_bz | 是否抢救用药标志 0否,1是 |
| otcbz | ut_bz | 是否OTC标志 0否,1是 |
| lgypbz | ut_bz | 是否临购药品标志 0否,1是 |
| bxbz | ut_bz | 报销标志 1 可报 2 不可报 3 部分报 4 适应症 |
| zbm | ut_xmdm | 自编码, mit,2oo4-12-28,广州用 |
| syfw | ut_bz | 使用范围(0 全院使用 1自费使用 2医保使用) |
| syzbz | ut_bz | 适应症用药标志(0 |
| hybz | ut_bz | 同规格是否允许自动换药标志(0允许1不允许) |
| yzglbz | ut_bz | 医嘱管理标志(0：普通1：医嘱录入时不显示 2：不用于长期医嘱) |
| htbz | ut_bz | 合同标志 0非合同药品 1合同药品 |
| xsbz | ut_bz | 稀释标志(0 |
| scypjj | ut_money | 上次药品进价 |
| isjstj | ut_bz | 是否计时标志 (0 否 1是) |
| 📅 tjksrq | ut_rq16 | 统计开始日期 |
| 📅 tjjsrq | ut_rq16 | 统计结束日期 |
| tjts | int | 统计天数 |
| zglsj | ut_money | 最高零售价 |
| isqfkz | ut_bz | 欠费控制标志(0不控制1控制) |
| sjzjbz | ut_bz | 顺加作价标志 |
| ypsms | varchar(250) | 药品说明书扫描文件名 |
| pybbz | ut_bz | 省医保标志 |
| pgfbz | ut_bz | 省公费标志 |
| sybbz | ut_bz | 市医保标志 |
| sgfbz | ut_bz | 市公费标志 |
| abc | ut_dm2 | 药品ABC属性 |
| jgyj | ut_mc64 | 价格依据 |
| cfyp | ut_bz | 药品拆分属性 |
| gfmc | ut_mc32 | 公费名称 |
| ybmc | ut_mc32 | 医保名称 |
| gfbz | ut_mc16 | 公费标志，手工输入 |
| ybfydj | varchar(3) | 医保费用等级 |
| zbybz | ut_bz | 药品自备属性(0否 1是) |
| cybbz | ut_bz | 药品草药包标志: 0否 1是 |
| zbm | ut_xmdm | 自编码, mit,2oo4-12-28,广州用 |
| govprice | ut_money | 政府指导价,重医用 |
| cfyp | ut_bz | 拆分属性 可拆分为0,不可拆分为1,重医用 |
| 🔗 pwdydm | ut_bz | 配伍对应代码 2007-1-11 |
| dbcybz | ut_bz | 是否为打包草药 0否1是 |
| slxbz | ut_bz | 省离休标志 |
| islcjsyp | ut_bz | 是否零差结算药品(0否1是) |
| tsypglbz | ut_bz | 特殊药品管理标志 0 普通管理 1贵重药品管理系统 |
| tsypcgfs | ut_bz | 特殊药品采购方式 1 定量 2 定期 |
| gybz | ut_dm2 | 公药标志 0 普通 1公药 |
| bqdjbz | ut_dm2 | 病区单据标志  0 普通 1片剂针发 2 针剂片发 |
| lcdw1 | ut_unit | 临床单位1 |
| lcxs1 | ut_dwxs | 临床系数1 |
| pzwhxq | datetime | 批准文号有效期 |
| tbid | int | 药品同步代码 |
| basicdrug_flag | int | 国家基本药物目录 0否 1是 |
| jhsyyp_flag | ut_bz | 计划生育药品标志 0 非计划生育药品 1计划生育药品 |
| kjhyp_flag | ut_bz | 抗结核药品标志 0 非抗结核药品 1抗结核药品 |
| mzlybz | ut_bz | 门诊领药标志0:普通(按剂量×频次×天数 ) 1：按次取整（每次用药取整） |
| cfsm | ut_memo | 存放说明 |
| mzbz | int | 门诊标志  (0:不使用,1:使用) |
| jzbz | int | 急诊标志  (0:不使用,1:使用) |
| mzysz_bz | ut_bz | 门诊医生站提示标志 0不提示 1仅提示 2提示并拒绝 |
| mzysz_nr | varchar(100) | 门诊医生站提示内容 |
| djbz | ut_bz | - |
| mzysz_mrjl | ut_bz | 门诊医生站默认输入单位  0最小单位 1剂量单位 |
| tsyfdybz | ut_bz | 特殊用法打印标志 |
| tsyfdymemo | varchar(128) | 特殊用法打印内容 |

### 索引

`idx_ypdm`(ypdm), `idx_py`(py), `idx_wb`(wb), `idx_gg_idm`(gg_idm), `idx_lc_idm`(lc_idm)

---

## YK_YPYFDYK

**用途**: (药库)药品用法对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | idm |
| ypyf | ut_dm2 | ZY_YPYFK.id |
| 🔗 pcdm | ut_dm2 | ZY_YZPCK.id |
| ypjl | ut_sl10 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，2门诊单位，3住院单位) |
| ts | int | 天数 |
| ypsl | ut_sl10 | 药品数量 |
| xtlb | ut_bz | 系统类别(0门诊，1住院，2全院) |
| zyxtlb | ut_bz | 住院系统类别（选择住院系统时用，0：全部，1：个人，2：科室，3：病区） |
| 🔗 zylbdm | varchar(12) | 住院系统类别代码（选择住院系统时用，zyxtlb=0：该字段不用，zyxtlb=1：操作员号，zyxtlb=2：科室代码，zyxtlb=3：病区代码） |

### 索引

`YK_YPYFDYK_index`(idm, xtlb,zyxtlb,zylbdm)

---

## YK_YPBLK

**用途**: (药品别名库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 规格idm |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| zfbz | ut_bz | 自费标志 |
| zfbl | ut_zfbl | 自费比例 |
| yhbz | ut_bz | 优惠标志 0：不优惠 1：优惠 |
| yhbl | ut_zfbl | 优惠比例 |
| memo | ut_memo | memo |

---

## YK_YPBMK

**用途**: (药品别名库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 产地idm |
| bmmc | ut_mc32 | 别名 |
| 🔗 ypdm | ut_dm12 | 别名代码 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | memo |

### 索引

`idx_py`(py), `idx_wb`(wb), `idx_ypdm`(ypdm)

---

## YK_YKZKC

**用途**: (药库总库存)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 药库代码 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| kcsl | ut_sl10 | 库存数量 |
| lsje | ut_je14 | 库存金额 |
| pfje | ut_je14 | 库存金额1 |
| jxje | ut_je14 | 库存进销差额 |
| cfwz | ut_mc32 | 存放位置 |
| kzbz | ut_bz | 控制标志0:不控制，1：控制 |
| ⚠️ tybz | ut_bz | 停用标志0：不停用，1：停用 |
| tsbz | ut_bz | 特殊药品标志 (产地目录) |
| gzbz | ut_bz | 贵重药品标志0:普通1：贵重 |
| memo | ut_memo | memo |
| djsl | ut_sl10 | 冻结数量 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| gldj | ut_bz | 管理等级，药库管理使用，设置值为0,1或2，方便药房请领保存单据时按此拆分 |
| ksry | ut_mc32 | 控制原因 |

---

## YK_YPPCK

**用途**: (药库批次库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 批次序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ph | ut_mc16 | 批号 |
| ypjj | ut_money | 药品进价(用于显示) |
| pcsl | ut_sl10 | 批次数量 |
| kcsl | ut_sl10 | 库存数量 |
| 📅 rkrq | ut_rq16 | 入库日期 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| 📅 scrq | ut_rq8 | 生产日期 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 1：作废 |
| memo | ut_memo | memo |
| djsl | ut_sl10 | 冻结数量 |
| jxje | ut_money | 进销差额 |

### 索引

`idx_cd_idm`(cd_idm,ksdm), `idx_ph`(ph)

---

## YK_YKDMK

**用途**: (药库代码库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| name | ut_mc16 | 科室名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| xybz | ut_bz | 西药标志  1：西药 |
| zybz | ut_bz | 中药标志  1：中药 |
| cybz | ut_bz | 草药标志  1：草药 |
| sfzdyj | ut_bz | 是否自动月结(0否1是) |
| zdyjfs | ut_bz | 自动月结方式自动月结方式(0每月第一天1每月最后一天2指定日期) |
| 📅 zdyjrq | ut_rq8 | 自动月结日期(在zdyjfs=2时有效) |
| memo | ut_memo | memo |
| zmlb | varchar(255) | 药库可以管理的账目类别 |
| yfdm_ql | varchar(256) | 药房自动请领列表 |

---

## YK_YPDWDMK

**用途**: (药库药品单位代码库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| dwlb | ut_bz | 单位类别(1,药库单位，2门诊单位，3住院单位，4进货单位) |
| isbm | ut_bz | 是否使用别名 |

---

## YK_YPCZDMK

**用途**: (药库药品操作代码库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 操作代码 |
| name | ut_mc16 | 操作名称 |
| tab_name | ut_mc32 | 操作表名 |
| zfbz | ut_bz | 正负标志(0：+，1-，2零) |
| memo | ut_memo | memo |

---

## YK_TZMBK

**用途**: 药库台帐模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 模板代码 |
| name | ut_mc16 | 模板名称 |
| czjh | varchar(255) | 操作(代码)集合，用‘，’分隔 |
| rcbz | ut_bz | 入出(0：+，1-) |
| memo | ut_memo | - |

---

## YK_YPTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| cjczyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| yplh | ut_kmdm | 药品类号(01,02,03) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl14 | 药品数量 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jxje | ut_je14 | 进销金额(对有些操作可能没有意义) |
| lb | ut_bz | 类别0:药品操作1：期初 2：期末 3：调整 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| ztsl | ut_sl14 | 在途数量,当czdm为入库时，表示新增在途数量，lb为期初期未表示结存在途 |
| ztje | ut_je14 | 表示在途金额，czdm为入库时，表示新增在途金额，lb为期初期未表示结存在途金额 |
| dpsl | ut_sl14 | 表示到票数量，只有当czdm为入库时，有意义，表示冲本月以前的在途的数量 |
| dpje | ut_je14 | 表示到票金额，只有当czdm为入库时，有意义，表示冲本月以前的在途的金额 |

---

## YK_YPTZMXK

**用途**: (药库台帐明细库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| zdxh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| tab_name | ut_mc16 | 表名 |
| tab_xh | ut_mc16 | 纪录序号 |
| ylsj | ut_money | 药零售价 |
| ypfj | ut_money | 药批发价 |
| ypjj | ut_money | 药品进价 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| rksl | ut_sl10 | 入库数量 |
| cksl | ut_sl10 | 出库数量 |
| jcsl | ut_sl14 | 结存数量 |
| jcje_ls | ut_je14 | 结存金额 |
| jcje_pf | ut_je14 | 结存金额1 |
| tzje_ls | ut_je14 | 调整金额 |
| tzje_pf | ut_je14 | 调整金额1 |
| rkje_ls | ut_je14 | 入库金额 |
| ckje_ls | ut_je14 | 出库金额 |
| rkje_pf | ut_je14 | 入库金额1 |
| ckje_pf | ut_je14 | 出库金额1 |
| jxce | ut_je14 | 进销差额 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc32 | 操作名称 |
| memo | ut_memo | memo |

### 索引

`idx_cd_idm`(cd_idm,ny), `idx_czrq`(czrq)

---

## YK_TJQSZ

**用途**: (库统计期设置)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 统计期 |
| tjqmc | ut_mc64 | 统计期名称 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志 0:未结帐 1：结帐 2：台帐记账 |
| qcje_pf | ut_je14 | 期初库存金额_批发 |
| qcje_ls | ut_je14 | 期初库存金额_零售 |
| qcje_jx | ut_je14 | 期初进销金额 |
| qmje_pf | ut_je14 | 期末库存金额_批发 |
| qmje_ls | ut_je14 | 期末库存金额_零售 |
| qmje_jx | ut_je14 | 期初进销金额 |
| tzgxwcbz | ut_bz | 台帐更新完成标志(0未操作或已完成1未完成) |

---

## YK_YPCGZD

**用途**: (采购计划帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| djh | ut_sjh | 单据号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| shry | ut_czyh | 审核员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| ⚠️ jlzt | ut_bz | 记录状态 0:录入 1：审核 2：作废 3:已入库 |
| jzbz | ut_bz | 记账标志 0:录入 1：记账 |
| pfje | ut_je14 | 批发金额 |
| lsje | ut_je14 | 零售金额 |
| jjje | ut_je14 | 进价金额 |
| memo | ut_memo | memo |
| tsypglbz | ut_bz | 特殊药品采购单标志 0 普通管理 1贵重药品 |

### 索引

`idx_djh`(djh), `idx_cjrq`(cjrq)

---

## YK_YPCGMX

**用途**: (采购计划明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | xh |
| cgxh | ut_xh12 | 采购序号 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 cd_idm | ut_xh9 | 产地idm(选择) |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| kcsl | ut_sl10 | 医院库存 |
| cgsl | ut_sl10 | 采购数量 |
| ghdw_mc | ut_mc32 | 供货单位名称 |
| ghdw_id | ut_ghdwdm | 供货单位代码 |
| ypjj | ut_money | 药品进价 |
| memo | ut_memo | memo |
| ckjj | ut_money | 参考进价 |
| cgbz | ut_bz | 采购标志 0普通 1招标药品 2合同药品 |
| qldh | ut_xh12 | - |
| shks | ut_ksdm | 送货科室(药房) |
| rksl | ut_sl10 | 采购计划的入库数量 |
| cksl | ut_sl10 | 采购计划的出库数量 |
| cfwz | ut_mc32 | 药库采购明细存放位置 |
| lrxh | ut_xh9 | - |

### 索引

`idx_cgxh`(cgxh)

---

## YK_YPRKFS

**用途**: (药品入库方式)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| gzbz | ut_bz | 挂帐标志 0：正常入库 1：挂帐入库 2赠送标志 |
| memo | ut_memo | memo |

---

## YK_YPCKFS

**用途**: (药品出库方式)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| memo | ut_memo | memo |

---

## YK_YPRKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | xh |
| 🔗 rkdm | ut_dm2 | 入库方式代码 |
| ny | ut_ny | 统计期 |
| rkdh | ut_sjh | 入库单号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| 📅 dprq | ut_rq8 | 到票日期 |
| 📅 rkrq | ut_rq16 | 入库日期 |
| rkczyh | ut_czyh | 入库操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jjje | ut_je14 | 进价金额 |
| yhje | ut_je14 | 优惠金额 |
| 🔗 ghdwdm | ut_ghdwdm | 供货单位代码 |
| ghdwmc | ut_mc32 | 供货单位名称 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| gzbz | ut_bz | 挂帐标志 0：正常入库 1：挂帐入库 2赠送标志 |
| dpbz | ut_bz | 到票标志 0：正常(包括挂帐)，1：到票记录，2：在途到票完成 |
| cxbz | ut_bz | 撤销标志 0：正常 1：撤销入库 |
| ⚠️ jlzt | ut_bz | 记录状态 0：正常 1：红冲记录 |
| xgxh | ut_xh12 | 相关序号 |
| memo | ut_memo | memo |
| ypzlsm | ut_mc16 | 药品质量(好/不好) |
| cgxh | ut_xh12 | 采购单序号，为空或NULL的为无对应采购单 |
| ypbz | ut_bz | 药品标志 0全部1西药2成药3草药 |
| fkxh | ut_xh12 | 付款序号0未付款>0已付款(YK_YKYPFKMX.xh) |
| dybz | ut_bz | 打印标志(0未打印 >1打印次数) |
| ysczyh | ut_czyh | 药库入库增加验收操作员号 |
| tsspczyh | ut_czyh | 药库入库增加特殊审批操作员号 |

### 索引

`idx_rkdh`(rkdh), `idx_rkrq`(rkrq)

---

## YK_YPRKMX

**用途**: (药库药品入库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| 📅 dprq | ut_rq8 | 到票日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| pcxh | ut_xh12 | 批次序号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | varchar(16) | 批号 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| rksl | ut_sl10 | 入库数量 |
| czsl | ut_sl10 | 冲证数量 |
| ypkl | numeric(5 | 药品扣率 |
| ypjj | ut_money | 药品进价 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jjje | ut_je14 | 进价金额 |
| jxce | ut_je14 | 进销差额 |
| xgxh | ut_xh12 | 相关序号(到票时记录冲账记录序号) |
| dpbz | ut_bz | 到票标志 0：正常(包括挂帐)，1：到票记录(回写) |
| mrzbj | ut_money | 默认招标价 |
| zbqh | ut_mc32 | 招标期号 |
| zbdw | ut_mc64 | 招标单位 |
| ypmrkl | numeric(5 | 默认扣率 |
| cjxh | ut_xh12 | 冲价序号0未冲价-1无需冲价>0已冲价(YK_YKYPCJMX.xh) |
| 📅 scrq | ut_rq8 | 生产日期 |
| ysjl | ut_mc64 | 验收结论 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPDCZD

**用途**: (药库药品调出帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| 🔗 dcykdm | ut_ksdm | 调出药库代码 |
| 🔗 drykdm | ut_ksdm | 调入药库代码 |
| dcczyh | ut_czyh | 调出操作员 |
| drczyh | ut_czyh | 调入操作员 |
| 📅 drrq | ut_rq16 | 调入日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jxje | ut_money | 进销金额 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效  1：作废 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 3:未发送(开关3156设置为是) |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_dcrq`(dcrq), `idx_drrq`(drrq)

---

## YK_YPDCMX

**用途**: (药库药品调出明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| dbsl | ut_sl10 | 调拨数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPDRZD

**用途**: (药库药品调入帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dc_xh | ut_xh12 | 调入序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| 🔗 dcykdm | ut_ksdm | 调出药库代码 |
| 🔗 drykdm | ut_ksdm | 调入药库代码 |
| dcczyh | ut_czyh | 调出操作员 |
| drczyh | ut_czyh | 调入操作员 |
| 📅 drrq | ut_rq16 | 调入日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jxje | ut_money | 进销金额 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效  1：作废 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_dcrq`(dcrq), `idx_drrq`(drrq)

---

## YK_YPDRMX

**用途**: (药库药品调入明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| dbsl | ut_sl10 | 调拨数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPPDZD

**用途**: (药库盘点帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| pkje_ls | ut_je14 | 盘亏金额_零售 |
| pkje_pf | ut_je14 | 盘亏金额_批发 |
| pyje_pf | ut_je14 | 盘赢金额_批发 |
| pyje_ls | ut_je14 | 盘赢金额_零售 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态0：有效记录1：作废记录 |
| kzbz | ut_bz | 快照标志 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YK_YPPDMX

**用途**: (药库盘点明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| zmkc | ut_sl10 | 帐面库存(盘点单产生时的库存) |
| pdsl | ut_sl10 | 盘点库存差额(可正或负) |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |
| jzkcsl | ut_sl10 | - |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPBSZD

**用途**: (药库报损帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| bsje_ls | ut_je14 | 报损金额_批发 |
| bsje_pf | ut_je14 | 报损金额_零售 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志0：未记账1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效，1：作废 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YK_YPBSMX

**用途**: (药库报损明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| bssl | ut_sl10 | 报损数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零64 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| bsyy | ut_mc64 | 报损原因 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPTJTZZD

**用途**: (调价通知帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| djh | ut_sjh | 单据号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| 📅 tjrq | ut_rq16 | 调价日期 |
| tjwh | ut_mc64 | 调价文号 |
| ⚠️ jlzt | ut_bz | 记录状态0:录入 1：审核 2：作废 3：已调价 |
| jzbz | ut_bz | 记账标志0:录入，1：记账 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_tjrq`(tjrq)

---

## YK_YPTJTZMX

**用途**: (药品调价通知明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl10 | 药品数量 |
| qpfj | ut_money | 前批发价 |
| qlsj | ut_money | 前零售价 |
| xpfj | ut_money | 新批发价 |
| xlsj | ut_money | 新零售价 |
| qlcjsdj | ut_money | 前零差结算单价 |
| xlcjsdj | ut_money | 新零差结算单价 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPTJZD

**用途**: (药库调价帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tz_xh | ut_xh12 | 通知序号 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 统计期 |
| 📅 tjrq | ut_rq16 | 调价日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| tyje_ls | ut_je14 | 调赢金额_批发 |
| tyje_pf | ut_je14 | 调赢金额_零售 |
| tkje_pf | ut_je14 | 调亏金额_批发 |
| tkje_ls | ut_je14 | 调亏金额_零售 |
| tyje_js | ut_je14 | 调赢金额_零差结算单价 |
| tkje_js | ut_je14 | 调亏金额_零差结算单价 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志0:未记账，1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1：作废 |
| memo | ut_memo | memo |

### 索引

`idx_tz_xh`(tz_xh), `idx_tjrq`(tjrq)

---

## YK_YPTJMX

**用途**: (药库调价明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tz_xh | ut_xh12 | 通知序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| tjsl | ut_sl10 | 调价数量 |
| qpfj | ut_money | 前批发价 |
| qlsj | ut_money | 前零售价 |
| xpfj | ut_money | 新批发价 |
| xlsj | ut_money | 新零售价 |
| ypjj | ut_money | 药品进价 |
| qlcjsdj | ut_money | 前零差结算单价 |
| xlcjsdj | ut_money | 新零差结算单价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPTHZD

**用途**: (药库退货帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_rq16 | 统计期 |
| djh | ut_sjh | 单据号 |
| thfs | ut_dm2 | 退货方式代码(同入库方式) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| 🔗 ghdwdm | ut_ghdwdm | 供货单位 |
| ghdwmc | ut_mc32 | 供货单位名称 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| thje | ut_je14 | 退货金额 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志 0:未记账，1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 1：作废 |
| fph | ut_sjh | 发票号 |
| 📅 fprq | ut_rq8 | 开票日期 |
| fkxh | ut_xh12 | 付款序号0未付款>0已付款(YK_YKYPFKMX.xh) |
| memo | ut_memo | memo |
| gzbz | ut_bz | 退库挂账标志(0 正常 1挂账 2赠送) |
| dpbz | ut_bz | 到票标志 0：正常(包括挂帐)，2：挂账到票完成 |
| 📅 dprq | ut_rq8 | 到票日期 |
| dpczyh | ut_czyh | 到票操作员号 |
| ysczyh | ut_czyh | 药库退货增加验收操作员号 |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YK_YPTHMX

**用途**: (药库退货明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| fph | ut_sjh | 发票号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| thsl | ut_sl10 | 退货数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| thdj | ut_money | 退货单价 |
| thje | ut_je14 | 退货金额 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |
| thpfj | ut_money | 退货批发价 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPCKZD

**用途**: (药库出库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| ql_xh | ut_xh12 | 请领序号 |
| qldh | ut_sjh | 请领单号 |
| qlczy | ut_mc32 | 请领人（名称） |
| 🔗 ckfsdm | ut_dm2 | 出库方式代码 yk_ckfsdmk.id |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 ykrq | ut_rq16 | 药库日期 |
| ykczyh | ut_czyh | 药库操作员 |
| yfczyh | ut_czyh | 药房操作员 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志 0：未记账1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 1：作废 |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 |
| lybz | ut_bz | 来源标志0:直接出库1:请领出库 |
| dybz | ut_bz | 打印标志0:未打印1:已打印 |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |
| memo | ut_memo | memo |
| tsypglbz | ut_bz | 特殊药品出库单标志 0 普通管理 1贵重药品 |

### 索引

`idx_djh`(djh), `idx_qldh`(qldh), `idx_yfrq`(yfrq), `idx_ykrq`(ykrq)

---

## YK_YPCKMX

**用途**: (药库出库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| ckfs | ut_dm2 | 出库方式代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 |
| memo | ut_memo | memo |
| qlsl | ut_sl10 | 请领数量 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YFTKZD

**用途**: (药房退库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yf_xh | ut_xh12 | 药房序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| 📅 ykrq | ut_rq16 | 药库日期 |
| yfczyh | ut_czyh | 药房操作员 |
| ykczyh | ut_czyh | 药库操作员 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |
| memo | ut_memo | memo |
| ysczyh | ut_czyh | 药库退库增加验收操作员号 |

### 索引

`idx_djh`(djh), `idx_yfrq`(yfrq), `idx_ykrq`(ykrq)

---

## YK_YFTKMX

**用途**: (药房退库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| tksl | ut_sl10 | 退库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_KSFYZD

**用途**: (药库科室发药帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 🔑 ksdm | varchar(8) | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0:有效，1：无效 |
| fyfs | ut_bz | 发药方式 0:科室发药 1：科室发药退药 2:公药 3:职工发药 4:职工退药 |
| kslb | ut_bz | 科室标志 0：科室 1：病区 2:院外入库 |
| memo | ut_memo | memo |
| fph | ut_sjh | 科室发药中可以输入发票号 |
| ckyy | ut_dm2 | 出库原因 |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YK_KSFYMX

**用途**: (药库科室发药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypjj | ut_money | 药品进价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YFZKC

**用途**: (药房总库存)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 药房代码 |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 药品名称 |
| mzdw | ut_unit | 门诊单位 |
| mzxs | ut_dwxs | 门诊系数 |
| zydw | ut_unit | 住院单位 |
| zyxs | ut_dwxs | 住院系数 |
| kcsl2 | ut_sl10 | 库存数量2 |
| kcsl3 | ut_sl10 | 库存数量3 |
| djsl | ut_sl10 | 冻结数量 |
| lsje | ut_je14 | 库存金额 |
| pfje | ut_je14 | 库存金额1 |
| jxje | ut_je14 | 进销差额 |
| kzbz | ut_bz | 控制标志 |
| sjkzbz | ut_bz | 上级控制标志0无控制1控制2上级控制 |
| ⚠️ tybz | ut_bz | 停用标志 |
| tsbz | ut_bz | 特殊药品标志 |
| cfwz | ut_mc32 | 存放位置 |
| gzbz | ut_bz | 贵重药品标志 |
| djs | numeric(14) | 点击数 |
| memo | ut_memo | memo |
| 📅 sxrq | ut_rq8 | 失效日期 |
| sxbjbz | ut_bz | 失期报警标志1为报警0不报警 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| jbdyfw | ut_bz | 价表调用范围 0全院 1 仅门诊 2 仅住院 |
| UseFlag | ut_bz | 上下架标志，0-正常，-1-下架 |
| cyfybz | ut_bz | 出院带药发药标志 0不可发 1可发 |
| glfl | VARCHAR(2) | 管理分类 A-Z 26个字母允许用户自定义 【A-3L袋标志】 |
| cfid | int | - |
| mzfl | ut_bz | 门诊分类 0 药品 1特殊药品 |
| kzry | ut_mc32 | - |

---

## YF_YFDMK

**用途**: (药房代码库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 药房代码 |
| name | ut_mc32 | 药房名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| yfbz | ut_bz | 二三级药房标志 0:二级药房1：三级药房 |
| 🔗 yfdm | ut_ksdm | 所属二级药房 |
| xtbz | ut_bz | 系统标志 0：门诊，1=住院 |
| cybz | ut_bz | 草药标志 1：草药标志 |
| zyfbz | ut_bz | 中药标志 1：中药标志 |
| xyfbz | ut_bz | 西药标志 1：西药标志 |
| pybz | ut_bz | 配药标志 0：不配药， 1：配药 |
| zyfybz | ut_bz | 住院发药标志 0:不允许住院发药， 1允许住院发药 |
| mzdybz | ut_bz | 门诊打印标志 |
| pcbz | ut_bz | 批次标志 |
| pcqybz | ut_bz | - |
| pcfyfs | ut_bz | - |
| pcmxbz | ut_bz | - |
| pcjxcebz | ut_bz | - |
| memo | ut_memo | memo |
| zmlb | varchar(255) | 药房可以管理的帐目类别 |
| sfzdyj | ut_bz | 是否自动月结0否1是 |
| zdyjfs | ut_bz | 自动月结方式 |
| 📅 zdyjrq | ut_rq8 | 自动月结日期 |
| zpsybz | ut_bz | 0：不使用，1：使用 |
| pyfybz | ut_bz | 配药是否自动发药 |
| xnyfbz | ut_bz | 虚拟药房标志(0非虚拟药房 1虚拟药房) |

---

## YF_YPDWDMK

**用途**: (药房药品单位代码库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| dwlb | ut_bz | 单位类别(1,药库单位，2门诊单位，3住院单位,4进货单位) |
| isbm | ut_bz | 是否使用别名 |

---

## YF_YPCZDMK

**用途**: (药房药品操作代码库) 用户不能维护这个表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 操作代码 |
| name | ut_mc16 | 操作名称 |
| tab_name | ut_mc32 | 操作表名 |
| zfbz | ut_bz | 正负标志(0：+，1-，2零) |
| memo | ut_memo | memo |
| ypxhbz | ut_bz | 药品消耗标志(即是否算作药品消耗：0否，1是) |

---

## YF_TJQSZ

**用途**: (药房库存统计期设置)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 统计期 |
| tjqmc | ut_mc64 | 统计期名称 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志 0：未结帐 1：结帐 |
| qcje_pf | ut_je14 | 期初库存金额_批发 |
| qcje_ls | ut_je14 | 期出库存金额_零售 |
| qmje_pf | ut_je14 | 期末库存金额_批发 |
| qmje_ls | ut_je14 | 期末库存金额_零售 |
| tzgxwcbz | ut_bz | 台帐更新完成标志(0未操作或已完成1未完成) |
| 📅 sxrq | ut_rq8 | 失效日期 |

---

## YF_TZMBK

**用途**: 药房台帐模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 模板代码 |
| name | ut_mc16 | 模板名称 |
| czjh | varchar(255) | 操作(代码)集合，用‘，’分隔 |
| rcbz | ut_bz | 入出(0：+，1-) |
| memo | ut_memo | - |

---

## YF_YPTZK

**用途**: (药房药品台帐库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| cjczyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| yplh | ut_kmdm | 药品类号(01,02,03) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl14 | 药品数量 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jxje | ut_je14 | 进销金额(对有些操作可能没有意义) |
| lb | ut_bz | 类别0:药品操作1：期初 2：期末 3：调整 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| mrjj | ut_money | 默认进价 |

---

## YF_YPTZMXK

**用途**: (药房台帐明细库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| zdxh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| tab_name | ut_mc16 | 表名 |
| tab_xh | ut_xh12 | 纪录序号 |
| ylsj | ut_money | 药零售价 |
| ypfj | ut_money | 药批发价 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| rksl | ut_sl10 | 入库数量 |
| cksl | ut_sl10 | 出库数量 |
| jcsl | ut_sl14 | 结存数量 |
| jcje_ls | ut_je14 | 结存金额 |
| jcje_pf | ut_je14 | 结存金额1 |
| tzje_ls | ut_je14 | 调整金额 |
| tzje_pf | ut_je14 | 调整金额1 |
| rkje_ls | ut_je14 | 入库金额 |
| ckje_ls | ut_je14 | 出库金额 |
| rkje_pf | ut_je14 | 入库金额1 |
| ckje_pf | ut_je14 | 出库金额1 |
| jxce | ut_je14 | 进销差额 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc32 | 操作名称 |
| memo | ut_memo | memo |

### 索引

`idx_cd_idm`(cd_idm,ny), `idx_czrq`(czrq)

---

## YF_WBRKZD

**用途**: (药房外部入库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 rkdm | ut_dm2 | 入库方式代码 |
| ny | ut_ny | 统计期 |
| rkdh | ut_sjh | 入库单号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq16 | 开票日期 |
| 📅 rkrq | ut_rq16 | 入库日期 |
| rkczyh | ut_czyh | 入库操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jjje | ut_je14 | 进价金额 |
| yhje | ut_je14 | 优惠金额 |
| 🔗 ghdwdm | ut_ghdwdm | 供货单位代码 |
| ghdwmc | ut_mc32 | 供货单位名称 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| gzbz | ut_bz | 挂帐标志 0：正常入库 1：挂帐入库 |
| dpbz | ut_bz | 到票标志 0：正常(包括挂帐)，1：到票记录 |
| cxbz | ut_bz | 撤销标志 0：正常 1：撤销入库 |
| ⚠️ jlzt | ut_bz | 记录状态 0：正常 1：红冲记录 |
| xgxh | ut_xh12 | 相关序号 |
| memo | ut_memo | memo |
| 📅 dprq | ut_rq16 | - |

### 索引

`idx_rkdh`(rkdh), `idx_rkrq`(rkrq)

---

## YF_WBRKMX

**用途**: (药房外部入库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq16 | 开票日期 |
| 📅 rkrq | ut_rq16 | 入库日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| rksl | ut_sl10 | 入库数量 |
| czsl | ut_sl10 | 冲证数量 |
| ypkl | numeric(5 | 扣率 |
| ypjj | ut_money | 药品进价 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jjje | ut_je14 | 进价金额 |
| czjxce | ut_je14 | 冲账进销差额 |
| xgxh | ut_xh12 | 相关序号(到票时记录冲账记录序号) |
| dpbz | ut_bz | 到票标志 0：正常(包括挂帐)，1：到票记录(原在途记录) |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |
| 📅 dprq | ut_rq16 | - |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPPDZD

**用途**: (药房盘点帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 pdrq | ut_rq16 | 盘点日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| pkje_ls | ut_je14 | 盘亏金额_零售 |
| pkje_pf | ut_je14 | 盘奎金额_批发 |
| pyje_ls | ut_je14 | 盘赢金额_零售 |
| pyje_pf | ut_je14 | 盘赢金额_批发 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：作废 |
| kzbz | ut_bz | 快照标志 |
| mbxh | ut_xh12 | 药房盘点录入单模板序号 |
| memo | ut_memo | memo |
| zmkclsje | ut_je14 | - |
| pdkclsje | ut_je14 | - |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YF_YPPDMX

**用途**: (药房盘点明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| zmkc | ut_sl10 | 帐面库存(记账) |
| pdsl | ut_sl10 | 盘点库存差额 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |
| jzkcsl | ut_sl10 | 记帐时库存数量 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YFTKZD

**用途**: (药房药房退库帐单) 药库退库帐单读取此表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| 📅 ykrq | ut_rq16 | 药库日期 |
| yfczyh | ut_czyh | 药房操作员 |
| ykczyh | ut_czyh | 药库操作员 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jxje | ut_money | 进销金额 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态：0：有效1：无效 |
| qrbz | ut_bz | 确认标志 0：录入   1：药库确认 2：拒绝 |
| memo | ut_memo | memo |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |

### 索引

`idx_djh`(djh), `idx_yfrq`(yfrq), `idx_ykrq`(ykrq)

---

## YF_YFTKMX

**用途**: (药房退库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| pcxh | ut_xh12 | 批次序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| tksl | ut_sl10 | 退库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPRKZD

**用途**: (药房入库帐单) 从药库入库YK_YPCKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yk_xh | ut_xh12 | yk_ypckzd.xh |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 🔗 ckfsdm | ut_dm2 | 出库方式代码 yk_ckfsdmk.id |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 ykrq | ut_rq16 | 药库日期 |
| ykczyh | ut_czyh | 药库操作员 |
| yfczyh | ut_czyh | 药房操作员 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jzbz | ut_bz | 记账标志 0：未记账1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 1：作废 |
| memo | ut_memo | memo |
| qldh | ut_sjh | 请领单号 |

### 索引

`idx_djh`(djh), `idx_yfrq`(yfrq), `idx_ykrq`(ykrq)

---

## YF_YPRKMX

**用途**: (药房入库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| ckfs | ut_dm2 | 出库方式代码 |
| pcxh | ut_xh12 | 批次序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | varchar(16) | 批号 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jxce | ut_je14 | 进销差额 |
| yk_mxxh | ut_xh12 | 药库出库明细的序号 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPBSZD

**用途**: (药房报损帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| bsje_ls | ut_je14 | 报损金额_批发 |
| bsje_pf | ut_je14 | 报损金额_零售 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：作废 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YF_YPBSMX

**用途**: (药房报损明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| mzdw | ut_unit | 门诊单位 |
| mzxs | ut_dwxs | 门诊系数 |
| bssl | ut_sl10 | 报损数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| bsyy | ut_mc64 | 报损原因 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPTJZD

**用途**: (药房调价帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| tz_xh | ut_xh12 | 通知序号 |
| djh | ut_sjh | 单据号 |
| 📅 tjrq | ut_rq16 | 调价日期 |
| 🔑 ksdm | varchar(10) | 扩充足够大便于保存组合的科室，病区代码 |
| czyh | ut_czyh | 操作员 |
| tyje_ls | ut_je14 | 调赢金额_批发 |
| tyje_pf | ut_je14 | 调赢金额_零售 |
| tkje_pf | ut_je14 | 调亏金额_批发 |
| tkje_ls | ut_je14 | 调亏金额_零售 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：作废 |
| memo | ut_memo | memo |

### 索引

`idx_tz_xh`(tz_xh), `idx_tjrq`(tjrq)

---

## YF_YPTJMX

**用途**: (药房调价明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| tz_xh | ut_xh12 | 通知序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| tjsl | ut_sl10 | 调价数量 |
| qpfj | ut_money | 前批发价 |
| qlsj | ut_money | 前零售价 |
| xpfj | ut_money | 新批发价 |
| xlsj | ut_money | 新零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPTHZD

**用途**: (药房退货帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| 🔗 ghdwdm | ut_ghdwdm | 供货单位代码 |
| ghdwmc | ut_mc32 | 供货单位名称 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| thje | ut_je14 | 退货金额 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：作废 |
| fph | ut_sjh | 发票号 |
| 📅 fprq | ut_rq8 | 开票日期 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YF_YPTHMX

**用途**: (药房退货明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| thsl | ut_sl10 | 退货数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| thdj | ut_money | 退货单价 |
| thje | ut_je14 | 退货金额 |
| memo | ut_memo | memo |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPQLZD

**用途**: (药房请领帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 qrrq | ut_rq16 | 药库或药房确认日期 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ykdm | ut_ksdm | 药库或二级药房代码 |
| czyh | ut_czyh | 操作员 |
| qrczyh | ut_czyh | 确认操作员 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 3:未发送(开关3120设置为是) |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 |
| cgqrbz | ut_bz | 采购确认标志0未采购1已采购确认 |
| qllb | ut_bz | 请领类别 0药房入库请领 1药房调拔请领 |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |
| memo | varchar(50) | memo |
| tsypglbz | ut_bz | 特殊药品采购单标志 0 普通管理 1贵重药品 |
| 📅 fsrq | ut_rq16 | 请领单发送日期 |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq), `idx_qrrq`(qrrq)

---

## YF_YPQLMX

**用途**: (药房药品请领明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| qlsl | ut_sl10 | 请领数量 |
| sjsl | ut_sl10 | 实际数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| pfbzsm | ut_mc64 | 批发包装说明 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPCKZD

**用途**: (二级药房出库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 二级药房日期 |
| yfdm3 | ut_ksdm | 三级药房代码 |
| yfdm2 | ut_ksdm | 二级药房代码 |
| czyh2 | ut_czyh | 二级药房操作员 |
| czyh3 | ut_czyh | 三级药房操作员 |
| 📅 qrrq | ut_rq16 | 三级药房日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效  1：无效 |
| jzbz | ut_bz | 记账标志 0：未记账1：记账2：台帐记账 |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq), `idx_qrrq`(qrrq)

---

## YF_YPCKMX

**用途**: (二级药房出库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_SJYFRKZD

**用途**: (三级药房入库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ejyf_xh | ut_xh12 | 二级药房对应序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 二级药房日期 |
| yfdm3 | ut_ksdm | 三级药房代码 |
| yfdm2 | ut_ksdm | 二级药房代码 |
| czyh2 | ut_czyh | 二级药房操作员 |
| czyh3 | ut_czyh | 三级药房操作员 |
| 📅 qrrq | ut_rq16 | 三级药房日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效  1：确认 |
| jzbz | ut_bz | 记账标志 0：未记账1：记账2：台帐记账 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq), `idx_qrrq`(qrrq)

---

## YF_SJYFRKMX

**用途**: (三级药房入库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPDCZD

**用途**: (药房药品调出帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| 🔗 dcyfdm | ut_ksdm | 调出药房代码 |
| 🔗 dryfdm | ut_ksdm | 调入药房代码 |
| dcczyh | ut_czyh | 调出操作员 |
| drczyh | ut_czyh | 调入操作员 |
| 📅 drrq | ut_rq16 | 调入日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效  1：作废 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |
| memo | ut_memo | memo |
| xgxh | ut_xh12 | 相关序号 |

### 索引

`idx_djh`(djh), `idx_dcrq`(dcrq), `idx_drrq`(drrq)

---

## YF_YPDCMX

**用途**: (药房药品调出明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| dbsl | ut_sl10 | 调拨数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_YPDRZD

**用途**: (药房药品调入帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dc_xh | ut_xh12 | 调入序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| 🔗 dcyfdm | ut_ksdm | 调出药房代码 |
| 🔗 dryfdm | ut_ksdm | 调入药房代码 |
| dcczyh | ut_czyh | 调出操作员 |
| drczyh | ut_czyh | 调入操作员 |
| 📅 drrq | ut_rq16 | 调入日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效  1：作废 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_dcrq`(dcrq), `idx_drrq`(drrq)

---

## YF_YPDRMX

**用途**: (药房药品调入明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| dbsl | ut_sl10 | 调拨数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |
| 📅 sxrq | ut_rq8 | 失效日期 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_KSFYZD

**用途**: (药房科室发药帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔑 ksdm | varchar(8) | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jzbz | ut_bz | 记账标志 0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：作废 |
| fyfs | ut_bz | 发药方式 0:科室发药 1：科室发药退药 2:公药 3:职工发药 4:职工退药 |
| kslb | ut_bz | 科室标志 0：科室 1：病区 |
| memo | ut_memo | memo |
| ckyy | ut_dm2 | 出库原因 |
| xgxh | ut_xh12 | 相关序号 |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YF_KSFYMX

**用途**: (药房科室发药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YF_PYRYK

**用途**: (配药人员库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| czyh | ut_czyh | 配药人员代码 |
| name | ut_name | 配药人员姓名 |
| cardno | ut_cardno | 卡号或标识号 |
| 🔗 fyckdm | ut_dm2 | 发药窗口代码 |
| memo | ut_memo | - |
| ⚠️ tybz | ut_bz | 停用标志 0 启用 1停用 |

---

## YF_MZFYZD

**用途**: (门诊发药帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔑 patid | ut_xh12 | 病人标志 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| sfczry | ut_czyh | 收费操作员 |
| 📅 pyrq | ut_rq16 | 配药日期 |
| pyczry | ut_czyh | 配药操作员 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| fyczyh | ut_czyh | 发药操作员 |
| cfts | smallint | 草药贴数 |
| tfbz | ut_bz | 退方标志     0：非退方 1：退方 |
| tfqrbz | ut_bz | 退方确认标志 0：未确认 1：收费确认 |
| jzbz | ut_bz | 记账标志     0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态     0：有效   1：作废 |
| tfxh | ut_bz | 退方序号 |
| ejygbz | ut_bz | 二级药柜标志(0否，1是) |
| memo | ut_memo | memo |
| tfys | ut_czyh | 退方医生 |
| zrys | ut_czyh | 审核主任医生 |
| yfyjs | ut_czyh | 审核药剂师 |
| yszbz | ut_bz | 医生站标志 1是 |

### 索引

`idx_jssjh`(jssjh), `idx_cfxh`(cfxh), `idx_fyrq`(fyrq)

---

## YF_NMZFYZD

**用途**: (年门诊发药帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔑 patid | ut_xh12 | 病人标志 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| sfczry | ut_czyh | 收费操作员 |
| 📅 pyrq | ut_rq16 | 配药日期 |
| pyczry | ut_czyh | 配药操作员 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| fyczyh | ut_czyh | 发药操作员 |
| cfts | smallint | 草药贴数 |
| tfbz | ut_bz | 退方标志     0：非退方 1：退方 |
| tfqrbz | ut_bz | 退方确认标志 0：未确认 1：收费确认 |
| jzbz | ut_bz | 记账标志     0：未记账 1：记账2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态     0：有效   1：作废 |
| tfxh | ut_bz | 退方序号 |
| ejygbz | ut_bz | 二级药柜标志(0否，1是) |
| memo | ut_memo | memo |
| tfys | ut_czyh | 退方医生 |
| zrys | ut_czyh | 审核主任医生 |
| yfyjs | ut_czyh | 审核药剂师 |
| yszbz | ut_bz | 医生站标志 1是 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YF_MZFYMX

**用途**: (门诊发药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fyxh | ut_xh12 | 帐单序号yf_mzfyzd.xh |
| 🔗 czdm | ut_dm2 | 操作代码 |
| cfxh | ut_xh12 | 处方序号(收费处方库序号) |
| mxxh | ut_xh12 | 明细序号(收费处方明细库序号) |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| jxce | ut_money | 进销差额 |
| cfts | smallint | 草药贴数 |
| ypsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |

### 索引

`idx_fyxh`(fyxh), `idx_cd_idm`(cd_idm)

---

## YF_NMZFYMX

**用途**: (年门诊发药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fyxh | ut_xh12 | 帐单序号yf_mzfyzd.xh |
| 🔗 czdm | ut_dm2 | 操作代码 |
| cfxh | ut_xh12 | 处方序号(收费处方库序号) |
| mxxh | ut_xh12 | 明细序号(收费处方明细库序号) |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| jxce | ut_money | 进销差额 |
| cfts | smallint | 草药贴数 |
| ypsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |

### 索引

`idx_fyxh`(fyxh), `idx_cd_idm`(cd_idm)

---

## YF_ZYFYZD

**用途**: (住院发药帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 发药序号 |
| lyxh | ut_xh12 | 领药序号(BQ_HZLYD.xh) |
| 📅 fyrq | ut_rq16 | 执行时间 |
| fyczyh | ut_czyh | 执行操作员号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| lylx | ut_bz | 领药类型(0退药，1医嘱，2出院带药，3婴儿费用，4小处方，5手术发药请求，6医技发药请求,7草药录入,8二级药柜) |
| djfl | ut_dm4 | 单据分类 bq_yzdjflk.id |
| jzbz | ut_bz | 记账标志 0：未记账，1：记账，2：台帐记账 |
| pyczry | ut_czyh | 配药操作员号 |
| 📅 pyrq | ut_rq16 | 配药操作员名 |
| memo | ut_memo | 备注 |

### 索引

`idx_lyxh`(lyxh), `idx_fyrq`(fyrq), `idx_pyrq`(pyrq)

---

## YF_ZYFYMX

**用途**: (住院发药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fyxh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| qqxh | ut_xh12 | 领药序号(BQ_FYQQK.xh) |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jxce | ut_money | 进销差额 |
| ypsl | ut_sl10 | 数量(总数量) |
| qqlx | ut_bz | 请求类型0临时医嘱，1长期医嘱，2出院带药，3婴儿费用，4小处方(只对BQ_FYQQK适用,7草药录入,8二级药柜) |
| memo | ut_memo | memo |
| zdxh | ut_xh12 | YF_ZYFYD.xh |
| cfts | smallint | 处方贴数，请求类型5(草药录入)时使用 |

### 索引

`idx_fyxh`(fyxh), `idx_cd_idm`(cd_idm)

---

## YF_NZYFYZD

**用途**: (年住院发药帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 发药序号 |
| lyxh | ut_xh12 | 领药序号(BQ_HZLYD.xh) |
| 📅 fyrq | ut_rq16 | 执行时间 |
| fyczyh | ut_czyh | 执行操作员号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| lylx | ut_bz | 领药类型(0退药，1医嘱，2出院带药，3婴儿费用，4小处方，5手术发药请求，6医技发药请求,7草药录入,8二级药柜) |
| djfl | ut_dm4 | 单据分类 bq_yzdjflk.id |
| jzbz | ut_bz | 记账标志 0：未记账，1：记账，2：台帐记账 |
| pyczry | ut_czyh | 配药操作员号 |
| 📅 pyrq | ut_rq16 | 配药操作员名 |
| memo | ut_memo | 备注 |

### 索引

`idx_lyxh`(lyxh), `idx_fyrq`(fyrq), `idx_pyrq`(pyrq)

---

## YF_NZYFYMX

**用途**: (年住院发药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fyxh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| qqxh | ut_xh12 | 领药序号(BQ_FYQQK.xh) |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jxce | ut_money | 进销差额 |
| ypsl | ut_sl10 | 数量 |
| qqlx | ut_bz | 请求类型0临时医嘱，1长期医嘱，2出院带药，3婴儿费用，4小处方(只对BQ_FYQQK适用) |
| memo | ut_memo | memo |
| zdxh | ut_xh12 | YF_ZYFYD.xh |
| cfts | smallint | 处方贴数，请求类型5(草药录入)时使用 |

### 索引

`idx_fyxh`(fyxh), `idx_cd_idm`(cd_idm)

---

## YF_ZYFYD

**用途**: (住院发药单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 发药序号 |
| 📅 fyrq | ut_rq16 | 执行时间 |
| fyczyh | ut_czyh | 执行操作员号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| dybz | ut_bz | 发药打印标志(0未打印1正常打印 2..12补打累计) |
| memo | ut_memo | 备注 |
| 🔗 bqdm | ut_ksdm | - |

### 索引

`idx_fyrq`(fyrq)

---

## YF_ZYFYDMX

**用途**: (住院发药单明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zdxh | ut_xh12 | 发药单序号YF_ZYFYD.xh |
| fyxh | ut_xh12 | 发药序号YF_ZYFYZD.xh |

### 索引

`idx_fyxh`(fyxh)

---

## YF_YPTKZD

**用途**: (三级药房退库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 二级药房日期 |
| yfdm3 | ut_ksdm | 三级药房代码 |
| yfdm2 | ut_ksdm | 二级药房代码 |
| czyh2 | ut_czyh | 二级药房操作员 |
| czyh3 | ut_czyh | 三级药房操作员 |
| 📅 qrrq | ut_rq16 | 三级药房日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 1：无效 |
| jzbz | ut_bz | 记账标志0：未记账1：记账2：台帐记账 |
| qrbz | ut_bz | 确认标志 0：录入 1：确认 2：拒绝 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq), `idx_qrrq`(qrrq)

---

## YF_YPTKMX

**用途**: (三级药房退库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zdxh`(zd_xh)

---

## YF_EJYPTKZD

**用途**: (二级药房退库帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sjyf_xh | ut_xh12 | yf_yptkzd.xh |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 二级药房日期 |
| yfdm3 | ut_ksdm | 三级药房代码 |
| yfdm2 | ut_ksdm | 二级药房代码 |
| czyh2 | ut_czyh | 二级药房操作员 |
| czyh3 | ut_czyh | 三级药房操作员 |
| 📅 qrrq | ut_rq16 | 三级药房日期 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效 1：无效 |
| jzbz | ut_bz | 记账标志0：未记账1：记账2：台帐记账 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq), `idx_qrrq`(qrrq)

---

## YF_EJYPTKMX

**用途**: (二级药房退库明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| cksl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zdxh`(zd_xh)

---

## YF_PDMBK

**用途**: (盘点模板库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| mbmc | ut_mc16 | 模板名称 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | memo |

---

## YF_PDMBMXK

**用途**: (盘点模板明细库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| mbxh | ut_xh12 | 模板序号 |
| 🔗 idm | ut_xh9 | 产地idm |

### 索引

`idx_mbxh`(mbxh)

---

## YF_CYBJDY

**用途**: (草药包煎定义)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 产地idm |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| yfmc | ut_mc32 | 药房名称 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| sl | smallint | 次/付 |
| 🔗 kmdm | ut_kmdm | 所属科目代码 |
| kmmc | ut_mc16 | 科目名称 |
| memo | ut_memo | memo |

---

## YK_YPTZGXJL

**用途**: 药库台帐更新记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 gxrq | ut_rq8 | 更新日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| cgbz | ut_bz | 成功标志(0：成功，1：失败) |
| 📅 czrq | ut_rq16 | 操作日期 |
| errmsg | varchar(50) | 出错信息 |

---

## YY_YPMBLBK

**用途**: 药品模板类别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | smallint | 模板类别 |
| name | varchar(32) | 类别名称 |

---

## YY_YPMBK

**用途**: 药品消耗模板


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 模板序号 |
| name | ut_mc16 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| mblb | ut_bz | YY_YPMBLBK.lb |

---

## YY_YPMBMXK

**用途**: 药品消耗模板明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| 🔗 idm | ut_xh9 | 产地idm码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔑 xh | ut_xh12 | 录入序号 |

---

## YF_MZTYZD

**用途**: (门诊退药明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 tyrq | ut_rq16 | 退药日期 |
| tyczyh | ut_czyh | 退药操作员 |
| cfts | smallint | 草药贴数 |
| memo | ut_memo | memo |
| create | index | - |

---

## YF_MZTYMX

**用途**: (药品调价调整)      此表不再使用，数据保存到TJZD中


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tyxh | ut_xh12 | 退药序号 |
| cfxh | ut_xh12 | 处方序号(收费处方库序号) |
| mxxh | ut_xh12 | 明细序号(收费处方明细库序号) |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| ypsl | ut_sl10 | 数量 |
| create | clustered | - |

---

## YK_YPTJTZ

**用途**: (药品调价调整)      此表不再使用，数据保存到TJZD中


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zd_xh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| ny | ut_ny | 统计期 |
| 📅 tzrq | ut_rq16 | 调价调整日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| tzje_pf | ut_je14 | 调整金额_批发 |
| tzje_ls | ut_je14 | 调整金额_零售 |
| tzlb | ut_bz | 调整类别0:药库入库撤销，1:门诊病人退药 |
| jzbz | ut_bz | 记账标志0:未记账，1：记账，2：台帐记账 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效，1：作废 |
| memo | ut_memo | memo |

### 索引

`idx_zdxh`(zd_xh), `idx_tzrq`(tzrq)

---

## YK_ZMLBK

**用途**: 帐目类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | memo |

---

## YF_MFCFK

**用途**: (免费处方)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| hzxm | ut_name | 患者姓名 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| 🔗 ysdm | ut_czyh | 开方医生 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态0：有效,1：作废 |
| jzbz | ut_bz | 记账标志0：未记账1：记账2：台帐记账 |
| memo | ut_memo | memo |

### 索引

`idx_lrrq`(lrrq)

---

## YF_MFCFMX

**用途**: (免费处方明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cfxh | ut_xh12 | 帐单序号YF_MFCFK.xh |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypgg | ut_mc32 | 药品规格 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| ypsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_cfxh`(cfxh)

---

## YF_CZRYRZD

**用途**: YF_CZRYRZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| cfs | int | 处方数 |
| cfje | ut_money | 处方金额 |
| scjzsj | ut_rq16 | 开始时间 |
| bcjzsj | ut_rq16 | 结束时间 |
| memo | ut_memo | 备注 |

### 索引

`idx_czyh`(czyh), `idx_bcjzsj`(bcjzsj)

---

## YF_GFDY

**用途**: YF_GFDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| sl | smallint | 次/付 |
| 🔗 kmdm | ut_kmdm | 所属科目代码 |
| kmmc | ut_mc16 | 科目名称 |
| lb | ut_bz | 类别0：普通材料，1：需要计算 |
| jsgs | ut_memo | 计算公式 |
| memo | ut_memo | memo |

---

## YK_TSBZK

**用途**: 药品特殊标志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_bz | 代码 |
| name | ut_name | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| sftsbz | ut_bz | 收费提示标志 |
| memo | ut_memo | 备注 |
| memo | varchar(100) | - |

---

## YF_YPPDLRD

**用途**: (药房盘点录入单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 pdrq | ut_rq16 | 盘点日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| pkje_ls | ut_je14 | 盘亏金额_零售 |
| pkje_pf | ut_je14 | 盘奎金额_批发 |
| pyje_ls | ut_je14 | 盘赢金额_零售 |
| pyje_pf | ut_je14 | 盘赢金额_批发 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：已合并 2：作废 |
| kzbz | ut_bz | 快照标志 |
| qrxh | ut_xh12 | 确认序号 |
| mbxh | ut_xh12 | 药房盘点录入单模板序号 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YF_YPPDLRMX

**用途**: (药房盘点录入明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| zmkc | ut_sl10 | 帐面库存(记账) |
| pdsl | ut_sl10 | 盘点库存差额 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | memo |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YPPDLRD

**用途**: (药库盘点录入单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| pkje_ls | ut_je14 | 盘亏金额_零售 |
| pkje_pf | ut_je14 | 盘亏金额_批发 |
| pyje_pf | ut_je14 | 盘赢金额_批发 |
| pyje_ls | ut_je14 | 盘赢金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态0：有效   1：已合并 2：作废 |
| qrxh | ut_xh12 | 盘点确认序号 |
| memo | ut_memo | memo |

### 索引

`idx_djh`(djh), `idx_jzrq`(jzrq)

---

## YK_YPPDLRMX

**用途**: (药库盘点录入明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| zmkc | ut_sl10 | 帐面库存(盘点单产生时的库存) |
| pdsl | ut_sl10 | 盘点库存差额(可正或负) |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

### 索引

`idx_zd_xh`(zd_xh)

---

## YK_YLCBMK

**用途**: 药临床别名库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品临床idm |
| lcbm | ut_mc64 | 药品临床别名 |
| 🔗 ypdm | ut_zddm | 药品代码 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YK_ZBDWDMK

**用途**: 招标单位库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YK_PSYPDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 皮试药gg_idm |
| name | ut_mc32 | 皮试药名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 dy_idm | ut_xh9 | 对应皮试液idm |
| dy_ypmc | ut_mc64 | 对应皮试液名称 |
| ⚠️ jlzt | ut_bz | 0：有效记录 1:停用 |
| memo | ut_memo | memo |

---

## YK_YPSJZJBL

**用途**: 顺加作价比例设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| blbz | ut_bz | 0顺加作价比例1顺加作价取舍 |
| jexx | ut_money | 金额下限> |
| jesx | ut_money | 金额上限<= |
| jcbl | ut_money | 加成比例 |
| jcje | ut_money | 加成金额 |
| yplb | ut_bz | 药品类别1西药,2成药 3草药 |
| memo | ut_memo | 备注 |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## YK_YPSJZJSR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| srxh | ut_xh9 | 舍入序号YK_YPSJZJBL.xh |
| jexx | ut_money | 金额下限 > |
| jesx | ut_money | 金额下限 <= |
| srje | ut_money | 取舍金额 |
| memo | ut_memo | 备注 |
| insert | into | - |
| insert | into | - |
| insert | into | - |

### 索引

`idx_srxh`(srxh)

---

## YK_CKMBK

**用途**: (出库模板库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| mbmc | ut_mc16 | 模板名称 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| memo | ut_memo | memo |

---

## YK_CKMBMXK

**用途**: (入库模板明细库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| mbxh | ut_xh12 | 模板序号 |
| 🔗 idm | ut_xh9 | 产地idm |

### 索引

`idx_mbxh`(mbxh)

---

## YPCG_CGXXK

**用途**: 采购信息库  用于药品采购时对药品到货情况的跟踪(目前仅用于六院版)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | xh |
| cgdxh | ut_xh12 | 采购单号 |
| ghdid | ut_xh12 | 供货单号 |
| 📅 cgrq | ut_rq16 | 采购日期 |
| 📅 ghrq | ut_rq16 | 供货日期 |
| scbz | ut_bz | 生成标志(用于判断采购单是否导出)(0未生成1已生成) |
| shbz | ut_bz | 收货标志(用于判断供货单是否导入)(0未入库,1已入库) |
| memo | ut_memo | memo |

---

## YK_YPDJZD

**用途**: (药库冻结明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| djfs | ut_dm2 | 冻结方式代码 yk_ckfsdmk.id |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 ykrq | ut_rq16 | 药库日期 |
| ykczyh | ut_czyh | 药库操作员 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| memo | ut_memo | memo |
| create | index | - |
| create | index | - |
| if | not | - |

---

## YK_YPDJMX

**用途**: (药品冻结方式)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| djfs | ut_dm2 | 冻结方式代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| djsl | ut_sl10 | 出库数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jxce | ut_je14 | 进销差额 |
| xdjsl | ut_sl10 | 现冻结数量 |
| memo | ut_memo | memo |
| create | clustered | - |
| if | not | - |

---

## YK_YPDJFS

**用途**: (药品冻结方式)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 名称 |
| djfs | ut_bz | 冻结标志0:正，1：负 |
| py | ut_py | py |
| wb | ut_py | wb |
| memo | ut_memo | memo |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## YF_FYCKDMK

**用途**: 发药窗口代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 发药窗口名称 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| yfmc | ut_mc32 | 药房名称 |
| sybz | ut_bz | 0使用，1关闭 |
| fpzs | int | 未发药处方张数 |
| netaddr | ut_mc32 | 网卡地址 |
| jqmc | ut_mc16 | 机器名称 |
| czsj | ut_rq16 | 最近操作时间 |
| memo | ut_mc64 | 备注 |
| zcbz | ut_bz | 照顾窗口标志0:普通1:照顾窗口 2:专门用来处理包含自费药品的处方 |
| tsckbz | ut_bz | 特殊窗口标志0:普通1:特殊窗口，专门处理超时未拿药的病人 |
| 📅 fprq | ut_rq16 | 该窗口最后一个病人收费的时间 |
| zpbh | ut_dm18 | 转盘编号 |
| isptckfp | ut_bz | 是否同时用作普通窗口来分配（0否1是）注意：有特殊固定窗口时使用 |
| qy_id | ut_dm2 | 区域代码 |

---

## YF_PYCKDMK

**用途**: 配药窗口代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 配药窗口名称 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| yfmc | ut_mc32 | 药房名称 |
| sybz | ut_bz | 0使用，1关闭 |
| fpzs | int | 未发药处方张数 |
| netaddr | ut_mc32 | 网卡地址 |
| jqmc | ut_mc16 | 机器名称 |
| czsj | ut_rq16 | 最近操作时间 |
| memo | ut_memo | 备注 |
| zcbz | ut_bz | 照顾窗口标志0:普通1:照顾窗口 2:专门用来处理包含自费药品的处方 |
| tsckbz | ut_bz | 特殊窗口标志0:普通1:特殊窗口，专门处理超时未拿药的病人 |
| 📅 fprq | ut_rq16 | 该窗口最后一个病人收费的时间 |
| dyksdmjh | varchar(100) | 对应的科室代码集合(默认为空，不使用，格式为"2001","2002") |
| dytsbzjh | varchar(20) | 对应的特殊标志集合(默认为空，不使用，格式为1,2,3) |
| isptckfp | ut_bz | 是否同时用作普通窗口来分配（0否1是）注意：有特殊固定窗口时使用 |
| qy_id | ut_dm2 | 区域代码 |

---

## YF_DPDMK

**用途**: 大屏代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 大屏名称 |
| memo | ut_memo | 备注 |
| lb | ut_bz | 类别:0发药,1预检,2收费,3医技 |
| path | varchar(64) | 文件路径与名称 |

---

## YF_DPDYK

**用途**: 大屏和发药窗口对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 dpdm | ut_dm2 | 大屏代码 |
| 🔗 fyckdm | ut_dm2 | 发药窗口代码 |
| lb | ut_bz | 窗口类别:0发药窗口，1收费 |

---

## YF_DPGGK

**用途**: 大屏广告库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 dpdm | ut_dm2 | 大屏代码 |
| bfsx | int | 播放顺序(从小到大) |
| ggnr | varchar(200) | 内容 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| gglx | ut_bz | 广告类型(0：文本，1：图片(jpg,bmp格式)，2：AVI视频（标准格式）) |

---

## YF_PYQDSD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cfxh | ut_xh12 | 处方序号 |
| state | ut_bz | 状态 |

---

## YK_YKYPFKK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 收据号 |
| czyh | ut_czyh | 操作员号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 年月 |
| 🔗 ghdwdm | ut_ghdwdm | 供货单位代码 |
| ghdwmc | ut_mc32 | 供货单位名称 |
| 📅 fkrq | ut_rq16 | 付款日期 |
| fkje | ut_money | 付款金额 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1作废2已审核 |
| memo | ut_memo | 备注 |
| jzbz | ut_bz | 记帐标志0录入1已记帐 |
| create | index | - |
| create | index | - |

---

## YK_YKYPFKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fkxh | ut_xh12 | 付款序号YK_YKYPFKK.xh |
| rkxh | ut_xh12 | 入库序号 |
| fph | ut_sjh | 发票号 |
| jzbz | ut_bz | 记帐标志 0入库1退货3冲价4让利 |
| jzje | ut_money | 金额 |
| memo | ut_memo | 备注 |
| rkmxxh | ut_xh12 | 入库，退货明细序号 |
| create | index | - |
| create | index | - |

---

## YF_YFLSHK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| memo | ut_memo | memo |

---

## YF_YPCYBMXK

**用途**: 药房药品草药包明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czxh | ut_xh12 | 成组序号(对应YK_YPCDMLK中的草药包) |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 数量 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## YF_DBCLZD

**用途**: 药房药品草药包打包，拆包


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| czlx | ut_bz | 操作类型(0 打包 1 拆包) |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jxje | ut_je14 | 进销金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 2：台帐记账) |
| memo | ut_memo | 备注 |

---

## YF_DBCLMX

**用途**: 药房药品草药包打包，拆包明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl10 | 数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| jxce | ut_je14 | 进销差额 |
| memo | ut_memo | memo |

---

## YF_EJYGYLJL

**用途**: 二级药柜预留记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 yfdm | ut_ksdm | 对应药房 |
| kslb | ut_bz | 科室标志 0：科室 1：病区 |
| 🔑 ksdm | ut_ksdm | 科室/病区代码 |
| ksmc | ut_mc32 | 病区或科室名称 |
| hzlyxh | ut_xh12 | 汇总领药序号(kslb=0:YF_KSFYZD.xh;kslb=1:BQ_HZLYD.xh) |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 数量 |
| ⚠️ jlzt | ut_bz | 记录状态 0:正常，1:已回收 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YK_YPCDMLK_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 记录序号 |
| 🔗 idm | ut_xh9 | idm |
| 🔗 lc_idm | ut_xh9 | lc_idm |
| 🔗 gg_idm | ut_xh9 | gg_idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称(商品名) |
| yplh | ut_kmdm | 药品类号(01,02,03) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 jxdm | ut_jxdm | 剂型代码 |
| 🔗 fldm | ut_fldm | 分类代码 |
| zxdw | ut_unit | 最小单位 |
| ggdw | ut_unit | 规格单位 |
| ggxs | ut_dwxs | 规格系数 |
| 🔗 cjdm | ut_cjdm | 厂家代码 |
| cjmc | ut_mc32 | 厂家名称 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| jhdw | ut_unit | 进货单位 |
| jhxs | ut_dwxs | 进货系数 |
| mzdw | ut_unit | 门诊单位 |
| mzxs | ut_dwxs | 门诊系数 |
| zydw | ut_unit | 住院单位 |
| zyxs | ut_dwxs | 住院系数 |
| ekdw | ut_unit | 儿科单位 |
| ekxs | ut_dwxs | 儿科系数 |
| pzwh | ut_mc64 | 批准文号 |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |
| ylsj | ut_money | 零售价(药库单位) |
| ypfj | ut_money | 批发价(药库单位) |
| sxjg | ut_money | 上限价格(药库单位) |
| zfbz | ut_bz | 门诊自费标志 0：不自费 1：自费 |
| zfbl | ut_zfbl | 门诊自费比例 |
| zyzfbz | ut_bz | 住院自费标志 0：不自费 1：自费 |
| zyzfbl | ut_zfbl | 住院自费比例 |
| gzbz | ut_bz | 贵重药品标志  0:普通1：贵重 |
| tsbz | ut_bz | 特殊药品标志 YK_TSBZK.id |
| ljlybz | ut_bz | 累计领药标志 0:普通(按次取整 ) 1：当日累计(按天取整) 2：逐日累计(累计取药) 3：按实际发 |
| psbz | ut_bz | 皮试标志 0：普通     1：皮试(有时间限制) 2：皮试(永久有效) |
| qzbz | ut_bz | 取整标志 0：按次取整 1：按天取整 |
| ybxzbz | ut_bz | 医保限制标志 0：正常，1：限制使用 |
| ybkzbz | ut_bz | 医保控制标志 0：正常，1：控制使用 |
| zbbz | ut_bz | 招标标志0：不招标，1市招标，2区招标，3院招标, 4省招标 |
| zmlb | ut_dm2 | 帐目类别YK_ZMLBK.id |
| yply | ut_dm2 | 药品来源YK_YPLYK.id |
| gmpbz | ut_bz | GMP标志0否1是 |
| flzfbz | ut_bz | 门诊分类自负标志0否1是 |
| zyflzfbz | ut_bz | 住院分类自负标志0否1是 |
| dffbz | ut_bz | 单复方标志(1处理单复方，其他不处理) |
| isdy | ut_bz | 是否对应	0 |
| 🔗 dydm | ut_mc32 | 医保对应代码 |
| bxbz | ut_bz | 报销标志 1 可报 2 不可报 3 部分报 4 适应症 |
| syfw | ut_bz | 使用范围(0 全院使用 1自费使用 2医保使用) |
| yzglbz | ut_bz | 医嘱管理标志(0：普通1：医嘱录入时不显示 2：不用于长期医嘱) |
| isqfkz | ut_bz | 欠费控制标志(0不控制1控制) |
| ⚠️ tybz | ut_bz | 停用标志 0:正常 1：停用 |
| memo | varchar(200) | 备注(医保适应症说明) |
| ypdm1 | ut_xmdm | 药品代码1 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| yxq | ut_sl10 | 缺省有效期(月份为单位)default 24 |
| mrjj | ut_money | 默认进价(药库单位) |
| ypkl | ut_kl | 默认扣率default 75.00 |
| ghdw_id | ut_ghdwdm | 供货单位代码 |
| ghdw_mc | ut_mc32 | 供货单位名称 |
| mrzbj | ut_money | 默认招标价 |
| zbqh | ut_mc32 | 招标期号 |
| zbdw | ut_mc64 | 招标单位 |
| babz | ut_bz | 是否备案标志 0否,1是 |
| qjyybz | ut_bz | 是否抢救用药标志 0否,1是 |
| otcbz | ut_bz | 是否OTC标志 0否,1是 |
| lgypbz | ut_bz | 是否临购药品标志 0否,1是 |
| zbm | ut_xmdm | 自编码, mit,2oo4-12-28,广州用 |
| syzbz | ut_bz | 适应症用药标志(0 |
| hybz | ut_bz | 同规格不允许自动换药标志(0是1否) |
| htbz | ut_bz | 合同标志 0非合同药品 1合同药品 |
| xsbz | ut_bz | 稀释标志(0 |
| zglsj | ut_money | 最高零售价格(药库单位) |
| sjzjbz | ut_bz | 顺加作价标志 |
| ypsms | varchar(250) | 药品说明书扫描文件名 |
| abc | ut_dm2 | 药品ABC属性 |
| jgyj | ut_mc64 | 价格依据 |
| cfyp | ut_bz | 药品拆分标志(0否1是) |
| gfmc | ut_mc32 | 公费名称 |
| ybmc | ut_mc32 | 医保名称 |
| gfbz | ut_bz | 公费标志(0否1是) |
| ybfydj | varchar(3) | 医保费用等级 |
| zbybz | ut_bz | 药品自备标志(0否1是) |
| scypjj | ut_money | 上次药品进价 |
| cybbz | ut_bz | 药品草药包标志: 0否 1是 |
| 📅 rzjlrq | ut_rq16 | 日志记录日期 |

---

## YK_YPQLZD

**用途**: (药库请领帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 统计期 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 qrrq | ut_rq16 | 药库确认日期 |
| 🔗 lrykdm | ut_ksdm | 录入药库代码 |
| 🔗 qrykdm | ut_ksdm | 确认药库代码 |
| czyh | ut_czyh | 录入操作员 |
| qrczyh | ut_czyh | 确认操作员 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| ⚠️ jlzt | ut_bz | 记录状态 0：有效   1：作废 |
| qrbz | ut_bz | 确认标志 0：未确认 1：确认 2：拒绝 |
| qllb | ut_bz | 请领类别 0药库调拔请领 |
| 🔗 syksdm | ut_ksdm | 当前正在使用的科室代码 |
| memo | ut_memo | memo |
| xgxh | ut_xh12 | 采购单序号 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YK_YPQLMX

**用途**: (药库药品请领明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ykdw | ut_unit | 药库单位 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| qlsl | ut_sl10 | 请领数量 |
| sjsl | ut_sl10 | 实际数量 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| pcxh | ut_xh12 | 批次序号 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| memo | ut_memo | memo |
| create | clustered | - |

---

## YF_SYTSYPK

**用途**: 输液特殊药品库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 产地药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| dyyslb | ut_bz | 对应颜色类别(0红色1黄色) |
| memo | ut_memo | memo |

---

## YF_ZPDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yfdm | ut_ksdm | 药房代码 |
| zpbh | ut_dm18 | 转盘编号 |
| zpmc | ut_mc64 | 转盘名称 |

---

## YF_ZPWZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zpbh | ut_dm18 | 转盘编号 |
| wzbh | ut_dm18 | 位置编号 |
| row | int | 所在转盘第几层，或者架柜第几排。当不分层时默认1 |
| col | int | 架柜第几列 |
| sybz | ut_bz | 0:空 1：被使用 |
| 📅 zyrq | ut_rq16 | 占用日期时间，即配药时间 |
| ⚠️ jlzt | ut_bz | 0：有效，  1：作废 |

---

## YK_YPCDMLKZK

**用途**: (产地目录扩展库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | YK_YPCDMLK.idm |
| jgly | ut_dm2 | 字典设置价格来源 YY_JBZDSZK.id(sblb=1) |
| djqx | ut_dm2 | 字典设置定价权限 YY_JBZDSZK.id(sblb=2) |
| kssgljb | ut_dm2 | 抗生素管理级别(YY_JBZDSZK.szlb=3 |

---

## YF_XKCXX

**用途**: (虚库存下限)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| kcxx | ut_sl10 | 库存下限(以最小包装为单位) |

---

## YF_XKCK

**用途**: (虚库存表)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| xkcsl | ut_sl10 | 虚库存数量(以最小包装为单位) |

---

## YK_NTJQSZ

**用途**: (库统计期设置_年库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 统计期 |
| tjqmc | ut_mc64 | 统计期名称 |
| 🔗 ykdm | ut_ksdm | 药库代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志 0:未结帐 1：结帐 2：台帐记账 |
| qcje_pf | ut_je14 | 期初库存金额_批发 |
| qcje_ls | ut_je14 | 期初库存金额_零售 |
| qcje_jx | ut_je14 | 期初进销金额 |
| qmje_pf | ut_je14 | 期末库存金额_批发 |
| qmje_ls | ut_je14 | 期末库存金额_零售 |
| qmje_jx | ut_je14 | 期初进销金额 |
| tzgxwcbz | ut_bz | 台帐更新完成标志(0未操作或已完成1未完成) |

---

## YF_NTJQSZ

**用途**: (药房库存统计期设置_年库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 统计期 |
| tjqmc | ut_mc64 | 统计期名称 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志 0：未结帐 1：结帐 |
| qcje_pf | ut_je14 | 期初库存金额_批发 |
| qcje_ls | ut_je14 | 期出库存金额_零售 |
| qmje_pf | ut_je14 | 期末库存金额_批发 |
| qmje_ls | ut_je14 | 期末库存金额_零售 |
| tzgxwcbz | ut_bz | 台帐更新完成标志(0未操作或已完成1未完成) |

---

## YK_NYPTZK

**用途**: _年库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| cjczyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| yplh | ut_kmdm | 药品类号(01,02,03) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl14 | 药品数量 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jxje | ut_je14 | 进销金额(对有些操作可能没有意义) |
| lb | ut_bz | 类别0:药品操作1：期初 2：期末 3：调整 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| ztsl | ut_sl14 | 在途数量,当czdm为入库时，表示新增在途数量，lb为期初期未表示结存在途 |
| ztje | ut_je14 | 表示在途金额，czdm为入库时，表示新增在途金额，lb为期初期未表示结存在途金额 |
| dpsl | ut_sl14 | 表示到票数量，只有当czdm为入库时，有意义，表示冲本月以前的在途的数量 |
| dpje | ut_je14 | 表示到票金额，只有当czdm为入库时，有意义，表示冲本月以前的在途的金额 |

---

## YK_NYPTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| pcxh | ut_xh12 | 批次序号 |
| ph | varchar(16) | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| zdxh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| tab_name | ut_mc16 | 表名 |
| tab_xh | ut_mc16 | 纪录序号 |
| ylsj | ut_money | 药零售价 |
| ypfj | ut_money | 药批发价 |
| ypjj | ut_money | 药品进价 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| rksl | ut_sl10 | 入库数量 |
| cksl | ut_sl10 | 出库数量 |
| jcsl | ut_sl14 | 结存数量 |
| jcje_ls | ut_je14 | 结存金额 |
| jcje_pf | ut_je14 | 结存金额1 |
| tzje_ls | ut_je14 | 调整金额 |
| tzje_pf | ut_je14 | 调整金额1 |
| rkje_ls | ut_je14 | 入库金额 |
| ckje_ls | ut_je14 | 出库金额 |
| rkje_pf | ut_je14 | 入库金额1 |
| ckje_pf | ut_je14 | 出库金额1 |
| jxce | ut_je14 | 进销差额 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc32 | 操作名称 |
| memo | ut_memo | memo |

---

## YF_NYPTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| cjczyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| yplh | ut_kmdm | 药品类号(01,02,03) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ypsl | ut_sl14 | 药品数量 |
| lsje | ut_je14 | 零售金额 |
| pfje | ut_je14 | 批发金额 |
| jxje | ut_je14 | 进销金额(对有些操作可能没有意义) |
| lb | ut_bz | 类别0:药品操作1：期初 2：期末 3：调整 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| mrjj | ut_money | 默认进价 |

---

## YF_NYPTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ny | ut_ny | 统计期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| zdxh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| tab_name | ut_mc16 | 表名 |
| tab_xh | ut_xh12 | 纪录序号 |
| ylsj | ut_money | 药零售价 |
| ypfj | ut_money | 药批发价 |
| ykxs | ut_dwxs | 药库系数 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| rksl | ut_sl10 | 入库数量 |
| cksl | ut_sl10 | 出库数量 |
| jcsl | ut_sl14 | 结存数量 |
| jcje_ls | ut_je14 | 结存金额 |
| jcje_pf | ut_je14 | 结存金额1 |
| tzje_ls | ut_je14 | 调整金额 |
| tzje_pf | ut_je14 | 调整金额1 |
| rkje_ls | ut_je14 | 入库金额 |
| ckje_ls | ut_je14 | 出库金额 |
| rkje_pf | ut_je14 | 入库金额1 |
| ckje_pf | ut_je14 | 出库金额1 |
| jxce | ut_je14 | 进销差额 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc32 | 操作名称 |
| memo | ut_memo | memo |

---

## YF_YFPB_SJD

**用途**: 药房排班时间段


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| sjmc | ut_mc32 | 时间名称对应于SF_YFDYK.yfmc |
| kssj | ut_rq8 | 开始时间 |
| jssj | ut_rq8 | 结束时间 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1停用 |

---

## YF_YFPB

**用途**: 药房排班


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 rqdm | int | 日期代码从-7表示星期一到七 |
| sjmc | ut_mc32 | 时间名称sjmc为空表示 |
| 🔑 ksdm | ut_rq8 | 科室代码 |
| kslb | ut_bz | 科室类别0科室1病区 |
| mryf | ut_bz | 默认药房表示是 |

---

## YK_YPCGJKHZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cggsdm | ut_ghdwdm | 公司代码 |
| cggsmc | ut_mc64 | 公司名称 |
| memo | ut_memo | - |

---

## YK_YPDWXSB

**用途**: 贵重药品箱规单位设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | - |
| dwlb | ut_bz | 1药房与药库转换,2药库与医药公司 |
| ykdw | ut_unit | 药库单位 |
| xgdw | ut_unit | 箱规单位 |
| xgxs | ut_dwxs | 箱规系数 |

---

## YK_YPCGPTDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cgptid | ut_ksdm | 采购平台代码 |
| cgptname | ut_mc64 | 采购平台名称 |
| memo | ut_memo | - |

---

## YK_YPCDMLK_DYYF

**用途**: 药品字典中要设置药品对应药房功能


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 药品代码 YK_YPCDMLK.idm |
| 🔗 yfdm | ut_ksdm | 药房代码 YF_YFDMK.id |
| memo | ut_memo | - |
| create | index | - |

---

## YF_SYCFPCK

**用途**: 输液处方批次库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| mxxh | ut_xh12 | BQ_SYCFMXK.xh序号 |
| sylyxh | ut_xh12 | BQ_SYCFXXK.xh |
| syfyxh | ut_xh12 | YF_SYFYD.xh 药房输液发药单序号 |
| lyxh | ut_xh12 | 领药序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 申请日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| 🔗 idm | ut_xh9 | idm |
| 🔗 gg_idm | ut_xh9 | gg_idm |
| 🔗 lc_idm | ut_xh9 | lc_idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 数量 |
| ypgg | ut_mc32 | 规格 |
| ypdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| pcmc | ut_mc32 | 频次 |
| ypyf | ut_mc32 | 用法 |
| mcsl | ut_sl10 | 每次数量 |
| mcjl | numeric(12 | 每次剂量 |
| jldw | ut_unit | 每次剂量单位 |
| jzsl | ut_sl10 | 记帐数量 |
| qqlx | ut_bz | 请求类型(0临时1长期) |
| djfl | ut_dm4 | 单据分类 |
| yexh | ut_syxh | 婴儿序号 |
| zbbz | ut_bz | 自备药标志 |
| ⚠️ jlzt | ut_bz | 记录状态(-1撤消输液批次0未发1已发输液批次) |
| ztnr | varchar(100) | 嘱托内容 |
| memo | ut_memo | 备注 |
| groupname | varchar(2) | 组标志 |
| zxsxh | int | 执行顺序号 |
| yzpc | varchar(12) | 批次 |
| tyxh | ut_xh12 | 退药序号（对应的退药的BQ_SYCFXXK.xh） |
| sylsh | ut_xh12 | 输液打印流水号 每次从1开始 |
| tmh | varchar(16) | 条形码号（YF_SYCFPCK.fzxh + '-' + YF_SYCFPCK.zxsxh ） |
| dybz | ut_bz | - |
| create | index | - |
| create | index | - |

---

## YK_YPFJBZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cd_idm | ut_xh9 | 产地idm |
| fjdw | ut_unit | 分级单位 |
| fjxs | ut_dwxs | 分级系数 |
| memo | varchar(100) | 备注 |
| sybz | ut_bz | 使用标志(1使用0停用) |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## YF_YPFJBZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| fjdw | ut_unit | 分级单位 |
| fjxs | ut_dwxs | 分级系数 |
| memo | varchar(100) | 备注 |
| lb | ut_bz | 单位类别(1系统原有单位[门诊单位，住院单位] 0用户自定义分级包装) |
| sybz | ut_bz | 使用标志(1使用0停用) |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| bqyz | ut_bz | 病区医嘱(1使用0不使用) |
| cydy | ut_bz | 出院带药(1使用0不使用) |
| xcf | ut_bz | 小处方  (1使用0不使用) |
| mzfy | mallint | 门诊发药  (1使用0不使用) |
| ksfy | smallint | 科室发药  (1使用0不使用) |

---

## YK_YPYBBLTZ

**用途**: (药库)药品医保比例调整


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 操作员 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| 📅 tjrq | ut_rq16 | 调整日期 |
| tjwh | ut_mc64 | 调整文号 |
| mzzfbz | ut_bz | 门诊自费标志 |
| mzzfbl | ut_zfbl | 门诊自费比例 |
| zyzfbz | ut_bz | 住院自费标志 0：不自费 1：自费 |
| zyzfbl | ut_zfbl | 住院自费比例 |
| mzflzfbz | ut_bz | 门诊分类自负标志 |
| zyflzfbz | ut_bz | 住院分类自负标志 |
| bxbz | ut_bz | 报销标志 1 可报 2 不可报 3 部分报 4 适应症 |
| ⚠️ jlzt | ut_bz | 记录状态0:录入 1：审核 2：作废 3：已调价 |
| memo | ut_memo | memo |

---

## YK_YPFLDDLK

**用途**: (药品分类大大类)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_fldm | 大大类代码 |
| name | ut_mc32 | 大大类名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| memo | ut_memo | memo |

---

## YF_SYYPJLPDFW

**用途**: (药房输液药品计量判断范围)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | - |
| 🔗 gg_idm | ut_xh9 | gg_idm |
| 🔗 idm | ut_xh9 | idm |
| ggxs | ut_dwxs | - |
| czyh | ut_czyh | 操作员 |
| 📅 czrq | ut_rq16 | 操作日期 |

---

## WZ_SGZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 🔗 sgksdm | ut_dm5 | 申购科室代码 |
| 🔗 syksdm | ut_dm5 | 使用科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| 📅 sprq | ut_rq16 | 审批日期 |
| spczy | ut_czyh | 审批操作员 |
| spr | ut_czyh | 审批人(职工编码库) |
| cgjhzd_xh | ut_xh12 | 采购计划单序号(回写) |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 审批标志(0:录入 1:所有审批已结束但未汇总为采购计划单 2:已汇总为采购计划单 3科室完成审批等待其他审批 4已拒绝 5预审核已完成等待集中审批) |
| spyj | ut_mc64 | 审批意见 |
| sgjb | ut_bz | 申购级别(0:一般 1:特殊) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| autocgd | ut_bz | 是否自动生成采购计划单(0：否 1：是) |
| shdh | ut_sjh | 送货单号 |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| fhf | ut_ghdwdm | 发货方 |
| cgczy | ut_czyh | 采购操作员 |
| zxks | ut_dm5 | 直销科室 |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh)

---

## WZ_SGMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| fph | ut_sjh | 发票号(回写) |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| cgj | ut_money | 采购价(实际发生额度) |
| sgsl | ut_sl10 | 申购数量 |
| cgsl | ut_sl10 | 采购批准数量 |
| jzbz | ut_bz | 0:未确认 2:已确认 |
| ⚠️ jlzt | ut_bz | 是否已拒绝(0：通过 1：拒绝) |
| memo | ut_memo | 备注 |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_CRKFSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| crkbz | ut_bz | 出入库标志(0:入库　1:出库) |
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc16 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| tsbz | ut_bz | 特殊标志(0 正常   1 挂帐) |
| memo | ut_memo | 备注 |

---

## WZ_XXDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| yymc | ut_mc16 | 引用名 |
| mc | ut_mc32 | 名称 |
| js | ut_dm12 | 级数 |
| sjlx | ut_bz | 数据类型 |
| dmlx | ut_bz | 代码类型 |
| memo | ut_memo | 备注 |

---

## WZ_XXDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 dm | ut_dm12 | 代码 |
| 🔑 xh | ut_xh12 | 序号 |
| mc | ut_mc16 | 名称 |
| haschild | ut_bz | 有无子级(0:无　1:有) |
| memo | ut_memo | 备注 |

---

## WZ_KSFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_dm5 | 科室代码 |
| ksfl | smallint | 科室分类(YY_KSLBK.lb) |
| ksbzbm | ut_dm15 | 科室标准编码 |
| memo | ut_memo | 备注 |

---

## WZ_WZBMDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| id1 | ut_dm15 | 别名代码 |
| wzxh | ut_xh12 | 消耗品序号 |
| name | ut_mc64 | 别名 |
| mcbz | ut_bz | 名称标志(0 正名 1 别名) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## WZ_XDJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| zfyje | ut_je14 | 总费用金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh)

---

## WZ_XDJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码(暂时记为'00') |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| fcsl | ut_sl10 | 发出数量 |
| dssl | ut_sl10 | 点收数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| xdf | ut_je14 | 洗涤费 |
| qtfy | ut_je14 | 其它费用 |
| memo | ut_memo | 备注 |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_FBJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| zfyje | ut_je14 | 总费用金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh)

---

## WZ_FBJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码(暂时记为'00') |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| fcsl | ut_sl10 | 发出数量 |
| dssl | ut_sl10 | 点收数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| xdf | ut_je14 | 缝补费 |
| qtfy | ut_je14 | 其它费用 |
| memo | ut_memo | 备注 |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_JHWPBMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 jhwpdm | ut_xh12 | 交换物品序号(即医用包信息号) |
| 🔗 xmdm | ut_xh12 | 交换物品的细目序号(即医用包明细的信息号) |
| djfs | ut_bz | 定价方式(医用包定价方式0：自动 1：手工) |
| jgscxs | ut_dwxs | 价格生成系数 |
| zsj | ut_money | 折损价 |
| zscs | ut_sl10 | 折损次数 |
| sl | ut_sl10 | 数量 |
| memo | ut_memo | 备注 |

### 索引

`idx_jhwpdm`(jhwpdm)

---

## WZ_ZRCPDJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| fph | ut_sjh | 发票号(根据HIS单据号的递增算法实现(日期 + 序号)) |
| 📅 djrq | ut_rq16 | 登记日期 |
| zd_xh | ut_xh12 | 帐单序号 |
| jlxh | ut_xh12 | 记录序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 有效期 |
| ggxh | ut_mc32 | 规格型号 |
| zyh | ut_blh | 住院号 |
| brxm | ut_name | 病人姓名 |
| cpxh | ut_mc16 | 产品序号(由医院填入) |
| sssj | ut_rq16 | 手术时间 |
| ssys | ut_name | 手术医生 |
| ghr | ut_name | 供货人 |
| ⚠️ jlzt | ut_bz | 记录状态(0 暂存记录 1 已登记有效记录 2已审核) |
| memo | ut_memo | 备注 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_xh12 | patid |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| brlb | ut_bz | 病人类型(病人类别1门诊2住院) |
| jssjh | ut_sjh | 结算收据号sf_brjsk.sjh |
| 🔑 jsxh | ut_xh12 | 结算收据号zy_brjsk.xh |
| fyxh | ut_sjh | 费用序号zy_brfymxk.xh或是sf_cfmxk中的xh |
| djlb | ut_bz | 0审核前记录，1审核后新记录 |
| xgxh | ut_xh12 | 相关序号，指原记录中保存的审核后记录的序号,如为0表示与xh值一样,即审核前后是同一条记录 |
| cgj | ut_money | 采购价 |
| sl | ut_sl10 | 数量 |
| 🔗 ssysdm | ut_czyh | 手术医生代码 |
| lrczy | ut_czyh | 录入操作员 |
| 🔗 zxksdm | ut_ksdm | 直销科室代码 |
| cgczy | ut_czyh | 采购操作员 |
| 📅 cqrq | ut_rq8 | 出厂日期 |
| tmzsj | ut_mc64 | 条码主数据 |
| tmcsj | ut_mc64 | 条码次数据 |
| sfzh | ut_sfzh | 身份证号 |
| lsj | ut_money | 零售价 |
| 🔗 cjdm | ut_cjdm | 厂家代码 |
| cjmc | ut_mc64 | 厂家名称 |
| ghrmc | ut_mc32 | 供应商名称 |
| addr | ut_mc64 | 地址 |
| ssmc | ut_mc32 | 手术名称 |
| ssdd | ut_mc32 | 手术地点 |
| scd | ut_mc64 | 产品生产地 |
| scz | ut_mc64 | 生产者 |
| 📅 xgrq | ut_rq16 | 修改日期 |
| sex | ut_sex | 性别 |
| birth | ut_rq8 | 出生年月 |
| 📅 delrq | ut_rq16 | 删除日期 |
| delczy | ut_czyh | 删除操作员 |

### 索引

`idx_syxh`(syxh), `idx_patid`(patid), `idx_djrq`(djrq)

---

## WZ_TJQSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志(0:未结帐 1：结帐 2：台帐记账) |
| qcje | ut_je14 | 期初库存金额_采购 |
| qmje | ut_je14 | 期末库存金额_采购 |
| memo | ut_memo | 备注 |

---

## WZ_WBRKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 crkdm | ut_dm2 | 入库方式代码 |
| ny | ut_ny | 年月 |
| rkdh | ut_sjh | 入库单号 |
| shdh | ut_sjh | 送货单号 |
| cgjhzd_xh | ut_xh12 | 采购计划帐单序号(仅当入库方式为"直销入库"时，填入) |
| 🔑 ksdm | ut_dm5 | 科室代码(直销出库科室代码：仅当入库方式为"直销入库"时，代码所指定的科室) |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| 📅 dprq | ut_rq8 | 到票日期(根据入库日期和到票日期判断本期到票。) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员(职工代码库) |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczy | ut_czyh | 记帐操作员 |
| fhf | ut_ghdwdm | 发货方(供货商代码)(外部单位代码或者是科室代码) |
| cgczy | ut_czyh | 采购经手人(职工代码库) |
| cgje | ut_je14 | 采购金额 |
| zjly | ut_dm2 | 资金来源(WZ_ZJLYK.id) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲 4:库存记帐台帐未记帐) |
| gzbz | ut_bz | 挂帐标志(0：正常入库 1：挂帐入库 即估价标志) |
| dpbz | ut_bz | 到票标志(0：正常(包括挂帐)，1：到票记录，2：在途到票完成) |
| cxbz | ut_bz | 撤消标志(0：正常 1：撤销入库) |
| fkbz | ut_bz | 付款标志(0 未付款 1 已付款 2 已付款完成) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| hzbz | ut_bz | 汇总标志(0 未汇总 1 已汇总) |
| memo | ut_memo | 备注 |
| ckzjly | ut_dm2 | 出库资金来源 |
| lyr | ut_name | 领用人 |
| shuilv | ut_kl | 税率(百分数) |
| xgxh | ut_xh12 | 相关序号(红冲时，新产生的记录中xgxh保存原单据的序号) |
| cwqrbz | ut_bz | 财务确认标志(0未确认，1已确认) |
| cwqrczy | ut_czyh | 财务确认操作员 |
| 📅 cwqrrq | ut_rq16 | 财务确认日期 |

### 索引

`idx_rkdh`(rkdh)

---

## WZ_WBRKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| 📅 dprq | ut_rq8 | 到票日期(根据入库日期和到票日期判断本期到票。) |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| sl | ut_sl10 | 数量 |
| kl | ut_kl | 扣率(市场价和采购价的差价率) |
| cfwz | ut_mc16 | 存放位置 |
| xgxh | ut_xh12 | 相关序号((到票时记录冲账记录序号)) |
| dpbz | ut_bz | 到票标志(0：正常(包括挂帐)，1：到票记录(回写) ) |
| fkbz | ut_bz | 付款标志(0 未付款 1 已付款 2 已付款完成) |
| memo | varchar(100) | 备注 |
| thsl | ut_sl10 | 退货数量 |
| shuilv | ut_kl | 税率 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1未审核2审核通过3审核不通过 |
| shuije | ut_je14 | 税额 |
| cgje | ut_je14 | 采购金额 |
| xdph | ut_mc32 | 消毒批号（卫生材料需要录入） |
| 📅 scrq | ut_rq8 | 生产日期 |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_WZZKC


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| yjdw | ut_unit | 一级单位 |
| dwxs | ut_dwxs | 单位系数 |
| kcsl | ut_sl14 | 库存数量 |
| kccgje | ut_je14 | 库存采购金额 |
| jjj | ut_money | 加价价 |
| cfwz | ut_mc16 | 存放位置 |
| memo | ut_memo | 备注 |

### 索引

`idx_xxh`(xxh)

---

## WZ_WZPCK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号(在别的表中存为批次序号：代表库房代码、信息号、批号、效期、市场价、采购价) |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| yjdw | ut_unit | 一级单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 有效期 |
| kcsl | ut_sl10 | 库存数量 |
| kccgje | ut_je14 | 库存采购金额 |
| jjj | ut_money | 加价价(不再使用，因为加价是具体到具体物资的，不需要到具体批次) |
| cfwz | ut_mc16 | 存放位置(也称柜号) |
| shbz | ut_bz | 审核标志(0未审核1审核通过2审核不通过) |
| shczyh | ut_czyh | 审核操作员号 |
| shyj | ut_mc64 | 审核意思 |
| memo | ut_memo | 备注 |
| 📅 scrq | ut_rq8 | 生产日期 |
| xdph | ut_mc32 | 消毒批号 |

### 索引

`idx_xxh`(xxh)

---

## WZ_KFTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 台帐序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| ny | ut_ny | 年月 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| lb | ut_bz | 类别(0:药品操作1：期初 2：期末 3：调整) |
| czyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| sl | ut_sl14 | 数量 |
| cgje | ut_je14 | 采购金额 |
| jjzjje | ut_je14 | 加价作价金额 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| memo | ut_memo | - |

### 索引

`idx_xxh`(xxh)

---

## WZ_KFTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tzxh | ut_xh12 | 台帐序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc64 | 操作名称 |
| tab_name | ut_mc32 | 表名 |
| tab_xh | ut_xh12 | 记录序号 |
| rsl | ut_sl10 | 入数量 |
| csl | ut_sl10 | 出数量 |
| jcsl | ut_sl10 | 结存数量 |
| rje | ut_je14 | 入金额 |
| cje | ut_je14 | 出金额 |
| jcje | ut_je14 | 结存金额 |
| tzje | ut_je14 | 调整金额 |
| jjj | ut_money | 加价价 |
| memo | ut_memo | 备注 |

### 索引

`idx_tzxh`(tzxh), `idx_czrq`(czrq)

---

## WZ_KSTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 台帐序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| ny | ut_ny | 年月 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| lb | ut_bz | 类别(0:药品操作1：期初 2：期末 3：调整) |
| czyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| sl | ut_sl14 | 数量 |
| cgje | ut_je14 | 采购金额 |
| jjzjje | ut_je14 | 加价作价金额 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| memo | ut_memo | - |

### 索引

`idx_ksdm`(ksdm), `idx_xxh`(xxh), `idx_xxhphxq`(ksdm,ny,xxh,ph,xq,lb)

---

## WZ_KSTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tzxh | ut_xh12 | 台帐序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc64 | 操作名称 |
| tab_name | ut_mc32 | 表名 |
| tab_xh | ut_xh12 | 记录序号 |
| rsl | ut_sl10 | 入数量 |
| csl | ut_sl10 | 出数量 |
| jcsl | ut_sl10 | 结存数量 |
| rje | ut_je14 | 入金额 |
| cje | ut_je14 | 出金额 |
| jcje | ut_je14 | 结存金额 |
| tzje | ut_je14 | 调整金额 |
| jjj | ut_money | 加价价 |
| memo | ut_memo | 备注 |

### 索引

`idx_tzxh`(tzxh), `idx_czrq`(czrq)

---

## WZ_GRTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 台帐序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 rydm | ut_czyh | 个人代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| ny | ut_ny | 年月 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| lb | ut_bz | 类别(0:药品操作1：期初 2：期末 3：调整) |
| czyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| sl | ut_sl14 | 数量 |
| cgje | ut_je14 | 采购金额 |
| jjzjje | ut_je14 | 加价作价金额 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| memo | ut_memo | - |

### 索引

`idx_rydm`(rydm), `idx_xxh`(xxh), `idx_xxhphxq`(rydm,ny,xxh,ph,xq,lb)

---

## WZ_GRTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tzxh | ut_xh12 | 台帐序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc64 | 操作名称 |
| tab_name | ut_mc32 | 表名 |
| tab_xh | ut_xh12 | 记录序号 |
| rsl | ut_sl10 | 入数量 |
| csl | ut_sl10 | 出数量 |
| jcsl | ut_sl10 | 结存数量 |
| rje | ut_je14 | 入金额 |
| cje | ut_je14 | 出金额 |
| jcje | ut_je14 | 结存金额 |
| tzje | ut_je14 | 调整金额 |
| jjj | ut_money | 加价价 |
| memo | ut_memo | 备注 |

### 索引

`idx_tzxh`(tzxh)

---

## WZ_WZPMDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| wzxh | ut_xh12 | 消耗品序号 |
| 🔑 id | ut_wzdm | 消耗品代码 |
| name | ut_mc64 | 名称 |
| 🔗 zxdwdm | ut_unit | 单位(最小使用单位) |
| 🔗 fldm | ut_dm12 | 分类代码 |
| sx | ut_bz | 属性(0：普通材料 1：医用包 2：卫生材料 3：被服 9：其它) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| gbm | ut_dm15 | 国标码 |
| memo | ut_memo | 备注 |
| fylb | ut_dm2 | 费用类别 |

### 索引

`idx_wzxh`(wzxh)

---

## WZ_WZGGDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xxh | ut_xh12 | 消耗品基本信息号 |
| wzxh | ut_xh12 | 消耗品序号 |
| 🔗 wzggdm | ut_wzdm | 物资规格代码 |
| yjdw | ut_unit | 一级单位 |
| dwxs | ut_dwxs | 单位系数 |
| ggxh | ut_mc32 | 规格型号 |
| pp | ut_mc16 | 品牌 |
| 🔗 cjdm | ut_cjdm | 厂家代码 |
| cjmc | ut_mc64 | 厂家名称 |
| tscl | ut_bz | 特殊材料(0 普通 1 植入产品) |
| clxhfs | ut_bz | 材料消耗方式(0 报损 1 一次性 2 分摊 3 不记分户帐) |
| ftcs | ut_sl10 | 分摊次数 |
| ftzq | ut_sl10 | 分摊周期 |
| ckdj | ut_money | 参考单价 |
| zxcgj | ut_money | 最新采购价 |
| sfglph | ut_bz | 是否管理批号 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 停用) |
| bkbz | ut_bz | 备库标志(0 不备库 1 备库） |
| memo | ut_memo | 备注 |
| bz | ut_mc32 | 包装 |
| bzrl | ut_mc32 | 包装容量 |
| sfwscl | ut_bz | 是否卫生材料(暂时不用，默认为0) |
| jglb | ut_dm2 | 价格类别(WZ_JGLBK.id) |
| sfxycj | ut_bz | 是否需要抽检 |
| ycxbz | ut_bz | 一次性物品标志1直接，0间接 |
| qrbz | ut_bz | 确认标志(0否,1是－自动生成收费小项目 2作废撤消) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| zxdj | ut_je14 | 最新单间单价 |
| ghdw_id | ut_ghdwdm | 供应商代码 |
| ghdw_mc | ut_mc32 | 供应商名称 |
| krksl | ut_sl10 | 可入库数量 |
| zbh | ut_mc16 | 招标号 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| scd | ut_mc64 | 生产地 |
| scz | ut_mc64 | 生产者 |
| wzlybz | ut_bz | 物资来源（0国产、1进口、2合资） |
| 🔗 dzdm | ut_dm15 | - |
| srfs | ut_bz | 舍入方式(0 舍入到分 1舍入到角 2舍入到元 3舍入到10元 4舍入到百元  舍入都为4舍5入) |
| cfks | ut_ksdm | 存放科室 |
| zblx | ut_bz | 招标类型 0部标、1省标、2市标、3其他 |

### 索引

`idx_wzxh`(wzxh)

---

## WZ_WZFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 分类码 |
| name | ut_mc32 | 分类名称 |
| 🔗 dldm | ut_dm4 | 大类代码 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## WZ_KFMCK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| kfmc | ut_mc64 | 库房名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| kfjb | ut_bz | 库房级别(0：一级仓库 1：二级库房 2:三级库房) |
| zzbz | ut_bz | 是否增殖库房(0:否 1:是) |
| memo | ut_memo | 备注 |

---

## WZ_KCBJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| kcsx | ut_sl10 | 库存上限 |
| kcxx | ut_sl10 | 库存下限 |
| memo | ut_memo | 备注 |

---

## WZ_CKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码(调出方) |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ql_xh | ut_xh12 | 请领序号 |
| shf | ut_czyh | 收货方 |
| shr | ut_czyh | 收货人 |
| shfbz | ut_bz | 收货方标志(0:仓库 1:部门 2:个人) |
| lyr | ut_name | 领用人 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账已核对密码 2:已记账未核对密码 3:红冲 4:库存记帐台帐未记帐) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| qrbz | ut_bz | 确认标志(0：未确认 1：确认 2：拒绝) |
| lybz | ut_bz | 来源标志(0: 直接出库 1: 请领出库 2:赠送出库) |
| hzbz | ut_bz | 汇总标志(0 未汇总 1 已汇总) |
| ydybz | ut_bz | 已打印标志(0未打印 1已打印)审核后才更新此标志 |
| wbrkzd_xh | ut_xh12 | 外部入库单序号 |
| qlzl | ut_dm2 | 请领帐类 |
| memo | ut_memo | 备注 |
| zjly | ut_dm2 | 出库资金来源 |
| ydjh | ut_sjh | 原单据号 |
| 📅 ydrq | ut_rq16 | 原单日期 |
| cwqrbz | ut_bz | 财务确认标志(0未确认，1已确认) |
| cwqrczy | ut_czyh | 财务确认操作员 |
| 📅 cwqrrq | ut_rq16 | 财务确认日期 |
| kyxmid | ut_ksdm | 科研项目id |

### 索引

`idx_djh`(djh)

---

## WZ_CKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| sl | ut_sl10 | 数量 |
| brlysl | ut_sl10 | 病人领用数量(出库时指定，为出库数量的一部分，必小于出库数量) |
| tksl | ut_sl10 | 退库数量(方便根据出库情况退库) |
| cgj | ut_money | 采购价(实际发生额度) |
| ckkl | ut_kl | 出库扣率(根据配置参数输入) |
| je | ut_je14 | 金额 |
| dhbz | ut_bz | 调换标志	0:正常 1:调换 |
| memo | ut_memo | 备注 |
| shr | ut_czyh | 收货人(WZ_CKZD.shfbz=2 and shr=''时填入) |
| lyr | ut_name | 领用人(WZ_CKZD.shfbz=2 and shr=''时填入) |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_BSZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| bsbm | ut_dm5 | 报损部门(bsjb=1,3,4时填人) |
| bsry | ut_czyh | 报损人员(bsjb=2时填人) |
| bsjb | ut_bz | 报损级别(0 仓库报损 1 部门报损 2 个人报损 3科室报损　4病区报损) |
| bsr | ut_name | 报损人(bsjb<>2时存放报损人名称) |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| spyj | ut_mc64 | 审批意见 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

---

## WZ_BSMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| sl | ut_sl10 | 数量 |
| cgj | ut_money | 采购价(实际发生额度) |
| bsyy | ut_mc64 | 报损原因 |
| memo | ut_memo | 备注 |
| bsry | ut_czyh | 报损人员(WZ_BSZD.bsjb=2 and bsry=''时填入) |

---

## WZ_PDZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| pkcgje | ut_je14 | 盘亏采购金额 |
| pycgje | ut_je14 | 盘赢采购金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| isonlysl | ut_bz | 是否只盘库存:0否，能盘库存和金额 1是，只盘库存 |
| memo | ut_memo | 备注 |

---

## WZ_PDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| cgj | ut_money | 采购价(实际发生额度) |
| 📅 sxrq | ut_rq8 | 失效日期 |
| zmsl | ut_sl14 | 帐面数量 |
| zmje | ut_je14 | 账面金额 |
| pdsl | ut_sl14 | 盘点数量 |
| pdje | ut_je14 | 盘点金额 |
| cfwz | ut_mc16 | 存放位置(也称柜号) |
| memo | ut_memo | 备注 |

---

## WZ_CGJHZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| lybz | ut_bz | 来源标志(0:手工 1:由库存报警生成 2:由申购单生成) |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 2：已入库 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |
| 📅 rkshrq | ut_rq16 | 入库审核日期 |
| tzbz | ut_bz | 通知标志 |
| tzghs | ut_ghdwdm | 通知供货商代码 |
| 📅 tzrq | ut_rq16 | 通知供货商日期 |
| shdh | ut_sjh | 送货单号 |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| fhf | ut_ghdwdm | 发货方 |
| cgczy | ut_czyh | 采购操作员 |
| zxks | ut_dm5 | 直销科室 |

---

## WZ_CGJHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| sgxh | ut_xh12 | 申购单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| fph | ut_sjh | 发票号(回写) |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| cgj | ut_money | 采购价(实际发生额度) |
| kccgj | ut_money | 库存采购价 |
| kcsl | ut_sl10 | 库存数量 |
| sghzsl | ut_sl10 | 申购汇总数量 |
| cgjhsl | ut_sl10 | 采购计划数量 |
| cgsl | ut_sl10 | 采购数量（实际批准数量） |
| memo | ut_memo | 备注 |
| tzbz | ut_bz | 通知标志 |
| tzghs | ut_ghdwdm | 通知供货商代码 |
| 📅 tzrq | ut_rq16 | 通知供货商日期 |
| rksl | ut_sl10 | 入库数量 |
| jzbz | ut_bz | 0:未记帐 2:已入库 |
| sgks | ut_mc32 | 申购科室 |
| ghdw | ut_mc64 | 供货单位 |

---

## WZ_TJZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tz_xh | ut_xh12 | 通知序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| tyje | ut_je14 | 调赢金额-批发(科室领用价) |
| tyje0 | ut_je14 | 调赢金额-零售(病人使用价) |
| tkje | ut_je14 | 调亏金额-批发(科室领用价) |
| tkje0 | ut_je14 | 调亏金额-零售(病人使用价) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

---

## WZ_TJTZZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

---

## WZ_TJTZMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号((消耗品基本信息库)) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| cgj | ut_money | 采购价(实际发生额度) |
| ypfj | ut_money | 原批发价(科室领用价) |
| ylsj | ut_money | 原零售价(病人使用价) |
| xpfj | ut_money | 新批发价(科室领用价) |
| xlsj | ut_money | 新零售价(病人使用价) |
| tjsl | ut_sl10 | 调价数量 |
| memo | ut_memo | 备注 |

---

## WZ_TJMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| tz_xh | ut_xh12 | 通知序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号((消耗品基本信息库)) |
| xhpmc | ut_mc64 | 消耗品名称 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| cgj | ut_money | 采购价(实际发生额度) |
| ypfj | ut_money | 原批发价(科室领用价) |
| ylsj | ut_money | 原零售价(病人使用价) |
| xpfj | ut_money | 新批发价(科室领用价) |
| xlsj | ut_money | 新零售价(病人使用价) |
| tjsl | ut_sl10 | 调价数量 |
| memo | ut_memo | 备注 |

---

## WZ_TKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 sjkfdm | ut_dm5 | 上级库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| tklx | ut_bz | 退库类型(0:科室 1:个人) |
| 🔗 kfdm | ut_dm5 | 库房代码(tklx=0时有效，存放退库科室代码) |
| tkr | ut_czyh | 退库人(tklx=1时有效，存放退库人员编码) |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| qrbz | ut_bz | 确认标志(0：未确认 1：确认 2：拒绝) |
| tklb | ut_bz | 退库类别（0正常1其它） |
| memo | ut_memo | 备注 |
| ql_xh | ut_xh12 | 请领序号 |
| kfzl | ut_dm2 | 二级库房帐类代码 |
| tkzjly | ut_dm2 | 退库资金来源 |
| tkczy | ut_czyh | 退库操作员 |
| cwqrbz | ut_bz | 财务确认标志(0未确认，1已确认) |
| cwqrczy | ut_czyh | 财务确认操作员 |
| 📅 cwqrrq | ut_rq16 | 财务确认日期 |

---

## WZ_TKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| tksl | ut_sl10 | 退库数量 |
| cgj | ut_money | 采购价(实际发生额度) |
| ckmxxh | ut_xh12 | 出库明细序号 |
| memo | ut_memo | 备注 |

---

## WZ_DRZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dc_xh | ut_xh12 | 调出序号(无调出单时为空) |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 🔗 dckfdm | ut_dm5 | 调出库房代码 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| dcczyh | ut_czyh | 调出操作员 |
| 🔗 drkfdm | ut_dm5 | 调入库房代码 |
| 📅 drrq | ut_czyh | 调入日期 |
| drczyh | ut_czyh | 调入操作员 |
| cgje | ut_je14 | 采购金额 |
| 🔗 drzldm | ut_dm2 | 调入帐类代码 |
| 🔗 dczldm | ut_dm2 | 调出帐类代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

---

## WZ_DRMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| dbsl | ut_sl10 | 调拨数量 |
| memo | ut_memo | 备注 |

---

## WZ_THZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员(职工代码库) |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| 🔗 ghdwdm | ut_ghdwdm | 供货单位 |
| thje | ut_je14 | 退货金额 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| hzbz | ut_bz | 汇总标志(0 未汇总 1 已汇总) |
| fph | ut_sjh | 发票号 |
| memo | ut_memo | 备注 |
| rkdjh | ut_sjh | 入库单据号 |
| rkzdxh | ut_xh12 | 入库帐单序号 |
| thzjly | ut_dm2 | 退货资金来源 |
| thbz | ut_bz | 退货标志 0:取到批次库 1：取外部入库 |
| cgczy | ut_czyh | 采购经手人(职工代码库) |
| ytkje | ut_je14 | 已退款金额,退货单fkbz<>2有效 |
| fkbz | ut_bz | 付款标志 |

---

## WZ_THMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| sl | ut_sl10 | 数量 |
| thdj | ut_money | 退货单价 |
| memo | ut_memo | 备注 |
| fkbz | ut_bz | 付款标志(0 未付款 1 已付款 2 已付款完成) |
| ytkje | ut_je14 | 已退款金额,退货单fkbz<>2有效 |

---

## WZ_ZCPRKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 入库金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

---

## WZ_ZCPRKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| rksl | ut_sl10 | 入库数量 |
| jgf | ut_je14 | 加工费 |
| memo | ut_memo | 备注 |

---

## WZ_CZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 操作代码 |
| name | ut_mc16 | 操作名称 |
| tab_name | ut_mc32 | 操作表名 |
| zfbz | ut_bz | 正负标志((0：+，1-，2零)) |
| dwsz | ut_bz | 单位设置(0:否 1:是 设置单位类别) |
| memo | ut_memo | 备注 |

---

## WZ_DCZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 🔗 dckfdm | ut_dm5 | 调出库房代码 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| dcczyh | ut_czyh | 调出操作员 |
| 🔗 drkfdm | ut_dm5 | 调入库房代码 |
| 📅 drrq | ut_rq16 | 调入日期 |
| drczyh | ut_czyh | 调入操作员 |
| cgje | ut_je14 | 采购金额 |
| 🔗 drzldm | ut_dm2 | 调入帐类代码 |
| 🔗 dczldm | ut_dm2 | 调出帐类代码 |
| qrbz | ut_bz | 确认标志( 0：未确认 1：确认 2：拒绝) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh), `idx_dcrq`(dcrq), `idx_drrq`(drrq)

---

## WZ_DCMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_menu | 采购价(实际发生额度) |
| dbsl | ut_sl10 | 调拨数量 |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_MCMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| mcj | ut_money | 卖出价 |
| sl | ut_sl10 | 数量 |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_MCZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 🔗 dckfdm | ut_dm5 | 调出库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| dcczyh | ut_czyh | 调出操作员 |
| 🔗 xsdwdm | ut_ghdwdm | 销售单位代码 |
| mcje | ut_je14 | 卖出金额 |
| cgje | ut_money | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh), `idx_dcrq`(dcrq)

---

## WZ_QLZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 sjkfdm | ut_dm5 | 上级库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 kfdm | ut_dm5 | 库房/部门代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| qrczyh | ut_czyh | 确认操作员 |
| spr | ut_czyh | 审批人(职工编码库) |
| spyj | ut_mc64 | 审批意见 |
| cgje | ut_je14 | 采购金额 |
| qrbz | ut_bz | 确认标志(0：未确认(已审核) 1：确认 2：拒绝 3:录入未审核(请领单需审核时的录入状态)) |
| jjly | varchar(1000) | 拒绝理由 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| autosgd | ut_bz | 是否根据库存自动生成申购单(0：否 1：是) |
| sgzd_xh | ut_xh12 | 申购单序号(自动生成的申购单序号) |
| memo | varchar(50) | 备注扩充长度 |
| qlksmc | ut_mc32 | 请领科室名称 |
| qlkslx | ut_bz | 请领科室类型(0:库房1:科室/病区) |
| qlzl | ut_dm2 | 请领帐类 |
| kyxmid | ut_ksdm | 科研项目id |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq)

---

## WZ_QLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| qlsl | ut_sl10 | 请领数量 |
| sjsl | ut_sl10 | 实际数量 |
| brlysl | ut_sl10 | 病人领用数量(为请领数量的一部分，必小于请领数量) |
| cgj | ut_money | 采购价(实际发生额度) |
| jzbz | ut_bz | 0:未记帐 2:已入库 4:拒绝 |
| sgbz | ut_bz | 申购标志 |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_YFKDZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| rkdh | ut_sjh | 入库单号 |
| fhf | ut_ghdwdm | 发货方(供货商代码)(外部单位代码或者是科室代码) |
| cgje | ut_je14 | 采购金额 |
| bcfkje | ut_je14 | 本次付款金额 |
| ye | ut_je14 | 余额 |
| fkpzh | ut_sjh | 付款凭证号 |
| fkr | ut_name | 付款人 |
| fksj | ut_rq16 | 付款时间 |
| czyh | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| wcbz | ut_bz | 付款完成标志(0:未完成　1:已完成) |
| memo | ut_memo | 备注 |
| fph | ut_sjh | 增加发票号字段 |
| lb | ut_bz | 增加票据号来源 0：物资外部入库单 1：补差价入库单 |
| yzd_xh | ut_xh12 | 增加原帐单序号，即发票号来源为1时，其在外部入库单的序号 |
| fkbz | ut_bz | 增加原帐单序号，即发票号来源为1时，其在外部入库单的序号 |

### 索引

`idx_rkdh`(rkdh), `idx_lrrq`(lrrq)

---

## WZ_RKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| dc_xh | ut_xh12 | 调出序号 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 🔗 dckfdm | ut_dm5 | 调出库房代码 |
| 🔗 dczldm | ut_dm2 | 调出帐类代码 |
| 📅 dcrq | ut_rq16 | 调出日期 |
| dcczyh | ut_czyh | 调出操作员 |
| 🔗 drkfdm | ut_dm5 | 调入库房代码 |
| 🔗 drzldm | ut_dm2 | 调入帐类代码 |
| 📅 drrq | ut_rq16 | 调入日期 |
| drczyh | ut_czyh | 调入操作员 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh), `idx_drrq`(drrq)

---

## WZ_RKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| drsl | ut_sl10 | 调入数量 |
| cgj | ut_money | 采购价(实际发生额度) |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_BMDBZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| dcbm | ut_dm5 | 调出部门 |
| drbm | ut_dm5 | 调入部门 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh), `idx_kfrq`(kfrq)

---

## WZ_BMDBMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| dbsl | ut_sl10 | 调拨数量 |
| cgj | ut_money | 采购价(实际发生额度) |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_KFTZMBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔑 id | ut_dm2 | 代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| name | ut_mc16 | 名称 |
| czjh | ut_mc64 | 操作(代码)集合 |
| rcbz | ut_bz | 入出标志(0：+，1-) |
| memo | ut_memo | 备注 |

---

## WZ_KFPDMBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djlb | ut_bz | 单据类别(0盘点1外部入库2出库) |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| name | ut_mc16 | 模板名称 |
| czyh | ut_czyh | 操作员 |
| 📅 cjrq | ut_rq16 | 创建日期 |
| ⚠️ jlzt | ut_bz | 记录状态(0：+，1-) |
| memo | ut_memo | 备注 |

---

## WZ_KFPDMBMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| mbxh | ut_xh12 | 模板序号 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| sl | ut_sl10 | 数量(可以为空) |
| memo | ut_memo | 备注 |

---

## WZ_YCLLYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh), `idx_kfrq`(kfrq)

---

## WZ_YCLLYMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| sl | ut_sl10 | 数量 |
| cgj | ut_money | 采购价(实际发生额度) |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_WZDLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 大类代码 |
| name | ut_mc32 | 大类名称 |
| lyfs | ut_bz | 领用方式(暂不用) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| ddl_id | ut_dm4 | 大大类代码 WZ_WZDDLK.ddl_id |

---

## WZ_DWDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| dwlb | ut_bz | 单位类别(1库房单位，2部门单位或最小单位) |

---

## WZ_ZLDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| zlmc | ut_mc32 | 帐类名称 |
| xsph | ut_bz | 显示批号(0：不显示 1：显示 默认1) |
| fndjhsc | ut_bz | 单据号自动生成(0：手工录入 1：自动 默认自动生成1) |
| fnzwgl | ut_bz | 帐务管理(0：否 1：是 默认0) |
| phscfs | ut_bz | 批号生成方式(0：系统默认(批号00000效期21021212)1：批号当日，效期用户指定(当效期指定为100年时按系统默认)2:批号效期自选) |
| xqns | ut_sl10 | 效期年数(默认2) |
| xkc | ut_bz | 是否使用虚库存(0否1是) |
| fnbqdjhsc | ut_bz | 科室/病区单据号自动生成(0：手工录入 1：自动 默认自动生成1) |
| fnmrckdh | ut_bz | 默认出库调换(0：否 1：是:参数A066打开时才能使用) |

---

## WZ_ZLSQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| czryh | ut_czyh | 操作人员代码 |
| 🔗 fldm | VARCHAR(3000) | 分类代码(以逗号隔开的分类代码) |

---

## WZ_ZLDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 fldm | VARCHAR(3000) | 分类代码(以逗号隔开的分类代码) |

---

## WZ_KSCLJSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| xxh | ut_xh12 | 基本信息号 |
| js | ut_sl10 | 基数 |

---

## WZ_FTJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码(区别是什么库表) |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 有效期 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 🔗 rydm | ut_czyh | 个人代码 |
| lb | ut_bz | 类别(0 科室台帐 1 个人台帐) |
| ysje | ut_je14 | 原始金额 |
| dqje | ut_je14 | 当前金额 |
| mcftje | ut_je14 | 每次分摊金额 |
| ftzq | ut_sl10 | 分摊周期 |
| dqzq | ut_sl10 | 当前周期 |

### 索引

`idx_xh`(xh), `idx_zdxh`(zd_xh)

---

## WZ_CLJGK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xxh | ut_xh12 | 消耗品基本信息号 |
| pfj | ut_money | 批发价(此价格为默认价格) |
| lsj | ut_money | 零售价(此价格为默认价格) |
| djfs | ut_bz | 定价方式(0 比例系数法 1 统一定价 2 均价法) |
| jgxs | ut_dwxs | 价格系数 |
| 🔗 xxmdm | ut_xmdm | 收费小项目代码 |
| sfyb | ut_bz | 是否医保 |
| sfzb | ut_bz | 是否招标 0否1是 |
| sfwscg | ut_bz | 是否网上采购　0否1是 |
| memo | ut_memo | 备注 |

### 索引

`idx_xxh`(xxh)

---

## WZ_FLXDZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| jgf | ut_je14 | 加工费 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账) |
| ydybz | ut_bz | 已打印标志(0未打印 1已打印)审核后才更新此标志 |
| memo | ut_memo | 备注 |

### 索引

`idx_xh`(xh)

---

## WZ_FLXDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| xhpmc | ut_mc64 | 消耗品名称 |
| sl | ut_sl10 | 数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| jgf | ut_je14 | 加工费 |
| memo | ut_memo | 备注 |
| xdfs | ut_dm4 | 消毒方式 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_DBCLZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| OpType | ut_bz | 操作类型(0 打包 1 拆包) |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| memo | ut_memo | 备注 |

### 索引

`idx_xh`(xh)

---

## WZ_DBCLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xhpmc | ut_mc64 | 消耗品名称 |
| sl | ut_sl10 | 数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_DBCLMX_D


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| mx_xh | ut_xh12 | 账单明细序号 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| xhpmc | ut_mc64 | 消耗品名称 |
| sl | ut_sl10 | 数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_BJHZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| djh | ut_sjh | 单据号 |
| ny | ut_ny | 年月 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 采购金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| qlxh | ut_xh12 | 请领序号 |
| dybz | ut_bz | 打印标志 |
| memo | ut_memo | 备注 |

### 索引

`idx_xh`(xh)

---

## WZ_BJHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| sl | ut_sl10 | 数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| memo | ut_memo | 备注 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_FTLSDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ftjlxh | ut_xh12 | 分摊记录序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| bcftje | ut_je14 | 本次分摊金额 |
| 📅 czrq | ut_rq16 | 操作日期 |

### 索引

`idx_kfdm`(kfdm)

---

## WZ_BCJRKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| fhf | ut_ghdwdm | 发货方(供货商代码)(外部单位代码或者是科室代码) |
| fph | ut_sjh | 发票号 |
| 📅 kprq | ut_rq8 | 开票日期 |
| 📅 dprq | ut_rq8 | 到票日期(根据入库日期和到票日期判断本期到票。) |
| ydjh | ut_sjh | 原单据号 |
| yzd_xh | ut_xh12 | 原帐单序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员(职工代码库) |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| cgje | ut_je14 | 采购金额 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

---

## WZ_GJKCJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| zd_xh | ut_xh12 | 帐单序号(外部入库帐单序号) |
| 📅 rkrq | ut_rq16 | 入库日期(外部入库的记帐日期) |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| rksl | ut_sl10 | 估价入库数量 |
| rkje | ut_je14 | 估价入库金额 |
| kcsl | ut_sl10 | 库存数量 |
| kcje | ut_je14 | 库存金额 |
| clbz | ut_bz | 处理标志(0：未处理 1：已处理 2：分户已金额调整) |
| sjj | ut_money | 实际价(补差价时的实际价) |
| gxcj | ut_money | 更新差价(后台更新时的差价) |
| memo | ut_memo | 备注 |

---

## WZ_KSJETZZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| djh | ut_sjh | 单据号 |
| tzfs | ut_bz | 调整方式(0 直接录入 1 根据估价物资流动跟踪选择) |
| tzje | ut_je14 | 调整金额 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员(职工代码库) |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

---

## WZ_KSJETZMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ykcje | ut_je14 | 原库存金额 |
| xkcje | ut_je14 | 新库存金额 |
| tzyy | ut_mc64 | 调整原因 |
| memo | ut_memo | 备注 |
| ykc | ut_sl10 | - |
| xkc | ut_sl10 | - |

---

## WZ_BCJRKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| sl | ut_sl10 | 数量 |
| gjj | ut_money | 估计价(实际发生额度) |
| sjj | ut_money | 实际价 |
| memo | ut_memo | 备注 |
| mxfph | ut_sjh | 明细发票号 |
| fkbz | ut_bz | 增加付款标志字段(0 未付款 1 已付款 2 已付款完成) |
| thsl | ut_sl10 | 退货数量 |

---

## WZ_GJWZBMGZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| sl | ut_sl14 | 数量 |
| je | ut_je14 | 金额 |
| clbz | ut_bz | 处理标志(0 未进行金额调整，1 已经进行了金额调整) |
| memo | ut_memo | 备注 |

---

## WZ_YYBZC


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| xxh | ut_xh12 | 医用包信息号 |
| djfs | ut_bz | 定价方式(医用包定价方式0：自动 1：手工) |
| jgscxs | ut_dwxs | 价格生成系数 |
| dj | ut_money | 单价 |
| memo | ut_memo | 备注 |

---

## WZ_YYBZCMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zc_xh | ut_xh12 | 组成序号(与主表中序号关联) |
| xxh | ut_xh12 | 医用包明细信息号 |
| sl | ut_sl10 | 数量 |
| zsj | ut_money | 折损价 |
| zscs | ut_sl10 | 折损次数 |
| memo | ut_memo | 备注 |

---

## WZ_BFXGXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xxh | ut_xh12 | 消耗品基本信息号 |
| xdf | ut_money | 洗涤费 |
| fbf | ut_money | 缝补费 |
| qtfy | ut_money | 其它费用 |
| memo | ut_memo | 备注 |

---

## WZ_BJHLSDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| bjhjlxh | ut_xh12 | 包交换记录序号 |
| bxxh | ut_xh12 | 医用包信息号 |
| bph | ut_mc16 | 医用包批号 |
| 📅 bsxrq | ut_rq8 | 医用包失效日期 |
| bmxxxh | ut_xh12 | 医用包明细信息号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| bczssl | ut_sl10 | 本次折损数量(本次交换医用包明细的数量=医用包数量*组成数量) |
| bczscs | ut_sl10 | 本次折损次数(一般为1) |
| bcbssl | ut_sl10 | 本次报损数量(一般折损次数为1的医用包明细，系统会自动报损) |
| memo | ut_memo | 备注 |

---

## WZ_WZKPK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| cardno | ut_cardno | 卡片号(或者编号，必须唯一) |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔑 ksdm | ut_dm5 | 科室代码(即领用科室) |
| lyr | ut_name | 领用人(存放名称，用于统计，不能为空) |
| djh | ut_sjh | 单据号(即出库单号) |
| xxh | ut_xh12 | 消耗品基本信息号 |
| xhpmc | ut_mc64 | 消耗品名称 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| yjdw | ut_unit | 单位(存放最小单位) |
| cgj | ut_money | 采购价(实际发生额度) |
| sl | ut_sl10 | 数量 |
| brlysl | ut_sl10 | 病人领用数量(出库时指定，为出库数量的一部分，必小于出库数量，暂不用) |
| cgje | ut_je14 | 采购金额 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| bsczyh | ut_czyh | 报损操作员 |
| bssl | ut_sl10 | 报损数量 |
| bssj | ut_rq16 | 报损时间 |
| bsyy | ut_mc64 | 报损原因 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| ⚠️ zt | ut_bz | 当前状态(0 正常 1 报损 ) |
| memo | ut_memo | 备注 |

### 索引

`idx_xxh`(xxh), `idx_ksdm`(ksdm), `idx_lyr`(lyr)

---

## WZ_WZPZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| pzh | ut_xh12 | 凭证号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 🔑 ksdm | ut_dm5 | 科室代码(即领用科室) |
| fhf | ut_ghdwdm | 发货方(供货商代码)(外部单位代码或者是科室代码) |
| lb | ut_bz | 类别(0 外部入库 1 出库) |
| memo | ut_memo | 备注 |

---

## WZ_GHDWDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ghdwdm | 单位编码 |
| name | ut_mc64 | 单位名称 |
| mcsx | ut_mc32 | 名称缩写 |
| qyfr | ut_mc64 | 企业法人 |
| yyzz | ut_mc64 | 营业执照 |
| yyxq | ut_rq8 | 营业有效期 |
| jyxkz | ut_mc64 | 经营许可证 |
| jyxq | ut_rq8 | 经营有效期 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| khyh | ut_mc64 | 开户银行 |
| yhzh | ut_mc32 | 开户银行帐号 |
| addr | ut_mc64 | 地址 |
| zip | ut_dm12 | 邮编 |
| lxr | ut_name | 联系人 |
| lxdh | ut_mc16 | 联系电话 |
| mail | ut_mc32 | 邮件地址 |
| ⚠️ jlzt | ut_bz | 记录状态(0：有效 1:停用 ) |
| memo | ut_memo | 备注 |
| qylx | ut_bz | 经销商类型（3:器械生产企业 4:器械经营企业） |
| 🔗 dzdm | ut_dm15 | - |

---

## WZ_XSDWK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ghdwdm | 销售单位编码 |
| name | ut_mc64 | 销售单位名称 |
| mcsx | ut_mc32 | 名称缩写 |
| yyzz | ut_mc64 | 营业执照 |
| yyxq | ut_rq8 | 营业有效期 |
| dlxkz | ut_mc64 | 代理许可证 |
| dlxq | ut_rq8 | 代理有效期 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 0:有效，1：停用 |
| memo | ut_memo | 备注 |

---

## WZ_CJDMK

**用途**: 物资厂家代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_cjdm | 厂家代码 |
| name | ut_mc64 | 厂家名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dq_id | ut_dqdm | 地区代码 |
| dq_mc | ut_mc32 | 地区名称 |
| qyfr | ut_mc64 | 企业法人 |
| lxr | ut_name | 联系人 |
| lxdh | ut_mc16 | 联系电话 |
| addr | ut_mc64 | 详细地址 |
| zip | ut_dm12 | 邮编 |
| mail | ut_mc32 | E-mail |
| yyzz | ut_mc64 | 营业执照 |
| xq | ut_rq8 | 有效期 |
| ⚠️ jlzt | ut_bz | 0:有效，1：停用 |
| memo | ut_memo | - |
| scxkz | ut_mc64 | 生产许可证 |
| scxq | ut_rq8 | 生产许可证效期 |
| wsxkz | ut_mc64 | 卫生许可证 |
| wsxq | ut_rq8 | 卫生许可证效期 |
| scqy_id | ut_dm12 | 生产企业ID |
| 🔗 dzdm | ut_dm15 | - |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## WZ_WZSZGLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 cjdm | ut_cjdm | 厂家代码 |
| wzxh | ut_xh12 | 物资序号(gllb=0) |
| 🔗 fldm | ut_dm12 | 分类代码(gllb=1) |
| cpxkz | ut_mc64 | 产品注册证(产品许可证) |
| cpxq | ut_rq8 | 产品有效期 |
| gllb | ut_bz | 管理类别(0单个物资1单个分类) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |
| xxh | ut_xh12 | 规格信息号 |
| 📅 fzrq | ut_rq8 | 发证日期 |
| cfwz | ut_mc16 | 存放位置 |
| slh | ut_mc64 | 受理号 |
| zccpm | ut_mc64 | 注册产品名 |

### 索引

`idx_cjdm`(cjdm)

---

## WZ_MZCLZD

**用途**: (门诊材料帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔑 patid | ut_xh12 | 病人标志 |
| 🔑 ksdm | ut_ksdm | 库房代码 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| sfczry | ut_czyh | 收费操作员 |
| tfbz | ut_bz | 退方标志     0：非退方 1：退方 |
| tfxh | ut_xh12 | 退方序号 |
| memo | ut_memo | memo |

### 索引

`idx_jssjh`(jssjh), `idx_cfxh`(cfxh)

---

## WZ_NMZCLZD

**用途**: (门诊材料年帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| jssjh | ut_sjh | 结算收据号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔑 patid | ut_xh12 | 病人标志 |
| 🔑 ksdm | ut_ksdm | 库房代码 |
| 📅 sfrq | ut_rq16 | 收费日期 |
| sfczry | ut_czyh | 收费操作员 |
| tfbz | ut_bz | 退方标志     0：非退方 1：退方 |
| tfxh | ut_xh12 | 退方序号 |
| memo | ut_memo | memo |

### 索引

`idx_jssjh`(jssjh), `idx_cfxh`(cfxh)

---

## WZ_MZCLMX

**用途**: (门诊材料明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zdxh | ut_xh12 | 帐单序号wz_mzclzd.xh |
| 🔗 czdm | ut_dm2 | 操作代码 |
| cfxh | ut_xh12 | 处方序号(收费处方库序号) |
| 🔗 idm | ut_xmdm | 项目idm |
| xmsl | ut_sl10 | 项目数量 |
| 🔑 ksdm | ut_ksdm | 库房代码 |
| xxh | ut_xh12 | 规格代码 |
| wzxh | ut_xh12 | 材料代码 |
| cldw | ut_unit | 材料单位 |
| cldj | ut_money | 材料单价 |
| clsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |

### 索引

`idx_zdxh`(zdxh)

---

## WZ_NMZCLMX

**用途**: (门诊材料年明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zdxh | ut_xh12 | 帐单序号wz_mzclzd.xh |
| 🔗 czdm | ut_dm2 | 操作代码 |
| cfxh | ut_xh12 | 处方序号(收费处方库序号) |
| 🔗 idm | ut_xmdm | 项目idm |
| xmsl | ut_sl10 | 项目数量 |
| 🔑 ksdm | ut_ksdm | 库房代码 |
| xxh | ut_xh12 | 规格代码 |
| wzxh | ut_xh12 | 材料代码 |
| cldw | ut_unit | 材料单位 |
| cldj | ut_money | 材料单价 |
| clsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |

### 索引

`idx_zdxh`(zdxh)

---

## WZ_ZYCLZD

**用途**: (住院材料帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fyxh | ut_xh12 | 费用明细序号(ZY_BRFYMXK.xh) |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 zxrq | ut_rq16 | 执行时间 |
| czyh | ut_czyh | 操作员 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| fylb | ut_bz | 费用类别 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效记录，1作废记录，2 退费记录) |
| memo | ut_memo | 备注 |

### 索引

`idx_fyxh`(fyxh)

---

## WZ_NZYCLZD

**用途**: (住院材料年帐单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fyxh | ut_xh12 | 费用明细序号(ZY_BRFYMXK.xh) |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 zxrq | ut_rq16 | 执行时间 |
| czyh | ut_czyh | 操作员 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| fylb | ut_bz | 费用类别 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效记录，1作废记录，2 退费记录) |
| memo | ut_memo | 备注 |

### 索引

`idx_fyxh`(fyxh)

---

## WZ_ZYCLMX

**用途**: (住院材料明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zdxh | ut_xh12 | 帐单序号 |
| fyxh | ut_xh12 | 费用明细序号(ZY_BRFYMXK.xh) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 idm | ut_xmdm | 项目idm |
| xmsl | ut_sl10 | 项目数量 |
| 🔑 ksdm | ut_ksdm | 库房代码 |
| xxh | ut_xh12 | 规格代码 |
| wzxh | ut_xh12 | 材料代码 |
| cldw | ut_unit | 材料单位 |
| cldj | ut_money | 材料单价 |
| clsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |

### 索引

`idx_fyxh`(fyxh)

---

## WZ_NZYCLMX

**用途**: (住院材料年明细)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zdxh | ut_xh12 | 帐单序号 |
| fyxh | ut_xh12 | 费用明细序号(ZY_BRFYMXK.xh) |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 idm | ut_xmdm | 项目idm |
| xmsl | ut_sl10 | 项目数量 |
| 🔑 ksdm | ut_ksdm | 库房代码 |
| xxh | ut_xh12 | 规格代码 |
| wzxh | ut_xh12 | 材料代码 |
| cldw | ut_unit | 材料单位 |
| cldj | ut_money | 材料单价 |
| clsl | ut_sl10 | 数量 |
| memo | ut_memo | memo |

### 索引

`idx_fyxh`(fyxh)

---

## WZ_FYJGZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| jgdw | ut_ghdwdm | 发货方(供货商代码)(外部单位代码或者是科室代码) |
| 📅 kfrq | ut_rq16 | 库房日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzkfrq | ut_rq16 | 记帐日期 |
| jzkfczyh | ut_czyh | 记帐操作员 |
| cgje | ut_je14 | 发出采购金额 |
| cgje0 | ut_je14 | 回收采购金额 |
| jgf | ut_je14 | 加工费 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

---

## WZ_FYJGMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgj | ut_money | 采购价(实际发生额度) |
| sl | ut_sl10 | 数量 |
| cgje | ut_je14 | 采购金额 |
| xxh0 | ut_xh12 | 消耗品基本信息号(以上为发出,以下为回收) |
| xhpmc0 | ut_mc64 | 消耗品名称 |
| yjdw0 | ut_unit | 单位 |
| dwxs0 | ut_dwxs | 单位系数 |
| ph0 | ut_mc16 | 批号 |
| sxrq0 | ut_rq8 | 失效日期 |
| cgj0 | ut_money | 采购价(实际发生额度) |
| sl0 | ut_sl10 | 数量 |
| cgje0 | ut_je14 | 采购金额 |
| jgf | ut_je14 | 加工费 |
| memo | ut_memo | 备注 |

---

## WZ_JGLBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| sm | ut_mc16 | 说明 |
| jesx | ut_je14 | 价格底线(元) |
| jexx | ut_je14 | 价格顶线(元) |
| jjbl | ut_sl10 | 加价比例(%) |
| jjz | ut_money | 加价值(元) |
| memo | ut_memo | 备注 |

---

## WZ_SLZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 sjkfdm | ut_dm5 | 上级库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 kfdm | ut_dm5 | 科室/病区代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 fsrq | ut_rq16 | 发送日期 |
| fsczyh | ut_czyh | 发送操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| qrczyh | ut_czyh | 确认操作员 |
| cgje | ut_je14 | 采购金额 |
| qrbz | ut_bz | 确认标志(0：未发送 1：已发送 2：已确认  3:已发货打印 4表示部分已出库，5全部出库) |
| sppz | varchar(255) | 审批批注 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| bkbz | ut_bz | 备库标志(0 不备库-申购 1 备库－申领 2 退货） |
| memo | varchar(50) | 备注扩充长度 |
| cgqrbz | ut_bz | 采购计划取数据标记0未取1已取 |
| cgjhzd_xh | ut_xh12 | 采购计划单序号(回写) |
| 📅 printrq | ut_rq16 | 打印日期 |

### 索引

`idx_djh`(djh), `idx_lrrq`(lrrq), `idx_printrq`(printrq)

---

## WZ_SLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| qlsl | ut_sl10 | 申领数量 |
| sjsl | ut_sl10 | 实际数量 |
| cgj | ut_money | 采购价(参考单价) |
| memo | ut_memo | 备注 |
| spyj | ut_mc64 | 审批意见 |
| qrbz | ut_bz | 确认标志(0：未审核  1：已确认 2：已拒绝 3:已发货) |
| bkbz | ut_bz | 备库标志0不备库-申购 1 备库 |

### 索引

`idx_zd_xh`(zd_xh)

---

## WZ_SPYJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效 1无效） |
| memo | ut_memo | 备注 |

---

## WZ_PJJQHSFHJLK

**用途**: (物资平均加权作价回收返还记录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码(当前) |
| 🔗 zldm | ut_dm2 | 帐类代码(当前) |
| ny | ut_ny | 年月 |
| zd_xh | ut_xh12 | 入库单序号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| kfdm0 | ut_dm5 | 库房代码0(非当前) |
| zldm0 | ut_dm2 | 帐类代码0(非当前) |
| ny0 | ut_ny | 年月0(非当前) |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 rydm | ut_czyh | 个人代码 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| sl | ut_sl10 | 数量 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| cgje | ut_je14 | 采购额 |
| memo | ut_memo | 备注 |

### 索引

`idx_xxh`(xxh)

---

## WZ_JJTZJLK

**用途**: 物资加价调整记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| 🔗 idm | ut_xmdm | 项目代码(YY_SFXXMK.id) |
| name | ut_mc64 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| wzxh | ut_xh12 | 材料序号(WZ_WZPMDMK.wzxh) |
| 🔗 wzdm | ut_wzdm | 材料代码 |
| wzmc | ut_mc64 | 材料名称 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| ph | ut_mc16 | 批号 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| yjj | ut_money | 原加价 |
| xjj | ut_money | 新加价 |
| memo | ut_memo | 备注 |

---

## WZ_YYBQLZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| djh | ut_sjh | 单据号 |
| 🔗 sjkfdm | ut_dm5 | 上级库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| 🔗 kfdm | ut_dm5 | 库房/部门代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kfczyh | ut_czyh | 库房操作员 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记账操作员 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| qrczyh | ut_czyh | 确认操作员 |
| spr | ut_czyh | 审批人(职工编码库) |
| spyj | ut_mc64 | 审批意见 |
| cgje | ut_je14 | 采购金额 |
| qrbz | ut_bz | 确认标志(0：未确认(已审核) 1：确认 2：拒绝 3:录入未审核) |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| autosgd | ut_bz | not use |
| sgzd_xh | ut_xh12 | not use |
| memo | ut_memo | -备注 |
| qlksmc | ut_mc32 | -not use |
| jjly | varchar(1000) | 拒绝理由 |

---

## WZ_YYBQLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| xxh | ut_xh12 | 消耗品基本信息号(消耗品基本信息库) |
| xhpmc | ut_mc64 | 消耗品名称 |
| yjdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 sxrq | ut_rq8 | 失效日期 |
| ph | ut_mc16 | 批号 |
| qlsl | ut_sl10 | 请领数量 |
| sjsl | ut_sl10 | 实际数量 |
| brlysl | ut_sl10 | 病人领用数量(为请领数量的一部分 |
| cgj | ut_money | 采购价(实际发生额度) |
| jzbz | ut_bz | 0:未记帐确认 2:已入库确认 |
| memo | ut_memo | 备注 |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_ZJLYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| lb | ut_bz | 资金来源类别(1表示入库资金来源,2表示出库的资金来源,3退库,4退货) |

---

## WZ_CJJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号( |
| cjbh | ut_sjh | 抽检编号（报告编号） |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| shbz | ut_bz | 审核标志(0未审核1审核通过2审核不通过) |
| shczyh | ut_czyh | 审核操作员号 |
| shyj | ut_mc64 | 审核意见 |
| 📅 mjrq | ut_rq16 | 灭菌日期 |
| 📅 sdrq | ut_rq16 | 收到日期 |
| 📅 shyxrq | ut_rq16 | 有效日期 |
| 📅 bgrq | ut_rq16 | 报告日期 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## WZ_BB_CLJEK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_dm5 | 科室代码 |
| clje | ut_je14 | 材料金额 |
| 📅 jlrq | ut_rq16 | 记录日期 |

---

## WZ_TMXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xxh | ut_xh12 | 信息号 |
| tmlx | ut_bz | 条码类型0为自制值型；1为EAN/UCC型；2为HIBC型 |
| tm | ut_mc64 | 条码 |
| xlhcol | ut_bz | 0没有序列号栏,1有序列号栏，对于HIBC型才有效，其他类型条码永为0 |
| ref | ut_dm12 | ref |
| sfpch | ut_bz | 是否有批次号（LOT号） |
| sfqbq | ut_bz | 是否是起搏器 |
| 📅 sfscrq | ut_bz | 是否有生产日期 |
| bzq | ut_sl10 | 保质期(按天) |
| 📅 sfjzrq | ut_bz | 是否有截止日期 |
| scdz | ut_mc32 | 产品实际生产地（国家+城市） |
| sfxlh | ut_bz | 是否有序列号（SN号） |
| cpsyfw | ut_memo | 产品适用范围 |
| shfwjg | ut_mc64 | 售后服务机构 |
| yxqwzjs | ut_memo | 非灭菌产品有效期的文字解释 |
| hlws | int | 忽略位数 |

### 索引

`ind_tm`(tm)

---

## WZ_KSJEBJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_dm5 | 代码 |
| bjxje | ut_je14 | 报警线金额 |

---

## WZ_CKDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ckdm | ut_dm5 | 仓库代码 |
| ckmc | ut_mc32 | 仓库名称 |
| 🔑 ksdm | ut_mc32 | 科室名称 |
| 🔗 fldm | VARCHAR(3000) | 分类代码(以逗号隔开的分类代码) |
| ckgly | ut_czyh | 仓库管理员 |

---

## WZ_ZRCLHJK

**用途**: 植入材料划价单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| brlb | ut_bz | 病人类别1门诊2住院 |
| blh | ut_blh | 病历号 |
| 🔑 patid | ut_xh12 | 病人标识 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 患者姓名 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| ⚠️ jlzt | ut_bz | 记录状态 0:正常，1:收费处已接收,2作废 |
| memo | ut_memo | 备注 |
| sfhjxh | ut_xh12 | 对应的划价序号 |

### 索引

`idx_blh`(blh), `idx_lrrq`(lrrq)

---

## WZ_ZRCLHJMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc64 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| sl | ut_sl10 | 数量 |
| xmdj | ut_money | 项目单价 |
| zxks | ut_ksdm | 执行科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效记录，1作废记录) |

### 索引

`idx_xmdm`(xmdm)

---

## WZ_WZSZGLK_GHDW


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 ghsdm | ut_cjdm | 供货商代码 |
| wzxh | ut_xh12 | 物资序号 |
| 🔗 sqsdm | ut_mc64 | 授权书代码 |
| sqsxq | ut_rq8 | 授权书有效期 |
| ⚠️ jlzt | ut_bz | 记录状态(0 正常 1 作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_ghsdm`(ghsdm)

---

## WZ_XHPKRKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| xxh | ut_xh12 | 信息号 |
| cgmxxh | ut_xh12 | 对应采购明细序号 |
| cgsl | ut_sl10 | 采购数量 |
| rksl | ut_sl10 | 已成为入库明细 |

---

## WZ_CGRKMXGX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cgmxxh | ut_xh12 | 采购计划明细 |
| rkmxxh | ut_xh12 | 入库单明细 |
| cgzdxh | ut_xh12 | 采购帐单序号 |
| rkzdxh | ut_xh12 | 入库帐单序号 |
| xxh | ut_xh12 | 物品信息号 |
| cgsl | ut_sl10 | 采购数量 |
| cxsl | ut_sl10 | 入库数量 |

---

## WZ_DHZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| djh | ut_sjh | - |
| 🔗 sjkfdm | ut_dm5 | - |
| 🔗 zldm | ut_dm2 | - |
| ny | ut_ny | - |
| tklx | ut_bz | - |
| 🔗 kfdm | ut_dm5 | - |
| tkr | ut_czyh | - |
| 📅 kfrq | ut_rq16 | - |
| kfczyh | ut_czyh | - |
| 📅 jzrq | ut_rq16 | - |
| jzczyh | ut_czyh | - |
| cgje | ut_je14 | - |
| jzbz | ut_bz | - |
| ⚠️ jlzt | ut_bz | - |
| qrbz | ut_bz | - |
| bsxh | ut_xh12 | - |
| memo | ut_memo | - |

---

## WZ_DHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| zd_xh | ut_xh12 | - |
| 🔗 czdm | ut_dm2 | - |
| xxh | ut_xh12 | - |
| xhpmc | ut_mc64 | - |
| yjdw | ut_unit | - |
| dwxs | ut_dwxs | - |
| ph | ut_mc16 | - |
| 📅 sxrq | ut_rq8 | - |
| tksl | ut_sl10 | - |
| cgj | ut_money | - |
| memo | ut_memo | - |

---

## WZ_WZFYLBK

**用途**: (物资费用类别)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | - |

---

## WZ_SFDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xmdm | - |
| name | ut_mc64 | - |
| xmdw | ut_unit | - |
| wzxh | ut_xh12 | - |
| 🔗 wzdm | ut_wzdm | - |
| wzmc | ut_mc64 | - |
| zxdw | ut_unit | - |
| dysl | ut_sl10 | - |
| sybz | ut_bz | - |
| memo | ut_memo | - |
| xxh | ut_xh12 | - |

---

## WZ_KSBMK

**用途**: 物资新加科室设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| name | ut_mc32 | 科室名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |

---

## WZ_FKZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| ny | ut_ny | 年月 |
| fhf | ut_ghdwdm | 发货方(供货商代码) |
| bcfkje | ut_je14 | 本次付款金额 |
| fkpzh | ut_sjh | 付款凭证号 |
| fkr | ut_name | 付款人 |
| fksj | ut_rq16 | 付款时间 |
| czyh | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 jzrq | ut_rq16 | 记帐日期 |
| jzczyh | ut_czyh | 记帐操作员 |
| jzbz | ut_bz | 记账标志(0：未记账 1：已记账 3:红冲) |
| cxbz | ut_bz | 撤销标志 0：正常记录 1：撤销记录 |
| 🔗 dldm | ut_dm4 | 大类代码 |
| fph | ut_sjh | 发票号 |
| glxh | ut_xh12 | 关连序号当cxbz=1时指原来被撤销记录的xh. |
| memo | ut_memo | 备注 |

### 索引

`idx_lrrq`(lrrq)

---

## WZ_FKMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| zd_xh | ut_xh12 | 帐单序号WZ_FKZD.xh |
| lb | ut_bz | 数据类别 0：物资外部入库单 1：补差价入库单 2:退货单 |
| wbrkzd_xh | ut_xh12 | 帐单序号(lb=0为外部入库帐单序号lb=1为补差入库帐单序号lb=2为退货单帐单序号) |
| bcjrkmxxh | ut_xh12 | 单据的明细序号 |
| fph | ut_sjh | 发票号 |
| memo | ut_memo | 备注 |

### 索引

`idx_zdxh`(zd_xh)

---

## WZ_WZHSFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 分类码 |
| name | ut_mc32 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dy_fljh | ut_dm12 | 对应的分类码集合(WZ_WZFLK.id，格式"01","02") |
| memo | ut_memo | 备注 |

---

## WZ_WZHSKSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 代码(长度要大) |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dy_ksjh | ut_dm12 | 对应的科室代码集合(VW_WZ_KSBMK.id，格式"01","02") |
| memo | ut_memo | 备注 |

---

## WZ_WZHSKSK_CY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 代码(WZ_WZHSKSK.id) |
| name | ut_mc32 | 名称(WZ_WZHSKSK.name) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## WZ_ZGBMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 职工代码 |
| name | ut_mc32 | 职工名称 |
| py | ut_py | py |
| wb | ut_py | wb |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |

---

## WZ_NTJQSZ

**用途**: (库统计期设置_年库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| ny | ut_ny | 年月 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| jzbz | ut_bz | 结帐标志(0:未结帐 1：结帐 2：台帐记账) |
| qcje | ut_je14 | 期初库存金额_采购 |
| qmje | ut_je14 | 期末库存金额_采购 |
| memo | ut_memo | 备注 |

---

## WZ_NKFTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 台帐序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| ny | ut_ny | 年月 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| lb | ut_bz | 类别(0:药品操作1：期初 2：期末 3：调整) |
| czyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| sl | ut_sl14 | 数量 |
| cgje | ut_je14 | 采购金额 |
| jjzjje | ut_je14 | 加价作价金额 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| memo | ut_memo | - |

---

## WZ_NKFTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tzxh | ut_xh12 | 台帐序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc64 | 操作名称 |
| tab_name | ut_mc32 | 表名 |
| tab_xh | ut_xh12 | 记录序号 |
| rsl | ut_sl10 | 入数量 |
| csl | ut_sl10 | 出数量 |
| jcsl | ut_sl10 | 结存数量 |
| rje | ut_je14 | 入金额 |
| cje | ut_je14 | 出金额 |
| jcje | ut_je14 | 结存金额 |
| tzje | ut_je14 | 调整金额 |
| jjj | ut_money | 加价价 |
| memo | ut_memo | 备注 |

---

## WZ_NKSTZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 台帐序号 |
| 🔗 kfdm | ut_dm5 | 库房代码 |
| 🔑 ksdm | ut_dm5 | 科室代码 |
| 🔗 zldm | ut_dm2 | 帐类代码 |
| xxh | ut_xh12 | 消耗品基本信息号 |
| ph | ut_mc16 | 批号 |
| xq | ut_rq8 | 效期 |
| ny | ut_ny | 年月 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| lb | ut_bz | 类别(0:药品操作1：期初 2：期末 3：调整) |
| czyh | ut_czyh | 操作员 |
| yjczyh | ut_czyh | 月结操作员 |
| sl | ut_sl14 | 数量 |
| cgje | ut_je14 | 采购金额 |
| jjzjje | ut_je14 | 加价作价金额 |
| jlbz | ut_bz | 记录标志(0:有效1：作废) |
| dzbz | ut_bz | 对帐标志(0：未对帐，1对帐) |
| memo | ut_memo | - |

---

## WZ_NKSTZMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tzxh | ut_xh12 | 台帐序号 |
| zd_xh | ut_xh12 | 帐单序号 |
| djh | ut_sjh | 单据号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| czmc | ut_mc64 | 操作名称 |
| tab_name | ut_mc32 | 表名 |
| tab_xh | ut_xh12 | 记录序号 |
| rsl | ut_sl10 | 入数量 |
| csl | ut_sl10 | 出数量 |
| jcsl | ut_sl10 | 结存数量 |
| rje | ut_je14 | 入金额 |
| cje | ut_je14 | 出金额 |
| jcje | ut_je14 | 结存金额 |
| tzje | ut_je14 | 调整金额 |
| jjj | ut_money | 加价价 |
| memo | ut_memo | 备注 |

---

## WZ_KZRDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm5 | 科室/病区代码 |
| name | ut_mc64 | 名称 |
| 🔗 dy_kzrdm | ut_czyh | 对应的科主任代码 |
| dy_kzrmc | ut_name | 对应的科主任姓名 |
| 🔗 dy_sjkzrdm | ut_czyh | 对应的上级科主任代码 |
| dy_sjkzrmc | ut_name | 对应的上级科主任姓名 |
| memo | ut_memo | 备注 |

---

## WZ_WZCBHSFLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 分类码 |
| name | ut_mc32 | 分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dy_fljh | varchar(3000) | 对应的分类码集合(WZ_WZFLK.id，格式"01","02") |
| memo | ut_memo | 备注 |

---

## WZ_WZCBHSKSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | 代码(长度要大) |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| dy_ksjh | varchar(3000) | 对应的科室代码集合(VW_WZ_KSBMK.id，格式"01","02") |
| memo | ut_memo | 备注 |
| 🔗 dy_yjksdm | ut_dm12 | 一级科室代码 |
| dy_yjksmc | ut_mc32 | 一级科室名称 |

---

## dictionary


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| FBCFN | varchar(30) | 字典项目名称 |
| MFBClass | int | 字典项目等级 |
| FBPID | int | 上级项目ID |
| state | int | 状态 |
| starttime | char(25) | 起用时间 |
| endtime | char(25) | 终止时间 |
| TOPID | int | 顶级ID |
| FBCFN1 | varchar(30) | 项目名称1 |
| FBCFN2 | varchar(30) | 项目名称2 |
| FBCFN3 | varchar(30) | 项目名称3 |
| IFUPDATE | int | 是否可更新 |
| Order_1 | int | 显示顺序 |
| add_time | char(25) | 新增时间 |
| add_men | varchar(100) | 新增人 |
| UpdateDate | char(25) | 修改时间 |
| UpdateMen | varchar(100) | 修改人 |

---

## InstrumentPlant


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| CompCorp_Id | varchar(8) | 生产企业ID |
| Ref | varchar(5) | 商品编码 |
| Name | varchar(50) | 商品名称 |
| MSpec | varchar(50) | 商品型号规格 |
| SClass | varchar(8) | 标准分类 |
| MBigClass | varchar(8) | 医保大类 |
| IfImp | varchar(8) | 是否进口商品 |
| IfEmbed | varchar(8) | 是否植入医疗器械品名称 |
| IfLot | varchar(8) | 是否进行批号管理 |
| PArea | varchar(8) | 空 |
| IfSn | varchar(8) | 是否进行序列号管理 |
| QPeriod | varchar(8) | 产品有效期 |
| LPUnit | varchar(8) | 最小包装单位 |
| InvPrice | varchar(8) | 医院招标采购价 |
| MArea | varchar(8) | 生产场所地址 |
| Alias | varchar(100) | 商品别名 |
| Purp | varchar(100) | 用途 |
| SCond | varchar(8) | 产品适用范围 |
| TProdName | varchar(50) | 中文医疗器械注册证2产 |
| TRegCode | varchar(50) | 中文医疗器械注册证件编号 |
| PADate | char(25) | 许可证发证日期 |
| PCDate | char(25) | 许可证截止日期 |
| TregPic | varchar(50) | 注册证图片 |
| TProdName1 | varchar(50) | 中文医疗器械注册证2产品名称 |
| TRegCode1 | varchar(8) | 中文医疗器械注册证2件编号 |
| PADate1 | char(25) | 许可证发证日期2 |
| PCDate1 | char(25) | 许可证截止日期2 |
| TregPic1 | varchar(50) | 注册证图片2 |
| TProdName2 | varchar(50) | 中文医疗器械注册证3产品名称 |
| TRegCode2 | varchar(8) | 中文医疗器械注册证3编号 |
| PADate2 | char(25) | 许可证发证日期3 |
| PCDate2 | char(25) | 许可证截止日期3 |
| TregPic2 | varchar(50) | 注册证图片3 |
| TProdName3 | varchar(50) | 中文医疗器械注册证4产品名称 |
| TRegCode3 | varchar(8) | 中文医疗器械注册证4编号 |
| PADate3 | char(25) | 许可证4发证日期 |
| PCDate3 | char(25) | 许可证4截止日期 |
| TregPic3 | varchar(50) | 注册证4图片 |
| MCode | varchar(8) | 产品合格证编号 |
| IRCode | varchar(8) | 进口注册证编号 |
| Brand | varchar(50) | 注册代理 |
| RBrand | varchar(50) | 注册商标 |
| CCode | varchar(50) | 售后服务机构 |
| BCode1 | varchar(50) | 条码1 |
| BCode2 | varchar(50) | 条码2 |
| BCode3 | varchar(50) | 条码3 |
| BCode4 | varchar(50) | 条码4 |
| Logo | varchar(10) | 品牌 |
| IfHeart | varchar(8) | 是否起博器 |
| FactCorp | varchar(50) | 产品实际生产商名称 |
| AddDate | char(25) | 新增时间 |
| AddMen | varchar(20) | 新增人 |
| UpdateDate | char(25) | 修改时间 |
| UpdateMen | varchar(20) | 修改人 |
| 📅 IfHadEnddate | char(25) | - |
| if | not | - |

---

## InstrumCorp


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ERCode | varchar(50) | 企业注册证件代码 |
| Name | varchar(100) | 企业名称 |
| SpellCode | varchar(30) | 拼音码 |
| NameShort | varchar(30) | 企业简称 |
| IfGComp1 | varchar(50) | 是否集团公司 |
| BrandList | varchar(100) | 品牌列表 |
| Country | int | 国家 |
| State | int | 省/自治区/直辖市 |
| ApplyId | int | 申请用户的ID |
| City | int | 市/区 |
| Region | int | - |
| AreaCode | varchar(50) | 区域 |
| Tele | varchar(30)null | 电话 |
| Fax | varchar(30)null | 传真 |
| WebName | varchar(30)null | 网址 |
| Address1 | varchar(100)null | 地址1 |
| PostCode1 | varchar(50) | 邮政编码1 |
| Address2 | varchar(100) | 地址2 |
| PostCode2 | varchar(50) | 邮政编码2 |
| CRCapital | varchar(50) | 注册资金 |
| CEQulaity | int | 企业性质 |
| CMRange | text | 生产范围 |
| CRAddress | varchar(100) | 注册地址 |
| CCorporation | varchar(30)null | 法人代表 |
| CMDirector | varchar(30)null | 经营负责人 |
| BCode | varchar(100)null | 营业执照编号 |
| BADate | char(25) | 营业执照发证日期 |
| BPeriod | char(25) | 营业执照有效期 |
| MPCode | varchar(50) | 经营许可证编号 |
| MPADate | char(25) | 生产许可证发证日期 |
| MPRange | text | 生产许可证范围 |
| MPPeriode | char(25) | 生产许可证有效期 |
| MPPicture | text | 生产许可证图片 |
| TaxCode | varchar(100) | - |
| OpenAccount | varchar(50) | - |
| Accounts | varchar(100) | 开户银行帐号1 |
| OpenAccount2 | varchar(50) | 开户银行2 |
| Accounts2 | varchar(30) | 开户银行帐号2 |
| Linkman | varchar(30) | 主要联系人1 |
| L1Dep | varchar(30) | 部门1 |
| LDuty | varchar(30) | 职务1 |
| LOTele | varchar(100) | 办公电话1 |
| LMTele | varchar(100) | 移动电话1 |
| LiFax | varchar(100) | 传真1 |
| LEmail | varchar(100) | 邮件地址1 |
| Linkman2 | varchar(100) | 主要联系人2 |
| L2Dep | varchar(100) | 部门2 |
| L2Duty | varchar(100) | 职务2 |
| Li2OTele | varchar(100) | 办公电话2 |
| L2MTele | varchar(100) | 移动电话2 |
| L2Fax | varchar(100) | 传真2 |
| L2Email | varchar(100) | 邮件地址2 |
| CreateDate | char(10) | 创建时间 |
| AwardDate | char(25) | 申请日期 |
| CloseDate2 | char(25) | 批准日期 |
| CloseDate | char(25) | 停用日期 |
| Applystate | varchar(50) | 新增时间 |
| AddDate | char(25) | 新增时间 |
| Addmen | varchar(30) | 新增人 |
| UpdateDate | char(25) | 修改时间 |
| Updatemen | varchar(30) | 修改人 |

---

## Instrumtrade


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ERCode | varchar(30) | 企业注册证件代码 |
| Name | varchar(100) | 企业名称 |
| SpellCode | varchar(30) | 拼音码 |
| NameShort | varchar(30) | 企业简称 |
| IfGComp | char(1) | 是否集团公司 |
| BrandList | varchar(100) | 品牌列表 |
| Country | int | 国家 |
| State | int | 省/自治区/直辖市 |
| ApplyId | varchar(50) | 申请用户的ID |
| City | int | 市/区 |
| Region | int | 区域 |
| AreaCode | varchar(100) | 区号 |
| Tele | int | 电话 |
| Fax | varchar(30) | 传真 |
| WebName | varchar(30) | 网址 |
| Address1 | varchar(30) | 地址1 |
| PostCode | varchar(30) | 邮政编码 |
| Address2 | varchar(100) | 地址2 |
| PostCode2 | varchar(12) | 邮政编码2 |
| CRCapital | varchar(30) | 注册资金 |
| CEQulaity | int | 企业性质 |
| CMRange | text | 经营范围 |
| CRAddress | varchar(100) | 注册地址 |
| CCorporation | varchar(30) | 法人 |
| CMDirector | varchar(30) | 经营负责人 |
| BCode | varchar(30) | 营业执照编号 |
| BADate | char(25) | 营业执照发证日期 |
| BPeriod | char(25) | 营业执照有效期 |
| MPCode | char(25) | 经营许可证编号 |
| MPADate | char(25) | 经营许可证发证日期 |
| MPRange | text | 经营许可证范围 |
| MPPeriod | char(25) | 经营许可证有效期 |
| MPPicture | text | 经营许可证图片 |
| TaxCode | varchar(30) | 税号 |
| OpenAccount1 | varchar(30) | 帐号1 |
| Accounts1 | varchar(100) | 开户银行1 |
| OpenAccount3 | varchar(30) | 帐号2 |
| Accounts2 | varchar(30) | 开户银行2 |
| Linkman | varchar(30) | 主要联系人1 |
| L1Dep | varchar(30) | 部门1 |
| LDuty | varchar(30) | 职务1 |
| LOTele | varchar(30) | 办公电话1 |
| LMTele | varchar(30) | LMTele |
| LiFax | varchar(30) | 传真1 |
| LEmail | varchar(30) | 邮件地址1 |
| Linkman2 | varchar(30) | 主要联系人2 |
| L2Dep | varchar(30) | 部门2 |
| L2Duty | varchar(30) | 职务2 |
| Li2OTele | varchar(30) | 办公电话2 |
| L2MTele | varchar(30) | 移动电话2 |
| L2Fax | varchar(30) | 传真2 |
| L2Email | varchar(30) | 邮件地址2 |
| AwardDate | char(25) | 申请日期 |
| CloseDate3 | char(25) | 停用日期 |
| CloseDate2 | char(25) | 批准日期 |
| IfPass | varchar(30) | 空值 |
| Applystate | char(25) | 是否批准 |
| AddDate | char(25) | 新增时间 |
| AddMen | varchar(100) | 新增人 |
| UpdateDate | char(25) | 修改时间 |
| UpdateMen | varchar(100) | 修改人 |

---

## ProdVendor


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| HospId | varchar(30) | 医院Id |
| ProdId | int | 商品ID |
| Comptype | int | 供应商类型 |
| ProdType | int | 产品类型 |
| Price | decimal | 价格 |
| CompId | int | 供应商ID |
| ADate | char(25) | 开始供货日期 |
| PDate | char(25) | 截止供货日期 |
| State | char(1) | 供货状态 |
| AddDate | char(25) | 新增时间 |
| AddMen | char(25) | 新增人 |
| UpdateDate | char(25) | 修改时间 |
| UpdateMen | varchar(100) | 修改人 |
| CheckMen | varchar(100) | 确认人 |

---

## WZ_ZRCL_SJSB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| HospId | bigint | 医院ID |
| HospName | varchar(100) | 医院名称 |
| Reg_id | bigint | 手术编号 |
| BillNo | varchar(30) | 单据号 |
| PatName | varchar(30) | 病人名称 |
| Sex | int | 病人性别 |
| Age | int | 病人年龄 |
| Adress | varchar(200) | 病人地址 |
| TelePat | varchar(50) | 病人电话 |
| Mob | varchar(50) | 病人手机 |
| SICode | varchar(30) | 证件类型 |
| MTCode | varchar(30) | 证件编号 |
| OpeName | varchar(500) | 手术名称 |
| OpDate | datetime | 手术时间 |
| BedNum | varchar(50) | 住院号 |
| Section | varchar(50) | 科室 |
| CgDoctor | varchar(50) | 主刀医生 |
| Oper | varchar(50) | 操作员 |
| BookinDate | datetime | 创建时间 |
| ReportDate | datetime | 单据上报时间 |
| FillDate | datetime | 单据登记日期 |
| Record_id | bigint | 手术使用器材编号 |
| Prod_Id | bigint | 产品ID |
| name | varchar(100) | 产品名称 |
| MSpec | varchar(100) | 规格型号 |
| Ref | varchar(200) | 商品编码 |
| MEnName | varchar(100) | 生产商名称 |
| MTele | varchar(30) | 生产企业电话 |
| MAddress | varchar(200) | 生产企业地址 |
| PEnName | varchar(100) | 产品供货商名称 |
| Parea | varchar(100) | 产地 |
| TRegCode | varchar(200) | 医疗器械注册证件编号 |
| 📅 adate | datetime | 注册证发证日期 |
| 📅 pdate | datetime | 注册证截止日期 |
| QPeriod | datetime | 产品有效期 |
| LFDate | datetime | 产品出厂日期 |
| Lot | varchar(30) | 产品批号(LOT) |
| Sn | varchar(30) | 产品序列号(SN) |
| PurPirce | money | 采购价格 |
| Qty | float | 数量 |
| PruAmount | money | 采购金额 |
| CgUnit | varchar(50) | 最小计量单位 |
| CgPirce | money | 收费价格 |
| CgAmount | money | 收费金额 |
| Vvendorid | int | 供应商ID |
| VType | int | 商业模式 |
| VEnName | varchar(200) | 供应商名称 |
| VTele | varchar(50) | 供货厂商电话 |
| VAddress | varchar(200) | 供货厂商地址 |
| GunSn | varchar(30) | 扫描枪SN |
| DetailId | varchar(30) | 植入物明细顺序号 |
| Bcode1 | varchar(50) | 条码1 |
| Bcode1p | varchar(50)null | 条码1(原始) |
| Bcode2 | varchar(50) | 条码2(扫描) |
| Bcode2p | varchar(50) | 条码2(原始) |
| Bcode3 | varchar(50) | 条码3(扫描) |
| Bcode3p | varchar(50) | 条码3(原始) |
| Bcode4 | varchar(50) | 条码4(扫描) |
| Bcode4p | varchar(50) | 条码4(原始) |
| MVendorId | int | 生产者id |
| if | not | - |

---

## WZ_SPKSDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| 🔗 dykfdm | ut_ksdm | 对应的库房代码 |
| memo | ut_memo | 备注 |

---

## WZ_WZDDLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 大大类代码 |
| name | ut_mc32 | 大大类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## WZ_KYXMK

**用途**: 物资科研项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | - |
| ⚠️ jlzt | ut_bz | 记录状态 0使用，1停用 |

---

## BQ_YZDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 编码 |
| name | ut_mc32 | 单据名称 |
| yfjh | varchar(255) | 用法代码集合 |
| lb | ut_bz | 0:药品类 1：非药品类 |
| memo | varchar(16) | memo |
| pxsz | ut_memo | 排序字段内容,例如(syxh;ypdm) |
| dybz | ut_bz | - |

---

## YY_ZFFSK

**用途**: 支付方式


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 支付方式 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| sfdy | ut_bz | 此种收费方式是否打印  1打印 0不打印 |

---

## ZY_GDXMK

**用途**: (住院)固定项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| zxcs | int | 默认次数 |
| ⚠️ jlzt | ut_bz | 记录状态(0正在记帐，1暂停记帐) |
| memo | ut_memo | 备注 |

---

## ZY_BRFJGDXMK

**用途**: (住院)病人附加固定项目


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| zxcs | int | 默认次数 |
| ⚠️ jlzt | ut_bz | 记录状态(0正在记帐，1暂停记帐) |
| memo | ut_memo | 备注 |
| bz | ut_bz | 标志(0包床1婴儿床位费) |
| 🔗 yecwfdm | ut_xmdm | - |

---

## ZY_XMLDK

**用途**: 项目联动库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 idm | ut_xh9 | 药品代码 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| 🔗 ldidm | ut_xh9 | 联动idm |
| 🔗 ldxmdm | ut_xmdm | 联动项目代码 |
| 🔗 lddxmdm | ut_kmdm | 联动所属大项目 |
| ldxmsl | ut_sl10 | 联动项目数量 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |
| lybz | ut_bz | 来源标志  0普通项目联动 1主从项目设置 |
| 🔗 pcdm | ut_dm2 | 频次代码 |

---

## ZY_BRJSK

**用途**: (住院)病人结算主表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fph | int | 发票号 |
| fpjxh | ut_xh12 | 发票卷序号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 patid | ut_syxh | 病人标识 |
| blh | ut_blh | 病历号 |
| 📅 djrq | ut_rq16 | 登记日期 |
| djczyh | ut_czyh | 登记操作员 |
| 📅 jsrq | ut_rq16 | 结算日期 |
| jsczyh | ut_czyh | 结算操作员 |
| zyts | numeric(10 | 住院天数 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| sfzh | ut_sfzh | 身份证号 |
| dwbm | ut_ybdwdm | 单位代码 |
| brlx | ut_dm2 | 病人类型 |
| pzh | ut_pzh | 凭证号 |
| cardno | ut_cardno | 主要卡号 |
| cardtype | ut_dm2 | 卡类别 |
| deje | ut_money | 医保定额 |
| zje | ut_money | 总金额 |
| zfyje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| zfje | ut_money | 自负金额 |
| srje | ut_money | 舍入金额 |
| qfbz | ut_bz | 欠费标志 |
| qfje | ut_money | 欠费金额 |
| jszt | ut_bz | 结算状态(0：未结算,1：在院结算,2：出院结算) |
| ybjszt | ut_bz | 医保结算状态(0：未结算，1：结算1，2：结算2) |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：红冲,2：被红冲,3:作废) |
| hcxh | ut_xh12 | 红冲序号 |
| zhbz | ut_mc32 | 账户标志 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| dnzhye | ut_money | 当年账户余额 |
| lnzhye | ut_money | 当年账户余额 |
| zxlsh | ut_lsh | 中心流水号 |
| jslsh | ut_lsh | 计算流水号 |
| memo | ut_memo | 备注 |
| flzfje | ut_money | 分类自负金额 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jzrq | ut_rq16 | 结束日期 |
| isztjz | ut_bz | 预交金是否中途结转(0:否1:是) |
| tsyhje | ut_money | 特殊优惠金额 |
| gbbz | ut_bz | 干保标志 |
| gbje | ut_money | 干保支付标志 |
| gbtsbz | ut_bz | 干保特殊医疗费用标志 |
| gbfwwje | ut_money | 干保范围外金额 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| shbz | ut_bz | 审核标志0 未审核或未复核, 1 审核、复核均通过, 2 未通过(需要2审复核) |
| kzbz | ut_bz | 控制标志 0 未控制(不允许改变费用), 1 控制(允许改变费用) |
| shczy | ut_czyh | 审核操作员 |
| 📅 shrq | ut_czyh | 审核日期 |
| fhczy | ut_czyh | 复核操作员 |
| 📅 fhrq | ut_czyh | 复核日期 |
| pzh2 | ut_pzh | 第二凭证号 |
| zyjslb | ut_bz | 在院结算类别,0 正常, 1 单项目 |
| yxmje | ut_money | 原项目金额，根据ZY_BRFYMXK.yylsj来算 |
| cdbje | ut_money | 超过低保限定总额的部分 |
| ffpfs | tinyint | 分发票方式 0 不分 1 自费非自费分开 2 母婴分开 |
| tsyhje2 | ut_money | 特殊优惠金额2 |
| xjjess | ut_money | - |
| xjjezl | ut_money | - |
| zks | ut_ksdm | 记账科室（用于报表统计） |
| gdzxbz | ut_bz | 固定项目执行标志 0:普通 1：固定项目执行存储过程所产生 2:出区时已回滚，以后再出区时不处理这部分 |
| sffjxm | ut_bz | 附加固定项目费标志,用于仁济包床 |
| jzys | ut_czyh | 记账医生（用于报表统计） |
| sbid | ut_xh9 | 设备id |
| ztdjlsh | varchar(64) | 用于上海农合跨年中途结算 |
| ztjsbz | ut_bz | - |
| ztdjlsh | varchar(64) | 用于上海农合跨年中途结算 |
| ztjsbz | ut_bz | - |

### 索引

`idx_syxh`(syxh), `idx_jsrq`(jsrq)

---

## ZY_BRJSMXK

**用途**: (住院)病人结算明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 jsxh | ut_xh12 | 结算序号 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| dxmmc | ut_mc16 | 大项名称 |
| 🔗 fpxmdm | ut_kmdm | 发票项目代码 |
| fpxmmc | ut_mc16 | 发票项目名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| yeje | ut_money | 婴儿金额 |
| memo | ut_memo | 备注 |
| flzfje | ut_money | 分类自负金额 |
| tsyhje | ut_money | 特殊优惠金额 |
| gbzfje | ut_money | 干保支付金额 |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsfwje | ut_money | 干保特殊费用范围金额 |
| gbtsfwwje | ut_money | 干保特殊费用范围外金额 |
| gbtszfje | ut_money | 干保特殊费用支付金额 |
| yxmje | ut_money | 原项目金额，根据ZY_BRFYMXK.yylsj来算 |

---

## ZY_BRJSJEK

**用途**: (住院)结算医保金额


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 jsxh | ut_xh12 | 结算序号 |
| lx | ut_dm4 | 金额类型 |
| mc | ut_mc32 | 金额名称 |
| je | ut_money | 金额数量 |
| memo | ut_memo | 备注 |

---

## ZY_BRJSFPMXK

**用途**: (住院)病人结算发票明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 jsxh | ut_xh12 | 结算序号 |
| yjxh | ut_xh12 | 病人押金库序号 |
| 🔗 fpxmdm | ut_kmdm | 发票项目代码 |
| fpxmmc | ut_mc16 | 发票项目名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| yeje | ut_money | 婴儿金额 |
| memo | ut_memo | 备注 |

---

## ZY_BRFYMXK

**用途**: (住院)病人费用明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 zxrq | ut_rq16 | 执行时间 |
| czyh | ut_czyh | 操作员 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| qqxh | ut_xh12 | 请求序号 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 idm | ut_xh9 | 药idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| zxks | ut_ksdm | 执行科室 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypsl | ut_sl10 | 药品数量 |
| ypdj | ut_money | 药品单价 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| zje | ut_money | 金额 |
| zfje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| fylb | ut_bz | 费用类别(	0：临时医嘱生成 |
| yexh | ut_syxh | 婴儿序号 |
| 🔑 jsxh | ut_xh12 | 结算序号 |
| jszt | ut_bz | 结算状态(0未结算，1已结算) |
| ⚠️ jlzt | ut_bz | 记录状态(0有效记录，1作废记录，2退费记录) |
| scbz | ut_bz | 上传标志(外地医保) |
| memo | ut_memo | 备注 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| flzfje | ut_money | 分类自负金额 |
| ybshbz | ut_bz | 医保审核标志0不用审核1审核通过2审核不能过 |
| ybspbz | ut_bz | - |
| ybspbh | ut_mc32 | 医保审批编号 |
| qrks | ut_ksdm | 确认科室 |
| xzks_id | ut_ksdm | 行政科室编码 |
| 🔗 zrysdm | ut_czyh | 主任医生 |
| 🔗 zzysdm | ut_czyh | 主治医生 |
| prnxh | ut_xh12 | 打印序号 add by yjy 20041128 （为了满足福州省立的需求）。打印的时候实现排序 |
| 🔗 zxmdm | ut_dm15 | 主项目代码 add by yjy 20041128 （为了满足福州省立的需求）。 如果是除外项目，存放的是对应主项目的代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 add by yjy 20041128 （为了满足福州省立的需求）。 |
| spsl | ut_sl10 | 审批数量   add by yjy 20041130 （为了满足福州省立的需求）。 |
| spzfbl | ut_zfbl | 审批自负比例 |
| spzfce | ut_money | 审批自负金额差额 |
| txbl | ut_zfbl | 特需比例 |
| ybscbz | ut_bz | 医保上传标志 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| tdxmxh | ut_rq16 | 特定项目序号 |
| hzlybz | ut_bz | 汇总领用标志(0未汇总1已汇总2已确认领用；物资使用) |
| ysks | ut_ksdm | - |
| czybq | ut_ksdm | - |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| gbtsbl | ut_zfbl | 干保特殊自负比例 |
| lcxmmc | ut_mc64 | - |
| qqmxxh | ut_xh12 | - |
| 🔗 dydm | varchar(32) | 医保系统中药品与小项目的代码 |
| jzbz | ut_bz | 记账标志 |
| yylsj | ut_money | 原药零售价，存YK_YPCDMLK.ylsj(ylsj存lcjsdj) |
| tfxh | ut_xh12 | - |
| zfyy | varchar(100) | 增加作废原因字段 |
| yzlb | ut_bz | 医嘱类别 0 临时 1 长期 |

### 索引

`idx_syxh`(syxh), `idx_zxrq`(zxrq)

---

## ZY_NBRFYMXK

**用途**: (住院)年病人费用明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 zxrq | ut_rq16 | 执行时间 |
| czyh | ut_czyh | 操作员 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| qqxh | ut_xh12 | 请求序号 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 idm | ut_xh9 | 药idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| zxks | ut_ksdm | 执行科室 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypsl | ut_sl10 | 药品数量 |
| ypdj | ut_money | 药品单价 |
| zfdj | ut_money | 自费单价 |
| yhdj | ut_money | 优惠单价 |
| zje | ut_money | 金额 |
| zfje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| fylb | ut_bz | 费用类别(	0：临时医嘱生成 |
| yexh | ut_syxh | 婴儿序号 |
| 🔑 jsxh | ut_xh12 | 结算序号 |
| jszt | ut_bz | 结算状态(0未结算，1已结算) |
| ⚠️ jlzt | ut_bz | 记录状态(0有效记录，1作废记录，2退费记录) |
| scbz | ut_bz | 上传标志(外地医保) |
| memo | ut_memo | 备注 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| flzfje | ut_money | 分类自负金额 |
| ybshbz | ut_bz | 医保审核标志0不用审核1审核通过2审核不能过 |
| ybspbh | ut_mc32 | 医保审批编号 |
| qrks | ut_ksdm | 确认科室 |
| xzks_id | ut_ksdm | 行政科室编码 |
| 🔗 zrysdm | ut_czyh | 主任医生 |
| 🔗 zzysdm | ut_czyh | 主治医生 |
| prnxh | ut_xh12 | 打印序号 add by yjy 20041128 （为了满足福州省立的需求）。打印的时候实现排序 |
| 🔗 zxmdm | ut_dm15 | 主项目代码 add by yjy 20041128 （为了满足福州省立的需求）。 如果是除外项目，存放的是对应主项目的代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 add by yjy 20041128 （为了满足福州省立的需求）。 |
| spsl | ut_sl10 | 审批数量   add by yjy 20041130 （为了满足福州省立的需求）。 |
| spzfbl | ut_zfbl | 审批自负比例 |
| spzfce | ut_money | 审批自负金额差额 |
| txbl | ut_zfbl | 特需比例 |
| ybscbz | ut_bz | 医保上传标志 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| tdxmxh | ut_rq16 | 特定项目序号 |
| hzlybz | ut_bz | 汇总领用标志(0未汇总1已汇总2已确认领用；物资使用) |
| ysks | ut_ksdm | - |
| czybq | ut_ksdm | - |
| gbfwje | ut_money | 干保范围金额 |
| gbfwwje | ut_money | 干保范围外金额 |
| gbtsbz | ut_bz | 干保特殊标志 |
| gbtsbl | ut_zfbl | 干保特殊自负比例 |
| lcxmmc | ut_mc64 | - |
| qqmxxh | ut_xh12 | - |
| 🔗 dydm | varchar(32) | 医保系统中药品与小项目的代码 |
| jzbz | ut_bz | 记账标志 |
| yylsj | ut_money | 原药零售价，存YK_YPCDMLK.ylsj(ylsj存lcjsdj) |
| tfxh | ut_xh12 | - |
| zfyy | varchar(100) | 增加作废原因字段 |
| jzks | ut_ksdm | 记账科室（用于报表统计） |
| gdzxbz | ut_bz | 固定项目执行标志 0:普通 1：固定项目执行存储过程所产生 2:出区时已回滚，以后再出区时不处理这部分 |
| sffjxm | ut_bz | 附加固定项目费标志,用于仁济包床 |
| jzys | ut_czyh | 记账医生（用于报表统计） |
| sbid | ut_xh9 | 设备id |
| yzlb | ut_bz | 医嘱类别 0 临时 1 长期 |

### 索引

`idx_syxh`(syxh), `idx_zxrq`(zxrq)

---

## ZY_BRFYYHZ

**用途**: (住院)病人费用月汇总


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| ny | ut_ny | 年月 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| 🔗 bqdm | ut_dqdm | 病区代码 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0当前记录，1历史记录，2红冲记录，3被红冲记录，4作废记录) |
| hcxh | ut_xh12 | 红冲序号 |
| 🔑 jsxh | ut_xh12 | 结算序号 |
| jzzt | ut_bz | 结账状态(0未结帐，1在院结帐，2出院结帐) |
| byfyhj | ut_money | 本月费用合计 |
| byylf | ut_money | 本月医疗费 |
| byzf | ut_money | 本月自费 |
| byyh | ut_money | 本月优惠 |
| byysje | ut_money | 本月预收 |
| bytkje | ut_money | 本月退款 |
| syfylj | ut_money | 上月费用累计 |
| syylflj | ut_money | 上月医疗费累计 |
| syzflj | ut_money | 上月自费累计 |
| syyhlj | ut_money | 上月优惠累计 |
| syyslj | ut_money | 上月预收累计 |
| byfylj | ut_money | 本月费用累计 |
| byylflj | ut_money | 本月医疗费累计 |
| byzflj | ut_money | 本月自费累计 |
| byyhlj | ut_money | 本月优惠累计 |
| byyslj | ut_money | 本月预收累计 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## ZY_BRFYYMX

**用途**: (住院)病人费用月明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| hzxh | ut_xh12 | 汇总序号 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| dxmmc | ut_mc16 | 大项名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自费金额 |
| yhje | ut_money | 优惠金额 |
| memo | ut_memo | 备注 |

---

## ZY_XCFK

**用途**: (住院)小处方


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 🔗 yfdm | ut_ksdm | 对应药房或执行科室 |
| yplh | ut_kmdm | 01：西药 02：中成药 03：草药..... |
| 📅 fyrq | ut_rq16 | 发药日期 |
| fyczyh | ut_czyh | 发药操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| zfczyh | ut_czyh | 作废操作员 |
| cflx | ut_bz | 处方类型(0小处方，2婴儿处方) |
| sycfbz | ut_bz | 输液处方标志0普通，1输液处方 |
| cfts | smallint | 处方贴数 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1发药，2作废) |
| ybshbz | ut_bz | 医保审核标志 |
| ybspbh | ut_bz | 医保审批编号 |
| memo | ut_memo | 备注 |
| 🔗 zddm | ut_zddm | 诊断代码 |

### 索引

`idx_syxh`(syxh)

---

## ZY_NXCFK

**用途**: (住院)小处方年表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 🔗 yfdm | ut_ksdm | 对应药房或执行科室 |
| yplh | ut_kmdm | 01：西药 02：中成药 03：草药..... |
| 📅 fyrq | ut_rq16 | 发药日期 |
| fyczyh | ut_czyh | 发药操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| zfczyh | ut_czyh | 作废操作员 |
| cflx | ut_bz | 处方类型(0小处方，2婴儿处方) |
| sycfbz | ut_bz | 输液处方标志0普通，1输液处方 |
| cfts | smallint | 处方贴数 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1发药，2作废) |
| ybshbz | ut_bz | 医保审核标志 |
| ybspbh | ut_bz | 医保审批编号 |
| memo | ut_memo | 备注 |
| 🔗 zddm | ut_zddm | 诊断代码 |

### 索引

`idx_syxh`(syxh)

---

## ZY_XCFMXK

**用途**: (住院)小处方明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| cfts | smallint | 处方贴数 |
| ypsl | ut_sl10 | 数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| shbz | ut_bz | 审核标志 |
| spbh | ut_mc32 | 审批编号 |
| memo | ut_memo | 备注 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| ts | int | 天数 |
| 🔗 ypyfdm | ut_dm2 | 药品用法代码 |
| ypjl | ut_sl14_3 | 药品剂量 |
| jldw | ut_unit | 剂量单位 |
| fzbz | ut_name | 分组标志 |

### 索引

`idx_syxh`(syxh), `idx_cfxh`(cfxh)

---

## ZY_NXCFMXK

**用途**: (住院)小处方明细年表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| cfxh | ut_xh12 | 处方序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| cfts | smallint | 处方贴数 |
| ypsl | ut_sl10 | 数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| shbz | ut_bz | 审核标志 |
| spbh | ut_mc32 | 审批编号 |
| memo | ut_memo | 备注 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| ts | int | 天数 |
| 🔗 ypyfdm | ut_dm2 | 药品用法代码 |
| ypjl | ut_sl14_3 | 药品剂量 |
| jldw | ut_unit | 剂量单位 |
| fzbz | ut_name | 分组标志 |

### 索引

`idx_syxh`(syxh), `idx_cfxh`(cfxh)

---

## ZY_BRZDQK

**用途**: (住院)病人诊断情况


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zdlb | ut_bz | 诊断类别(0：门诊诊断，1：入院诊断，2：出院诊断,3:中医入院诊断,4:中医出院诊断) |
| zdlx | ut_bz | 诊断类型(0：主要诊断，1：第一辅诊，2：第二辅诊。。。) |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| 📅 zdrq | ut_rq16 | 诊断日期 |
| 🔗 zdysdm | ut_czyh | 诊断医生代码 |
| memo | ut_memo | 备注 |
| 🔗 zyzxdm | ut_zddm | 中医证型代码 |
| zyzxmc | ut_mc32 | 中医证型名称 |
| yexh | ut_syxh | - |
| 🔗 bsdm | ut_zddm | 诊断维护是否保存病理生理状态 |

---

## ZY_BRSYK

**用途**: (住院)病人首页


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| blh | ut_blh | 住院号 |
| mzh | ut_blh | 门诊号 |
| hzxm | ut_mc32 | 姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| sfzh | ut_sfzh | 身份证号 |
| sex | ut_sex | 性别 |
| birth | ut_rq16 | 生日 |
| brzt | ut_bz | 病人状态(	0：入院登记) |
| ycqbz | ut_bz | 预出区标志 0正常，1预出区 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 cwdm | ut_cwdm | 床位 |
| 🔗 hldm | ut_xmdm | 护理代码 |
| 🔗 ssdm | ut_xmdm | 膳食代码 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| 📅 rqrq | ut_rq16 | 入区日期 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| 📅 cqrq | ut_rq16 | 出区日期 |
| wzjb | ut_dm2 | 危重级别 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| yjdx | ut_money | 押金停药线 |
| yjbj | ut_money | 押金报警线 |
| ryfs | ut_dm2 | 入院方式 |
| cyfs | ut_dm2 | 出院方式 |
| 📅 gdxmrq | ut_rq8 | 固定项目执行日期 |
| jgbz | ut_bz | 急观标志(0：住院1：在观2：出观) |
| yebz | ut_bz | 婴儿标志 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| deje | ut_money | 医保定额 |
| brlx | ut_dm2 | 病人类型 |
| pzh | ut_pzh | 凭证号 |
| cardno | ut_cardno | 主要卡号 |
| cardtype | ut_dm2 | 卡类型 |
| sbkh | ut_cardno | 社保卡号 |
| qtkh | ut_cardno | 其它卡号 |
| dwbm | ut_ybdwdm | 医保单位编码 |
| zhbz | ut_mc32 | 账户标志 |
| lxr | ut_name | 联系人 |
| lxrgx | ut_dm2 | 联系人关系 |
| lxrdh | ut_mc16 | 联系人电话 |
| lxrdz | ut_mc64 | 联系人地址 |
| zycs | int | 住院次数 |
| zhye | ut_money | 账户余额 |
| ybljje | ut_money | 医保累计金额 |
| tcljje | ut_money | 统筹累计金额 |
| centerid | ut_lsh | 医保中心编号(外地医保) |
| memo | ut_memo | 备注 |
| dbr | ut_mc16 | 担保人 |
| gmxx | varchar(100) | 病人过敏信息 |
| qfsx | ut_money | 欠费上限 |
| 🔗 cyzddm | ut_zddm | 出院诊断代码 |
| cyzdmc | ut_mc64 | 出院诊断名称 |
| ssdm1 | ut_zddm | 手术代码1 |
| ssdm2 | ut_zddm | 手术代码2 |
| bagxbz | ut_bz | 病案更新标志 |
| qjcybz | ut_bz | 病人请假出院标志 |
| yezcbz | ut_bz | 婴儿转床标志 (0 一起转 1 不一起转) |
| brnlsm | ut_name | 医生站使用（年龄的文字说明，医院自己输入） |
| blgdbz | ut_bz | 病历归档标志 |
| brnldw | ut_name | 病人年龄单位(YY_NLDWK.name) |
| brnldw1 | ut_name | 病人年龄单位1(YY_NLDWK.name) |
| yexh | ut_syxh | 增加婴儿序号 |
| blgdsj | ut_rq16 | 归档时间 |
| gbbz | ut_bz | 干保标志 |
| mzzdys | ut_czyh | 门诊诊断医生 |
| 🔗 hlzdm | ut_dm4 | 护理组代码 |
| 🔗 ylzdm | ut_dm4 | 医疗组代码 |
| sfbrbz | ut_bz | 随访病人标志 |
| pzh2 | ut_pzh | 第二凭证号 |
| mzzdys2 | ut_czyh | 门诊诊断医生2 |
| tz | ut_mc16 | 体重 |
| rywzjb | ut_dm2 | 入院危重级别 |
| 🔗 dbzzddm | ut_zddm | 单病种诊断代码 |
| cyzddybz | ut_bz | 打印标志 0 未打印  1已经打印 |
| 📅 cyzddyrq | ut_rq16 | 打印时间 |
| cmpdybz | ut_bz | 触摸屏打印标志 |
| tsbz | ut_bz | 推算标志(1年龄为推算，0实际年龄) |
| islcljbz | ut_bz | 临床路径标志（1：临床路径属性病人，非1，走正常流程的病人） |
| zdqrbz | ut_bz | 诊断确认标志（0或者null:没有医生确认过  1：诊断已经确认） |
| ewtwgz | varchar(10) | 额外体温规则 |
| zhyy | varchar(1000) | 召回原因 |
| ewgzszsj | datetime | 额外规则设置时间 |
| wdhm | ut_xh9 | 腕带号码 |

### 索引

`idx_patid`(patid), `idx_blh`(blh), `idx_cwdm`(cwdm,bqdm), `idx_py`(py), `idx_wb`(wb), `idx_cyrq`(cyrq), `idx_syk_cardno`(cardno), `idx_syk_cardno`(cardno), `idx_bqdm`(brzt,bqdm)

---

## ZY_CARDINFO

**用途**: (住院)卡信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类型 |
| 🔑 patid | ut_syxh | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| grybh | ut_mc32 | 个人医保号 |
| dwybh | ut_mc32 | 单位医保号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员号 |
| 📅 cbrq | ut_rq8 | 参保日期 |
| 📅 bgrq | ut_rq8 | 变更日期 |
| ⚠️ jlzt | ut_bz | 记录状态(0=有效，1=作废，3:=挂失) |
| memo | ut_memo | 备注 |

### 索引

`idx_patid`(patid)

---

## ZY_BRXXK

**用途**: (住院)病人基本信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 patid | ut_syxh | 病人标识 |
| blh | ut_blh | 病历号 |
| bah | ut_blh | 病案号 |
| hzxm | ut_mc32 | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 📅 djrq | ut_rq8 | 登记日期 |
| czyh | ut_czyh | 操作员号 |
| cardno | ut_cardno | 主要卡号 |
| cardtype | ut_dm2 | 卡类型 |
| sbkh | ut_cardno | 社保卡号 |
| qtkh | ut_cardno | 其它卡号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| pzh | ut_pzh | 凭证号 |
| sfzh | ut_sfzh | 身份证号 |
| sex | ut_sex | 性别 |
| birth | ut_rq16 | 生日 |
| hyzk | ut_bz | 婚姻状况(0未婚,1已婚,2离独,3丧偶) |
| csd_s | ut_dqdm | 出生地(省) |
| csd_x | ut_dqdm | 出生地(区、县) |
| lxdz | ut_mc256 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| dwbm | ut_ybdwdm | 单位编码 |
| dwmc | ut_mc64 | 单位名称 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| gjbm | ut_dm4 | 国家编码 |
| mzbm | ut_dm4 | 民族编码 |
| zybm | ut_dm4 | 职业编码 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1无效) |
| centerid | ut_lsh | 医保中心编号(外地医保) |
| memo | ut_memo | 备注 |
| skid | ut_dm2 | 受控类型 |
| mzys | ut_czyh | 门诊医生 |
| dyid | ut_qxdm | 地域代码 |
| pzh2 | ut_pzh | 第二凭证号 |
| lxdz_s | ut_dqdm | 联系地址（省市） |
| lxdz_x | ut_dqdm | 联系地址（县区） |
| uniqueno | ut_mc64 | - |
| yhljje | ut_money | 优惠累计金额 |

### 索引

`idx_blh`(blh), `idx_py`(py), `idx_wb`(wb), `idx_cardno`(cardno), `idx_sfzh`(sfzh)

---

## ZY_BLHHSK

**用途**: (住院)住院号回收库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| blh | ut_blh | 病历号 |
| 🔑 patid | ut_syxh | 病人标识 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1已重用) |

### 索引

`idx_blh`(blh)

---

## ZY_YBPZK

**用途**: (住院)医保凭证


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| pzh | ut_pzh | 凭证号 |
| pzlx | ut_dm2 | 凭证类型 |
| 🔑 patid | ut_syxh | 病人标识 |
| 📅 ksrq | ut_rq8 | 开始日期 |
| 📅 jsrq | ut_rq8 | 结束日期 |
| dwbm | ut_ybdwdm | 单位编码 |
| ffdwbm | ut_ybdwdm | 付费单位编码 |
| 🔗 qxdm | ut_qxdm | 区县代码 |
| ylxm | ut_dm2 | 医疗项目 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 gsrq | ut_rq16 | 挂失日期 |
| gsczyh | ut_czyh | 挂失操作员 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1过期，2挂失，3注销) |
| memo | ut_memo | 备注 |

### 索引

`idx_patid`(patid)

---

## ZY_BCDMK

**用途**: (住院)病床代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_cwdm | 病床代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| bqmc | ut_mc32 | 病区名称 |
| fjh | ut_mc16 | 房间号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| 🔗 cwfdm | ut_xmdm | 床位费代码 |
| 🔗 gfcwfdm | ut_xmdm | 公费床位费代码 |
| 🔗 zyysdm | ut_czyh | 住院医师代码 |
| 🔗 zzysdm | ut_czyh | 主治医师代码 |
| 🔗 zrysdm | ut_czyh | 主任医师代码 |
| cwlx | ut_bz | 床位类型(0：男，1：女，2：混) |
| bzlx | ut_bz | 编制类型(0：在编，1：非编，2：加床) |
| zcbz | ut_bz | 占床标志(0空床，1占床，2包床) |
| txbz | ut_bz | 特需标志(0普通，1特需) |
| 🔑 syxh | ut_syxh | 首页序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |
| 🔗 ybqdm | ut_ksdm | 原病区代码 |
| 🔗 ycwdm | ut_cwdm | 原床位代码 |
| 🔗 yksdm | ut_ksdm | 原科室代码 |
| jcbz | ut_bz | 借床标志(0:普通1:借床) |
| yebz | ut_bz | 婴儿标志 |
| yybz | ut_bz | 预约标志(0未被预约，1已预约) |
| 📅 cqrq | ut_rq16 | 出区日期 |
| czxh | ut_xh12 | 成组床位费序号 |
| ylzid | ut_dm4 | 床位对应医疗组id |

---

## ZY_YPYFK

**用途**: (住院)药品用法


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 用法代码 |
| name | ut_mc16 | 用法名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zbz | ut_bz | 组标志(0：普通，1：只用于成组医嘱) |
| lb | ut_bz | 用法类别(0普通，1口服，2输液, 3针剂) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## ZY_JXYFDYK

**用途**: (住院)剂型用法对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 jxdm | ut_jxdm | 剂型代码 |
| yfjh | varchar(1000) | 该剂型对应下的用法集合 |
| memo | ut_memo | - |

---

## ZY_YPYFXMK

**用途**: 用法项目库(选择一种用法时联动的项目和zy_ypyfk联动)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 yfdm | ut_dm2 | ZY_YPYFK.id |
| 🔗 idm | ut_xh9 | 药品idm(对于sfxxmk,idm=0) |
| 🔗 xmdm | ut_xmdm | 对应sfxxmk.id |
| xmsl | smallint | 缺省的数量 |
| memo | ut_memo | 备注 |

---

## ZY_YZPCK

**用途**: (住院)医嘱频次


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 频次代码 |
| name | ut_mc32 | 频次名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| zxcs | int | 执行次数(每天执行的次数) |
| zxzq | int | 执行周期 |
| zxzqdw | ut_bz | 执行周期时间单位(-1:不规则周期，0：天，1：小时，2：分钟) |
| zbz | char(7) | 周标志 |
| zxsj | ut_mc64 | 执行时间 |
| ⚠️ jlzt | ut_bz | 记录标志(0有效，1无效) |
| memo | ut_memo | 备注 |
| zbbz | ut_bz | 自备标志(0:不自备,1:自备) |
| pcsm | ut_memo | 增加频次说明 |
| zxbz | ut_bz | 中医西医标志 0西医(默认) 1中医 |

---

## ZY_BABYSYK

**用途**: (住院)新生儿首页


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_syxh | 婴儿首页序号 |
| 🔑 syxh | ut_syxh | 母亲首页序号 |
| name | ut_name | 姓名 |
| father | ut_name | 父亲姓名 |
| 📅 ycrq | ut_rq8 | 预产期 |
| hyzs | int | 孕周 |
| birth | ut_rq16 | 出生时间 |
| sex | ut_sex | 性别 |
| tc | int | 胎次 |
| cc | int | 产次 |
| tb | int | 胎别 |
| tfw | ut_mc16 | 胎方位 |
| fmqk | ut_dm2 | 分娩情况(字典类别6) |
| yezk | ut_dm2 | 婴儿状况(字典类别7) |
| hyzk | ut_mc16 | 会阴情况 |
| hyqk | ut_mc16 | 会阴切开 |
| nfzs | int | 内缝针次 |
| nfzsqr | ut_bz | 内缝针次(0:不确认，1：确认） |
| wfzs | int | 外缝针次 |
| wfzsqr | ut_bz | 外缝针次(0:不确认，1：确认） |
| ccsj1 | int | 产程时间一(小时） |
| ccsj1fs | int | 产程时间一(分钟） |
| ccsj2 | int | 产程时间二（小时） |
| ccsj2fs | int | 产程时间二(分钟） |
| ccsj3 | int | 产程时间三（小时） |
| ccsj3fs | int | 产程时间三(分钟） |
| tpqk | ut_mc16 | 胎盘情况 |
| ycqk | ut_mc32 | 异常情况 |
| yepf | ut_sl10 | 评分 |
| wczd | ut_mc32 | 危产儿畸形诊断 |
| tz | ut_sl10 | 出生体重 |
| sc | ut_sl10 | 出生身长 |
| jsry | ut_czyh | 接生者 |
| hlry | ut_czyh | 护理者 |
| syry | ut_czyh | 送婴儿者 |
| sysj | ut_rq16 | 送婴时间 |
| rssj | ut_rq16 | 入室时间 |
| cyqk | ut_dm2 | 出院情况(字典类别8) |
| zcqk | ut_dm2 | 助产情况(字典类别6) |
| qrsw | ut_bz | 七日死亡判别0正常，1死亡 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1作废，2出院) |
| memo | ut_memo | 备注 |
| gmxx | varchar(100) | 过敏信息 |
| hyts | int | 怀孕天数 |
| rszd | ut_zddm | 入室诊断 |
| cyzd | ut_zddm | 出院诊断诊断 |
| zlqk | ut_mc32 | 治疗情况 |
| yesyxh | ut_syxh | 婴儿首页序号(对应ZY_BRSYK中的序号) |
| yc | int | 孕次 |
| brqx | int | 病人去向 |

### 索引

`idx_syxh`(syxh), `idx_birth`(birth)

---

## ZYB_BRYJK

**用途**: (住院)预交金信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| fpjxh | ut_xh12 | 收据卷序号 |
| fph | int | 收据号(发票号) |
| 🔑 syxh | ut_syxh | 首页序号 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| jje | ut_money | 借金额 |
| dje | ut_money | 贷金额 |
| yje | ut_money | 余额 |
| zffs | ut_dm2 | 支付方式 |
| khyh | ut_mc64 | 开户银行 |
| zph | ut_mc32 | 支票号 |
| czlb | ut_bz | 操作类别(	0：预交金收 |
| 🔑 jsxh | ut_xh12 | 结算序号 |
| hcxh | ut_xh12 | 红冲序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1被红冲,2:作废) |
| jszt | ut_bz | 结算状态(0正常状态，1已结算) |
| 📅 jsrq | ut_rq16 | 结算日期 |
| memo | ut_memo | 备注 |
| zpdw | ut_mc64 | 支票单位 |
| ncs | ut_bz | 内催收 |
| jzbrkxh | ut_xh12 | YY_JZBRK.xh |
| hxbz | smallint | 核销的标志(0：未审核  1：已审核  2：已撤消 ) |
| memo2 | ut_memo | 备注 |
| lb | ut_memo | 预交金操作类别 |
| yjsxh | ut_xh12 | 原结算序号 |
| bdyhklsh | ut_lsh | 绑定银行卡流水号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| zpzh | varchar(32) | 支票帐号 |

### 索引

`idx_syxh`(syxh), `idx_lrrq`(lrrq)

---

## ZYB_SFJZK

**用途**: (住院)收费结帐


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| czyh | ut_czyh | 操作员号 |
| czym | ut_name | 操作员名 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 📅 ksrq | ut_rq16 | 开始时间 |
| 📅 jzrq | ut_rq16 | 结账时间 |
| 📅 qbjzrq | ut_rq16 | 全班结账时间 |
| ksxh | ut_xh12 | 开始序号 |
| 🔑 jsxh | ut_xh12 | 结束序号 |
| sjzs | int | 收据张数 |
| hczs | int | 红冲张数 |
| jxj | ut_money | 借现金 |
| dxj | ut_money | 贷现金 |
| jzp | ut_money | 借支票 |
| dzp | ut_money | 贷支票 |
| fpzs | int | 发票张数 |
| tpzs | int | 退票张数 |
| fpje | ut_money | 发票总费用 |
| tpje | ut_money | 退票总费用 |
| xjjs | ut_money | 结算现金 |
| zpjs | ut_money | 结算支票 |
| ⚠️ jlzt | ut_bz | 记录状态(0未结帐，1个人结帐，2全班结帐) |
| jkzt | ut_bz | 缴款状态（0未缴款，1已缴款） |
| jksj | ut_rq16 | 缴款时间 |
| skczy | ut_czyh | 收款操作员号 |
| memo | ut_memo | 备注 |
| cdxjhj | ut_money | 冲抵预交金现金合计 |
| cdzphj | ut_money | 冲抵预交金支票合计 |
| cdsjzs | int | 冲抵预交金收据张数 |
| cwqrbz | ut_bz | 财务确认标志 |

### 索引

`idx_jzrq`(jzrq)

---

## ZYB_SFJZMXK

**用途**: (住院)收费结帐明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| jzxh | ut_xh9 | 结账序号 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| dxmmc | ut_mc16 | 大项名称 |
| xmje | ut_money | 项目金额 |
| zfje | ut_money | 自费金额 |
| yeje | ut_money | 婴儿金额 |
| wyje | ut_money | 外院金额 |

---

## ZYB_QFBRJLK

**用途**: (住院)欠费病人记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 jsxh | ut_xh12 | 结算序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 患者姓名 |
| zje | ut_money | 总金额 |
| zfje | ut_money | 自负金额 |
| yjje | ut_money | 预交金额 |
| qfje | ut_money | 欠款金额 |
| dcje | ut_money | 抵冲金额 |
| dbr | ut_czyh | 担保人 |
| dbrxm | ut_name | 担保人姓名 |
| dbrdh | ut_mc16 | 担保人电话 |
| dbrks | ut_ksdm | 担保人科室 |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| cdczyh | ut_czyh | 冲抵操作员 |
| 📅 cdrq | ut_rq16 | 冲抵日期 |
| ⚠️ jlzt | ut_bz | 记录状态(0欠款，1冲抵, 3未冲抵取消，4已冲抵取消) |
| yjxh | ut_xh12 | 押金序号ZYB_BRYJK.xh |
| zffs | ut_dm2 | 支付方式 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_lrrq`(lrrq), `idx_cdrq`(cdrq)

---

## ZYB_QBJZK

**用途**: (住院)全班结帐


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| czyh | ut_czyh | 操作员号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 📅 jzrq | ut_rq16 | 结帐日期 |
| jzlb | ut_bz | 结帐类别(0：预交金,1：住院收费) |
| memo | ut_memo | 备注 |

### 索引

`idx_jzrq`(jzrq)

---

## ZYB_QBJZMXK

**用途**: (住院)全班结帐明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| jzxh | ut_xh9 | 结账序号 |
| mxxh | ut_xh9 | 明细序号 |

### 索引

`idx_jzxh`(jzxh)

---

## ZYB_RYFSK

**用途**: (住院)入院方式


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 入院方式 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## ZYB_CYFSK

**用途**: (住院)出院方式


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 出院方式 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## ZYB_YYXXK

**用途**: (住院)预约信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| blh | ut_blh | 病历号 |
| cardno | ut_cardno | 卡号 |
| cardtype | ut_dm2 | 卡类型 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 操作员 |
| 📅 djrq | ut_rq16 | 登记日期 |
| 📅 yyrq | ut_rq16 | 预约日期 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| mzzd | ut_zddm | 门诊诊断 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| pzh | ut_pzh | 凭证号 |
| sfzh | ut_sfzh | 身份证号 |
| sex | ut_sex | 性别 |
| birth | ut_rq8 | 生日 |
| hyzk | ut_bz | 婚姻状况(0未婚,1已婚,2离独,3丧偶) |
| csd_s | ut_dqdm | 出生地(省) |
| csd_x | ut_dqdm | 出生地(区、县) |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| dwbm | ut_ybdwdm | 单位编码 |
| dwmc | ut_mc64 | 单位名称 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| gjbm | ut_dm4 | 国家编码 |
| mzbm | ut_dm4 | 民族编码 |
| zybm | ut_dm4 | 职业编码 |
| lxr | ut_name | 联系人 |
| lxrgx | ut_dm2 | 联系人关系 |
| lxrdh | ut_mc16 | 联系人电话 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1入院，2作废) |
| memo | varchar(500) | 备注 |
| bydh | ut_mc16 | 备用电话 |
| sjhm | ut_mc16 | 手机号码 |
| bah | ut_blh | 病案号 |
| 🔗 ssdm | ut_zddm | 手术代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| yybrlx | ut_dm2 | 预约病人类型 |
| zwbm | ut_dm2 | 职务编码 |
| fjh | ut_mc16 | 房间号 |
| 🔗 cwdm | ut_cwdm | 床位号 |
| zdnr | ut_memo | 诊断信息 |
| gjzyr | ut_sl10 | 估计住院日 |
| gjsxl | ut_sl10 | 估计输血量 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yxjb | int | - |

### 索引

`idx_blh`(blh), `idx_cardno`(cardno)

---

## ZYB_CRYTJK

**用途**: (住院)出入院统计库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 tjrq | ut_rq8 | 统计日期yyyymmdd |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| rym | int | 入院人数(男) |
| ryf | int | 入院人数(女) |
| cym | int | 出院人数(男) |
| cyf | int | 出院人数(女) |
| zrm | int | 转入人数(男) |
| zrf | int | 转入人数(女) |
| zcm | int | 转出人数(男) |
| zcf | int | 转出人数(女) |
| zym | int | 在院人数(男) |
| zyf | int | 在院人数(女) |
| cws | int | 床位数 |

---

## BQ_BRTZJLK

**用途**: (病区)病人体诊记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 📅 clrq | ut_rq16 | 测量日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| dbcs | ut_mc16 | 大便次数 |
| xbcs | int | 小便次数 |
| xbl | ut_sl10 | 尿量 |
| tl | ut_sl10 | 痰量 |
| yll | ut_sl10 | 引流量 |
| otl | ut_sl10 | 呕吐量 |
| rl | ut_sl10 | 入量 |
| tz | ut_mc16 | 体重 |
| shts | ut_mc16 | 术后天数 |
| ryts | int | 入院天数 |
| xqyll | ut_sl10 | 胸腔引流 |
| fqyll | ut_sl10 | 腹腔引流 |
| tgyll | ut_sl10 | T管引流 |
| pqyll | ut_sl10 | 盆腔引流 |
| memo | ut_memo | 备注 |
| cxl | ut_mc16 | 出血量 |
| ywgm | ut_mc32 | 药物过敏 |
| wcjy | ut_sl10 | 胃肠减压 |
| sg | ut_sl10 | 身高 |
| fw | ut_sl10 | 胸围 |
| ylby1 | ut_sl10 | 引流备用1 |
| ylby2 | ut_sl10 | 引流备用2 |
| xy | ut_mc32 | 血压 |
| clhz | ut_sl10 | 总出量 |
| memo1 | varchar(300) | 备用字段 |
| memo1mc | varchar(300) | 备用字段说明 |
| memo2 | varchar(300) | 备用字段2 |
| memo2mc | varchar(300) | 备用字段2说明 |
| memo3 | varchar(300) | 备用字段3 |
| memo3mc | varchar(300) | 备用字段3说明 |
| memo4 | varchar(300) | 备用字段4 |
| memo4mc | varchar(300) | 备用字段4说明 |
| fbjq | ut_mc16 | 发病节气 |
| mx | ut_mc32 | 脉象 |
| sx | ut_mc32 | 舌象 |
| clhz | ut_sl10 | 总出量汇总 |
| xy | ut_mc32 | - |
| dbcs2 | ut_mc16 | 大便次数 （下午） |
| xbcs2 | int | 小便次数 （下午） |
| tz2 | ut_mc16 | 体重 （下午） |
| xy2 | ut_mc32 | 血压 （下午） |
| dysm | ut_mc16 | 对应说明 |

### 索引

`idx_syxh`(syxh)

---

## BQ_BRTZMXK

**用途**: (病区)病人体诊明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 体诊序号 |
| 📅 clrq | ut_rq8 | 测量日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| clsj | ut_rq16 | 测量时间 |
| tw | numeric(5 | 体温数量 |
| mb | integer | 脉搏数量 |
| hx | integer | 呼吸数量 |
| xy | ut_mc16 | 血压数量 |
| xl | ut_mc16 | 心率 |
| memo | ut_memo | 备用数量 |
| memo2 | ut_memo | 说明2(用于显示下半部分的补充信息 如:不升) |
| wljw | numeric(5 | 物理降温 |
| qbxl | ut_mc16 | 起搏心率 |
| rghx | ut_mc16 | 人工呼吸 |
| kb | ut_mc16 | 口表 |
| yb | ut_mc16 | 腋表 |
| gw | ut_mc16 | 肛温 |
| cjsj | varchar(24) | 采集时间，新表单专用 |
| wljw | numeric(5 | 物理降温 |
| qbxl | ut_mc16 | 起搏心率 |
| rghx | ut_mc16 | 人工呼吸 |
| kb | ut_mc16 | 口表 |
| yb | ut_mc16 | 腋表 |
| gw | ut_mc16 | 肛温 |
| cjsj | varchar(24) | 采集时间，新表单专用 |
| memo2 | ut_memo | - |

---

## BQ_NBRTZJLK

**用途**: (病区)年病人体诊记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 📅 clrq | ut_rq8 | 测量日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| dbcs | ut_mc16 | 大便次数 |
| xbcs | int | 小便次数 |
| xbl | ut_sl10 | 尿量 |
| tl | ut_sl10 | 痰量 |
| yll | ut_sl10 | 引流量 |
| otl | ut_sl10 | 呕吐量 |
| rl | ut_sl10 | 入量 |
| tz | ut_sl10 | 体重 |
| shts | ut_mc16 | 术后天数 |
| ryts | int | 入院天数 |
| xqyll | ut_sl10 | 胸腔引流 |
| fqyll | ut_sl10 | 腹腔引流 |
| tgyll | ut_sl10 | T管引流 |
| pqyll | ut_sl10 | 盆腔引流 |
| memo | ut_memo | 备注 |
| cxl | ut_mc16 | 出血量 |
| ywgm | ut_mc32 | 药物过敏 |
| wcjy | ut_sl10 | 胃肠减压 |
| sg | ut_sl10 | 身高 |
| fw | ut_sl10 | 胸围 |
| ylby1 | ut_sl10 | 引流备用1 |
| ylby2 | ut_sl10 | 引流备用2 |
| xy | ut_mc32 | 血压 |
| clhz | ut_sl10 | 总出量 |
| memo1 | varchar(300) | 备用字段 |
| memo1mc | varchar(300) | 备用字段说明 |
| memo2 | varchar(300) | 备用字段2 |
| memo2mc | varchar(300) | 备用字段2说明 |
| memo3 | varchar(300) | 备用字段3 |
| memo3mc | varchar(300) | 备用字段3说明 |
| memo4 | varchar(300) | 备用字段4 |
| memo4mc | varchar(300) | 备用字段4说明 |
| clhz | ut_sl10 | 总出量汇总 |
| fbjq | ut_mc16 | 发病节气 |
| mx | ut_mc32 | 脉象 |
| sx | ut_mc32 | 舌象 |
| memo1 | ut_memo | - |
| memo2 | ut_memo | - |
| memo1mc | ut_memo | - |
| memo2mc | ut_memo | - |
| xy | ut_mc32 | - |
| dbcs2 | ut_mc16 | 大便次数 （下午） |
| xbcs2 | int | 小便次数 （下午） |
| tz2 | ut_mc16 | 体重 （下午） |
| xy2 | ut_mc32 | 血压 （下午） |
| dysm | ut_mc16 | 对应说明 |

### 索引

`idx_syxh`(syxh)

---

## BQ_NBRTZMXK

**用途**: (病区)病人体诊明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 体诊序号 |
| 📅 clrq | ut_rq8 | 测量日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| clsj | ut_rq16 | 测量时间 |
| tw | numeric(5 | 体温数量 |
| mb | integer | 脉搏数量 |
| hx | integer | 呼吸数量 |
| xy | ut_mc16 | 血压数量 |
| xl | ut_mc16 | 心率 |
| memo | ut_memo | 备用数量 |
| memo2 | ut_memo | 说明2(用于显示下半部分的补充信息 如:不升) |
| wljw | numeric(5 | 物理降温 |
| qbxl | ut_mc16 | 起搏心率 |
| rghx | ut_mc16 | 人工呼吸 |
| kb | ut_mc16 | 口表 |
| yb | ut_mc16 | 腋表 |
| gw | ut_mc16 | 肛温 |
| cjsj | varchar(24) | 采集时间，新表单专用 |
| emo2 | ut_memo | - |

---

## BQ_YSPBK

**用途**: (病区)医生排班


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | id码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 cbrq | ut_rq8 | 出班日期 |
| cblb | ut_bz | 出班类别(0：日班,1：中班,2：晚班,3：二线班) |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| rylb | ut_bz | 人员类别(0：医生,1：护士) |
| memo | ut_memo | 备注 |
| ryzt | ut_xh12 | 排班人员状态（BQ_PBRYZT.id） |
| shbz | ut_bz | 审核标志 0:未审核 1:已审核 |

---

## BQ_CZYZK

**用途**: (病区)成组医嘱


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| name | ut_mc32 | 医嘱名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| yzlb | ut_bz | 医嘱类别(0：医嘱,1：医技) |
| memo | ut_memo | 备注 |
| ismzxdf | ut_bz | 是否为麻醉协定方(1:是) |
| yzfw | ut_bz | 成套医嘱范围 (0:全院 1:部门 2:病区 3:个人) |
| 🔑 ksdm | ut_ksdm | 成套医嘱科室代码 |
| ysgh | ut_czyh | 成套医嘱医生工号 |
| zxks | ut_ksdm | 默认执行科室 |
| kjsbz | ut_bz | 抗菌素成套标志（0非抗菌素成套1预防性抗菌素成套2治疗性抗菌素成套） |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## BQ_CZYZMXK

**用途**: (病区)成组医嘱明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czxh | ut_xh12 | 成组序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypjl | ut_sl10 | 住院单位下数量 |
| jldw | ut_unit | 住院单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，3住院单位) |
| ypyf | ut_dm2 | 药品用法 |
| yfmc | ut_mc16 | 用法名称 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| pcmc | ut_mc32 | 频次名称 |
| zbz | ut_bz | 组标志(0未分组,1组开始 ,2组中间 ,3组结束) |
| zxks | ut_ksdm | 执行科室 |
| memo | ut_memo | 备注 |
| cqlsbz | ut_bz | 长期临时标志(0 临时 1长期) |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| memo | varchar(100) | 备注 |
| yjbbbz | varchar(4) | 医技标本标志 |
| xmlb | int | 项目类别 |

### 索引

`idx_czxh`(czxh)

---

## BQ_CZCLK

**用途**: (病区)成组材料


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| name | ut_mc32 | 医嘱名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| yzlb | ut_bz | 医嘱类别(0：材料) |
| memo | ut_memo | 备注 |
| bqbz | ut_bz | 病区标志(0本病区使用1全院使用) |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## BQ_CZCLMXK

**用途**: (病区)成组材料明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czxh | ut_xh12 | 成组序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 数量 |
| ypdw | ut_unit | 单位 |
| yzlb | ut_bz | 单位标志(0长期医嘱，1临时医嘱) |
| memo | ut_memo | 备注 |
| 🔗 pcdm | ut_dm2 | 药品频次代码 |

### 索引

`idx_czxh`(czxh)

---

## BQ_YZDJFLK

**用途**: (病区)医嘱单据分类


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 单据编号 |
| name | ut_mc32 | 单据名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ypdl | varchar(255) | 大项目代码 "01","02","03" ... ... |
| ypjx | varchar(512) | 药品剂型  "01","02","03" ... ... |
| ypyf | varchar(255) | 药品用法  "01","02","03" ... ... |
| tsyp | ut_mc32 | 特殊药品 |
| hzlybz | ut_bz | 汇总领药标志(0：汇总,1：不汇总) |
| yzlb | ut_bz | 医嘱类别(0：全部,1：临时,2：长期) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| dybz | ut_bz | 打印标志(0打印明细，1不打明细) |
| yjqrbz | ut_bz | 医技确认标志(0不确认，1确认) |
| memo | ut_memo | 备注 |
| sybz | ut_bz | 输液标志(0：普通，1：输液) |
| zjpf | ut_bz | 针剂片发(0：普通，1：片剂针发,2：针剂片发) |
| cfid | int | - |

---

## BQ_HZLYD

**用途**: (病区)汇总领药单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 领药序号 |
| 📅 zxrq | ut_rq16 | 执行时间 |
| zxczyh | ut_czyh | 执行操作员号 |
| 📅 lyrq | ut_rq16 | 领药日期 |
| lyczyh | ut_czyh | 领药操作员号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 病区或科室名称 |
| 📅 yzxrq | ut_rq8 | 预执行日期 |
| lylx | ut_bz | 领药类型(1医嘱，2出院带药，3婴儿费用，4小处方，5手术发药，6医技发药，7草药录入，8二级药柜) |
| ⚠️ jlzt | ut_bz | 记录状态(0药房不能读取，1药房可以读取，2发药完成) |
| memo | ut_mc64 | 备注 |
| ⚠️ tybz | ut_bz | 退药标志 |

### 索引

`idx_jlzt`(jlzt,lylx), `idx_bqdmjlzt`(bqdm,jlzt,lylx)

---

## BQ_NHZLYD

**用途**: (病区)年汇总领药单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 领药序号 |
| 📅 zxrq | ut_rq16 | 执行时间 |
| zxczyh | ut_czyh | 执行操作员号 |
| 📅 lyrq | ut_rq16 | 领药日期 |
| lyczyh | ut_czyh | 领药操作员号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 病区或科室名称 |
| 📅 yzxrq | ut_rq8 | 预执行日期 |
| lylx | ut_bz | 领药类型(1医嘱，2出院带药，3婴儿费用，4小处方，5手术发药，6医技发药，7草药录入，8二级药柜) |
| ⚠️ jlzt | ut_bz | 记录状态(0药房不能读取，1药房可以读取，2发药完成) |
| memo | ut_mc64 | 备注 |
| ⚠️ tybz | ut_bz | 退药标志 |

### 索引

`idx_jlzt`(jlzt,lylx)

---

## BQ_FYQQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| djfl | ut_dm4 | 单据分类 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| hzlybz | ut_bz | 汇总领药标志(0不汇总，1汇总) |
| tysl | ut_sl10 | 退药数量 |
| fyczyh | ut_czyh | 发药操作员 |
| qqlx | ut_bz | 请求类型(0临时医嘱，1长期医嘱，2出院带药，3婴儿费用，4小处方) |
| yexh | ut_syxh | 婴儿序号 |
| cfxh | ut_xh12 | 小处方序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认发药，2作废) |
| zbbz | ut_bz | 自备药品标志 0：非自备 1：自备 |
| memo | ut_memo | 备注 |
| sfyxh | ut_xh12 | 输液领药序号(BQ_SYCFXXK.xh) |
| mcsl | ut_sl10 | 每次数量 |
| mzxdfh | ut_xh12 | 麻醉协定方领药序号(BQ_MZCDFXXK.xh) |
| sybz | ut_bz | 标志 (1输液2麻醉协定方　其它：普通) |
| xdfh | ut_xh12 | 协定方序号(BQ_CZYZK.xh) |
| tyxh | ut_xh12 | 退药序号 |
| jjbz | ut_bz | 禁忌标志 |
| ybshbz | ut_bz | 医保审核标志 |
| ybspbh | ut_bz | 医保审批编号 |
| 🔗 pcdm | ut_dm2 | 频次 |
| ypyf | ut_dm2 | 药品用法 |
| cfts | smallint | 处方贴数，(医生站草药录入)时使用 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| ispreqf | ut_bz | 是否已经确费 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| kzbz | ut_bz | - |
| hfczy | ut_czyh | 恢复操作员 |
| tyyy | ut_mc32 | 退药原因 |
| hsqfbz | ut_bz | 护士确费标志 |
| yzzt | ut_mc64 | - |
| blzbz | ut_bz | - |
| jzyq | ut_bz | 煎煮要求 |
| sclybz | ut_bz | 首次领药标志 |
| dmjsxx | varchar(100) | 毒麻\精神信息 |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| kjsssyz | ut_xh12 | 抗菌素对应手术医嘱序号 |
| kjslx | ut_bz | 抗菌素类型（0普通1预防性2治疗性） |
| tyys | ut_mc64 | 退药医生 |
| tyysgh | ut_czyh | 退药医生工号 |
| 🔗 tyyydm | ut_xh9 | 退药原因代码 |

### 索引

`idx_syxh`(syxh), `idx_fyrq`(fyrq), `idx_bqdm`(bqdm,qqlx,jlzt), `idx_jlzt`(jlzt,bqdm,qqlx,yfdm), `idx_lyxh`(lyxh)

---

## BQ_NFYQQK

**用途**: (病区)年发药请求


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| djfl | ut_dm4 | 单据分类 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| hzlybz | ut_bz | 汇总领药标志(0不汇总，1汇总) |
| tysl | ut_sl10 | 退药数量 |
| fyczyh | ut_czyh | 发药操作员 |
| qqlx | ut_bz | 请求类型(0临时医嘱，1长期医嘱，2出院带药，3婴儿费用，4小处方) |
| yexh | ut_syxh | 婴儿序号 |
| cfxh | ut_xh12 | 小处方序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认发药，2作废) |
| zbbz | ut_bz | 自备药品标志 0：非自备 1：自备 |
| memo | ut_memo | 备注 |
| sfyxh | ut_xh12 | 输液领药序号(BQ_SYCFXXK.xh) |
| mcsl | ut_sl10 | 每次数量 |
| mzxdfh | ut_xh12 | 麻醉协定方领药序号(BQ_MZCDFXXK.xh) |
| sybz | ut_bz | 标志 (1输液2麻醉协定方　其它：普通) |
| xdfh | ut_xh12 | 协定方序号(BQ_CZYZK.xh) |
| tyxh | ut_xh12 | 退药序号 |
| jjbz | ut_bz | 禁忌标志 |
| ybshbz | ut_bz | 医保审核标志 |
| ybspbh | ut_bz | 医保审批编号 |
| 🔗 pcdm | ut_dm2 | 频次 |
| ypyf | ut_dm2 | 药品用法 |
| cfts | smallint | 处方贴数，(医生站草药录入)时使用 |
| ejygbz | ut_bz | 二级药柜标志(0不处理，1未汇总，2已汇总，3已领用) |
| ispreqf | ut_bz | 是否已经确费 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| kzbz | ut_bz | - |
| hfczy | ut_czyh | 恢复操作员 |
| tyyy | ut_mc32 | 退药原因 |
| hsqfbz | ut_bz | 护士确费标志 |
| yzzt | ut_mc64 | - |
| blzbz | ut_bz | - |
| jzyq | ut_bz | 煎煮要求 |
| sclybz | ut_bz | 首次领药标志 |
| dmjsxx | varchar(100) | 毒麻\精神信息 |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| kjsssyz | ut_xh12 | 抗菌素对应手术医嘱序号 |
| kjslx | ut_bz | 抗菌素类型（0普通1预防性2治疗性） |
| tyys | ut_mc64 | 退药医生 |
| tyysgh | ut_czyh | 退药医生工号 |
| 🔗 tyyydm | ut_xh9 | 退药原因代码 |

### 索引

`idx_syxh`(syxh), `idx_fyrq`(fyrq), `idx_yfdm`(yfdm,jlzt), `idx_bqdm`(bqdm,qqlx,jlzt), `idx_jlzt`(jlzt,bqdm,qqlx), `idx_lyxh`(lyxh)

---

## BQ_YJFYQQK

**用途**: 医技发药请求


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| qqxh | ut_xh12 | 医技请求序号或手术记账序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 qqksdm | ut_ksdm | 请求科室代码 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| fyczyh | ut_czyh | 发药操作员 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| hzlybz | ut_bz | 汇总领药标志(0未汇总，1汇总) |
| qqlx | ut_bz | 请求类型(0医技，1手术，2草药处方) |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认发药，2作废) |
| memo | ut_memo | 备注 |
| cfts | smallint | 处方贴数，请求类型2（草药处方）时使用 |
| 🔗 cfpcdm | ut_dm2 | 处方频次 |
| 🔗 cfyfdm | ut_dm2 | 处方用法 |
| 🔗 ypyfdm | ut_dm2 | 药品用法 |
| yexh | ut_syxh | 婴儿序号 |
| zfyy | varchar(100) | 增加作废原因字段 |
| hzlysj | ut_rq16 | 生成汇总领药时间 |

### 索引

`idx_syxh`(syxh), `idx_lyxh`(lyxh), `idx_fyrq`(fyrq), `idx_jlzt`(qqksdm,jlzt)

---

## BQ_NYJFYQQK

**用途**: 年医技发药请求


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| qqxh | ut_xh12 | 医技请求序号或手术记账序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 qqksdm | ut_ksdm | 请求科室代码 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| fyczyh | ut_czyh | 发药操作员 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| hzlybz | ut_bz | 汇总领药标志(0未汇总，1汇总) |
| qqlx | ut_bz | 请求类型(0医技，1手术，2草药处方) |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认发药，2作废) |
| memo | ut_memo | 备注 |
| cfts | smallint | 处方贴数，请求类型2（草药处方）时使用 |
| yexh | ut_syxh | 婴儿序号 |
| zfyy | varchar(100) | 增加作废原因字段 |
| hzlysj | ut_rq16 | 生成汇总领药时间 |

### 索引

`idx_syxh`(syxh), `idx_lyxh`(lyxh), `idx_fyrq`(fyrq), `idx_jlzt`(qqksdm,jlzt)

---

## BQ_XMZTK

**用途**: (病区)项目嘱托


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| ztnr | ut_mc64 | 嘱托内容 |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | 备注 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ⚠️ jlzt | ut_bz | 记录状态0表示使用1表停用 |
| sylb | ut_bz | 使用类别0，全院 1，病区 2，科室 3，个人  5：退药原因  10:文字医嘱全院，11：文字医嘱病区，12：文字医嘱科室，13：文字医嘱个人 |
| mrbz | ut_bz | 默认显示标志（0：正常 1：默认） |

---

## BQ_BRTYD

**用途**: (病区)病人退药单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| yfczyh | ut_czyh | 药房操作员 |
| ⚠️ jlzt | ut_bz | 纪录状态(0录入，1确认，2作废) |
| memo | ut_memo | 备注 |
| bybz | ut_bz | 摆药标志(0：摆药,1：不摆药) |
| sybz | ut_bz | 输液标志(0普通1：输液2：麻醉协定方) |
| 🔑 ksdm | ut_ksdm | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_NBRTYD

**用途**: (病区)年病人退药单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| yfczyh | ut_czyh | 药房操作员 |
| ⚠️ jlzt | ut_bz | 纪录状态(0录入，1确认，2作废) |
| memo | ut_memo | 备注 |
| bybz | ut_bz | 摆药标志(0：摆药,1：不摆药) |
| sybz | ut_bz | 输液标志(0普通1：输液2：麻醉协定方) |
| 🔑 ksdm | ut_ksdm | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_BRTYMX

**用途**: (病区)病人退药明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| tyxh | ut_xh12 | 退药序号 |
| qqxh | ut_xh12 | 请求序号 |
| yexh | ut_xh12 | 婴儿序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| ypmc | ut_mc64 | 药品名称 |
| tysl | ut_sl10 | 退药数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 原单价 |
| zje | ut_money | 总金额 |
| memo | ut_memo | 备注 |
| djfl | ut_dm4 | 单据分类 |
| sylyxh | ut_xh12 | 输液领药序号(BQ_SYCFXXK.xh) |
| mcsl | ut_sl10 | 每次数量 |
| mzxdfh | ut_xh12 | 麻醉协定方领药序号(BQ_MZXDFXXK.xh) |
| xdfh | ut_xh12 | 协定方序号(BQ_CZYZK.xh) |
| pcmc | ut_mc32 | 频次名称 |
| yftysl | ut_sl10 | 药房退药数量 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认，2作废) |
| tyyy | ut_mc32 | 退药原因 |
| shczyh | ut_czyh | - |
| yfjjtyyy | ut_mc32 | 药房拒绝退药原因 |
| tyys | ut_mc64 | 增加退药医生字段 |
| ypyxq | ut_rq16 | 增加药品有效期字段 |
| 🔗 tyyydm | ut_xh9 | 退药原因代码 |
| tyysgh | ut_czyh | 退药医生工号 |

### 索引

`idx_syxh`(syxh), `idx_tyxh`(tyxh)

---

## BQ_NBRTYMX

**用途**: (病区)年病人退药明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| tyxh | ut_xh12 | 退药序号 |
| qqxh | ut_xh12 | 请求序号 |
| yexh | ut_xh12 | 婴儿序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| ypmc | ut_mc64 | 药品名称 |
| tysl | ut_sl10 | 退药数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 原单价 |
| zje | ut_money | 总金额 |
| memo | ut_memo | 备注 |
| djfl | ut_dm4 | 单据分类 |
| sylyxh | ut_xh12 | 输液领药序号(BQ_SYCFXXK.xh) |
| mcsl | ut_sl10 | 每次数量 |
| mzxdfh | ut_xh12 | 麻醉协定方领药序号(BQ_MZXDFXXK.xh) |
| xdfh | ut_xh12 | 协定方序号(BQ_CZYZK.xh) |
| pcmc | ut_mc32 | 频次名称 |
| yftysl | ut_sl10 | 药房退药数量 |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认，2作废) |
| tyyy | ut_mc32 | 退药原因 |
| shczyh | ut_czyh | - |
| yfjjtyyy | ut_mc32 | - |
| tyys | ut_mc64 | 增加退药医生字段 |
| ypyxq | ut_rq16 | 增加药品有效期字段 |
| 🔗 tyyydm | ut_xh9 | 退药原因代码 |
| tyysgh | ut_czyh | 退药医生工号 |

### 索引

`idx_syxh`(syxh), `idx_tyxh`(tyxh)

---

## BQ_ICUDJK

**用途**: (病区)ICU产房登记


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 icudm | ut_ksdm | ICU(产房)病区代码 |
| 🔗 icucwdm | ut_cwdm | ICU(产房)床位代码 |
| 🔗 bqdm | ut_ksdm | 原病区代码 |
| 🔗 cwdm | ut_cwdm | 原床位代码 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 zrrq | ut_rq16 | 转入日期 |
| 📅 zcrq | ut_rq16 | 转出日期 |
| ⚠️ jlzt | ut_bz | 记录状态(1入区，2出区) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_LSYZK

**用途**: (病区)临时医嘱


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| hzxm | ut_name | 患者姓名(存患者或婴儿姓名) |
| fzxh | ut_xh12 | 分组标志 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| zxczyh | ut_czyh | 执行操作员 |
| dcczyh | ut_czyh | 取消操作员 |
| xzczyh | ut_czyh | 修正操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 🔗 pcdm | ut_dm2 | 频次 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品(项目)代码 |
| ypmc | ut_mc64 | 药品(项目)名称 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，1药库单位，2门诊单位，3住院单位，4进货单位) |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| zxdw | ut_unit | 最小单位 |
| ztnr | VARCHAR(100) | 嘱托 |
| yznr | ut_mc64 | 医嘱内容 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| yzlb | ut_bz | 医嘱类别(0:药品，1治疗，2手术，3膳食，4输血，5护理，6检查， |
| cgyzbz | ut_bz | 常规医嘱(0普通，1常规医嘱) |
| yjqrbz | ut_bz | 医技确认标志(0普通，1医技确认) |
| 🔗 mzdm | ut_xmdm | 麻醉代码(手术医嘱时) |
| tzxh | ut_xh12 | 停止序号 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| yzzt | ut_bz | 医嘱状态(-1实习医生 -2术中医嘱  -3出院带药，0待审，1审核，2执行，3取消(DC)，4停止) |
| zbybz | ut_bz | 自备药标志(0普通，1自备，2PRN) |
| zdydj | ut_money | 自定义单价 |
| 🔗 dcysdm | ut_czyh | 取消医生代码 |
| dybz | ut_bz | 打印标志(0未打印，1已打印，2不打印) |
| djfl | ut_dm4 | BQ_YZDJFLK.id医嘱单据分类代码 |
| zxczyh_hs | ut_rq16 | 执行操作员(给病人执行医嘱的护士,由护士自己填) |
| zxrq_hs | ut_rq16 | 执行时间(护士给病人执行医嘱的时间,,由护士自己填) |
| mzxdfh | ut_xh12 | 麻醉协定方序号 |
| jjbz | ut_bz | 禁忌标志 |
| ybshbz | ut_bz | 医保审核标志0不用审核1审核通过2审核不能过 |
| ybspbh | ut_mc32 | 医保审批编号 |
| sqzd | ut_zddm | 术前诊断 |
| sstyz | ut_bz | 手术停医嘱标志(0否1停长期医嘱2停长期医嘱且停止日期为当前） |
| memo | ut_memo | 备注 |
| qrys | ut_name | 忌配确认医生 |
| 🔗 sxysdm | ut_czyh | 实习医生代码 |
| sqdxh | ut_xh12 | 医技申请单序号 |
| sybph | ut_xh12 | 输液编批号 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| sqdxh | ut_xh12 | 医技申请单序号 |
| memo2 | ut_memo | 医嘱校验字段 |
| djdybz | ut_bz | 打印标志 0:未打印 1：已打印 |
| 📅 djdyrq | ut_rq8 | 打印日期 |
| yzlbdy | ut_bz | 医嘱类别对应 |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| hszxbz | ut_bz | 0:须执行1:不须执行 |
| jzybz | ut_bz | 急诊药标志 |
| zxczyh_hs2 | ut_czyh | - |
| jzbz | ut_bz | 急诊标志 0普通 1急诊 |
| xkyzdybz | ut_bz | 新开医嘱对应标志 |
| blzbz | ut_bz | - |
| blzbz | ut_bz | 补临时医嘱标志 |
| blyzxh | ut_xh12 | 病历医嘱序号 |
| sqdid | int | 申请单id |
| 🔗 yypdm | ut_xmdm | 原药品代码 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1麻醉,2精神,3剧毒) |
| dmjszd | ut_zddm | 毒麻\精神诊断（YY_ZDDMK.id） |
| dmjszjlx | ut_bz | 毒麻\精神证件类型（YY_ZJLXK.id） |
| dmjszjh | ut_sfzh | 毒麻\精神证件号 |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| 🔗 kjsssdm | ut_xh12 | 抗菌素对应手术代码 |
| kjslx | ut_bz | 抗菌素类型（0普通1预防性2治疗性） |
| jajbz | ut_bz | 加急标志(0普通1加急) |
| pxxh | int | 排序序号 |
| yzlb2 | ut_bz | 医嘱类别2(0普通，1术中医嘱) |
| yshdbz | ut_bz | 医生核对标志 |
| 🔗 ssxmdm | varchar(1000) | 膳食项目代码 |
| xzyzdybz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |
| hdbz | ut_bz | - |
| 📅 hdrq | ut_rq16 | - |
| hdczyh | ut_czyh | - |
| xkyzzxbz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| lcljyzxh | ut_xh12 | 临床路径医嘱序号 |
| dychdsj | ut_rq16 | 第一次核对时间 |
| dychdys | ut_mc64 | 第一次核对操作员 |
| dechdsj | ut_rq16 | 第二次核对时间 |
| dechdys | ut_mc64 | 第二次核对操作员 |
| zlbz | ut_bz | 自理标志 |
| szbz | ut_bz | 受阻标志 |
| szyy | varchar(200) | 受阻原因 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |
| 🔗 ssyzysdm | ut_czyh | 手术一助医生代码 |
| 🔗 ssezysdm | ut_czyh | 手术二助医生代码 |
| 🔗 ssszysdm | ut_czyh | 手术三助医生代码 |
| 📅 ssaprq | ut_rq16 | 手术安排日期 |
| cydyzd | ut_memo | - |
| ssyzzt | ut_bz | 0:未开始审批（可以修改删除，不能进行医嘱审核），1：开始审批（还没有审批通过，不能修改删除，不能进行医嘱审核），2：审批通过（不能修改删除，可以进行医嘱审核），3：审批拒绝(可以修改删除医嘱，不能修改删除手术通知单，不能进行医嘱审核) |

### 索引

`idx_syxh`(syxh), `idx_yexh`(yexh), `idx_fzxh`(fzxh), `idx_tzxh`(tzxh), `idx_sqdxh`(sqdxh)

---

## BQ_NLSYZK

**用途**: (病区)年临时医嘱


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| hzxm | ut_name | 患者姓名(存患者或婴儿姓名) |
| fzxh | ut_xh12 | 分组标志 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczyh | ut_czyh | 审核操作员 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| zxczyh | ut_czyh | 执行操作员 |
| dcczyh | ut_czyh | 取消操作员 |
| xzczyh | ut_czyh | 修正操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 🔗 pcdm | ut_dm2 | 频次 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品(项目)代码 |
| ypmc | ut_mc64 | 药品(项目)名称 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，1药库单位，2门诊单位，3住院单位，4进货单位) |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| zxdw | ut_unit | 最小单位 |
| ztnr | VARCHAR(100) | 嘱托 |
| yznr | ut_mc64 | 医嘱内容 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| yzlb | ut_bz | 医嘱类别(0:药品，1治疗，2手术，3膳食，4输血，5护理，6检查， |
| cgyzbz | ut_bz | 常规医嘱(0普通，1常规医嘱) |
| yjqrbz | ut_bz | 医技确认标志(0普通，1医技确认) |
| 🔗 mzdm | ut_xmdm | 麻醉代码(手术医嘱时) |
| tzxh | ut_xh12 | 停止序号 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| yzzt | ut_bz | 医嘱状态(-1实习医生 -2术中医嘱  -3出院带药，0待审，1审核，2执行，3取消(DC)，4停止) |
| zbybz | ut_bz | 自备药标志(0普通，1自备，2PRN) |
| zdydj | ut_money | 自定义单价 |
| 🔗 dcysdm | ut_czyh | 取消医生代码 |
| dybz | ut_bz | 打印标志(0未打印，1已打印，2不打印) |
| djfl | ut_dm4 | BQ_YZDJFLK.id医嘱单据分类代码 |
| zxczyh_hs | ut_rq16 | 执行操作员(给病人执行医嘱的护士,由护士自己填) |
| zxrq_hs | ut_rq16 | 执行时间(护士给病人执行医嘱的时间,,由护士自己填) |
| mzxdfh | ut_xh12 | 麻醉协定方序号 |
| jjbz | ut_bz | 禁忌标志 |
| ybshbz | ut_bz | 医保审核标志0不用审核1审核通过2审核不能过 |
| ybspbh | ut_mc32 | 医保审批编号 |
| sqzd | ut_zddm | 术前诊断 |
| sstyz | ut_bz | 手术停医嘱标志(0否1停长期医嘱） |
| memo | ut_memo | 备注 |
| qrys | ut_name | 忌配确认医生 |
| 🔗 sxysdm | ut_czyh | 实习医生代码 |
| sqdxh | ut_xh12 | 医技申请单序号 |
| sybph | ut_xh12 | 输液编批号 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| sqdxh | ut_xh12 | 医技申请单序号 |
| memo2 | ut_memo | 医嘱校验字段 |
| djdybz | ut_bz | 打印标志 0:未打印 1：已打印 |
| 📅 djdyrq | ut_rq8 | 打印日期 |
| yzlbdy | ut_bz | 医嘱类别对应 |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| hszxbz | ut_bz | 0:须执行1:不须执行 |
| jzybz | ut_bz | 急诊药标志 |
| zxczyh_hs2 | ut_czyh | - |
| jzbz | ut_bz | 急诊标志 0普通 1急诊 |
| xkyzdybz | ut_bz | 新开医嘱对应标志 |
| blzbz | ut_bz | - |
| blyzxh | ut_xh12 | 病历医嘱序号 |
| sqdid | int | 申请单id |
| 🔗 yypdm | ut_xmdm | 原药品代码 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1麻醉,2精神,3剧毒) |
| dmjszd | ut_zddm | 毒麻\精神诊断（YY_ZDDMK.id） |
| dmjszjlx | ut_bz | 毒麻\精神证件类型（YY_ZJLXK.id） |
| dmjszjh | ut_sfzh | 毒麻\精神证件号 |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| 🔗 kjsssdm | ut_xh12 | 抗菌素对应手术代码 |
| kjslx | ut_bz | 抗菌素类型（0普通1预防性2治疗性） |
| jajbz | ut_bz | 加急标志(0普通1加急) |
| pxxh | int | 排序序号 |
| yzlb2 | ut_bz | 医嘱类别2(0普通，1术中医嘱) |
| yshdbz | ut_bz | 医生核对标志 |
| 🔗 ssxmdm | varchar(1000) | 膳食项目代码 |
| xzyzdybz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |
| hdbz | ut_bz | - |
| 📅 hdrq | ut_rq16 | - |
| hdczyh | ut_czyh | - |
| xkyzzxbz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| lcljyzxh | ut_xh12 | 临床路径医嘱序号 |
| dychdsj | ut_rq16 | 第一次核对时间 |
| dychdys | ut_mc64 | 第一次核对操作员 |
| dechdsj | ut_rq16 | 第二次核对时间 |
| dechdys | ut_mc64 | 第二次核对操作员 |
| zlbz | ut_bz | 自理标志 |
| szbz | ut_bz | 受阻标志 |
| szyy | varchar(200) | 受阻原因 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |
| 🔗 ssyzysdm | ut_czyh | 手术一助医生代码 |
| 🔗 ssezysdm | ut_czyh | 手术二助医生代码 |
| 🔗 ssszysdm | ut_czyh | 手术三助医生代码 |
| 📅 ssaprq | ut_rq16 | 手术安排日期 |
| cydyzd | ut_memo | - |
| ssyzzt | ut_bz | 0:未开始审批（可以修改删除，不能进行医嘱审核），1：开始审批（还没有审批通过，不能修改删除，不能进行医嘱审核），2：审批通过（不能修改删除，可以进行医嘱审核），3：审批拒绝(可以修改删除医嘱，不能修改删除手术通知单，不能进行医嘱审核) |

### 索引

`idx_syxh`(syxh), `idx_yexh`(yexh), `idx_fzxh`(fzxh)

---

## BQ_LSYZCLK

**用途**: (病区)临时医嘱材料


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| xmsl | ut_sl10 | 数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_fzxh`(fzxh)

---

## BQ_NLSYZCLK

**用途**: (病区)年临时医嘱材料


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| xmsl | ut_sl10 | 数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_fzxh`(fzxh)

---

## BQ_LSYZDYJLK

**用途**: (病区)临时医嘱打印日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| pageno | int | 页号 |
| rowno | int | 行号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 📅 ksrq | ut_rq8 | 开始日期 |
| kssj | ut_rq16 | 开始时间 |
| yznr | varchar(1000) | 医嘱内容 |
| ypyf | ut_mc16 | 用法、频次 |
| zcczym | ut_name | 转抄者 |
| zxsj | ut_rq8 | 执行时间 |
| zxczym | ut_name | 执行者 |
| ysxm | ut_name | 医生姓名 |
| shczym | ut_name | 审核者 |
| yzzt | ut_bz | 医嘱状态 |
| dybz | ut_bz | 打印标志(0未打印，1已打印) |
| ⚠️ jlzt | ut_bz | 记录状态(0单条医嘱，1组开始，2组中间，3组结束) |
| zhbz | ut_bz | 折行标志(0单行，1折行首行，2折行其它) |
| memo | ut_memo | 备注 |
| dysj | ut_rq16 | 打印时间 |
| bdybz | ut_bz | 补打印标志1正常2打停止信息 |
| 📅 zxrq | ut_rq8 | - |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |

---

## BQ_NLSYZDYJLK

**用途**: (病区)年临时医嘱打印日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| pageno | int | 页号 |
| rowno | int | 行号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| kssj | ut_rq8 | 开始时间 |
| yznr | varchar(1000) | 医嘱内容 |
| ypyf | ut_mc16 | 用法、频次 |
| zcczym | ut_name | 转抄者 |
| zxsj | ut_rq8 | 执行时间 |
| zxczym | ut_name | 执行者 |
| ysxm | ut_name | 医生姓名 |
| shczym | ut_name | 审核者 |
| yzzt | ut_bz | 医嘱状态 |
| dybz | ut_bz | 打印标志(0未打印，1已打印) |
| ⚠️ jlzt | ut_bz | 记录状态(0单条医嘱，1组开始，2组中间，3组结束) |
| zhbz | ut_bz | 折行标志(0单行，1折行首行，2折行其它) |
| memo | ut_memo | 备注 |
| dysj | ut_rq16 | 打印时间 |
| bdybz | ut_bz | 补打印标志1正常2打停止信息 |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |

---

## BQ_CQYZK

**用途**: (病区)长期医嘱


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| hzxm | ut_name | 患者姓名(存患者或婴儿姓名) |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 tzysdm | ut_czyh | 停止医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczyh | ut_czyh | 审核操作员 |
| tzczyh | ut_czyh | 停止操作员 |
| dcczyh | ut_czyh | 取消操作员 |
| xzczyh | ut_czyh | 修正操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| dqzxsj | ut_rq16 | 当前执行时间 |
| 📅 yzxrq | ut_rq8 | 预执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| 🔗 pcdm | ut_dm2 | 频次 |
| zxcs | int | 执行次数 |
| zxzq | int | 执行周期 |
| zxzqdw | ut_bz | 执行周期时间单位(-1:不规则周期，0：天,1：小时,2：分钟) |
| 🔗 zdm | char(7) | 周代码 |
| zxsj | ut_mc64 | 执行时间 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品(项目)代码 |
| ypmc | ut_mc64 | 药品(项目)名称 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，1药库单位，2门诊单位，3住院单位，4进货单位) |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| zxdw | ut_unit | 最小单位 |
| ztnr | VARCHAR(100) | 嘱托 |
| yznr | ut_mc64 | 医嘱内容 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| yzlb | ut_bz | 医嘱类别(0药品，1治疗，3膳食，4输血，5护理，6检查，7检验，8输液，14术后医嘱，15产后医嘱) |
| yzzt | ut_bz | 医嘱状态(-1实习医生 -2术中医嘱  -3出院带药，0待审，1审核，2执行，3取消(DC)，4停止) |
| cgyzbz | ut_bz | 常规医嘱(0普通，1常规医嘱) |
| yjqrbz | ut_bz | 医技确认标志(0普通，1医技确认) |
| zbybz | ut_bz | 自备药标志(0普通，1自备药，2PRN) |
| zdydj | ut_money | 自定义单价 |
| 🔗 dcysdm | ut_czyh | 取消医生代码 |
| yztzyy | ut_bz | 医嘱停止原因(0：正常停,1：手术停,2：转科停,3：转icu、产房停,4产后停) |
| ssyzxh | ut_xh12 | 手后医嘱序号或产后医嘱序号 |
| ljlybz | ut_bz | 累计领药标志(0：普通，1：当日累计，2：逐日累计) |
| dybz | ut_bz | 打印标志(0未打印，1已打印，2不打印) |
| djfl | ut_dm4 | BQ_YZDJFLK.id医嘱单据分类代码 |
| mzxdfh | ut_xh12 | 麻醉协定方序号 |
| jjbz | ut_bz | 禁忌标志 |
| ybshbz | ut_bz | 医保审核标志0不用审核1审核通过2审核不能过 |
| ybspbh | ut_mc32 | 医保审批编号 |
| memo | ut_memo | 备注 |
| lzbz | ut_bz | 临嘱标志 |
| qrys | ut_name | 忌配确认医生 |
| 🔗 sxysdm | ut_czyh | 实习医生代码 |
| sybph | ut_xh12 | 输液编批号 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| memo2 | ut_memo | 医嘱校验字段 |
| djdybz | ut_bz | 打印标志 0:未打印 1：已打印 |
| 📅 djdyrq | ut_rq8 | 打印日期 |
| yzlbdy | ut_bz | 医嘱类别对应 |
| sczxczyh | ut_czyh | 首次执行操作员 |
| sczxsj | ut_rq16 | 首次执行时间 |
| jzybz | ut_bz | 急诊药标志 |
| xkyzdybz | ut_bz | 新开医嘱对应标志 |
| blyzxh | ut_xh12 | 病历医嘱序号 |
| sqdid | int | 申请单id |
| 🔗 yypdm | ut_xmdm | 原药品代码 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1麻醉,2精神,3剧毒) |
| dmjszd | ut_zddm | 毒麻\精神诊断（YY_ZDDMK.id） |
| dmjszjlx | ut_bz | 毒麻\精神证件类型（YY_ZJLXK.id） |
| dmjszjh | ut_sfzh | 毒麻\精神证件号 |
| jajbz | ut_bz | 加急标志(0普通1加急) |
| pxxh | int | 排序序号 |
| yshdbz | ut_bz | 医生核对标志 |
| 🔗 ssxmdm | varchar(1000) | 膳食项目代码 |
| xzyzdybz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |
| hdbz | ut_bz | - |
| 📅 hdrq | ut_rq16 | - |
| hdczyh | ut_czyh | - |
| xkyzzxbz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| lcljyzxh | ut_xh12 | 临床路径医嘱序号 |
| dychdsj | ut_rq16 | 第一次核对时间 |
| dychdys | ut_mc64 | 第一次核对操作员 |
| dechdsj | ut_rq16 | 第二次核对时间 |
| dechdys | ut_mc64 | 第二次核对操作员 |
| zlbz | ut_bz | 自理标志 |
| szbz | ut_bz | 受阻标志 |
| szyy | varchar(200) | 受阻原因 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |

### 索引

`idx_syxh`(syxh), `idx_yexh`(yexh), `idx_fzxh`(fzxh)

---

## BQ_NCQYZK

**用途**: (病区)年长期医嘱


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| hzxm | ut_name | 患者姓名(存患者或婴儿姓名) |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 tzysdm | ut_czyh | 停止医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| shczyh | ut_czyh | 审核操作员 |
| tzczyh | ut_czyh | 停止操作员 |
| dcczyh | ut_czyh | 取消操作员 |
| xzczyh | ut_czyh | 修正操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| dqzxsj | ut_rq16 | 当前执行时间 |
| 📅 yzxrq | ut_rq8 | 预执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| 🔗 pcdm | ut_dm2 | 频次 |
| zxcs | int | 执行次数 |
| zxzq | int | 执行周期 |
| zxzqdw | ut_bz | 执行周期时间单位(-1:不规则周期，0：天,1：小时,2：分钟) |
| 🔗 zdm | char(7) | 周代码 |
| zxsj | ut_mc64 | 执行时间 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| 🔗 ypdm | ut_xmdm | 药品(项目)代码 |
| ypmc | ut_mc64 | 药品(项目)名称 |
| ypjl | ut_sl14_3 | 剂量 |
| jldw | ut_unit | 剂量单位 |
| dwlb | ut_bz | 单位标志(0剂量单位，1药库单位，2门诊单位，3住院单位，4进货单位) |
| ypsl | ut_sl10 | 药品数量 |
| ypgg | ut_mc32 | 药品规格 |
| zxdw | ut_unit | 最小单位 |
| ztnr | VARCHAR(100) | 嘱托 |
| yznr | ut_mc64 | 医嘱内容 |
| ypyf | ut_dm2 | 药品用法 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| yzlb | ut_bz | 医嘱类别(0药品，1治疗，3膳食，4输血，5护理，6检查，7检验，8输液，13术后医嘱，14产后医嘱) |
| yzzt | ut_bz | 医嘱状态(-1实习医生 -2术中医嘱  -3出院带药，0待审，1审核，2执行，3取消(DC)，4停止) |
| cgyzbz | ut_bz | 常规医嘱(0普通，1常规医嘱) |
| yjqrbz | ut_bz | 医技确认标志(0普通，1医技确认) |
| zbybz | ut_bz | 自备药标志(0普通，1自备药，2PRN) |
| zdydj | ut_money | 自定义单价 |
| 🔗 dcysdm | ut_czyh | 取消医生代码 |
| yztzyy | ut_bz | 医嘱停止原因(0：正常停,1：手术停,2：转科停,3：转icu、产房停,4产后停) |
| ssyzxh | ut_xh12 | 手后医嘱序号或产后医嘱序号 |
| ljlybz | ut_bz | 累计领药标志(0：普通，1：当日累计，2：逐日累计) |
| dybz | ut_bz | 打印标志(0未打印，1已打印，2不打印) |
| djfl | ut_dm4 | BQ_YZDJFLK.id医嘱单据分类代码 |
| mzxdfh | ut_xh12 | 麻醉协定方序号 |
| jjbz | ut_bz | 禁忌标志 |
| ybshbz | ut_bz | 医保审核标志0不用审核1审核通过2审核不能过 |
| ybspbh | ut_mc32 | 医保审批编号 |
| memo | ut_memo | 备注 |
| lzbz | ut_bz | 临嘱标志 |
| qrys | ut_name | 忌配确认医生 |
| 🔗 sxysdm | ut_czyh | 实习医生代码 |
| sybph | ut_xh12 | 输液编批号 |
| clbz | ut_bz | 超量标志0：正常1：超量 |
| memo2 | ut_memo | 医嘱校验字段 |
| djdybz | ut_bz | 打印标志 0:未打印 1：已打印 |
| 📅 djdyrq | ut_rq8 | 打印日期 |
| yzlbdy | ut_bz | 医嘱类别对应 |
| sczxczyh | ut_czyh | 首次执行操作员 |
| sczxsj | ut_rq16 | 首次执行时间 |
| jzybz | ut_bz | 急诊药标志 |
| xkyzdybz | ut_bz | 新开医嘱对应标志 |
| blyzxh | ut_xh12 | 病历医嘱序号 |
| sqdid | int | 申请单id |
| 🔗 yypdm | ut_xmdm | 原药品代码 |
| dmjsbz | ut_bz | 毒麻\精神标志(0普通1麻醉,2精神,3剧毒) |
| dmjszd | ut_zddm | 毒麻\精神诊断（YY_ZDDMK.id） |
| dmjszjlx | ut_bz | 毒麻\精神证件类型（YY_ZJLXK.id） |
| dmjszjh | ut_sfzh | 毒麻\精神证件号 |
| jajbz | ut_bz | 加急标志(0普通1加急) |
| pxxh | int | 排序序号 |
| yshdbz | ut_bz | 医生核对标志 |
| 🔗 ssxmdm | varchar(1000) | 膳食项目代码 |
| xzyzdybz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |
| hdbz | ut_bz | - |
| 📅 hdrq | ut_rq16 | - |
| hdczyh | ut_czyh | - |
| xkyzzxbz | ut_bz | 新增医嘱打印标志 0未打印，1已打印 |
| lcljyzxh | ut_xh12 | 临床路径医嘱序号 |
| dychdsj | ut_rq16 | 第一次核对时间 |
| dychdys | ut_mc64 | 第一次核对操作员 |
| dechdsj | ut_rq16 | 第二次核对时间 |
| dechdys | ut_mc64 | 第二次核对操作员 |
| zlbz | ut_bz | 自理标志 |
| szbz | ut_bz | 受阻标志 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |
| yzlrbz | ut_bz | 医嘱录入标志 1:医生录入，0:护士录入 |

### 索引

`idx_syxh`(syxh), `idx_yexh`(yexh), `idx_fzxh`(fzxh)

---

## BQ_CQYZCLK

**用途**: (病区)长期医嘱材料


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| xmsl | ut_sl10 | 数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_fzxh`(fzxh)

---

## BQ_NCQYZCLK

**用途**: (病区)年长期医嘱材料


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| xmsl | ut_sl10 | 数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_fzxh`(fzxh)

---

## BQ_CQYZDYJLK

**用途**: (病区)长期医嘱打印日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| pageno | int | 页号 |
| rowno | int | 行号 |
| zlxh | int | 整理序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| kssj | ut_rq8 | 开始时间 |
| yznr | ut_mc64 | 医嘱内容 |
| ypyf | ut_mc16 | 用法、频次 |
| zcczym | ut_name | 转抄者 |
| 📅 zxrq | ut_rq8 | 停止日期 |
| zxsj | ut_rq8 | 停止时间 |
| zxczym | ut_name | 停止者 |
| ysxm | ut_name | 医生姓名 |
| shczym | ut_name | 审核者 |
| yzzt | ut_bz | 医嘱状态 |
| dybz | ut_bz | 打印标志(0未打印，1打印开始医嘱，2打印停止医嘱，3打印完成) |
| ⚠️ jlzt | ut_bz | 记录状态(0单条医嘱，1组开始，2组中间，3组结束) |
| zhbz | ut_bz | 折行标志(0单行，1折行首行，2折行其它) |
| zlbz | ut_bz | 整理标志(0当前，1历史) |
| memo | ut_memo | 备注 |
| tzysm | ut_name | 停止医生 |
| dysj | ut_rq16 | 打印时间 |
| bdybz | ut_bz | 补打印标志1正常2打停止信息 |
| 📅 shrq | ut_rq16 | - |
| 📅 tzzxrq | ut_rq16 | - |
| tzzxhs | ut_rq16 | - |
| tzzxhsxm | ut_rq16 | - |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |

---

## BQ_NCQYZDYJLK

**用途**: (病区)年长期医嘱打印日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲医嘱；>=1：婴儿医嘱，ZY_BABYSYK.xh) |
| pageno | int | 页号 |
| rowno | int | 行号 |
| zlxh | int | 整理序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| kssj | ut_rq8 | 开始时间 |
| yznr | ut_mc64 | 医嘱内容 |
| ypyf | ut_mc16 | 用法、频次 |
| zcczym | ut_name | 转抄者 |
| 📅 zxrq | ut_rq8 | 停止日期 |
| zxsj | ut_rq8 | 停止时间 |
| zxczym | ut_name | 停止者 |
| ysxm | ut_name | 医生姓名 |
| shczym | ut_name | 审核者 |
| yzzt | ut_bz | 医嘱状态 |
| dybz | ut_bz | 打印标志(0未打印，1打印开始医嘱，2打印停止医嘱，3打印完成) |
| ⚠️ jlzt | ut_bz | 记录状态(0单条医嘱，1组开始，2组中间，3组结束) |
| zhbz | ut_bz | 折行标志(0单行，1折行首行，2折行其它) |
| zlbz | ut_bz | 整理标志(0当前，1历史) |
| memo | ut_memo | 备注 |
| tzysm | ut_name | 停止医生 |
| dysj | ut_rq16 | 打印时间 |
| bdybz | ut_bz | 补打印标志1正常2打停止信息 |
| 📅 shrq | ut_rq16 | - |
| 📅 tzzxrq | ut_rq16 | - |
| tzzxhs | ut_rq16 | - |
| tzzxhsxm | ut_rq16 | - |
| sxbz | ut_bz | 手写标志 0非手写，1手写 |

---

## BQ_YJQQK

**用途**: (病区)医技请求


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| djfl | ut_dm4 | 单据分类 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 yjksdm | ut_ksdm | 医技科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 qqksdm | ut_ksdm | 请求科室代码 |
| qqksmc | ut_mc32 | 请求科室名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 bgysdm | ut_czyh | 报告医生代码 |
| 🔗 jcysdm | ut_czyh | 检查医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| 🔗 idm | ut_xh9 | 药idm |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmsl | ut_sl10 | 数量 |
| xmgg | ut_mc32 | 规格 |
| xmdw | ut_unit | 单位 |
| xmdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| qrczyh | ut_czyh | 确认操作员 |
| qqlx | ut_bz | 请求类型(0临时医嘱，1长期医嘱，3婴儿费用，4小处方，5手术记帐请求,6 医技增加) |
| yexh | ut_syxh | 婴儿序号 |
| cfxh | ut_xh12 | 小处方序号或手术记帐序号 |
| qqlb | ut_bz | 请求分类(0:药品,3膳食，4输血，6检查，7检验，0其它) |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认，2拒绝，3病区取消，4作废) |
| memo | ut_memo | 备注 |
| ypyf | ut_mc16 | 药品用法 |
| zysx | varchar(2000) | 注意事项 |
| address | varchar(200) | 地点 |
| 📅 aprq | varchar(64) | 安排时间 |
| yjqrbz | ut_bz | 确认标志0未确认，1已确认，2绑定，3安排 |
| sqdxh | ut_xh12 | 申请单序号 |
| jjyy | ut_mc64 | 拒绝原因 |
| ispreqf | ut_bz | 是否已经确费 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| lcxmmc | ut_mc64 | - |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| bglx | varchar(20) | 报告类型 |
| bgdh | varchar(32) | 报告类型 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| fyczyh | ut_czyh | 发药操作员号 |
| hfczy | ut_czyh | 恢复操作员 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| kjmc | ut_mc64 | 控件名称 |
| sqdid | int | 申请单id |
| hspr | ut_bz | 频次代码 |
| tfczy | ut_czyh | 退费操作员号 |
| kybz | ut_bz | 科研标志（普通科研类申请单） |

### 索引

`idx_syxh`(syxh), `idx_qqrq`(qqrq), `idx_lyxh`(lyxh), `idx_bgdh`(bgdh,bglx), `idx_bqdm`(bqdm,qqlx,jlzt)

---

## BQ_NYJQQK

**用途**: (病区)年医技请求


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| djfl | ut_dm4 | 单据分类 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 yjksdm | ut_ksdm | 医技科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 qqksdm | ut_ksdm | 请求科室代码 |
| qqksmc | ut_mc32 | 请求科室名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 bgysdm | ut_czyh | 报告医生代码 |
| 🔗 jcysdm | ut_czyh | 检查医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| 🔗 idm | ut_xh9 | 药idm |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmsl | ut_sl10 | 数量 |
| xmgg | ut_mc32 | 规格 |
| xmdw | ut_unit | 单位 |
| xmdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| qrczyh | ut_czyh | 确认操作员 |
| qqlx | ut_bz | 请求类型(0临时医嘱，1长期医嘱，3婴儿费用，4小处方，5手术记帐请求,6 医技增加) |
| yexh | ut_syxh | 婴儿序号 |
| cfxh | ut_xh12 | 小处方序号或手术记帐序号 |
| qqlb | ut_bz | 请求分类(0:药品,3膳食，4输血，6检查，7检验，0其它) |
| ⚠️ jlzt | ut_bz | 记录状态(0录入，1确认，2拒绝，3病区取消，4作废) |
| memo | ut_memo | 备注 |
| ypyf | ut_mc16 | 药品用法 |
| zysx | varchar(2000) | 注意事项 |
| address | varchar(200) | 地点 |
| 📅 aprq | varchar(64) | 安排时间 |
| yjqrbz | ut_bz | 确认标志0未确认，1已确认，2绑定，3安排 |
| sqdxh | ut_xh12 | 申请单序号 |
| jjyy | ut_mc64 | 拒绝原因 |
| ispreqf | ut_bz | 是否已经确费 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| lcxmmc | ut_mc64 | - |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| bglx | varchar(20) | 报告类型 |
| bgdh | varchar(32) | 报告类型 |
| bgzt | ut_bz | 报告状态 |
| txzt | ut_bz | 图像状态 |
| fyczyh | ut_czyh | 发药操作员号 |
| hfczy | ut_czyh | 恢复操作员 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| kjmc | ut_mc64 | 控件名称 |
| sqdid | int | 申请单id |
| tfczy | ut_czyh | 退费操作员号 |
| kybz | ut_bz | 科研标志（普通科研类申请单） |

### 索引

`idx_syxh`(syxh), `idx_qqrq`(qqrq)

---

## BQ_BRZKQQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| lrczyh | ut_czyh | 录入操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| qrczyh | ut_czyh | 确认操作员号 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| 🔗 bqdm | ut_ksdm | 原来病区 |
| 🔑 ksdm | ut_ksdm | 原来科室 |
| bqdm1 | ut_ksdm | 转出病区 |
| ksdm1 | ut_ksdm | 转出科室 |
| qqlx | ut_bz | 请求类型0:转科，1：转icu，2：转产房，3:急观转住院 |
| ⚠️ jlzt | ut_bz | 记录状态0：录入，1：确认，2：撤销 |
| 🔗 cwdm | ut_cwdm | 原来床位代码 |
| yezcbz | ut_bz | 婴儿转床标志 (0 一起转 1 不一起转) |
| memo | ut_memo | - |
| memo2 | ut_memo | 备注2 |
| yylxzid | ut_dm4 | - |
| yexh | ut_syxh | 婴儿序号 |

### 索引

`idx_syxh`(syxh), `idx_jlzt`(jlzt)

---

## BQ_BRCWXXK

**用途**: (住院)病人床位信息


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| czyh | ut_czyh | 操作员号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 🔗 zyysdm | ut_czyh | 住院医生代码 |
| 🔗 zzysdm | ut_czyh | 主治医生代码 |
| 🔗 zrysdm | ut_czyh | 主任医生代码 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| 🔗 zcbqdm | ut_ksdm | 转出病区代码 |
| 🔗 zcksdm | ut_ksdm | 转出科室代码 |
| 🔗 zccwdm | ut_cwdm | 转出床位代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0当前床位，1转床记录，2转区记录，3出区记录) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_ksrq`(ksrq), `idx_jsrq`(jsrq)

---

## BQ_BRGMJLK

**用途**: (病区)病人过敏记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 🔗 gg_idm | ut_xh9 | 规格idm(读取皮试标志) |
| 🔗 lc_idm | ut_xh9 | 临床idm |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 xmdm | ut_xmdm | 皮试项目代码 |
| xmmc | ut_mc32 | 皮试项目名称 |
| czyh | ut_czyh | 测试操作员 |
| 📅 csrq | ut_rq16 | 测试日期 |
| 📅 ksrq | ut_rq16 | 阴性有效开始时间 |
| 📅 jsrq | ut_rq16 | 阴性有效结束日期 |
| gmlx | ut_bz | 过敏类型(0：阴性,1阳性) |
| ⚠️ jlzt | ut_bz | 记录状态(0当前记录，1历史记录) |
| memo | ut_memo | 备注 |
| yexh | ut_syxh | 婴儿序号 |
| shczyh | ut_czyh | 增加审核操作员号 |
| zfczyh | ut_czyh | 作废操作员号 |
| zfsj | ut_rq16 | 作废操作时间 |
| yzlb | ut_bz | 医嘱类别（0:临时，1:长期） |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YZZXSBJLK

**用途**: (病区)医嘱执行失败记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| lyxh | ut_xh12 | 领药序号 |
| yzlb | ut_bz | 医嘱类别(0临时医嘱，1长期医嘱) |
| 🔑 syxh | ut_xh9 | 首页序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| yznr | ut_mc64 | 医嘱内容 |
| ypsl | ut_sl10 | 药品数量 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| cwlx | ut_bz | 错误类型(0欠费，1药品过敏，2其它) |
| cwyy | ut_mc32 | 错误原因 |
| jjjy | ut_mc32 | 解决建议 |
| memo | ut_memo | 备注 |
| 📅 qqrq | ut_rq8 | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_NYZZXSBJLK

**用途**: (病区)年医嘱执行失败记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| lyxh | ut_xh12 | 领药序号 |
| yzlb | ut_bz | 医嘱类别(0临时医嘱，1长期医嘱) |
| 🔑 syxh | ut_xh9 | 首页序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| yznr | ut_mc64 | 医嘱内容 |
| ypsl | ut_sl10 | 药品数量(累计) |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| cwlx | ut_bz | 错误类型(0欠费，1药品过敏，2其它) |
| cwyy | ut_mc32 | 错误原因 |
| jjjy | ut_mc32 | 解决建议 |
| memo | ut_memo | 备注 |
| 📅 qqrq | ut_rq8 | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_LJLYMX

**用途**: (病区)累计领药明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| ypsl | ut_sl10 | 药品数量 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0当前记录，1累计领药已结束记录) |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 lyrq | ut_rq16 | 领药时间 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_NLJLYMX

**用途**: (病区)年累计领药明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| ypsl | ut_sl10 | 药品数量 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0当前记录，1累计领药已结束记录) |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 lyrq | ut_rq16 | 领药时间 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_ZDTYJLK

**用途**: (病区)自动退药记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| qqxh | ut_xh12 | 请求序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| tysl | ut_sl10 | 退药数量 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| 📅 tyrq | ut_rq16 | 退药日期 |
| czyh | ut_czyh | 操作员 |
| ⚠️ jlzt | ut_bz | 记录状态(0未退，1已退) |
| memo | ut_memo | 备注 |
| tyyy | varchar(100) | 自动退药原因 |

### 索引

`idx_syxh`(syxh)

---

## BQ_NZDTYJLK

**用途**: (病区)年自动退药记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| qqxh | ut_xh12 | 请求序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| tysl | ut_sl10 | 退药数量 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| 📅 tyrq | ut_rq16 | 退药日期 |
| czyh | ut_czyh | 操作员 |
| ⚠️ jlzt | ut_bz | 记录状态(0未退，1已退) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_BQTYD

**用途**: (病区)病区退药单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ny | ut_ny | 年月 |
| djh | ut_sjh | 单据号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 yfrq | ut_rq16 | 药房日期 |
| yfczyh | ut_czyh | 药房操作员 |
| ypje_pf | ut_je14 | 药品金额_批发 |
| ypje_ls | ut_je14 | 药品金额_零售 |
| jzbz | ut_bz | 记账标志(0未记账，1记账，2台帐记账) |
| ⚠️ jlzt | ut_bz | 纪录状态(0录入，1确认，2作废) |
| memo | ut_memo | 备注 |

### 索引

`idx_djh`(djh), `idx_yfrq`(yfrq)

---

## BQ_BQTYMX

**用途**: (病区)病区退药明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tyxh | ut_xh12 | 退药序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| ypmc | ut_mc64 | 药品名称 |
| tysl | ut_sl10 | 退药数量 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypfj | ut_money | 批发价 |
| ylsj | ut_money | 零售价 |
| memo | ut_memo | 备注 |
| jxce | ut_je14 | 进销差额 |

### 索引

`idx_tyxh`(tyxh)

---

## SS_SFMBK

**用途**: (手术)收费模板本表取消由zy_czyzk代替


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| mbmc | ut_mc32 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 ssksdm | ut_mc32 | 手术室代码 |
| mblb | ut_bz | 模板类别(0麻醉协定方，1麻醉费用清单，2手术费用清单) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| syfw | ut_bz | 使用范围(0全院，1本科室) |
| memo | ut_memo | 备注 |
| pxbz | ut_bz | - |

---

## SS_SFMBMX

**用途**: (手术)收费模板明细本表取消由czyzk代替


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| mbxh | ut_xh9 | 模班序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypgg | ut_mc32 | 药品规格 |
| zydw | ut_unit | 住院单位 |
| ypdj | ut_money | 单价 |
| zyxs | ut_dwxs | 住院系数 |
| ykxs | ut_dwxs | 药库系数 |
| memo | ut_memo | 备注 |
| zxks | ut_ksdm | 执行科室 |
| 🔗 lcxmdm | ut_xmdm | 增加临床项目代码 |

### 索引

`idx_mbxh`(mbxh)

---

## SS_SSDJDMK

**用途**: (手术)手术等级代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_mc16 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| zwqx | ut_mc64 | 职务权限 |
| ssjs | ut_bz | 手术级数 |

---

## SS_SSFJK

**用途**: (手术)手术房间


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| roomno | ut_ksdm | 房间号 |
| roomname | ut_mc32 | 房间名称 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| ssksmc | ut_mc32 | 手术室名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## SS_QKDJK

**用途**: (手术)切口等级


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## SS_SSMZK

**用途**: (手术)手术麻醉


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 手术代码 |
| name | ut_mc64 | 手术名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| id2 | ut_xmdm | 代码2 |
| 🔗 djdm | ut_dm2 | 等级代码 |
| djmc | ut_mc16 | 等级名称 |
| lb | ut_bz | 类别(0：手术,1：麻醉) |
| memo | ut_memo | 备注 |
| sszc | ut_dm2 | 手术职称  1=住院1，2=住院2，3=住院3，4=住院4，5=住院5，6=主治1，7=主治2，8=主治3，9=主治4，10=主治5，11=副主任，12=主任 |
| cm3id | varchar(20) | cm3代码id |
| bwid | ut_dm2 | 手术部位id SS_SSBWK.id |
| qkid | ut_dm2 | 手术切口id SS_QKDJK.id |
| flid | ut_dm2 | 手术分类id SS_SSFLK.id |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## SS_SSDJK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号(医嘱分组序号) |
| 🔑 patid | ut_syxh | 病人标识 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔗 bqdm | ut_ksdm | 病区 |
| 🔑 ksdm | ut_ksdm | 科室 |
| 🔗 cwdm | ut_cwdm | 床号 |
| 🔗 ysdm | ut_czyh | 主刀医生 |
| 📅 djrq | ut_rq16 | 登记日期 |
| djczyh | ut_czyh | 登记操作员 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| 📅 aprq | ut_rq16 | 安排日期 |
| apczyh | ut_czyh | 安排操作员 |
| kssj | ut_rq16 | 手术开始时间 |
| jssj | ut_rq16 | 手术结束时间 |
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssmc | ut_mc32 | 手术名称 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| mzmc | ut_mc32 | 麻醉名称 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| roomno | ut_dm4 | 手术间 |
| sstc | int | 手术台次 |
| bqsm | ut_mc64 | 病情说明 |
| glbz | ut_bz | 隔离标志(0正常，1隔离，2放射) |
| qkdj | ut_dm2 | 切口愈合等级 |
| ⚠️ jlzt | ut_bz | 记录状态(0未安排，1已安排，2已完成，3病区取消，4手术室取消) |
| slbz | ut_bz | 顺利标志(0顺利，1不顺利) |
| sslb | ut_bz | 手术类别0：住院  1：门诊 |
| memo | ut_memo | 备注 |
| 📅 tzrq | ut_rq16 | 手术通知日期 |
| tzczyh | ut_czyh | 手术通知操作员 |
| tw | ut_mc32 | 体位 |
| tsqx | ut_mc32 | 特殊器械 |
| tsgr | ut_mc32 | 特殊感染 |
| jzssbz | ut_bz | 急诊手术标志 0普通手术1急诊手术 |
| sqzd | ut_zddm | 术前诊断 |
| isqj | ut_bz | 是否抢救 |
| 🔗 xssdm | ut_xmdm | 小手术代码 |
| xssmc | ut_mc64 | 小手术名称 |
| jbbz | ut_bz | 加班标志，0正常手术，1加班手术 |
| haabz | ut_bz | HAA阴阳性标志(HAA指肝炎相关抗原) |
| mzkssj | ut_rq16 | - |
| mzjssj | ut_rq16 | - |
| bx | ut_mc64 | SS_SSDJK 手术备血 |
| sszt | ut_bz | 手术状态(0未开始1手术中2手术结束3手术取消) |
| ssdj | ut_dm2 | 手术等级代码 |
| qrbz | ut_bz | 确认标志，0-未确认，1-确认 |
| 📅 qrrq | ut_rq16 | 确认日期 |
| 🔗 ysksdm | ut_ksdm | 主刀医生所在科室 |
| jssssj | ut_rq16 | 增加进手术室时间 |
| cssssj | ut_rq16 | 增加出手术室时间 |
| qxssyy | varchar(100) | 取消手术原因 |
| 🔗 yssdm | ut_xmdm | 首次手术代码 |
| yssmc | ut_mc32 | 首次手术名称 |

### 索引

`idx_syxh`(syxh), `idx_blh`(blh), `idx_py`(py), `idx_wb`(wb), `idx_djrq`(djrq), `idx_jssj`(jssj)

---

## SS_SSJZD

**用途**: (手术)手术记帐单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ssxh | ut_xh12 | 手术序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号(医嘱分组序号) |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | patid |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 药品数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室代码 |
| fylb | ut_bz | 费用类别(0：麻醉协定方,1：麻醉费用清单,2：手术费用清单,3:手术费) |
| xmlb | ut_bz | 项目类别(0药品，1治疗，4输血，6检查，7检验) |
| qqbz | ut_bz | 请求标志(0：不请求，1：请求) |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1作废) |
| jzbz | ut_bz | 记账标志(0录入，1记账，2台帐记账) |
| tysl | ut_sl10 | 退药数量 |
| memo | ut_memo | 备注 |
| kl | numeric(5 | 扣率 |
| kszbybz | ut_bz | 科室自备药 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 lcxmdm | ut_xmdm | 增加临床项目代码 |
| 🔑 ksdm | ut_ksdm | 病人所在科室代码 |
| sbid | ut_xh9 | 设备id |

### 索引

`idx_ssxh`(ssxh), `idx_syxh`(syxh)

---

## SS_NSSJZD

**用途**: (手术)年手术记帐单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ssxh | ut_xh12 | 手术序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号(医嘱分组序号) |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | patid |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 药品数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室代码 |
| fylb | ut_bz | 费用类别(0：麻醉协定方,1：麻醉费用清单,2：手术费用清单,3:手术费) |
| xmlb | ut_bz | 项目类别(0药品，1治疗，4输血，6检查，7检验) |
| qqbz | ut_bz | 请求标志(0：不请求，1：请求) |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1作废) |
| jzbz | ut_bz | 记账标志(0录入，1记账，2台帐记账) |
| tysl | ut_sl10 | 退药数量 |
| memo | ut_memo | 备注 |
| kl | numeric(5 | 扣率 |
| kszbybz | ut_bz | 科室自备药 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 lcxmdm | ut_xmdm | 增加临床项目代码 |
| 🔑 ksdm | ut_ksdm | 病人所在科室代码 |
| sbid | ut_xh9 | 设备id |
| 🔗 kfysdm | ut_czyh | 开方医生代码 |

### 索引

`idx_ssxh`(ssxh), `idx_syxh`(syxh)

---

## SS_BRTFD

**用途**: (手术)病人退费单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| ssxh | ut_xh12 | 手术序号 |
| hzxm | ut_name | 患者姓名 |
| czyh | ut_czyh | 操作员号 |
| 📅 tfrq | ut_rq16 | 退费日期 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| jzbz | ut_bz | 记账标志0录入，1记账，2台帐记账 |
| memo | ut_memo | 备注 |

---

## SS_NBRTFD

**用途**: (手术)年病人退费单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| ssxh | ut_xh12 | 手术序号 |
| hzxm | ut_name | 患者姓名 |
| czyh | ut_czyh | 操作员号 |
| 📅 tfrq | ut_rq16 | 退费日期 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| jzbz | ut_bz | 记账标志0录入，1记账，2台帐记账 |
| memo | ut_memo | 备注 |

---

## SS_BRTFMX

**用途**: (手术)病人退费明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tfxh | ut_xh12 | 退费序号 |
| mxxh | ut_xh12 | 明细序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 住院单位 |
| dwxs | int | 住院系数 |
| ykxs | int | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| tysl | ut_sl10 | 退药数量 |
| zje | ut_money | 总金额 |
| 🔗 zxksdm | ut_ksdm | 执行科室代码 |
| memo | ut_memo | 备注 |

---

## SS_NBRTFMX

**用途**: (手术)年病人退费明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| tfxh | ut_xh12 | 退费序号 |
| mxxh | ut_xh12 | 明细序号 |
| 🔗 czdm | ut_dm2 | 操作代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 住院单位 |
| dwxs | int | 住院系数 |
| ykxs | int | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypfj | ut_money | 批发价 |
| tysl | ut_sl10 | 退药数量 |
| zje | ut_money | 总金额 |
| 🔗 zxksdm | ut_ksdm | 执行科室代码 |
| memo | ut_memo | 备注 |

---

## SS_SSRYK

**用途**: (手术)手术人员


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ssxh | ut_xh12 | 手术序号 |
| rylb | ut_bz | 人员类别(	0：指导医生,1主刀医生,2：手术一助3:手术二助,4：手术三助 |
| 🔗 rydm | ut_czyh | 人员代码 |
| ryxm | ut_name | 人员姓名 |
| memo | ut_memo | 备注 |
| isjb | ut_bz | 1：手术接班人员，0：手术参与人员 |

---

## SS_SSZDK

**用途**: (手术)手术诊断


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ssxh | ut_xh12 | 手术序号 |
| zdlb | ut_bz | 诊断类别(0：术前诊断,1：术后诊断,2：病理诊断) |
| zdlx | ut_bz | 诊断类型(0：主诊,1：第一辅诊,2：第二辅诊,3：第三辅诊,4：第四辅诊) |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| memo | ut_memo | 备注 |
| zdmc | ut_mc256 | 诊断名称 |

---

## SS_SSDMK

**用途**: 手术科室代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| name | ut_mc32 | 科室名称 |
| memo | ut_memo | - |

---

## SS_MZDMK

**用途**: 麻醉科室代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| name | ut_mc32 | 科室名称 |
| memo | ut_memo | - |

---

## SS_SSMZDYK

**用途**: 手术麻醉对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ssksdm | ut_ksdm | 手术科室代码 |
| 🔗 mzksdm | ut_ksdm | 麻醉病区代码 |

---

## ZY_KJQSZ

**用途**: (住院会计期设置)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ny | ut_ny | 统计期 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| czyh | ut_czyh | 操作员号 |
| jzbz | ut_bz | 结帐标志 0:未结帐 1：结帐 |
| memo | ut_memo | 备注 |

---

## ZY_YBHSPZ

**用途**: 住院医保核算凭证(胜利油田医院)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sjh | ut_sjh | 凭证号 |
| 📅 hsrq | ut_rq16 | 核算日期 |
| cardno | ut_cardno | 手册编号 |
| blh | ut_blh | 住院号 |
| 🔑 syxh | ut_syxh | 病人标识 |
| 🔑 jsxh | ut_xh12 | 结算序号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_sex | 性别 |
| birth | ut_rq8 | 生日 |
| brlx | ut_dm2 | 用工类别(病人类型) |
| zycs | int | 住院次数 |
| ybljje | ut_je10 | 以往费用金额 |
| tcljje | ut_je10 | 以往统筹段 |
| hzlb | ut_dm2 | 局内外(患者类别) |
| zfyje | ut_je10 | 非医保费 |
| yjje | ut_je10 | 住院押金 |
| ylypje | ut_je10 | 乙类药品 |
| tsjcje | ut_je10 | 特殊检查 |
| qgclje | ut_je10 | 器官材料 |
| deje | ut_je10 | 起付段 |
| tcje_1 | ut_je10 | 统筹段1~2万 |
| tczfje_1 | ut_je10 | 统筹段1~2万中自付部分 |
| tcje_2 | ut_je10 | 统筹段2~4万 |
| tczfje_2 | ut_je10 | 统筹段2~4万中自付部分 |
| tcje_3 | ut_je10 | 统筹段4万以上 |
| tczfje_3 | ut_je10 | 统筹段4万以上自付部分 |
| ybje | ut_je10 | 医保金额合计 |
| zfje | ut_je10 | 自付金额合计 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| ⚠️ jlzt | ut_bz | 状态(0正常,1被红冲,2红冲,3作废) |
| czyh | ut_czyh | 操作员号 |
| czyh1 | ut_czyh | 住院处主任 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh), `idx_sjh`(sjh), `idx_hzxm`(hzxm), `idx_blh`(blh), `idx_hsrq`(hsrq)

---

## BQ_CQJZK

**用途**: (病区)长期记帐库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| tzczyh | ut_czyh | 停止操作员 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmgg | ut_mc32 | 项目规格 |
| xmdw | ut_unit | 项目单位 |
| xmdj | ut_money | 项目单价 |
| xmsl | ut_sl10 | 数量 |
| zxksid | ut_ksdm | 执行科室id |
| zxksmc | ut_mc32 | 执行科室名称 |
| ⚠️ jlzt | ut_bz | 记录状态0有效，1停止 |
| memo | ut_memo | 备注 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| pcmc | ut_mc32 | 频次名称 |
| zxsj | ut_rq16 | - |
| 🔗 zdm | ut_zddm | - |
| zxcs | int | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_NCQJZK

**用途**: (病区)长期记帐库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 zxrq | ut_rq8 | 当前执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| tzczyh | ut_czyh | 停止操作员 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmgg | ut_mc32 | 项目规格 |
| xmdw | ut_unit | 项目单位 |
| xmdj | ut_money | 项目单价 |
| xmsl | ut_sl10 | 数量 |
| zxksid | ut_ksdm | 执行科室id |
| zxksmc | ut_mc32 | 执行科室名称 |
| ⚠️ jlzt | ut_bz | 记录状态0有效，1停止 |
| memo | ut_memo | 备注 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| pcmc | ut_mc32 | 频次名称 |
| zxsj | ut_rq16 | - |
| 🔗 zdm | ut_zddm | - |
| zxcs | int | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_PBLXK

**用途**: 排班类型库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| cblb | ut_bz | 出班类别(0：日班,1：中班,2：晚班,3：二线班....) |
| cbmc | ut_mc32 | 出班名称 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| rylb | ut_bz | 人员类别(0：医生,1：护士) |
| memo | ut_memo | 备注 |

---

## ZY_YBPZXGLS

**用途**: 医保凭证修改历史


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 oldybdm | ut_ybdm | 原医保代码 |
| 🔗 newybdm | ut_ybdm | 新医保代码 |
| czyh | ut_czyh | 修改操作员 |
| 📅 xgrq | ut_rq16 | 修改日期 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YZDYSZ

**用途**: 医嘱打印设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| xmmc | varchar | 名称 |
| x | ut_sl10 | 横坐标 |
| y | ut_sl10 | 纵坐标 |
| sfdy | ut_bz | 是否打印0打印，1不打印 |
| lb | ut_bz | 类别0标题，1长期，2临时 |
| note | varchar | 备注 |

---

## BQ_YZDYSZ_EX

**用途**: 医嘱打印设置_扩展


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| xmmc | varchar | 名称 |
| config | ut_sl10 | 设置值 |
| note | varchar | 备注 |

---

## ZY_FYDJDYK

**用途**: 住院发药单据对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 发药窗口代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| yfmc | ut_mc32 | 药房名称 |
| sql | varchar(255) | sql内容(对应的单据号) |
| xsqt | ut_bz | 是否显示其它单据(0否1是) |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_HLJLD

**用途**: 护理记录单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 记录时间 |
| bcmc | ut_mc32 | 护理名称 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| memo | ut_memo | 备注 |
| notes | text | 护理录内容 |
| czyh | ut_czyh | - |
| xgczyh | ut_czyh | 修改操作员 |
| czym | ut_name | 操作员名 |
| xgczym | ut_name | 修改操作员名 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YETZJLK

**用途**: （病区）婴儿体诊记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yesyxh | ut_syxh | 婴儿首页序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 📅 clrq | ut_rq8 | 测量日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| mr | ut_mc16 | 母乳 |
| nr | ut_mc16 | 牛乳 |
| hd | ut_mc16 | 黄疸 |
| fb | ut_mc16 | 粪便 |
| jd | ut_mc16 | 脐带 |
| tz | ut_mc16 | 体重 |
| 📅 kjmjzrq | ut_rq16 | 卡介苗接种日期 |
| ryts | int | 入院天数 |
| csts | ut_mc16 | 出生天数 |
| my_hl | ut_mc16 | 沐浴护理 |
| my_sz | ut_mc16 | 沐浴水藻 |
| qd_cx | ut_mc16 | 脐带出血 |
| qd_fy | ut_mc16 | 脐带发炎 |
| qd_tl | ut_mc16 | 脐带脱落 |
| y_hz | ut_mc16 | 眼红中 |
| y_fm | ut_mc16 | 眼分泌 |
| kq_hz | ut_mc16 | 口腔红中 |
| kq_bd | ut_mc16 | 口腔白点 |
| bs | ut_mc16 | 鼻塞 |
| pf_hd | ut_mc16 | 皮肤黄疸 |
| pf_np | ut_mc16 | 皮肤脓泡 |
| pf_ht | ut_mc16 | 皮肤红臀 |
| t_lz | ut_mc16 | 头颅肿 |
| t_xz | ut_mc16 | 头血肿 |
| db_cs | ut_mc16 | 大便次数 |
| db_ys | ut_mc16 | 大便颜色 |
| db_xz | ut_mc16 | 大便性质 |
| xb | ut_mc16 | 小便 |
| nxwd | ut_mc16 | 暖箱温度 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(yesyxh)

---

## BQ_YETZMXK

**用途**: （病区）婴儿体诊明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| tzxh | ut_xh12 | 体诊序号 |
| 📅 clrq | ut_rq8 | 测量日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| clsj | ut_rq16 | 测量时间 |
| tw | numeric(5 | 体温数量 |
| tz | ut_mc16 | 血压数量 |
| memo | ut_memo | 备用数量 |

---

## BQ_BRCYXJ

**用途**: 病人出院小结


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 病人首页 |
| ks | ut_ksdm | 科室id |
| ksmc | ut_mc16 | 科室名称 |
| bq | ut_ksdm | 病区id |
| bqmc | ut_mc16 | 病区名称 |
| cwh | ut_cwdm | 床位代码 |
| mzh | ut_blh | 门诊号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_sex | 性别 |
| age | int | 年龄 |
| 📅 indate | ut_rq16 | 入院日期 |
| 📅 outdate | ut_rq16 | 出院日期 |
| cyzd | text | 出院诊断 |
| ryzd | text | 入院主要体症 |
| ryzd2 | text | 入院主要体症 2 |
| ryzd3 | text | 入院主要体症 3 |
| zyzd | text | 住院期间主要检查 |
| zyzd2 | text | 住院期间主要检查2 |
| zyzd3 | text | 住院期间主要检查3 |
| zyzd4 | text | 住院期间主要检查4 |
| zytszd | text | 住院期间特殊检查 |
| zytszd2 | text | 住院期间特殊检查2 |
| zytszd3 | text | 住院期间特殊检查3 |
| zytszd4 | text | 住院期间特殊检查4 |
| zytszd5 | text | 住院期间特殊检查5 |
| zybc | text | 住院期间病程与诊疗结果 |
| zybc2 | text | 住院期间病程与诊疗结果2 |
| zybc3 | text | 住院期间病程与诊疗结果3 |
| cyqk | text | 出院时情况 |
| cyqk2 | text | 出院时情况2 |
| cyjy | text | 出院后用药及建议 |
| cyjy2 | text | 出院后用药及建议2 |
| zdjgzy | varchar(4) | 治疗结果 |
| zdjghz | varchar(4) | 治疗结果2 |
| zdjgwy | varchar(4) | 治疗结果3 |
| zdjgsw | varchar(4) | 治疗结果4 |
| zdjgwz | varchar(4) | 治疗结果5 |
| zdjgzcy | varchar(4) | 治疗结果6 |
| zdjgzdcy | varchar(4) | 治疗结果7 |
| zdjgzyre | varchar(40) | 治疗结果内容 |
| zdjghzre | varchar(40) | 治疗结果内容2 |
| zdjgwyre | varchar(40) | 治疗结果内容3 |
| zdjgswre | varchar(40) | 治疗结果内容4 |
| zdjgjjwzre | varchar(40) | 治疗结果内容5 |
| zdjgzcyre | varchar(40) | 治疗结果内容6 |
| zdcyre | varchar(40) | 治疗结果内容7 |
| zrys | ut_czyh | 主任医师id |
| zrysxm | varchar(20) | 主任医师姓名 |
| zzys | ut_czyh | 主治医师id |
| zzysxm | varchar(20) | 主治医师姓名 |
| zyys | ut_czyh | 住院医师id |
| zyysxm | varchar(20) | 住院医师姓名 |
| 📅 bgrq | ut_rq16 | 报告日期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| czy | ut_czyh | 操作员 |
| ryzd4 | text | 入院主要体症 4 |
| zyzd5 | text | 住院期间主要检查 5 |
| zyzd6 | text | 住院期间主要检查 6 |
| zytszd6 | text | 住院期间特殊检查6 |
| zytszd7 | text | 住院期间特殊检查7 |
| zytszd8 | text | 住院期间特殊检查8 |
| zybc4 | text | 住院期间病程与诊疗结果4 |
| zybc5 | text | 住院期间病程与诊疗结果5 |
| cyqk3 | text | 出院时情况3 |
| cyjy3 | text | 院后用药及建议3 |
| ryzyzd | text | 入院诊断 |

### 索引

`bq_brcyxj_syxh`(syxh), `bq_brcyxj_czrq`(czrq), `bq_brcyxj_bgrq`(bgrq)

---

## BQ_BRCYXJLOG

**用途**: 病人出院小结历史记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| ks | ut_ksdm | 科室id |
| ksmc | ut_mc16 | 科室名称 |
| bq | ut_ksdm | 病区id |
| bqmc | ut_mc16 | 病区名称 |
| cwh | ut_cwdm | 床位代码 |
| mzh | ut_blh | 门诊号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_sex | 性别 |
| age | int | 年龄 |
| 📅 indate | ut_rq16 | 入院日期 |
| 📅 outdate | ut_rq16 | 出院日期 |
| cyzd | text | 出院诊断 |
| ryzd | text | 入院主要体症 |
| ryzd2 | text | 入院主要体症 2 |
| ryzd3 | text | 入院主要体症 3 |
| zyzd | text | 住院期间主要检查 |
| zyzd2 | text | 住院期间主要检查2 |
| zyzd3 | text | 住院期间主要检查3 |
| zyzd4 | text | 住院期间主要检查4 |
| zytszd | text | 住院期间特殊检查 |
| zytszd2 | text | 住院期间特殊检查2 |
| zytszd3 | text | 住院期间特殊检查3 |
| zytszd4 | text | 住院期间特殊检查4 |
| zytszd5 | text | 住院期间特殊检查5 |
| zybc | text | 住院期间病程与诊疗结果 |
| zybc2 | text | 住院期间病程与诊疗结果2 |
| zybc3 | text | 住院期间病程与诊疗结果3 |
| cyqk | text | 出院时情况 |
| cyqk2 | text | 出院时情况2 |
| cyjy | text | 出院后用药及建议 |
| cyjy2 | text | 出院后用药及建议2 |
| zdjgzy | varchar(4) | 治疗结果 |
| zdjghz | varchar(4) | 治疗结果2 |
| zdjgwy | varchar(4) | 治疗结果3 |
| zdjgsw | varchar(4) | 治疗结果4 |
| zdjgwz | varchar(4) | 治疗结果5 |
| zdjgzcy | varchar(4) | 治疗结果6 |
| zdjgzdcy | varchar(4) | 治疗结果7 |
| zdjgzyre | varchar(40) | 治疗结果内容 |
| zdjghzre | varchar(40) | 治疗结果内容2 |
| zdjgwyre | varchar(40) | 治疗结果内容3 |
| zdjgswre | varchar(40) | 治疗结果内容4 |
| zdjgjjwzre | varchar(40) | 治疗结果内容5 |
| zdjgzcyre | varchar(40) | 治疗结果内容6 |
| zdcyre | varchar(40) | 治疗结果内容7 |
| zrys | ut_czyh | 主任医师id |
| zrysxm | varchar(20) | 主任医师姓名 |
| zzys | ut_czyh | 主治医师id |
| zzysxm | varchar(20) | 主治医师姓名 |
| zyys | ut_czyh | 住院医师id |
| zyysxm | varchar(20) | 住院医师姓名 |
| 📅 bgrq | ut_rq16 | 报告日期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| czy | ut_czyh | 操作员 |
| ryzd4 | text | 入院主要体症 4 |
| zyzd5 | text | 住院期间主要检查 5 |
| zyzd6 | text | 住院期间主要检查 6 |
| zytszd6 | text | 住院期间特殊检查6 |
| zytszd7 | text | 住院期间特殊检查7 |
| zytszd8 | text | 住院期间特殊检查8 |
| zybc4 | text | 住院期间病程与诊疗结果4 |
| zybc5 | text | 住院期间病程与诊疗结果5 |
| cyqk3 | text | 出院时情况3 |
| cyjy3 | text | 院后用药及建议3 |
| ryzyzd | text | 入院诊断 |
| mzzd | text | 门诊诊断 |
| hbz | text | 合并症 |
| hbz2 | text | 合并症2 |

### 索引

`bq_brcyxjlog_syxh`(syxh), `bq_brcyxjlog_czrq`(czrq), `bq_brcyxjlog_bgrq`(bgrq)

---

## ZY_BRSKLX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 编码 |
| name | ut_mc32 | 受控名称 |
| py | ut_py | - |
| wb | ut_py | - |
| memo | ut_memo | - |

### 索引

`idx_brsklx_py`(py), `idx_brsklx_wb`(wb)

---

## BQ_YZZXDJFLK

**用途**: (病区)医嘱执行单据分类


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 单据编号 |
| name | ut_mc32 | 单据名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ypdl | varchar(255) | 大项目代码 "01","02","03" ... ... |
| ypjx | varchar(512) | 药品剂型  "01","02","03" ... ... |
| ypyf | varchar(512) | 药品用法  "01","02","03" ... ... |
| tsyp | varchar(255) | 特殊药品 |
| yzlb | ut_bz | 医嘱类别(0：全部,1：临时,2：长期) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| yjqrbz | ut_bz | 医技确认标志(0不确认，1确认) |
| sybz | ut_bz | 输液标志(0：普通，1：输液) |
| memo | ut_memo | 备注 |
| hzlybz | ut_bz | 汇总领药信息标志 |
| isqfkz | ut_bz | 欠费控制标志(0不控制1控制) |

---

## SS_MZSSDJK

**用途**: 门诊手术单据库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| cardno | ut_cardno | 卡号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔑 ksdm | ut_ksdm | 科室 |
| 🔗 ysdm | ut_czyh | 主刀医生 |
| 📅 djrq | ut_rq16 | 登记日期 |
| djczyh | ut_czyh | 登记操作员 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| 📅 aprq | ut_rq16 | 安排日期 |
| apczyh | ut_czyh | 安排操作员 |
| kssj | ut_rq16 | 手术开始时间 |
| jssj | ut_rq16 | 手术结束时间 |
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssmc | ut_mc32 | 手术名称 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| mzmc | ut_mc32 | 麻醉名称 |
| 🔗 zddm | ut_xmdm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| roomno | ut_dm4 | 手术间 |
| sstc | int | 手术台次 |
| bqsm | ut_mc64 | 病情说明 |
| glbz | ut_bz | 隔离标志(0正常，1隔离，2放射) |
| qkdj | ut_dm2 | 切口愈合等级 |
| ⚠️ jlzt | ut_bz | 记录状态(0安排，2已完成 4手术室取消) |
| slbz | ut_bz | 顺利标志(0顺利，1不顺利) |
| sslb | ut_bz | 手术类别0：住院  1：门诊 |
| memo | ut_memo | 备注 |
| 📅 tzrq | ut_rq16 | 手术通知日期 |
| tzczyh | ut_czyh | 手术通知操作员 |
| tw | ut_mc32 | 体位 |
| tsqx | ut_mc32 | 特殊器械 |
| tsgr | ut_mc32 | 特殊感染 |
| jzssbz | ut_bz | 急诊手术标志 0普通手术1急诊手术 |
| 🔗 ssdjdm | ut_dm2 | 手术等级代码 |
| sfsx | ut_dm2 | 是否输血 0输血 1不输血 |
| sqzd | ut_zddm | 术前诊断 |
| isqj | ut_bz | 是否抢救 |
| 🔗 xssdm | ut_xmdm | 小手术代码 |
| xssmc | ut_mc64 | 小手术名称 |
| jbbz | ut_bz | 加班标志，0正常手术，1加班手术 |
| cgry | ut_mc64 | 参观人员 |
| mzkssj | ut_rq16 | 麻醉开始时间 |
| mzjssj | ut_rq16 | 麻醉结束时间 |
| haabz | ut_bz | HAA阴阳性标志(HAA指肝炎相关抗原) |
| shzt | ut_bz | 审核状态 |
| 📅 shrq | ut_rq16 | 审核时间 |
| shczyh | ut_czyh | 审核操作员 |
| shjjly | ut_memo | 审核结果 |
| bx | ut_mc64 | SS_MZSSDJK 手术备血 |
| sszt | ut_bz | 手术状态(0未开始1手术中2手术结束3手术取消) |
| ssdj | ut_dm2 | 手术等级代码 |
| cfxh | ut_xh12 | 处方序号 |
| yyxh | ut_xh12 | 预约序号SS_MZSSYYDJK.xh |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## SS_MZSSJZD

**用途**: 门诊手术记帐库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ssxh | ut_xh12 | 手术序号 |
| 🔑 patid | ut_syxh | patid |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczyh | ut_czyh | 录入操作员 |
| 📅 jzrq | ut_rq16 | 记账日期 |
| jzczyh | ut_czyh | 记账操作员 |
| 🔗 ssksdm | ut_ksdm | 手术室代码 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔗 gg_idm | ut_xh9 | 规格idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypgg | ut_mc32 | 药品规格 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 药品系数 |
| ykxs | ut_dwxs | 药库系数 |
| ylsj | ut_money | 零售价 |
| ypsl | ut_sl10 | 药品数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室代码 |
| fylb | ut_bz | 费用类别(0：麻醉协定方,1：麻醉费用清单,2：手术费用清单,3:手术费) |
| xmlb | ut_bz | 项目类别(0药品，1治疗，4输血，6检查，7检验) |
| qqbz | ut_bz | 请求标志(0：不请求，1：请求) |
| ⚠️ jlzt | ut_bz | 记录状态(0正常，1作废) |
| jzbz | ut_bz | 记账标志(0录入，1记账，2台帐记账) |
| tysl | ut_sl10 | 退药数量 |
| memo | ut_memo | 备注 |
| yylsj | ut_money | 原单价 |
| hjmxxh | ut_xh12 | 划价明细序号 |
| create | clustered | - |
| create | index | - |

---

## SS_MZSSRYK

**用途**: (手术)手术人员


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ssxh | ut_xh12 | 手术序号 |
| rylb | ut_bz | 人员类别(	0：指导医生,1主刀医生,2：手术一助3:手术二助,4：手术三助 |
| 🔗 rydm | ut_czyh | 人员代码 |
| ryxm | ut_name | 人员姓名 |
| memo | ut_memo | 备注 |
| isjb | ut_bz | 是否接班 |

---

## ZY_DJKZSZK

**用途**: (住院)单据扩展设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| szlx | ut_bz | 设置类型（0：特殊病区，1：住院药房休息设置，2：单据对应发药药房设置） |
| 🔑 ksdm | ut_ksdm | 科室代码（szlx为0、2时，保存病区代码，为1时保存住院药房代码） |
| djbh | ut_dm4 | 单据编号（szlx为2时保存单据编号） |
| kssj | ut_rq8 | 开始时间（szlx为2时有效，和结束时间一起表示发药的时间段） |
| jssj | ut_rq8 | 结束时间 |
| thfs | ut_bz | 替换方式（0：不当班时使用接班药房，1：指定药房） |
| yfsz | varchar(255) | 药房设置（szlx为1时保存药房的休息设置，星期代码，用","隔开,用1～7分别表示星期日～星期六； |
| jbyf | varchar(255) | 接班药房（如果药房没有对应的接班药房，则在串中也保存一个空的代码，以便与药房设置一一对应） |
| memo | ut_memo | - |

---

## SS_SSTWQKK

**用途**: (手术)手术体位情况库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| name | ut_mc32 | 体位名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## SS_SSLB

**用途**: (手术)手术体位情况库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_mc16 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_BRDBK

**用途**: 病人担保表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| dbje | ut_money | 担保金额 |
| 🔗 dbrdm | ut_czyh | 担保人 |
| 📅 dbrq | ut_rq16 | 担保日期 |
| 📅 czrq | ut_rq16 | 操作日期 |
| czyh | ut_czyh | 操作员 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1作废 |
| zfczyh | ut_czyh | 作废操作员 |
| dbrxm | ut_mc16 | 担保人姓名 |
| dblx | ut_bz | 担保类型 0 院内（dbrxm保存的是YY_ZGBMK的姓名）  1院外 （dbrxm保存的是手写的姓名，dbrdm则为00） |
| memo | ut_memo | 备注 |
| mz_tfbz | ut_bz | 门诊是否能退别人的收费项目标志(0 不能 1可以) |
| create | index | - |

---

## BQ_SYCFXXK

**用途**: (病区)输液药品领用单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sylyxh | ut_xh12 | - |
| lyxh | ut_xh12 | 领药序号  bq_hzlyd.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| zts | int | 发药总贴数 |
| clts | int | 已处理贴数 |
| ⚠️ jlzt | ut_bz | 记录状态(0未发1已发) |
| dybz | ut_bz | 打印标志 |
| fyczy | ut_czyh | 发药操作员 |
| cxts | int | 撤消贴数 |
| cxczy | ut_czyh | 撤消者 |
| cxsj | ut_rq16 | 撤消日期 |
| jsbz | ut_bz | 是否接受(-1已发送-2被拒绝1已退药0正常) |
| qqlx | ut_bz | 请求类型(0临时医嘱，1长期医嘱) |
| yexh | ut_syxh | 婴儿序号 |
| memo | ut_memo | 备注 |
| sclybz | ut_bz | 首次领药标志 |
| jjbz | ut_bz | 禁忌标志 |
| sqczy | ut_czyh | 申请人员 |
| qrys | ut_name | 忌配确认医生 |
| tzsm | ut_memo | 停止医嘱说明(记录停医嘱时间) |
| sybph | ut_xh12 | 输液编批号 |
| ispreqf | ut_bz | 是否已经确费 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| tyyy | ut_mc32 | 退药原因 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| yzsqh | ut_xh12 | “医嘱申请号”根据病人与医嘱组号来排流水（即根据syxh,fzxh来排） |
| jajbz | ut_bz | 加急标志(0普通1加急) |
| pxxh | int | 排序序号 |
| 📅 yyrq | ut_rq8 | 用药日期 |

### 索引

`idx_syxh`(syxh), `idx_lyxh`(lyxh), `idx_zxrq`(sqrq), `idx_fyrq`(fyrq)

---

## BQ_SYCFMXK

**用途**: 输液处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sylyxh | ut_xh12 | BQ_SYCFXXK.xh |
| lyxh | ut_xh12 | 领药序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 申请日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| 🔗 idm | ut_xh9 | idm |
| 🔗 gg_idm | ut_xh9 | gg_idm |
| 🔗 lc_idm | ut_xh9 | lc_idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 数量 |
| ypgg | ut_mc32 | 规格 |
| ypdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| pcmc | ut_mc32 | 频次 |
| ypyf | ut_mc32 | 用法 |
| mcsl | ut_sl10 | 每次数量 |
| mcjl | numeric(12 | 每次剂量 |
| jldw | ut_unit | 每次剂量单位 |
| jzsl | ut_sl10 | 记帐数量 |
| qqlx | ut_bz | 请求类型(0临时1长期) |
| djfl | ut_dm4 | 单据分类 |
| yexh | ut_syxh | 婴儿序号 |
| zbbz | ut_bz | 自备药标志 |
| ⚠️ jlzt | ut_bz | 记录状态(-1撤消-2拒绝0未发1已发2已作废) |
| jjbz | int | 禁忌标志 0正常1未查2不定3忌配 -1未进行过审查 |
| ybspbh | ut_mc32 | 医保审批号 |
| ybshbz | ut_bz | 医保审核标志 |
| memo | ut_memo | 备注 |
| zxsxh | int | 执行顺序号 |
| isqfkz | int | 是否欠费控制 |
| ispreqf | ut_bz | 是否已经确费 |
| 📅 hfrq | ut_rq16 | - |
| hfczy | ut_rq16 | - |
| fyczyh | ut_czyh | 发药操作员号 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| jjscr | ut_czyh | 禁忌审查人 |
| 🔑 yzxh | ut_xh12 | 存储医嘱库fzxh |
| kzbz | ut_bz | 控制标志 0正常 1药房无库存 |
| ztnr | varchar(100) | - |
| ztnr | VARCHAR(100) | 嘱托内容 |
| jjscr | ut_czyh | 禁忌审查人 |
| kzbz | ut_bz | 控制标志 0正常 1药房无库存 |
| yzpc | varchar(12) | 批次 |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| kjsssyz | ut_xh12 | 抗菌素对应手术医嘱序号 |
| kjslx | ut_bz | 抗菌素类型（0普通1预防性2治疗性） |
| tsnr | varchar(1000) | 提示内容 |
| create | clustered | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_NSYCFXXK

**用途**: 年输液处方信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sylyxh | ut_xh12 | 领用序号 |
| lyxh | ut_xh12 | 领药序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| zts | int | 发药总贴数 |
| clts | int | 已处理贴数 |
| ⚠️ jlzt | ut_bz | 记录状态(0未发1已发) |
| dybz | ut_bz | 打印标志 |
| fyczy | ut_czyh | 发药操作员 |
| cxts | int | 撤消贴数 |
| cxczy | ut_czyh | 撤消者 |
| cxsj | ut_rq16 | 撤消日期 |
| jsbz | ut_bz | 是否接受(-1已发送-2被拒绝1已退药0正常) |
| qqlx | ut_bz | 请求类型(0临时医嘱，1长期医嘱) |
| yexh | ut_syxh | 婴儿序号 |
| memo | ut_memo | 备注 |
| sclybz | ut_bz | 首次领药标志 |
| jjbz | ut_bz | 禁忌标志 |
| sqczy | ut_czyh | 申请人员 |
| qrys | ut_name | 忌配确认医生 |
| tzsm | ut_memo | 停止医嘱说明(记录停医嘱时间) |
| sybph | ut_xh12 | 输液编批号 |
| ispreqf | ut_bz | 是否已经确费 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| tyyy | ut_mc32 | 退药原因 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| yzsqh | ut_xh12 | 记录状态0有效1未审核对2审核通过3审核不通过 |
| jajbz | ut_bz | 加急标志(0普通1加急) |
| pxxh | int | 排序序号 |
| 📅 yyrq | ut_rq8 | 用药日期 |
| create | clustered | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_NSYCFMXK

**用途**: 年输液处方明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sylyxh | ut_xh12 | BQ_SYCFXXK.xh |
| lyxh | ut_xh12 | 领药序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 yfdm | ut_ksdm | 药房代码 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 qqrq | ut_rq16 | 申请日期 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| 🔗 idm | ut_xh9 | idm |
| 🔗 gg_idm | ut_xh9 | gg_idm |
| 🔗 lc_idm | ut_xh9 | lc_idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 数量 |
| ypgg | ut_mc32 | 规格 |
| ypdw | ut_unit | 单位 |
| dwxs | ut_dwxs | 单位系数 |
| ykxs | ut_dwxs | 药库系数 |
| ypdj | ut_money | 单价 |
| zxcs | int | 执行次数 |
| pcmc | ut_mc32 | 频次 |
| ypyf | ut_mc32 | 用法 |
| mcsl | ut_sl10 | 每次数量 |
| mcjl | numeric(12 | 每次剂量 |
| jldw | ut_unit | 每次剂量单位 |
| jzsl | ut_sl10 | 记帐数量 |
| qqlx | ut_bz | 请求类型(0临时1长期) |
| djfl | ut_dm4 | 单据分类 |
| yexh | ut_syxh | 婴儿序号 |
| zbbz | ut_bz | 自备药标志 |
| ⚠️ jlzt | ut_bz | 记录状态(-1撤消-2拒绝0未发1已发2已作废) |
| jjbz | int | 禁忌标志 |
| ybspbh | ut_mc32 | 医保审批号 |
| ybshbz | ut_bz | 医保审核标志 |
| memo | ut_memo | 备注 |
| zxsxh | int | 执行顺序号 |
| isqfkz | ut_bz | 是否欠费控制 |
| ispreqf | ut_bz | 是否已经确费 |
| 📅 hfrq | ut_rq16 | - |
| hfczy | ut_rq16 | - |
| fyczyh | ut_czyh | 发药操作员号 |
| 📅 fyrq | ut_rq16 | 发药日期 |
| 🔑 yzxh | ut_xh12 | 存储医嘱库fzxh |
| ztnr | varchar(100) | - |
| ztnr | VARCHAR(100) | 嘱托内容 |
| jjscr | ut_czyh | 禁忌审查人 |
| kzbz | ut_bz | 控制标志 0正常 1药房无库存 |
| yzpc | varchar(12) | 批次 |
| kjsbz | ut_bz | 抗菌素明细标志（0非抗菌素1抗菌素2默认溶媒3可选溶媒） |
| kjsssyz | ut_xh12 | 抗菌素对应手术医嘱序号 |
| kjslx | ut_bz | 抗菌素类型（0普通1预防性2治疗性） |
| tsnr | varchar(1000) | 提示内容 |
| create | clustered | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## ZY_BQJCJLK

**用途**: (住院)病区借床记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 cwdm | ut_cwdm | 病床代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| bqmc | ut_mc32 | 病区名称 |
| 🔗 jcbqdm | ut_ksdm | 借床病区代码 |
| fjh | ut_mc16 | 房间号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| 🔗 cwfdm | ut_xmdm | 床位费代码 |
| 🔗 gfcwfdm | ut_xmdm | 公费床位费代码 |
| 🔗 zyysdm | ut_czyh | 住院医师代码 |
| 🔗 zzysdm | ut_czyh | 主治医师代码 |
| 🔗 zrysdm | ut_czyh | 主任医师代码 |
| cwlx | ut_bz | 床位类型(0：男，1：女，2：混) |
| bzlx | ut_bz | 编制类型(0：在编，1：非编，2：加床) |
| zcbz | ut_bz | 占床标志(0空床，1占床，2包床) |
| txbz | ut_bz | 特需标志(0普通，1特需) |
| 🔑 syxh | ut_syxh | 首页序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| 📅 jcrq | ut_rq16 | 借床日期 |
| 📅 hcrq | ut_rq16 | 还床日期 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## ZY_FJDMK

**用途**: (住院)房间代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 bqdm | ut_ksdm | 病区代码 |
| fjh | ut_cwdm | 房间号 |
| fjmc | ut_mc16 | 房间名称 |

---

## BQ_SHHLJLD

**用途**: 术后护理记录单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jrrq | ut_rq16 | 记录日期 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | ut_mc16 | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | ut_mc16 | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | ut_mc16 | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | ut_mc16 | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | ut_mc16 | 排出物ml5 |
| xrlmc | ut_mc16 | 吸入物 |
| xrljl | ut_mc16 | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 |
| xrljl2 | ut_mc16 | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 |
| xrljl3 | ut_mc16 | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4 |
| xrljl4 | ut_mc16 | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | ut_mc16 | 吸入物ml5 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## SS_MZSMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| note | varchar(255) | 说明内容 |
| ⚠️ jlzt | ut_bz | 0:未选择，1：已选择 |
| create | clustered | - |

---

## SS_SSICDMK

**用途**: 手术ICD代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 内码（通常为ICD9,保存数据时用） |
| bzbm | ut_zddm | 手术编码（现在使用的编码，只在显示代码时用） |
| name | ut_mc64 | 手术名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| bzlb | ut_dm4 | 病种类别 |
| sslb | ut_bz | 手术类别（0：特大；1：中；2：小；3：大） |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_LSJZK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmdw | ut_unit | 项目单位 |
| xmsl | ut_sl10 | 数量 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1作废) |
| memo | ut_memo | 备注 |
| create | clustered | - |
| create | index | - |

---

## BQ_BRWZJLK

**用途**: (病区)病人危重记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 patid | ut_syxh | 病人标识 |
| hzxm | ut_name | 患者姓名 |
| 🔗 wzdm | ut_dm4 | 危重代码 |
| 📅 wzlrrq | ut_rq16 | 危重录入日期 |
| wzczy | ut_czyh | 登记危重操作员 |
| 📅 wzcxrq | ut_rq16 | 危重撤销日期 |
| cxczy | ut_czyh | 撤销危重操作员 |
| state | ut_zt | 状态 １输入了危重级别，０撤销危重级别 |

---

## BQ_FKRBK

**用途**: 分科日报表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| rbid | ut_xh12 | 日报代码 |
| 📅 rbrq | ut_rq16 | 日报日期 |
| ksmc | ut_mc32 | 科室名称 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| kfcs | ut_sl10 | 开放床数 |
| bzcs | ut_sl10 | 编制床数 |
| yyrs | ut_sl10 | 原有人数 |
| ryrs | ut_sl10 | 入院人数 |
| qzjzry | ut_sl10 | 其中急诊入院 |
| tqzr | ut_sl10 | 他区转入 |
| tkzr | ut_sl10 | 他科转入 |
| zwtq | ut_sl10 | 转往他区 |
| zwtk | ut_sl10 | 转往他科 |
| cyrs | ut_sl10 | 出院人数 |
| qzswrs | ut_sl10 | 其中死亡数 |
| essxssw | ut_sl10 | 二十四小时死亡 |
| yjhlrs | ut_sl10 | 一级护理人数 |
| ejhlrs | ut_sl10 | 二级护理人数 |
| wzbrs | ut_sl10 | 危重病人数 |
| prs | ut_sl10 | 陪人数 |
| qjrs | ut_sl10 | 抢救人数 |
| ljbcr | ut_sl10 | 累计病床日 |
| ths | ut_sl10 | 臀红数 |
| kcs | ut_sl10 | 空床数 |
| zkrs | ut_sl10 | 专看人数 |
| zkts | ut_sl10 | 专看天数 |
| rcyqs | ut_sl10 | 褥疮一期数 |
| rceqs | ut_sl10 | 褥疮二期数 |
| rcsqs | ut_sl10 | 褥疮三期数 |
| zyrs | ut_sl10 | 在院人数 |
| zyts | ut_sl10 | 住院天数 |

### 索引

`index_rbid`(rbid)

---

## BQ_EJYGYPJLK

**用途**: 二级药柜药品记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 ksdm | ut_ksdm | 科室代码(住院二级药柜时，可以为'') |
| 🔗 bqdm | ut_ksdm | 病区代码(门诊二级药柜时，可以为'') |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 gg_idm | ut_xh9 | 规格idm(实现二级药柜可以按规格区分的功能) |
| kcjssl | ut_sl10 | 库存基数(界面显示时根据二级药柜的类别来区分门诊，住院) |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| create | index | - |

---

## BQ_TYXXGJL

**用途**: (停药线报警线修改记录表)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| hzxm | ut_name | 姓名 |
| yje | ut_money | 原金额 |
| xje | ut_money | 现金额 |
| ⚠️ jlzt | ut_bz | 记录状态(0: 修改停药线,1:修改报警线) |
| czyh | ut_czyh | 操作员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| create | index | - |

---

## ZYB_YYBRFLK

**用途**: 预约病人分类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 预约病人分类名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_YZDJZDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zid | ut_dm2 | 编码 |
| name | ut_mc32 | 组名称 |
| cwjh | varchar(255) | 床位代码集合 |
| 🔗 bqdm | ut_ksdm | 病区 |
| memo | varchar(16) | memo |

---

## ZY_BRXXKLOG

**用途**: (住院)病人基本信息修改日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gxczy | ut_czyh | 修改操作员 |
| czym | ut_name | 修改操作员姓名 |
| 📅 gxrq | ut_rq16 | 更新日期 |
| 🔑 patid | ut_syxh | 病人标识 |
| blh | ut_blh | 病历号 |
| bah | ut_blh | 病案号 |
| hzxm | ut_name | 患者姓名 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 📅 djrq | ut_rq8 | 登记日期 |
| czyh | ut_czyh | 操作员号 |
| cardno | ut_cardno | 主要卡号 |
| cardtype | ut_dm2 | 卡类型 |
| sbkh | ut_cardno | 社保卡号 |
| qtkh | ut_cardno | 其它卡号 |
| 🔗 ybdm | ut_ybdm | 医保代码 |
| pzh | ut_pzh | 凭证号 |
| sfzh | ut_sfzh | 身份证号 |
| sex | ut_sex | 性别 |
| birth | ut_rq8 | 生日 |
| hyzk | ut_bz | 婚姻状况(0未婚,1已婚,2离独,3丧偶) |
| csd_s | ut_dqdm | 出生地(省) |
| csd_x | ut_dqdm | 出生地(区、县) |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| dwbm | ut_ybdwdm | 单位编码 |
| dwmc | ut_mc64 | 单位名称 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| gjbm | ut_dm4 | 国家编码 |
| mzbm | ut_dm4 | 民族编码 |
| zybm | ut_dm4 | 职业编码 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效，1无效) |
| memo | ut_memo | 备注 |
| skid | ut_dm2 | 受控类型 |
| mzys | ut_czyh | 门诊医生 |
| centerid | ut_lsh | 医保中心编号(外地医保) |
| yybm | varchar(20) | - |
| dyid | ut_qxdm | 地域代码 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YY_BQGZLOG_EX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 shrq | ut_rq16 | 审核日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| lrz | ut_czyh | 录入人 |
| shr | ut_czyh | 审核人 |
| kfbc | int | 开放病床 |
| yyrs | int | 原有人数 |
| jrry | int | 今日入院 |
| tkzr | int | 他科转入 |
| jrcy | int | 今日出院 |
| jrsw | int | 今日死亡 |
| jwtk | int | 转往他科 |
| lyrs | int | 留院人数 |
| bwrs | int | 病危人数 |
| bzrs | int | 病重人数 |
| pbrs | int | 陪伴人数 |
| shbz | ut_bz | 审核标志	0:审核	1：未审核 |
| ⚠️ jlzt | ut_bz | 记录状态	0:有效	1:无效 |
| memo | ut_memo | 备注 |

---

## YY_BQRYMX_EX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG_EX.id) |
| bah | ut_blh | 病案号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## YY_BQCYMX_EX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG_EX.id) |
| bah | ut_blh | 病案号 |
| hzxm | ut_name | 患者姓名 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| zyts | ut_sl10 | 住院天数 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## YY_BQZKMX_ZR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG_EX.id) |
| bah | ut_blh | 病案号 |
| hzxm | ut_name | 患者姓名 |
| yzkb | ut_ksdm | 原住科别 |
| zwkb | ut_ksdm | 转往科别 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## YY_BQZKMX_ZC


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| logid | ut_xh9 | 日志序号(YY_BQGZLOG_EX.id) |
| bah | ut_blh | 病案号 |
| hzxm | ut_name | 患者姓名 |
| yzkb | ut_ksdm | 原住科别 |
| zwkb | ut_ksdm | 转往科别 |
| ⚠️ jlzt | ut_bz | 记录状态	0:正常	1:无效 |
| memo | ut_memo | 备注信息 |

---

## BQ_YS_SSSP


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ssxh | ut_xh12 | 手术序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| sqzdyj | text | 术前诊断及依据 |
| tw | ut_mc16 | 体温 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| tz | ut_mc16 | 体重 |
| ywgm | ut_mc16 | 药物过敏 |
| xdt | ut_mc64 | 心电图 |
| fgn | ut_mc64 | 肺功能 |
| bc | ut_mc64 | B超 |
| nkj | ut_mc64 | 内窥镜 |
| xx | ut_mc64 | x线 |
| qt1 | ut_mc64 | 其他 |
| xcg | ut_mc64 | 血常规 |
| cxsj | ut_mc16 | 出血时间 |
| nxsj | ut_mc16 | 凝血时间 |
| blood | ut_mc16 | 血型 |
| ncg | ut_mc64 | 尿常规 |
| dbcg | ut_mc64 | 大病常规 |
| ggn | ut_mc64 | 肝功能 |
| sgn | ut_mc64 | 肾功能 |
| qt2 | ut_mc64 | 其他 |
| sqzlzb | text | 术前治疗及准备 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssyf | text | 手术困难及预防措施 |
| sqth | ut_bz | 是否术前谈话 |
| ssys | ut_czyh | 主刀医生 |
| sszs1 | ut_czyh | 1助手 |
| sszs2 | ut_czyh | 2助手 |
| sszs3 | ut_czyh | 3助手 |
| spzrys | ut_czyh | 审批主任医生 |
| spfzrys | ut_czyh | 审批副主任医生 |
| spzzys | ut_czyh | 审批主治医生 |
| czyh | ut_czyh | 添表人 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| create | index | - |
| create | index | - |

---

## ZY_YS_YPXMXZK

**用途**: 住院药品&收费项目限制库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| pzlx | ut_dm2 | 凭证类型(-1全部,其它YY_PZLXK.id) |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| ypmc | ut_mc64 | 药品名称 |
| mrjl | ut_sl10 | 默认剂量 |
| dwlb | ut_bz | 单位标志(0剂量单位，2住院单位) |
| bjjl | ut_sl10 | 报警剂量 |
| kzjl | ut_sl10 | 控制剂量 |
| mrypsl | ut_sl10 | 默认累计用量 |
| bjypsl | ut_sl10 | 报警累计用量 |
| kzypsl | ut_sl10 | 控制累计用量 |
| memo | ut_memo | 备注 |
| 🔗 ybdm | ut_ybdm | - |
| create | clustered | - |

---

## BQ_CYDYYPXZ

**用途**: 出院带药药品限制


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ybdm | ut_ybdm | 医保代码 |
| ybsm | ut_mc32 | 医保说明 |
| zsxz | int | 总数限制(0表示不限制) |
| zjexz | ut_money | 总金额限制(0表示不限制) |
| jxxz | varchar(3000) | 剂型限制，不能录入的药品剂型集合(为空表示不限制) |
| ⚠️ jlzt | ut_bz | 0有效1作废 |
| memo | ut_memo | memo |

---

## BQ_CWYSSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 编码 |
| 🔗 bqdm | ut_czyh | 病区代码，="-1"为全院共用的默认值 |
| name | ut_mc32 | 参数说明 |
| code | ut_xmdm | 项目代码(在05-08时有效) |
| config | varchar(255) | 参数 |

---

## BQ_CLJZK

**用途**: 病区材料记帐库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmgg | ut_mc32 | 项目规格 |
| xmdw | ut_unit | 项目单位 |
| xmdj | ut_money | 单价 |
| xmsl | ut_sl10 | 数量 |
| jzbq | ut_ksdm | 病区 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| zxksmc | ut_mc32 | 执行科室名称 |
| lrry | ut_czyh | 录入者 |
| shry | ut_czyh | 审核者 |
| tzry | ut_czyh | 停止者 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| ⚠️ jlzt | ut_bz | 状态 |
| islong | ut_bz | 长期/临时 |
| bz | ut_bz | 按长短期/频次记帐 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| 🔗 zdm | char(7) | 组代码 |
| zxsj | ut_mc64 | 执行时间 |
| zxcs | int | 执行次数 |
| memo | ut_memo | 备注 |
| 🔗 szxmdm | ut_mc32 | 宿主项目代码（和医嘱相关联的药品代码，在停用时有效） |
| fzxh | ut_xh12 | 分组序号（和医嘱相关联的分组序号） |
| ldly | ut_bz | 联动来源，用来区分是用法联动还是主从项目的联动 |
| yexh | ut_syxh | 婴儿序号 |
| qftybz | ut_bz | 欠费标志 |
| 📅 qftyrq | ut_rq16 | 欠费停药日期 |
| xmldpc | ut_bz | 频次来源 0 医嘱 1项目自带 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| 🔗 zxmdm | ut_xmdm | 主项目代码 |
| zxmmc | ut_mc64 | 主项目名称 |
| create | clustered | - |
| create | index | - |
| create | index | - |

---

## BQ_DJDYJLK

**用途**: 病区单据打印记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| yzbz | ut_bz | 医嘱标志  0：临时医嘱；1：长期医嘱 |
| 📅 dyrq | ut_rq8 | 打印日期 |
| dylb | ut_dm2 | 单据类别 BQ_YZDJK.id |
| create | index | - |

---

## ZY_CZRTYXGXXE

**用途**: (停药线更新限额)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ryid | ut_czyh | 操作员 |
| ryname | ut_name | 操作员姓名 |
| sxje | ut_money | 上限金额 |
| xxje | ut_money | 下限金额 |
| memo | ut_mc32 | 备注 |

---

## BQ_XSEYMJZJL

**用途**: 新生儿疫苗接种库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | - |
| 🔑 syxh | ut_syxh | 产妇首页序号 |
| 🔑 xh | ut_syxh | 新生儿首页序号 |
| cfxm | varchar(8) | 产妇姓名 |
| cwh | char(8) | 床位代码 |
| hbeag | varchar(8) | hbeag检测 |
| hbsag | varchar(8) | hbeag检测 |
| hk | varchar(8) | 户口 |
| hkdz | ut_memo | 户口地址 |
| xsexb | char(2) | 新生儿性别 |
| birth | ut_rq16 | 出生时间 |
| apgarpf | char(10) | apgar评分 |
| tz | ut_sl10 | 新生儿体重 |
| wzyy | ut_memo | 未种原因 |
| bz | ut_memo | 备注 |
| 📅 ygrq | ut_rq16 | 乙肝接种日期 |
| ygph | varchar(20) | 乙肝批号 |
| ygys | varchar(20) | 乙肝接种者 |
| 📅 qdbrq | ut_rq16 | 乙肝疫苗球蛋白接种日期 |
| qdbph | varchar(20) | 乙肝疫苗球蛋白批号 |
| qdbys | varchar(20) | 乙肝疫苗球蛋白接种者 |
| 📅 kjmrq | ut_rq16 | 卡介苗接种日期 |
| kjmph | varchar(20) | 卡介苗批号 |
| kjmys | varchar(20) | 卡介苗接种者 |
| lxdh | ut_mc16 | 病人联系电话 |
| zjcx | ut_rq8 | 足接采血 |

---

## SS_SSRYLBDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 职工编码 |
| name | ut_mc32 | 职工姓名 |
| ryjh | varchar(255) | 代码集合 |
| memo | varchar(16) | memo |
| sszc | ut_dm2 | 手术职称  1=住院1，2=住院2，3=住院3，4=住院4，5=住院5，6=主治1，7=主治2，8=主治3，9=主治4，10=主治5，11=副主任，12=主任 |

---

## ZYB_YYYXJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| grade | int | 1 =最高优先级。 2=为第二优先级,按整型的小的为优先级高的， |
| name | varchar(16) | - |

---

## BQ_YZZXDJFLKEX

**用途**: 医嘱执行单据分类扩展(用于执行顺序调整)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | BQ_YZZXDJFLK.id |
| name | ut_mc32 | BQ_YZZXDJFLK.name |
| bqid | ut_ksdm | 病区代码 |
| orderid | int | 顺序号 |
| memo | ut_memo | 备注 |
| create | index | - |

---

## BQ_YZZJQFK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 ypdm | ut_xmdm | 项目代码 |
| 🔗 yfdm | ut_ksdm | 执行科室 |
| qqlx | ut_bz | 请求类型 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| zyxs | ut_dwxs | 执行系数 |
| ypsl | ut_money | 药品数量 |
| zdydj | ut_money | 自定义单价 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| ispreqf | ut_bz | 是否已经欠费 |
| isqfkz | ut_bz | 是否欠费控制 |
| zxsxh | ut_bz | 执行顺序号 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| ybshbz | ut_bz | - |
| ybspbh | ut_mc32 | - |
| 🔗 lcxmdm | ut_xmdm | - |
| lcxmmc | ut_mc64 | - |
| memo | ut_memo | 备注 |
| fyczyh | ut_czyh | 发药操作员号 |
| hfczy | ut_czyh | 恢复操作员 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | clustered | - |

---

## BQ_YZDYSZKZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | - |
| xmmc | ut_mc64 | - |
| yzlb | ut_bz | 0长嘱1短嘱 |
| isdy | ut_bz | 0打印1不打印 |
| iszh | ut_bz | -0允许折行1不允许折行 |
| sx | ut_xh12 | -组合顺序 |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## SS_SSXXJLK

**用途**: (手术信息记录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 内部序号 |
| 🔗 ssksdm | ut_ksdm | 手术科室 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 syxh | ut_syxh | 病人首页序号(-1表示非指定病人) |
| ssxh | ut_xh12 | 手术序号(-1表示无手术) |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrczy | ut_czyh | 录入操作员 |
| tsnr | text | 提示内容 |
| ⚠️ jlzt | ut_bz | 状态(0有效1作废) |
| zdscbz | ut_bz | 自动生成标志(0手工1手术开始2手术结束3取消) |
| memo | ut_mc32 | 备注 |

---

## BQ_ZCYYXZ

**用途**: (病区职称用药限制)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zc_id | ut_dm2 | 职称代码 |
| zc_mc | ut_mc32 | 职称名称 |
| 🔗 idm | ut_xh9 | 药品idm |
| ypmc | ut_mc64 | 药品名称 |
| iscanls | ut_bz | 是否允许录入临时医嘱 |
| ⚠️ jlzt | ut_bz | 记录状态(0有效1作废) |
| memo | ut_memo | 备注 |

---

## BQ_BRXZYYSQK

**用途**: 病人用药申请


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | ZY_BRSYK.syxh |
| sqry | ut_czyh | 申请医生 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| spry | ut_czyh | 审批员 |
| 📅 sprq | ut_rq16 | 审批日期 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 项目代码 |
| spbz | ut_bz | 0申请医生录入1主任确认2审批执行 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## SS_SPYSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zcid | ut_dm2 | 手术职称代码 |
| zcmc | ut_mc32 | 手术职称名称 |
| ⚠️ jlzt | ut_bz | 是否停用(0-停用，1-使用) |
| memo | ut_memo | 备注 |

---

## SS_SPQXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_czyh | 医生代码 |
| ysmc | ut_name | 医生姓名 |
| sszw | ut_dm4 | 手术职务 |
| ssjb | ut_dm4 | 手术等级 |
| spjb | ut_mc16 | 审批级别 |
| ⚠️ jlzt | ut_bz | 是否停用(0-停用，1-使用) |
| memo | ut_memo | 备注 |

---

## SS_SSSPJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| ssxh | ut_xh12 | - |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | - |
| 📅 sprq | ut_rq16 | - |
| spjs | ut_xh9 | 审批级数 |
| shbz | ut_xh9 | 审批标志（0-通过，1-不通过，2-取消） |
| shyy | ut_memo | 审核理由 |
| memo | ut_memo | 备注 |

---

## BQ_NYZZJQFK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 自增列 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| fzxh | ut_xh12 | 分组序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔗 ypdm | ut_xmdm | 项目代码 |
| 🔗 yfdm | ut_ksdm | 执行科室 |
| qqlx | ut_bz | 请求类型 |
| ypdw | ut_unit | 药品单位 |
| dwxs | ut_dwxs | 单位系数 |
| zyxs | ut_dwxs | 执行系数 |
| ypsl | ut_money | 药品数量 |
| zdydj | ut_money | 自定义单价 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| yexh | ut_syxh | 婴儿序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| ispreqf | ut_bz | 是否已经欠费 |
| isqfkz | ut_bz | 是否欠费控制 |
| zxsxh | ut_bz | 执行顺序号 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| ybshbz | ut_bz | - |
| ybspbh | ut_mc32 | - |
| 🔗 lcxmdm | ut_xmdm | - |
| lcxmmc | ut_mc64 | - |
| memo | ut_memo | 备注 |
| create | index | - |

---

## ZY_BRCYZDXG_LOG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| czyh | ut_czyh | - |
| 📅 czrq | ut_rq16 | - |
| 🔑 patid | ut_syxh | - |
| zddmy | ut_mc64 | - |
| zddmx | ut_mc64 | - |
| ssbm1y | varchar | - |
| ssbm1x | varchar | - |
| ssbm2y | varchar | - |
| ssbm2x | varchar | - |

---

## SS_MZSSZDK

**用途**: (门诊手术)手术诊断


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ssxh | ut_xh12 | 手术序号 |
| zdlb | ut_bz | 诊断类别(0：术前诊断,1：术后诊断,2：病理诊断) |
| zdlx | ut_bz | 诊断类型(0：主诊,1：第一辅诊,2：第二辅诊,3：第三辅诊,4：第四辅诊) |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| memo | ut_memo | 备注 |

---

## ZY_BRFYSHK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 syxh | ut_syxh | - |
| fyxh | ut_xh12 | - |
| 📅 shrq | ut_rq16 | - |
| czyh | ut_czyh | - |
| shbz | ut_bz | - |
| fylx | varchar | - |
| dsfy | ut_money | - |
| 🔗 bqdm | varchar | - |
| zxks | varchar | - |
| tbje | ut_money | - |
| memo | ut_memo | - |

---

## BQ_BFGZRBB_TJS_YB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| bqid | ut_ksdm | 病区代码 |
| bqmc | ut_mc64 | 病区名称 |
| 📅 lrrq | ut_rq8 | 录入日期 |
| qcrs | int | 期初人数 |
| ryrs | int | 入院人数 |
| zrrs | int | 转入人数 |
| cyrs | int | 出院人数 |
| swrs | int | 死亡人数 |
| zcrs | int | 转出人数 |
| xyrs | int | 在院人数 |

---

## BQ_CZLOG

**用途**: (病区_操作日志记录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 rzjlrq | ut_rq16 | 记录时间 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| czyh | ut_czyh | 操作员号 |
| note | varchar(255) | 内容描述 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| czlb | ut_bz | 操作类别(	0：转出(转床时转出操作) |

---

## BQ_CWYYK

**用途**: (病区床位预约库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| fjh | ut_mc16 | 房间号 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 🔗 ysdm | ut_czyh | 预约医生代码 |
| hzxm | ut_name | 预约病人姓名 |
| hzdh | ut_mc16 | 预约病人电话 |
| 📅 yyrq | ut_rq16 | 预约日期 |
| yyxs | ut_bz | 预约小时 |
| czyh | ut_czyh | 预约操作员 |
| 📅 djrq | ut_rq16 | 登记日期 |
| cxczyh | ut_czyh | 撤消操作员 |
| 📅 cxdjrq | ut_rq16 | 撤消预约日期 |
| ⚠️ jlzt | ut_bz | 状态(0有效,1撤消,2自动撤消) |
| memo | ut_mc32 | 备注 |
| yylb | ut_bz | 预约类别(0:人工预约,1:出入院预约,2:转区预约) |
| 🔑 syxh | ut_syxh | 病人首页序号 |
| yexh | ut_syxh | 婴儿序号 |

---

## ZY_JZMBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| fieldsm | varchar(200) | 字段含义说明 |
| btjbz | ut_bz | 0 统计 1 不统计（性能的考虑，不统计时，该项返回0） |

---

## ZY_JZMBMXDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| zfhbz | ut_bz | 正负号标志 -1 汇总时减去该项 1 汇总时加上该项 |

---

## ZY_JZMBMXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| subfieldsm | varchar(200) | 字段含义说明 |
| dyybdmjh | varchar(400) | 医保代码集合 空格表示所有 |
| yjkczlbjh | varchar(100) | 预交金正操作类别库 空格表示所有 增加两个虚拟操作类别 101 结帐总金额 201 取消结算总金额 102 结帐记帐金额 202 取消结算记帐金额 |
| zffsjh | varchar(100) | 支付方式集合 空格表示所有 |
| jsztjh | varchar(20) | 结算状态集合 |
| jlztjh | varchar(20) | 记录状态集合 |
| jjetjxs | ut_bz | 借金额统计系数 借金额乘以该系数 |
| djetjxs | ut_bz | 贷金额统计系数 贷金额乘以该系数 |
| tjfw | ut_bz | 统计范围 0 只统时间相在结帐时间段内的预交金记录 1 统计结算时间在操作员结帐时间段内的结算记录对应的预交金记录 |

---

## BQ_HS_SSQDD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| ssz | ut_mc64 | 手术者 |
| 📅 ssrq | ut_rq8 | 手术日期 |
| ssmc | ut_mc64 | 手术名称 |
| xsz | ut_czyh | 洗手者 |
| fzz | ut_czyh | 辅助者 |
| if | not | - |
| alter | table | 手术者 |
| if | not | - |
| alter | table | 手术日期 |
| if | not | - |
| alter | table | 手术名称 |
| if | not | - |
| alter | table | 洗手者 |
| if | not | - |
| alter | table | 辅助者 |

---

## BQ_SYCFMXPCK

**用途**: (病区)输液处方明细批次库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| sylyxh | ut_xh12 | 输液处方序号 |
| symxxh | ut_xh12 | 输液明细序号 |
| 🔗 cd_idm | ut_xh9 | 产地idm |
| 🔑 syxh | ut_syxh | 病人首页序号 |
| zxpc | varchar(8) | 发药批次(1# 2# 3#) |
| yzpc | varchar(4) | 医嘱频次(bid,qd,tid) |
| zxbh | int | 执行编号(1,2,3) |
| create | clustered | - |

---

## ZY_QFCSMXK

**用途**: (欠费催收明细记录)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| lrnr | varchar(255) | 录入内容 |
| czyh | ut_czyh | 操作员号 |
| ⚠️ jlzt | ut_bz | 0有效1作废 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## BQ_CZCWFK

**用途**: (病区)成组床位费


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| name | ut_mc32 | 成组床位费名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_CZCWFMXK

**用途**: (病区)成组床位费明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| czxh | ut_xh12 | 成组序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 dxmdm | ut_kmdm | 大项代码 |
| ypmc | ut_mc64 | 药品名称 |
| ypsl | ut_sl10 | 数量 |
| ypdw | ut_unit | 单位 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## ZY_CWFCZSZK

**用途**: (住院)床位费成组设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| czxh | ut_xh12 | 成组序号 |
| ⚠️ jlzt | ut_bz | 记录状态(0默认，1其他) |
| memo | ut_memo | 备注 |

---

## BQ_RQDJ_BRXXCWRZ

**用途**: 病区入区登记病人基本信息错误日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| rydjczy | ut_czyh | 入院登记操作员号 |
| 🔑 syxh | ut_syxh | 病人首页序号 |
| blh | ut_blh | 病人病历号 |
| bqjlczy | ut_czyh | 病区记录操作员号 |
| bqjlsj | ut_mc32 | 病区记录时间 |

---

## BQ_NCLJZK

**用途**: 病区年材料记帐库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 xmdm | ut_xmdm | 项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| xmgg | ut_mc32 | 项目规格 |
| xmdw | ut_unit | 项目单位 |
| xmdj | ut_money | 单价 |
| xmsl | ut_sl10 | 数量 |
| jzbq | ut_ksdm | 病区 |
| 🔗 zxksdm | ut_ksdm | 执行科室 |
| zxksmc | ut_mc32 | 执行科室名称 |
| lrry | ut_czyh | 录入者 |
| shry | ut_czyh | 审核者 |
| tzry | ut_czyh | 停止者 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| 📅 zxrq | ut_rq16 | 执行日期 |
| 📅 tzrq | ut_rq16 | 停止日期 |
| ⚠️ jlzt | ut_bz | 状态 |
| islong | ut_bz | 长期/临时 |
| bz | ut_bz | 按长短期/频次记帐 |
| 🔗 pcdm | ut_dm2 | 频次代码 |
| 🔗 zdm | char(7) | 组代码 |
| zxsj | ut_mc64 | 执行时间 |
| zxcs | int | 执行次数 |
| memo | ut_memo | 备注 |
| 🔗 szxmdm | ut_mc32 | 宿主项目代码（和医嘱相关联的药品代码，在停用时有效） |
| fzxh | ut_xh12 | 分组序号（和医嘱相关联的分组序号） |
| ldly | ut_bz | 联动来源，用来区分是用法联动还是主从项目的联动 |
| yexh | ut_syxh | 婴儿序号 |
| xmldpc | ut_bz | 频次来源 0 医嘱 1项目自带 |
| qftybz | ut_bz | 欠费标志 |
| 📅 qftyrq | ut_rq16 | 欠费停药日期 |
| 📅 shrq | ut_rq16 | 执行日期 |
| 🔗 zxmdm | ut_xmdm | 主项目代码 |
| zxmmc | ut_mc64 | 主项目名称 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| create | clustered | - |

---

## ZY_YZGZXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| pzh | ut_pzh | - |
| hzxm | ut_name | - |
| sfzh | ut_sfzh | - |
| dwbm | ut_ybdwdm | - |
| dwmc | ut_mc64 | - |
| ⚠️ jlzt | ut_bz | - |
| memo | ut_memo | - |

---

## ZY_BLHXXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dqblh | ut_blh | 当前病历号 |
| xtflag | ut_bz | 系统类型 0普通住院, 1,2分属急观 |
| FROM | ZY_BRXXK | - |
| INSERT | INTO | - |
| FROM | ZY_BRXXK | - |
| INSERT | INTO | - |
| INSERT | INTO | - |
| INSERT | INTO | - |

---

## BQ_PBRYZT

**用途**: 病区排班人员状态维护


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | 序号 |
| ryzt | ut_mc16 | 人员状态 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## ZY_BRCKJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 syxh | ut_syxh | syxh |
| blh | ut_blh | 病历号 |
| hzxm | ut_mc32 | - |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| ckje | ut_money | 催款金额 |
| yjljje | ut_money | 预交累计 |
| zje | ut_money | 病人费用总金额 |
| zfje | ut_money | 自付金额 |
| czyh | ut_czyh | 催款操作员 |
| 📅 ckrq | ut_rq16 | 催款打印日期 |

---

## BQ_SYKDYJLK

**用途**: 输液卡打印记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| syksj | ut_rq16 | 输液卡时间 |
| yzbz | ut_bz | 医嘱标志  0：临时医嘱；1：长期医嘱 |
| 📅 dyrq | ut_rq16 | 打印日期 |
| create | index | - |

---

## SS_SSRYZCK

**用途**: (手术)手术人员职称库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 职称代码 |
| name | ut_mc16 | 职称名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0使用，1停用) |
| memo | ut_memo | 备注 |

---

## BQ_TMYZDYK_MCS

**用途**: 条码医嘱对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | numeric(12 | 记录序号 |
| hisyzxh | numeric(12 | (HIS长期或临时)医嘱序号 |
| 📅 ksrq | varchar(8) | 开始日期(格式'20091103') |
| zxsj | varchar(64) | 执行时间(限制为两位的时间点) |
| yztm | varchar(32) | 医嘱条码 |
| hissyxh | numeric(12 | HIS首页序号 |
| 📅 crrq | varchar(19) | 插入日期 |
| yzlb | smallint | 医嘱类别(0: 临时 1: 长期) |
| yxjl | smallint | 有效记录 |
| create | clustered | - |

---

## BQ_YJCXDLK

**用途**: (病区) 病区医技查询大类库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | varchar(12) | 大类代码 |
| dlmc | ut_mc64 | 项目代码 |
| apbz | ut_bz | 安排标志 0：未安排 1：已安排 |
| memo | ut_memo | 备注 |

---

## BQ_YJCXDLBQDYK

**用途**: (病区) 病区医技查询大类病区对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 bqdm | ut_ksdm | 病区代码 |
| bqmc | ut_mc16 | 病区名称 |
| dlid | varchar(12) | 大类代码BQ_YJCXDLK.id |
| memo | ut_memo | 备注 |

---

## BQ_YS_RYJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 firstzddm | ut_zddm | 主治医师第一次查房诊断ICD |
| firstzdmc | ut_mc64 | 主治医师第一次查房诊断 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| bscs | ut_mc32 | 病史陈述者 |
| zsnr | ut_mc64 | 主诉 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| fbjq | varchar(12) | 发病节气 |
| yexh | ut_syxh | 增加婴儿序号 |
| bcxh | ut_xh12 | - |

---

## BQ_YS_RYJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别 0现病史，1过去史，2个人史，3家族史，4婚姻史，5体格检查，6专科检查，7实验室及辅助检查，9处理原则  11望诊12闻诊13切诊14四诊摘要15辨证分析16治则17煎服法18调护19方药说明 10月经史 20过敏史 21生育史 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_RYJLMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| mbmc | ut_mc64 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 📅 cjrq | ut_rq16 | 输入时间 |
| czyh | ut_czyh | 输入医生 |
| memo | ut_memo | 注释 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## BQ_YS_RYJLMBMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| lb | ut_bz | 类别 0现病史，1过去史，2个人史，3家族史，4婚姻史，5体格检查，6专科检查，7实验室及辅助检查，9处理原则 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |

---

## BQ_YS_RYJLMBZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| zdlb | ut_bz | 诊断类别0入院记录，1出院记录 |
| orderno | int | 顺序 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| memo | ut_memo | 注释 |

---

## BQ_YS_SCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| yexh | ut_syxh | 增加婴儿序号 |
| bcxh | ut_xh12 | - |

---

## BQ_YS_SCJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别0病史记录,1检查情况,2实验室及辅助诊断,3初步诊断,4诊断依据,5鉴别诊断,6诊疗计划7:病史加体格检查,8诊断依据,9诊断计划,10煎服法,11一般资料与流行病学史 |
| notes | text | - |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_BCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 病程录时间 |
| bcmc | ut_mc32 | 病程名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysxm | ut_name | 医生姓名 |
| 🔗 xgysdm | ut_czyh | 修改医生代码 |
| xgysxm | ut_name | 修改医生姓名 |
| xgxh | varchar(16) | 相关序号 |
| memo | ut_memo | 备注 |
| notes | text | 病程录内容 |
| ssbz | ut_bz | 手术标志 0 普通病程记录 1 术后病程开始记录(作为打印分页使用) |
| yexh | ut_syxh | 增加婴儿序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zyysdm | ut_czyh | - |
| zyysxm | ut_name | - |
| bclb | ut_bz | - |
| dybz | ut_bz | - |
| styhead | text | - |
| stytail | text | - |
| pageno | ut_xh9 | - |
| rownum | ut_xh9 | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_HZJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔗 qqksdm | ut_ksdm | 请求科室 |
| 🔗 qqysdm | ut_czyh | 请求医生 |
| 📅 jlrq | ut_rq16 | 会诊时间 |
| 🔗 hzksdm | ut_ksdm | 会诊科室 |
| 🔗 hzysdm | ut_czyh | 会诊医生 |
| ⚠️ jlzt | ut_bz | 记录状态0请求，1会诊，2作废 |
| memo | ut_memo | 备注 |
| qqnr | text | 请求内容 |
| hznr | text | 会诊内容 |
| hzdno | ut_xh12 | 会诊单号 BQ_YS_HZJLDJ.xh |
| tzczy | ut_czyh | 通知操作员 |
| ddczy | ut_czyh | 签到操作员 |
| tztime | ut_rq16 | 通知时间 |
| ddtime | ut_rq16 | 签到时间 |
| 🔗 qqbqdm | ut_ksdm | 病区代码 |
| scczy | ut_czyh | 删除时间 |
| sctime | ut_rq16 | 删除时间 |
| 🔗 hzbqdm | ut_ksdm | 会诊病区 |
| blzy | text | - |
| jcjg | text | - |
| hzyj | text | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_SSJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| ssxh | ut_xh12 | 手术序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| memo | ut_memo | 备注 |
| notes | text | 手术经过 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| sqtl | varchar(255) | 术前讨论 |
| sqzb | varchar(255) | 术前准备 |
| sqxj | varchar(255) | 术前小结 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_SSJLMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ssdm | ut_xmdm | - |
| ssmc | ut_mc32 | - |
| memo | ut_memo | 备注 |
| notes | text | 手术经过 |

---

## BQ_YS_SSXYS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| ssxh | ut_xh12 | 手术序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 📅 xyrq | ut_rq16 | 协议日期 |
| jsxm | ut_name | 家属签名 |
| ⚠️ jlzt | ut_bz | 记录状态0未签，1已签，2作废 |
| memo | ut_memo | 备注 |
| note1 | text | 手术的必要性及可能性： |
| note2 | text | 不利于手术的因素： |
| note3 | text | 麻醉和手术中的可能意外： |
| note4 | text | 可能发生的主要并发症： |
| ssqk | varchar(100) | 手术情况 |
| qmr | ut_name | 签名人 |
| qmrgx | ut_mc16 | 签名关系 |
| ssqk | varchar(100) | - |
| qmr | ut_name | - |
| qmrgx | ut_mc16 | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_SSXYMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssmc | ut_mc32 | 手术名称 |
| note1 | text | 手术的必要性及可能性： |
| note2 | text | 不利于手术的因素： |
| note3 | text | 麻醉和手术中的可能意外： |
| note4 | text | 可能发生的主要并发症： |

---

## BQ_YS_BLMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模班序号 |
| mbmc | ut_mc32 | 模班名称 |
| notes | text | 模板内容 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 类别1入院记录、2首程记录、3病程记录、4出院记录、jlzt=5引产记录、jlzt=6流产记录、7=其他文书、8=护理模板、9=交班模板、10=病程阶段小结 |
| mxlb | ut_bz | 明细类别 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| czyh | ut_czyh | 输入人 |
| lb | ut_bz | 0全院 1科室   2个人 |
| memo | ut_memo | 注释 |
| cxfs | ut_xh9 | 查询方式  BQ_YS_BLMBCXFS.id |
| cxvalue | ut_mc32 | 查询值对应BQ_YS_BLMBCXFS中设置的tabname的id值 |
| mbkey | ut_mc64 | 模板关键字 |
| mbzbz | ut_bz | 模板组标志 0明细1汇总2组 |
| hzmbmx | varchar(255)null | 组明细序号 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## BQ_YS_CYXJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| zlxg | ut_dm2 | 出院情况BQ_YS_CYQK.id |
| cyfs | ut_dm2 | 出院方式ZYB_CYFSK.id |
| 🔗 ysdm | ut_czyh | 主治医生代码 |
| ysdm1 | ut_czyh | 住院医生代码 |
| ysdm2 | ut_czyh | 实习医生代码 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| memo | ut_memo | 备注 |
| ryqk | text | 入院情况 |
| zyqk | text | 住院情况 |
| cyqk | text | 出院情况 |
| cyyz | text | 出院医嘱 |
| zlqk | text | 治疗情况   panlian 2004-01-09 |
| zysx | text | 出院注意事项 panlian 2004-01-09 |
| mzzd | text | 门诊诊断 |
| hbz | text | 合并症 |
| hbz2 | text | 合并症2 |
| yexh | ut_syxh | - |

---

## BQ_YS_ZLXG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm2 | 序号 |
| name | ut_name | 出院情况 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_YS_CYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |

---

## BQ_YS_CYSS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ssdm | ut_zddm | 手术代码 |
| ⚠️ jlzt | ut_bz | 记录状态0正常，1作废 |

---

## BQ_YS_HYSQ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 化验单序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| qqxh | ut_xh12 | 请求序号 |
| 🔗 bbdm | ut_xmdm | 化验标本代码 |
| bbmc | ut_mc32 | 化验标本名称 |
| 🔗 xmdm | ut_xmdm | 化验项目代码 |
| xmmc | ut_mc32 | 化验项目名称 |
| xmdj | ut_money | 项目单价 |
| xmsl | ut_sl10 | 项目数量 |
| xmdw | ut_unit | 项目单位 |
| sqys | ut_czyh | 申请医师 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| memo | ut_memo | 注释 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_JCSQ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 检查单序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| qqxh | ut_xh12 | 请求序号 |
| 🔗 xmdm | ut_xmdm | 检查项目代码 |
| xmmc | ut_mc32 | 检查项目名称 |
| xmdj | ut_money | 项目单价 |
| xmsl | ut_sl10 | 项目数量 |
| xmdw | ut_unit | 项目单位 |
| blzy | text | 病历摘要 |
| zljg | text | 诊疗过程 |
| jcbw | ut_mc64 | 检查部位 |
| jcmd | ut_bz | 检查目的(0: 明确诊断 1: 术前检查 2: 术后检查 3: 随诊) |
| jcbz | text | 检查备注 |
| sqys | ut_czyh | 申请医师 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| memo | ut_memo | 注释 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_SYJB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页标识 |
| brxz | ut_dm4 | 病人性质(字典类别1) |
| bahm | ut_blh | 病案号 |
| zyhm | ut_blh | 住院号码 |
| brxm | ut_name | 病人姓名 |
| brly | ut_dm4 | 病人来源(字典类别2) |
| rycs | int | 入院次数 |
| brxb | ut_sex | 病人性别 |
| gzdw | ut_mc64 | 工作单位 |
| csny | ut_rq8 | 出生年月 |
| brnl | ut_mc16 | 病人年龄 |
| brnlsm | ut_name | 年龄的文字说明，医院自己输入 |
| sfzh | ut_sfzh | 身份证号 |
| hyzk | ut_dm4 | 婚姻状况(字典类别3) |
| 🔗 zydm | ut_dm4 | 职业代码 (YY_ZYDMK) |
| 🔗 sfdm | ut_dm4 | 省份代码 (YY_DQDMK) |
| 🔗 jgdm | ut_dm4 | 籍贯代码 (YY_DQDMK) |
| 🔗 mzdm | ut_dm4 | 民族代码 (YY_MZDMK) |
| 🔗 gjdm | ut_dm4 | 国籍代码 (YY_GJDMK) |
| dwdz | ut_mc64 | 单位地址 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| hkdz | ut_mc64 | 户口地址 |
| hkdh | ut_mc16 | 户口电话 |
| hkyb | ut_mc16 | 户口邮编 |
| lxrm | ut_name | 联系人名 |
| lxgx | ut_dm4 | 联系关系 (YY_SHGXK) |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| ryqk | ut_dm4 | 入院情况(字典类别4) |
| rytj | ut_dm4 | 入院途径(字典类别9) |
| ryks | ut_ksdm | 入院科室 |
| rybq | ut_ksdm | 入院病区 |
| rych | ut_cwdm | 入院床号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| zkqk | ut_bz | 转科情况 |
| zkks | ut_ksdm | 转科科室 |
| zkbq | ut_ksdm | 转科病区 |
| zkch | ut_cwdm | 转科床号 |
| 📅 zkrq | ut_rq8 | 转科日期 |
| cyks | ut_ksdm | 出院科室 |
| cybq | ut_ksdm | 出院病区 |
| cych | ut_cwdm | 出院床号 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| zyts | int | 住院天数 |
| sqts | int | 术前天数 |
| shts | int | 术后天数 |
| 📅 swrq | ut_rq8 | 死亡日期 |
| swyy | ut_zddm | 死亡原因 |
| swzd | ut_zddm | 死亡诊断 |
| swlx | ut_dm4 | 死亡类型 |
| tlsj | ut_rq8 | 讨论时间 |
| cjry | ut_mc64 | 参加人员 |
| tljg | ut_mc64 | 讨论结果 |
| swbh | ut_dm12 | 死亡编号 |
| mzbm | ut_zddm | 门诊诊断编码 |
| mzzdmc | ut_mc64 | 门诊诊断名称 |
| rybm1 | ut_zddm | 入院诊断编码1 |
| rybm2 | ut_zddm | 入院诊断编码2 |
| rybm3 | ut_zddm | 入院诊断编码3 |
| rybm1_mc | ut_mc64 | 入院诊断名称1 |
| rybm2_mc | ut_mc64 | 入院诊断名称2 |
| rybm3_mc | ut_mc64 | 入院诊断名称3 |
| 📅 qzrq | ut_rq8 | 确诊日期 |
| qzts | int | 确诊天数 |
| zgqk | ut_dm4 | 转归情况(字典类别5) |
| jbbm | ut_zddm | 疾病编码(主要诊断) |
| bfjg | ut_dm4 | 并发结果(字典类别5) |
| bfbm | ut_zddm | 并发编码 |
| qtjg | ut_dm4 | 其他并发结果(字典类别5) |
| qtbm | ut_zddm | 其他并发编码 |
| grjg | ut_dm4 | 感染结果(字典类别5) |
| grbm | ut_zddm | 感染编码 |
| ssbm | ut_mc64 | 损伤编码 |
| zlbm | ut_zddm | 肿瘤编码 |
| blzd | ut_mc64 | 病理诊断 |
| blmc | ut_mc64 | 病理诊断名称 |
| gmyw | ut_mc64 | 过敏药物 |
| 🔗 xxdm | ut_dm4 | 血型代码 (YY_XXDMK) |
| qjcs | int | 抢救次数 |
| cgcs | int | 成功次数 |
| grcs | int | 感染次数 |
| szqk | ut_bz | 随诊情况 |
| szqx | int | 随诊期限 |
| szdw | ut_dm4 | 随诊单位(年、月、日) |
| bqqk | ut_dm4 | 病情情况 |
| crbg | ut_bz | 传染报告 |
| zlbg | ut_bz | 治疗报告 |
| xssw | ut_bz | 新生死亡 |
| cfsw | ut_bz | 产妇死亡 |
| qzlx | ut_bz | 确诊类型：3日确诊，5日确诊 |
| mcfh | ut_bz | 门出符合 1-符合,2-不符合,3-未知 |
| rcfh | ut_bz | 入出符合 |
| cydz | ut_bz | 出院待诊 |
| qhfh | ut_bz | 手术前后符合 |
| blfh | ut_bz | 病理符合 |
| fsfh | ut_bz | 放射符合 |
| ctfh | ut_bz | CT符合 |
| sjqk | ut_bz | 尸检情况 |
| sjfh | ut_bz | 尸检符合 |
| jbxz | ut_bz | 疾病性质 |
| zlff | ut_dm4 | 治疗方法 |
| qjff | ut_dm4 | 抢救方法 |
| cyfs | ut_dm4 | 出院方式(字典类别10) |
| sxjl | int | 输血剂量 |
| sxqk | ut_bz | 输血情况 |
| syqk | ut_bz | 输液情况 |
| bazl | ut_bz | 病案质量 |
| tbsy | ut_bz | 特别索引 |
| zfy | ut_money | 住院费 |
| cwf | ut_money | 床位费 |
| xyf | ut_money | 西药费 |
| zyf | ut_money | 中药费(中成药) |
| jcf | ut_money | 检查费 |
| zlf | ut_money | 治疗费 |
| fsf | ut_money | 放射费 |
| ssf | ut_money | 手术费 |
| hyf | ut_money | 化验费 |
| hlf | ut_money | 护理费 |
| sxf | ut_money | 输血费 |
| syf | ut_money | 输氧费 |
| jsf | ut_money | 接生费 |
| qjf | ut_money | 抢救费(陪床费) |
| qtf | ut_money | 其他费 |
| qtf1 | ut_money | 其他费1 |
| qtf2 | ut_money | 其他费2 |
| qtf3 | ut_money | 其他费3(中草药费) |
| qtf4 | ut_money | 其他费4(麻醉费) |
| qtf5 | ut_money | 其他费5(婴儿费) |
| cqjc | int | 产前检查 |
| jccs | int | 检查次数 |
| chcx | int | 产后出血 |
| mzys | ut_czyh | 门诊医生 |
| zyys | ut_czyh | 住院医生 |
| zzys | ut_czyh | 主治医生 |
| zrys | ut_czyh | 主任医生 |
| djys | ut_czyh | 登记医生 |
| cfwz | ut_mc32 | 存放位置 |
| ssbz | ut_bz | 手术标志 |
| yebz | ut_bz | 婴儿标志 |
| sfbrbz | ut_bz | 是否病人标志 |
| hy1 | int | 化验1(HBsAb) |
| hy2 | int | 化验2(HCV-Ab) |
| hy3 | int | 化验3(IIIV-Ab) |
| rhjy | int | Rh检验 |
| sxpz | int | 输血品种1(红细胞，单位) |
| sxpz2 | int | 输血品种2(血小板，袋) |
| sxpz3 | int | 输血品种3(血浆，ml) |
| sxpz4 | int | 输血品种4(全血,ml) |
| sxpz5 | int | 输血品种5(其他,ml) |
| fbfh | int | 放射与病理符合 |
| kzr | ut_czyh | 科主任 |
| jxys | ut_czyh | 进修医师 |
| sxys1 | ut_czyh | 研究生实习医师 |
| sxys2 | ut_czyh | 实习医师 |
| bmy | ut_czyh | 编码员 |
| zkys | ut_czyh | 质控医师 |
| zkhs | ut_czyh | 质控护士 |
| dyczl | ut_bz | 第一次治疗(手术、治疗、检查、诊断本院第一次) |
| 📅 barq | ut_rq8 | 质控日期 |
| rysj | ut_rq8 | 入院时间 |
| cysj | ut_rq8 | 出院时间 |
| czyh | ut_czyh | 操作员id号 |
| 📅 srrq | ut_rq16 | 输入病案日期 |
| jbbxkh | ut_cardno | 基本医疗保险卡号 |
| qtbxkh | ut_cardno | 其他医疗保险卡号 |
| zywz | ut_bz | 住院期间是否出现危重(1.是2.否) |
| zyjz | ut_bz | 住院期间是否出现急症(1.是2.否) |
| zyyn | ut_bz | 住院期间是否出现疑难情况(1.是2.否) |
| 🔗 zyzbdm | ut_zddm | 中医主病代码 |
| zyzbmc | ut_mc64 | 中医主病名称 |
| 🔗 zyzzdm | ut_zddm | 中医主症代码 |
| zyzzmc | ut_mc64 | 中医主症名称 |
| zyzbzg | ut_dm4 | 中医主病转归情况 |
| zyzzzg | ut_dm4 | 中医主症转归情况 |

---

## BQ_YS_BAZDQK

**用途**: 病案诊断情况


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zdxh | ut_xh9 | 诊断序号 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| zgqk | ut_bz | 转归情况(1治愈，2好转，3未愈，4死亡，5其他) |
| memo | ut_memo | 备注 |
| zxbz | ut_bz | 0 :中（中医诊断）1:西（西医诊断）标志 |

---

## BQ_YS_BASSK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssmc | ut_mc32 | 手术名称 |
| 🔗 ysdm | ut_czyh | 主刀医生 |
| ysdm1 | ut_czyh | 手术一助 |
| ysdm2 | ut_czyh | 手术二助 |
| ysdm3 | ut_czyh | 麻醉医师 |
| 📅 ssrq | ut_rq16 | 手术日期 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| mzmc | ut_mc32 | 麻醉名称 |
| qkdj | ut_dm2 | 切口愈合等级 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_BABYSYK

**用途**: 新生儿首页


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_syxh | 婴儿首页序号 |
| 🔑 syxh | ut_syxh | 母亲首页序号 |
| tc | int | 胎次 |
| cc | int | 产次 |
| tb | int | 胎别 |
| plcd | int | 会阴破裂程度 |
| jsry | ut_czyh | 接生者 |
| sex | ut_sex | 性别 |
| yepf | ut_sl10 | 评分 |
| tz | ut_sl10 | 出生体重 |
| sc | ut_sl10 | 出生身长 |
| birth | ut_rq16 | 出生时间 |
| ccqk | ut_dm2 | 产出情况 |
| fmqk | ut_dm2 | 分娩情况(字典类别6) |
| cyqk | ut_dm2 | 出院情况(字典类别8) |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_DMZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| dmlb | ut_dm2 | 代码类别 |
| 🔑 id | ut_dm2 | 标准编码 |
| name | ut_mc32 | 代码名称 |
| py | ut_py | 输入代码 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_YS_BLTLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| 📅 tlrq | ut_rq16 | 讨论日期 |
| tldd | ut_mc64 | 讨论地点 |
| zcry | ut_czyh | 主持人 |
| cjry | ut_mc64 | 参加人员 |
| tltm | ut_mc64 | 讨论题目 |
| tlnr | text | 讨论内容 |
| batl | text | 病案讨论 |
| jlry | ut_czyh | 记录人员 |
| czyh | ut_czyh | 操作员 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| memo | ut_memo | 备注 |
| cjryzw | text | - |
| yexh | ut_syxh | - |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_JBJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 jbrq | ut_rq16 | 交班日期 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| zbry | ut_czyh | 值班人员 |
| 📅 zbrq | ut_rq16 | 值班日期 |
| zbnr | text | 值班内容 |
| jbry | ut_czyh | 交班人员 |
| jblb | ut_bz | 交班类别0医生交班，1护士交班 |
| jbnr | text | 接班内容 |
| memo | ut_memo | 备注 |
| xybry | ut_czyh | 小夜班人员 |
| 📅 xybrq | ut_rq16 | 小夜班日期 |
| xybnr | text | 小夜班内容 |
| xyblb | ut_bz | 小夜班类别 |

### 索引

`idx_jbrq`(jbrq)

---

## BQ_YS_BQTSXMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔗 tsxmdm | ut_xmdm | 特色项目代码BQ_YS_TSXM.tsxmdm |
| ord | int | 顺序(1-6)之间 |
| memo | ut_memo | 备注 |

---

## BQ_YS_TSXMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 tsxmdm | ut_xmdm | 特色项目代码 |
| tsxmmc | ut_mc32 | 特色项目名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| memo | ut_memo | 备注 |

---

## BQ_YS_TSXMDYK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 tsxmdm | ut_xmdm | 特色项目代码 |
| 🔗 xmdm | ut_xmdm | 收费项目代码 |

---

## BQ_YS_CYSQD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| qjds | numeric(4 | 请假天数 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| jhr | ut_name | 监护人 |
| sqr | ut_name | 申请人 |
| sqrgx | ut_dm4 | 与病人关系 |
| 📅 sqrq | ut_rq16 | 申请日期 |
| 📅 pzrq | ut_rq16 | 批准日期 |
| 🔗 ysdm | ut_czyh | 医生 |
| memo | ut_memo | 注释 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_CYSQMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别(0:思维状态；1情感状态；2意志行为；3对疾病认识；4原因；5其他问题) |
| notes | text | 内容 |

### 索引

`idx_xh`(xh, syxh)

---

## BQ_YS_CYSQMB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模班序号 |
| mbmc | ut_mc32 | 模班名称 |
| notes | text | 模板内容 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| czyh | ut_czyh | 输入人 |
| memo | ut_memo | 注释 |
| lb | ut_bz | 标志 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YY_TSZF

**用途**: 特殊字符


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | id |
| name | ut_mc16 | 名称 |

---

## BQ_YS_ZY

**用途**: 医生站中药明细


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cd_idm | ut_xh9 | 药品idm |
| sl | ut_sl14_3 | 数量 |
| dw | ut_unit | 单位 |
| ypyf | ut_dm4 | 用法 |
| yfmc | ut_mc32 | 用法名称 |
| lyxh | ut_xh12 | 对应于BQ_HZLYD的id |
| cfpc | ut_dm2 | 处方频次 |
| cfypyf | ut_dm2 | 处方药品用法代码 |
| yzzt | ut_memo | 医托 |
| cfxh | int | 处方序号 |
| cfts | smallint | 处方帖数,mit,广州 |
| mcjl | ut_sl10 | 每次计量,mit,广州 |
| djh | ut_sjh | 单据号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| ⚠️ jlzt | ut_bz | 纪录状态（0录入 1审核 3取消） |
| dwxs | ut_dwxs | 单位系数 |
| cfts | smallint | 处方贴数 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| fzxh | ut_xh12 | 分组序号 |
| jyfbz | ut_bz | 煎药费标志(0不收1收) |
| 📅 fyksrq | ut_rq16 | 服药开始日期 |
| 📅 fyjsrq | ut_rq16 | 服药结束日期 |
| xdfbz | ut_bz | 协定方标志 0 非协定方, 1 协定方 |
| xdfxh | ut_xh12 | 协定方序号  <>0 |
| yexh | ut_syxh | - |
| cfzt | ut_memo | 增加处方嘱托标志 |
| jzyq | ut_dm4 | 煎煮要求 |
| jyf | ut_money | 煎药费 |
| cfje | ut_money | 处方金额 |
| cxczy | ut_czyh | 撤销操作员 |
| cxsj | ut_rq16 | 撤销时间 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_YCRYJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 csrdm | ut_czyh | 陈述人代码 |
| csr | ut_mc16 | 陈述人 |
| zs | text | 主诉 |
| xbs | text | 现病史 |
| yjs | text | 月经史 |
| jhs | text | 结婚史 |
| jws | text | 既往史 |
| jzs | text | 家族史 |
| tgjc | text | 体格检查 |
| yyfy | ut_bz | 营养发育 |
| tpf | ut_mc16 | 皮肤 |
| twg | ut_mc16 | 五官 |
| txz | ut_mc16 | 心脏 |
| tgz | ut_mc16 | 肝 |
| tsz | ut_mc16 | 四肢 |
| tgg | ut_mc16 | 宫高 |
| tjzx | ut_mc16 | 甲状腺 |
| tfz | ut_mc16 | 肺 |
| tpz | ut_mc16 | 脾 |
| tjz | ut_mc16 | 脊柱 |
| ttxy | ut_mc16 | 胎心音 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| 🔗 jlrdm | ut_czyh | 记录人代码 |
| jlr | ut_mc16 | 记录人 |
| memo | ut_memo | 备注 |

---

## BQ_YS_YCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 zddm | ut_zddm | - |
| zdmc | ut_mc64 | 诊断 |
| tw | ut_mc16 | 胎位 |
| sssj | ut_rq16 | 手术时间 |
| ff | ut_mc64 | 方法及药物名称 |
| jl | ut_mc16 | 剂量 |
| fzff | ut_mc64 | 辅助方法 |
| szqk | ut_mc64 | 术中情况 |
| 🔗 szdm | ut_czyh | 术者 |
| shfy | text | 术后反应 |
| qt | text | 其他 |
| fmgc | text | 分娩过程 |
| bz | text | 备注 |
| 🔗 jszdm | ut_czyh | 接生者代码 |
| jsz | ut_mc16 | 接生者 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| 🔗 jlrdm | ut_czyh | 记录人代码 |
| jlr | ut_mc16 | 记录人 |
| memo | ut_memo | 记录备注 |
| yexh | ut_syxh | - |

---

## BQ_YS_RGLCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| tc | ut_sl10 | 胎次 |
| cc | ut_sl10 | 产次 |
| gqbs | text | 过去病史 |
| yjs | text | 月经史 |
| fkjc | text | 妇科检查 |
| ssjg | text | 手术经过 |
| ssmc | text | 手术名称 |
| gjkz | text | 宫颈扩张 |
| gqsd | text | 宫颈深度 |
| szyy | text | 术中用药 |
| sscxl | ut_sl10 | 术时出血量 |
| ptzz | ut_sl10 | 胚胎组织 |
| bz | text | 备注 |
| ssz | ut_mc16 | 术者 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| 🔗 jlrdm | ut_czyh | 记录人代码 |
| jlr | ut_mc16 | 记录人 |
| memo | ut_memo | 备注 |

---

## SS_MZXYS

**用途**: 麻醉协议书


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号同ss_ssdjk中的xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| asa | ut_mc16 | Asa |
| sqzd | ut_zddm | 术前诊断 |
| mz | ut_xmdm | 麻醉代码 |
| ss | ut_xmdm | 手术代码 |
| bsjyc | text | 病史及异常 |
| yyjbfz | ut_mc64 | 意外及并发症,情况有18种，每种之间用逗号分开 |
| js | ut_mc16 | 家属签字 |
| thys | ut_czyh | 谈话医生 |
| 📅 rq | ut_rq16 | 日期 |
| jlr | ut_czyh | 记录人 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| memo | ut_memo | memo字段用来保存“其它”信息 |
| ybrgx | ut_name | 与病人关系 |
| 🔗 xxdm | ut_dm2 | 血型代码(YY_XXDMK) |

---

## BQ_YS_SXZLTYS

**用途**: 输血治疗同意书


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| sxmd | ut_mc64 | 输血目的 |
| ywsxs | ut_zt | 有无输血史 |
| yun | ut_zt | 孕 |
| chan | ut_zt | 产 |
| sxcf | ut_mc64 | 输血成份 |
| lczd | ut_zddm | 临床诊断 |
| alt | ut_mc16 | Alt |
| hbsag | ut_mc16 | HBsAg |
| antihbs | ut_mc16 | Anti-HBs |
| hbeag | ut_mc16 | HBeAg |
| antihbe | ut_mc16 | Anti-HBe |
| antihbc | ut_mc16 | Anti-HBc |
| antihcv | ut_mc16 | Anti-Hcv |
| antihiv | ut_mc16 | Anti-HIV1/2 |
| md | ut_mc16 | 梅毒 |
| br | ut_mc16 | 病人或监护人签字 |
| 📅 brqzrq | ut_rq16 | 病人签字日期 |
| 🔗 ysdm | ut_czyh | 医生 |
| 📅 ysqzrq | ut_rq16 | 医生签字日期 |
| memo | ut_memo | 备注 |

### 索引

`idx_syxh`(syxh)

---

## BQ_YS_JSZQTYS

**用途**: 家属知情同意书(精神病人)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| smzz | ut_mc32 | 生命症状现在是从1..9,如有则在smzz中加上对应的数字,症关之间用逗号分开 |
| smqk | ut_mc32 | 生命情况现在是从1..8,如有则在smqk中加上对应的数字,情况之间用逗号分开 |
| flwt | ut_mc32 | 法律问题1..5,如有则在flwt中加上对应的数字,问题之间用逗号分开 |
| jhr | ut_mc32 | 监护人 |
| jhrgx | ut_dm2 | 监护人关系 |
| jhrdh | ut_mc16 | 监护人电话 |
| jhryjdh | ut_mc16 | 临护人永久电话 |
| jhrsfz | ut_sfzh | 监护人身份证 |
| qtjhr | ut_mc16 | 其他监护人 |
| zgys | ut_czyh | 主管医生 |
| 📅 rq | ut_rq16 | 日期 |
| jhrtw | text | 监护人提问及医生回答 |
| jlr | ut_czyh | 记录人 |
| 📅 jlrq | ut_rq16 | 记录日期 |

---

## BQ_YS_WBMBLB

**用途**: --住院医生站文本模板类别


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| bz | ut_memo | - |

---

## BQ_YS_HZJLDJ

**用途**: 病人会诊单据


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| blh | ut_blh | 住院号 |
| hzxm | ut_name | 姓名 |
| lczd | text | 临床诊断 |
| hzmd | text | 会诊目的 |
| hzlx | varchar(10) | 会诊类型 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| czy | ut_czyh | 操作员 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| bqmc | ut_mc16 | 病区名称 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| ksmc | ut_mc16 | 科室名称 |
| qqnr | text | 请求内容 |
| hznr | text | 会诊内容 |
| ⚠️ jlzt | ut_bz | 状态 |
| memo | ut_memo | 备注 |

### 索引

`idx_hzdj_syxh`(syxh), `idx_hzdj_qqrq`(qqrq)

---

## BQ_YS_BCJDJJ

**用途**: (住院)病程阶段小结


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| bcxh | int | 病程序号 BQ_YS_SCJL (xh) |
| lb | ut_bz | 标志（1:主诉内容 2:入院情况 3:治疗过程 4:转入诊断（入院诊断） 5: 目前诊断 6:下一步诊断，预期诊断） |
| zdlx | ut_bz | 诊断类型(0：非诊断，1：主诊，2：第一辅诊 3：第二辅诊、、、、) |
| notes | text | 内容[当为诊断时，存储中医诊断说明] |
| 🔗 zyzddm | ut_zddm | 中医诊断代码 |
| 🔗 xyzddm | ut_zddm | 西医诊断代码 |
| zyzdmc | ut_mc32 | 中医诊断名称 |
| xyzdmc | ut_mc32 | 西医诊断名称 |
| memo | ut_memo | 备注[当为诊断时，存储西医诊断说明] |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_MZQFSJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| ssqk | char | 手术情况(1:择期2：急诊) |
| 📅 ssrq | ut_rq16 | 手术日期 |
| sqzd | ut_zddm | 术前诊断 |
| nxss | ut_xmdm | 拟行手术 |
| tz | char | 体重 |
| xy | ut_mc16 | 血压 |
| xlcs | ut_mc16 | 心率次数 |
| mb | int | 脉搏 |
| hx | int | 呼吸 |
| tw | numeric | 体温 |
| ys | char | （意识）1:清醒2：嗜睡3：昏迷 |
| xtbs | text | 系统病史 |
| ssmzs | char | 手术麻醉史(1 :无 2：有) |
| bfz | text | 并发症 |
| gms | char | - |
| gmw | varchar | 过敏物 |
| tjb | char | 头颈部 |
| kq | ut_memo | 口腔 |
| zk | ut_memo | 张口 |
| yc | char | 牙齿 |
| xftz | text | 心肺听诊 |
| slgj | ut_memo | 视力及感觉 |
| sxzt | char | 上下肢体 |
| wzjm | char | 外周静脉 |
| jzzk | char | 脊柱状况 |
| jzzkqt | ut_memo | 脊柱其他 |
| xgnfj | char | 心功能分级 |
| xdt | text | 心电图 |
| fgn | char | 肺功能 |
| xpxt | text | 胸片或胸透 |
| ggn | char | 肝功能 |
| sgn | char | 肾功能 |
| xhxb | ut_memo | 血红蛋白 |
| hxb | ut_memo | 红细胞 |
| xxbbr | ut_memo | 红细胞比容 |
| xxb | ut_memo | 血小板 |
| cxsj | ut_rq16 | 出血时间 |
| nxsj | ut_rq16 | 凝血时间 |
| nxmsj | ut_rq16 | 凝血酶时间 |
| xj | ut_memo | 血钾 |
| xn | ut_memo | -血钠 |
| xl | ut_memo | 血氯 |
| xt | ut_memo | 血糖 |
| qtjc | text | 其他异常 |
| aga | char | aga病情估计分析 |
| mzff | char | 麻醉方法 |
| ffcs | text | 防范措施 |
| thys | ut_czyh | 谈话医生 |
| ftsj | ut_rq8 | 访谈时间 |

---

## BQ_YS_SHSFJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | - |
| 🔑 syxh | ut_syxh | 首页序号 |
| xy | ut_mc16 | 血压 |
| xl | ut_mc16 | 心率 |
| hx | int | 呼吸 |
| hltt | char | 喉咙疼痛 |
| sysy | char | 声音嘶哑 |
| exot | char | 恶心呕吐 |
| ys | char | 意识 |
| tt | char | 头痛 |
| szwl | ut_memo | 四肢无力 |
| dzl | char | 尿潴留 |
| ccd | char | 穿刺点 |
| qt | ut_memo | 其他 |
| sfys | ut_czyh | 随访医生 |
| 📅 fsrq | ut_rq8 | 随访时间 |

---

## BQ_YS_YYZDK

**用途**: 医院诊断库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 内码（通常为ICD9,保存数据时用） |
| bzbm | ut_zddm | 标准编码（现在使用的编码，只在显示代码时用） |
| name | ut_mc64 | 疾病名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| dybm | ut_zddm | 对应编码 BQ_YS_ICDM.id) |
| zlbm | ut_zddm | 肿瘤编码 BQ_YS_ZLK.bzbm) |
| tjm | ut_dm4 | 所属统计分类 BQ_YS_BZSZ.id, lb = 1) |
| nbfl | ut_dm4 | 内部分类（医院内部自定义分类） |
| bzlb | ut_dm4 | 单病种代码 BQ_YS_BZSZ.id, lb = 0) |
| qtlb | ut_bz | 其他分类（1：急性驰缓性麻痹病，2：新生儿感染疾病,3:妊娠内科合并症） |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_YS_ZLK

**用途**: 肿瘤库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 内码（通常为ICD9,保存数据时用） |
| bzbm | ut_zddm | 肿瘤编码（现在使用的编码，只在显示代码时用） |
| name | ut_mc64 | 肿瘤名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_YS_SYJBK

**用途**: 首页基本库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 yydm | ut_dm12 | 医院代码 |
| bahm | ut_name | 病案号 |
| zyhm | ut_blh | 住院号码 |
| brxm | ut_name | 病人姓名 |
| py | ut_py | 拼音（病人姓名缩写） |
| wb | ut_py | 五笔（病人姓名缩写） |
| brxz | ut_dm4 | 病人性质（即 医疗付款方式）（BQ_YS_DMZDK.id, lb = 1） |
| brly | ut_dm4 | 病人来源（BQ_YS_DMZDK.id, lb = 2） |
| rycs | int | 入院次数 |
| brxb | ut_sex | 病人性别(性别都直接保存中文 男、女、未知，但保留对应的代码字典)（BQ_YS_DMZDK.id, lb = 3） |
| csny | ut_rq8 | 出生年月日 |
| brnl | int | 病人年龄（实际的年龄，格式为YYYYMMDD，YYYY表示年的数值，MM表示月的数值，DD表示日的数值） |
| xsnl | ut_name | 显示年龄（根据实际情况显示的年龄，如XXX年，XX月XX天，XX天） |
| sfzh | ut_sfzh | 身份证号 |
| hyzk | ut_dm4 | 婚姻状况（BQ_YS_DMZDK.id, lb = 4） |
| 🔗 zydm | ut_dm4 | 职业代码（YY_ZYDMK.id） |
| 🔗 sfdm | ut_dqdm | 省(市)代码(YY_DQDMK.id, lb = 0) |
| 🔗 qxdm | ut_dqdm | 区(县)代码(YY_DQDMK.id, lb = 1) |
| 🔗 mzdm | ut_dm4 | 民族代码(YY_MZDMK.id) |
| 🔗 gjdm | ut_dm4 | 国籍代码(YY_GJDMK.id) |
| gzdw | ut_ybdwdm | 工作单位(YY_YBDWBMK.id) |
| dwdz | ut_mc64 | 单位地址 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| hkdz | ut_mc64 | 户口地址 |
| hkdh | ut_mc16 | 户口电话 |
| hkyb | ut_mc16 | 户口邮编 |
| lxrm | ut_name | 联系人名 |
| lxgx | ut_dm4 | 联系关系(YY_SHGXK.id) |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| sbkh | ut_cardno | 社保卡号 |
| bxkh | ut_cardno | 保险卡号 |
| qtkh | ut_cardno | 其他卡号 |
| ryqk | ut_dm4 | 入院时病情（BQ_YS_DMZDK.id, lb = 5） |
| ryks | ut_ksdm | 入院科室(YY_KSBMK.id) |
| rybq | ut_ksdm | 入院病区(ZY_BQDMK.id) |
| rych | ut_cwdm | 入院床号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| zkcs | int | 转科次数 |
| zkks | ut_ksdm | 转科科室(YY_KSBMK.id) |
| zkbq | ut_ksdm | 转科病区(ZY_BQDMK.id) |
| zkch | ut_cwdm | 转科床号 |
| 📅 zkrq | ut_rq16 | 转科日期 |
| cyks | ut_ksdm | 出院科室(YY_KSBMK.id) |
| cybq | ut_ksdm | 出院病区(ZY_BQDMK.id) |
| cych | ut_cwdm | 出院床号 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| zyts | int | 住院天数 |
| sqts | int | 术前天数 |
| shts | int | 术后天数 |
| mzzd | ut_zddm | 门诊诊断 BQ_YS_YYZDK.id) |
| ryzd | ut_zddm | 入院诊断 BQ_YS_YYZDK.id) |
| 📅 qzrq | ut_rq8 | 确诊日期 |
| qzts | int | 确诊天数 |
| qzlx | ut_bz | 确诊类型（BQ_YS_DMZDK.id, lb = 7） |
| zyzd | ut_zddm | 主要诊断 BQ_YS_YYZDK.id) |
| zljg | ut_dm4 | 主诊断治疗结果（BQ_YS_DMZDK.id, lb = 8） |
| bfz | ut_zddm | 并发症  BQ_YS_YYZDK.id) |
| bfjg | ut_dm4 | 并发症结果（BQ_YS_DMZDK.id, lb = 8） |
| yndygr | ut_zddm | 院内第一感染 BQ_YS_YYZDK.id) |
| dygrjg | ut_dm4 | 第一感染结果（BQ_YS_DMZDK.id, lb = 8） |
| yndegr | ut_zddm | 院内第二感染 BQ_YS_YYZDK.id) |
| degrjg | ut_dm4 | 第二感染结果（BQ_YS_DMZDK.id, lb = 8） |
| sszd | ut_zddm | 损伤中毒 BQ_YS_SSZDK.id) |
| zlbm | ut_zddm | 肿瘤编码 BQ_YS_ZLK.id) |
| blzd | ut_zddm | 病理诊断（BQ_YS_YYZDK.id） |
| blbh | ut_name | 病理编号（直接输入） |
| gmyw | ut_mc64 | 过敏药物（BQ_YS_DMZDK.id, lb = 10）（内容多选，最多3个，代码加','隔开） |
| 🔗 xxdm | ut_dm4 | 血型代码(YY_XXDMK.id) |
| qjcs | int | 抢救次数 |
| cgcs | int | 成功次数 |
| grcs | int | 感染次数 |
| szqk | int | 随诊情况(1：有随诊；2：否) |
| szqx | int | 随诊期限(随诊的时间长度) |
| szdw | ut_dm4 | 随诊单位（BQ_YS_DMZDK.id, lb = 11） |
| sjbl | ut_bz | 示教病历（1：有；2：否） |
| kybl | ut_bz | 科研病历（1：有；2：否） |
| crbg | ut_bz | 传染报告(1：有；2：否) |
| zlbg | ut_bz | 肿瘤报告（1：有；2：否） |
| xssw | ut_bz | 新生死亡（新生儿死亡报告）（1：是；2：否） |
| cfsw | ut_bz | 产妇死亡（孕产妇死亡报告）（1：是；2：否） |
| bazl | ut_dm4 | 病案质量（BQ_YS_DMZDK.id, lb = 16） |
| tbsy | ut_dm12 | 特别索引（最多选两个，用“,”隔开）（BQ_YS_DMZDK.id, lb = 9） |
| mcfh | ut_dm4 | 门出符合（BQ_YS_DMZDK.id, lb = 12）(1-符合,2-不符合,3-未知) |
| rcfh | ut_dm4 | 入出符合（BQ_YS_DMZDK.id, lb = 12） |
| qhfh | ut_dm4 | 手术前后符合（BQ_YS_DMZDK.id, lb = 12） |
| blfh | ut_dm4 | 病理符合（BQ_YS_DMZDK.id, lb = 12） |
| fsfh | ut_dm4 | 放射符合（BQ_YS_DMZDK.id, lb = 12） |
| ctfh | ut_dm4 | CT符合（BQ_YS_DMZDK.id, lb = 12） |
| sjqk | ut_bz | 尸检情况（1：有；2：否） |
| zlff | ut_mc32 | 治疗方法（BQ_YS_DMZDK.id, lb = 13）（内容多选，最多4个，' ' 加代码加','隔开） |
| qjff | ut_dm4 | 抢救方法（BQ_YS_DMZDK.id, lb = 14） |
| cyfs | ut_dm4 | 出院方式（BQ_YS_DMZDK.id, lb = 15） |
| sxqk | ut_bz | 输血情况（1：是；2：否） |
| sxfy | ut_bz | 输血反应（1：有；2：无） |
| sxpz1 | int | 输血品种1（红细胞，单位） |
| sxpz2 | int | 输血品种2（血小板，袋） |
| sxpz3 | int | 输血品种3（血浆，ml） |
| sxpz4 | int | 输血品种4（全血,ml） |
| sxpz5 | int | 输血品种5（其他,ml） |
| sycs | int | 输液次数 |
| syfy | int | 输液反应（1：有；2：无） |
| rsmdsc | ut_bz | 妊娠梅毒筛查（1：有；2：无） |
| mzys | ut_czyh | 门诊医生(VW_YSK.id, 除操作人员，医生等都从VW_YSK走) |
| zyys | ut_czyh | 住院医生 |
| zzys | ut_czyh | 主治医生 |
| zrys | ut_czyh | 主任医生 |
| kzr | ut_czyh | 科主任 |
| jxys | ut_czyh | 进修医师 |
| sxys1 | ut_czyh | 研究生实习医师 |
| sxys2 | ut_czyh | 实习医师 |
| bmy | ut_czyh | 编码员 |
| zkys | ut_czyh | 质控医师 |
| zkhs | ut_czyh | 质控护士 |
| 📅 barq | ut_rq8 | 质控日期 |
| zlry | ut_czyh | 整理人员 |
| hsz | ut_czyh | 护士长 |
| ssbz | ut_bz | 手术标志（1：是；2：否） |
| sfbrbz | ut_bz | 是否病人标志（1：是；2：否） |
| hy1 | ut_dm4 | 化验1(HBsAg)（BQ_YS_DMZDK.id, lb = 17） |
| hy2 | ut_dm4 | 化验2(HCV-Ab)（BQ_YS_DMZDK.id, lb = 17） |
| hy3 | ut_dm4 | 化验3(HIV-Ab)（BQ_YS_DMZDK.id, lb = 17） |
| rhjy | ut_dm4 | Rh检验（BQ_YS_DMZDK.id, lb = 17） |
| dyczl | ut_bz | 手术、治疗、检查、诊断本院第一例（1：是；2：否） |
| wysfzl | ut_bz | 入院前是否经外院治疗(1：有；2：无） |
| rytj | ut_dm4 | 入院途径（BQ_YS_DMZDK.id, lb = 6） |
| cyfs_zy | ut_dm4 | 出院方式（BQ_YS_DMZDK.id, lb = 19）(1.常规2.自动3.转院) |
| zllb | ut_dm4 | 治疗类别（BQ_YS_DMZDK.id, lb = 20）( 1.中2.西3.中西) |
| zzzyzj | ut_dm4 | 自制中药制剂（1：有；2：无） |
| mzzd_zy | ut_zddm | 门诊诊断(中医) BQ_YS_ZYZDK.id) |
| mzzh_zy | ut_zddm | 门诊症候（中医） BQ_YS_ZYZDK.id) |
| ryzd_zy | ut_zddm | 入院诊断（中医） BQ_YS_ZYZDK.id) |
| ryzh_zy | ut_zddm | 入院症候（中医） BQ_YS_ZYZDK.id) |
| zyzd_zy | ut_zddm | 主要诊断（中医）－主病 BQ_YS_ZYZDK.id) |
| zyzz_zy | ut_zddm | 主要主证（中医） BQ_YS_ZYZDK.id) |
| zgqk_zy | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |
| mcfh_zy | ut_dm4 | 门出符合情况(中医)（BQ_YS_DMZDK.id, lb = 12） |
| rcfh_zy | ut_dm4 | 入出符合情况(中医)（BQ_YS_DMZDK.id, lb = 12） |
| qjff_zy | ut_dm4 | 抢救方法（中医）（BQ_YS_DMZDK.id, lb = 20）(1.中2.西3.中西) |
| zywz | ut_bz | 住院危重（住院期间出现危重）(1：是；2：否) |
| zyjz | ut_bz | 住院急症（住院期间出现急症）(1：是；2：否) |
| zyyn | ut_bz | 住院疑难（住院期间出现疑难情况）(1.是2.否) |
| swzd | ut_zddm | 死亡诊断（中医专用）（BQ_YS_YYZDK.id） |
| zfy | ut_money | 总费用(住院费) |
| cwf | ut_money | 床位费 |
| xyf | ut_money | 西药费 |
| chengyf | ut_money | （中）成药费 |
| caoyf | ut_money | （中）草药费 |
| jcf | ut_money | 检查费 |
| zhilf | ut_money | 治疗费 |
| zhenlf | ut_money | 诊疗费 |
| fsf | ut_money | 放射费 |
| ssf | ut_money | 手术费 |
| hyf | ut_money | 化验费 |
| hlf | ut_money | 护理费 |
| sxf | ut_money | 输血费 |
| syf | ut_money | 输氧费 |
| jsf | ut_money | 接生费 |
| pcf | ut_money | 陪床费 |
| mzf | ut_money | 麻醉费 |
| yef | ut_money | 婴儿费 |
| qtf1 | ut_money | 其他费1 |
| qtf2 | ut_money | 其他费2 |
| qtf3 | ut_money | 其他费3 |
| gsrxm | ut_name | 供史人姓名 |
| gsrgx | ut_dm4 | 供史人关系(YY_SHGXK.id) |
| xjkkcd | ut_dm4 | 详尽可靠程度（BQ_YS_DMZDK.id, lb = 21） |
| whcd | ut_dm4 | 文化程度（精神专用）（BQ_YS_DMZDK.id, lb = 25） |
| jsyc | ut_zddm | 精神遗传（BQ_YS_JSYCK.id） |
| qbyy | ut_mc32 | 起病诱因（BQ_YS_DMZDK.id, lb = 22）（内容多选，最多3个，代码加','隔开） |
| lczz | ut_mc32 | 临床症状（BQ_YS_DMZDK.id, lb = 23）（内容多选，最多5个，代码加','隔开） |
| cyyy | ut_dm4 | 出院原因（BQ_YS_DMZDK.id, lb = 24） |
| cyzz | ut_mc64 | 出院症状（BQ_YS_DMZDK.id, lb = 23）（内容多选，最多5个，代码加','隔开） |
| swyy | ut_dm4 | 死亡原因（精神专用）（BQ_YS_DMZDK.id, lb = 36） |
| jccs | int | 检查次数(孕妇产前) |
| chcx | int | 产后出血(出血量，单位 毫升) |
| yebz | ut_bz | 婴儿标志（1：是；2：否） |
| yetb | ut_bz | 婴儿胎别(本次生产是几胞胎) |
| yetc | ut_bz | 婴儿胎次(本次生产是产妇第几次怀孕) |
| cfcc | ut_bz | 产妇产次（本次生产是产妇第几次生产） |
| plqk | ut_dm4 | 破裂情况（BQ_YS_DMZDK.id, lb = 31） |
| cfys | ut_dm4 | 产妇羊水（BQ_YS_DMZDK.id, lb = 37） |
| cfxy | ut_dm4 | 产妇血压（BQ_YS_DMZDK.id, lb = 38） |
| cfyz | int | 产妇孕周（单位周） |
| jsys | ut_czyh | 接生医生 |
| jbxz | ut_dm4 | 疾病性质 （BQ_YS_DMZDK.id, lb = 40） |
| ynzd | ut_dm4 | 院内诊断 （BQ_YS_DMZDK.id, lb = 99） |
| ⚠️ jlzt | ut_bz | 记录状态（0：正常；1：停用；2：已审核） |
| 📅 srrq | ut_rq16 | 输入病案日期 |
| czyid | ut_czyh | 操作员id号 |
| shry | ut_czyh | 审核人员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| qybah | ut_name | 前一病案号 |
| scqz | ut_dm2 | 首次确诊(1：是；2：否) |
| ckbz | ut_dm2 | 产科标志(1：是；2：否) |
| srss | ut_bz | 三日手术标志（1：是；2：否） |
| ctph | ut_dm12 | CT片号 |
| xph | ut_dm12 | X片号 |
| sbbz | integer | 上报标志,1:未上报；2：已上报 |
| his_syxh | ut_syxh | HIS系统病人syxh |
| qt01 | ut_memo | 其他补充字段qt01-qt10 |
| qt02 | ut_memo | - |
| qt03 | ut_memo | - |
| qt04 | ut_memo | - |
| qt05 | ut_memo | - |
| qt06 | ut_memo | - |
| qt07 | ut_memo | - |
| qt08 | ut_memo | - |
| qt09 | ut_memo | - |
| qt10 | ut_memo | - |
| bfzjg | ut_memo | 并发症结果 |
| qt0 | ut_money | 备用金额字段qt0 |
| qt1 | ut_money | 备用金额字段qt1 |
| qt2 | ut_money | 备用金额字段qt2 |
| qt3 | ut_money | 备用金额字段qt3 |
| qt4 | ut_money | 备用金额字段qt4 |
| qt5 | ut_money | 备用金额字段qt5 |
| qt6 | ut_money | 备用金额字段qt6 |
| qt7 | ut_money | 备用金额字段qt7 |
| qt8 | ut_money | 备用金额字段qt8 |
| qt9 | ut_money | 备用金额字段qt9 |
| sxpz1 | ut_sl10 | 输血品种1（红细胞，单位） |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_YS_SYSSK

**用途**: 首页手术库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| ssxh | ut_bz | 手术序号(第几个手术) |
| 📅 ssrq | ut_rq16 | 手术日期 |
| 🔗 ssdm | ut_zddm | 手术代码 BQ_YS_SSDMK.id) |
| ssmc | ut_mc64 | 手术名称 |
| qkdj | ut_dm4 | 切口等级（BQ_YS_DMZDK.id, lb = 27） |
| yhlb | ut_dm4 | 愈合类别（BQ_YS_DMZDK.id, lb = 28） |
| ssys | ut_czyh | 手术医生 |
| zdys | ut_czyh | 指导医师 |
| ssyz | ut_czyh | 手术一助 |
| ssez | ut_czyh | 手术二助 |
| sqzd | ut_zddm | 术前诊断 BQ_YS_YYZDK.id) |
| shzd | ut_zddm | 术后诊断 BQ_YS_YYZDK.id) |
| yyxss | ut_bz | 医源性手术（由于医院原因导致）（1：是；2：否） |
| ssly | ut_dm4 | 手术来源（是否本院）（1：是；2：否) |
| 🔗 mzdm | ut_dm4 | 麻醉代码（BQ_YS_DMZDK.id, lb = 29） |
| mzfy | ut_dm4 | 麻醉反应（BQ_YS_DMZDK.id, lb = 30） |
| mzys | ut_czyh | 麻醉医师 |
| ssbfz | ut_zddm | 手术并发症 BQ_YS_YYZDK.id) |
| sszh | ut_bz | 手术组号（用来标记同时做的手术） |
| zcbz | ut_bz | 主次标志（每个病人只有一条为1）（1：是；2：否） |
| wcss | ut_bz | 微创手术（1：是；2：否）] |
| ssks | ut_ksdm | 手术科室 |
| ckbz | ut_bz | 产科标志 |
| create | index | - |
| create | index | - |

---

## BQ_YS_SYYEK

**用途**: 首页婴儿库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(同一胎次中第几个出生) |
| yexb | ut_sex | 婴儿性别（BQ_YS_DMZDK.id, lb = 3） |
| apg | int | APG计分 |
| yesc | ut_bz | 婴儿身长(单位 cm) |
| yetz | ut_bz | 婴儿体重(单位 g) |
| 📅 csrq | ut_rq16 | 出生日期 |
| ccqk | ut_dm4 | 产出情况（BQ_YS_DMZDK.id, lb = 32） |
| fmfs | ut_dm4 | 分娩方式（BQ_YS_DMZDK.id, lb = 33） |
| cyqk | ut_dm4 | (婴儿)出院情况（BQ_YS_DMZDK.id, lb = 34） |
| xsjb | ut_zddm | 新生（儿）疾病（BQ_YS_YYZDK.id） |
| qrsw | ut_bz | 七日死亡（1：是；2：否） |
| jc1 | ut_bz | 检查1（甲低）（1：是；2：否） |
| jc2 | ut_bz | 检查2（PKU）（1：是；2：否） |
| jc3 | ut_bz | 检查3（听力）（1：是；2：否） |
| yetx | ut_dm4 | 婴儿胎心（BQ_YS_DMZDK.id, lb = 39） |
| swsj | ut_rq16 | 死亡时间 |

---

## BQ_YS_SYYEZDK

**用途**: 首页婴儿诊断库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 BQ_YS_SYYEK.yexh) |
| zdxh | ut_bz | 诊断序号 |
| 🔗 zddm | ut_zddm | 诊断代码（BQ_YS_YYZDK.id） |
| zdmc | ut_mc32 | 诊断名称 BQ_YS_YYZDK.name) |
| zgqk | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |

---

## BQ_YS_SYZDK

**用途**: 首页诊断库（保存西医其他诊断）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zdxh | ut_bz | 诊断序号(第几个其他诊断) |
| 🔗 zddm | ut_zddm | 诊断代码 BQ_YS_YYZDK.id) |
| zdmc | ut_mc64 | 诊断名称 BQ_YS_YYZDK.name) |
| 🔗 zldm | ut_zddm | 肿瘤代码 BQ_YS_ZLK.id) |
| zlmc | ut_mc64 | 肿瘤名称 BQ_YS_ZLK.name) |
| zgqk | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |

---

## BQ_YS_SYZYZDK

**用途**: 首页中医诊断库（保存中医其他诊断）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zdxh | ut_bz | 诊断序号(第几个其他诊断) |
| 🔗 zddm | ut_zddm | 诊断代码(中医) BQ_YS_ZYZDK.id) |
| zdmc | ut_mc64 | 诊断名称(中医) BQ_YS_ZYZDK.name) |
| 🔗 zhdm | ut_zddm | 症候代码 BQ_YS_ZYZDK.id) |
| zhmc | ut_mc64 | 症候名称 BQ_YS_ZYZDK.name) |
| zgqk | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |

---

## BQ_YS_SYJSZLK

**用途**: 首页精神治疗库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zlxh | ut_bz | 治疗序号 |
| 🔗 zldm | ut_zddm | 治疗代码 BQ_YS_JSZLK.id) |
| zlmc | ut_mc64 | 治疗名称 BQ_YS_JSZLK.name) |
| zllx | ut_dm4 | 治疗疗效（BQ_YS_DMZDK.id, lb = 26） |

---

## BQ_YS_SYJSJCK

**用途**: 首页精神检查库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| jcxh | ut_bz | 检查序号 |
| 🔗 jcdm | ut_zddm | 检查代码 BQ_YS_JSJCK.id) |
| jcmc | ut_mc64 | 检查名称 BQ_YS_JSJCK.name) |

---

## BQ_YS_SYZBXXK

**用途**: 首页增补信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| cyjy | text | 出院建议（文本） |

---

## BQ_YS_LRMBK

**用途**: 录入模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| name | ut_mc32 | 模板名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| zxxh | ut_xh9 | 祖先序号（系统模板：自身序号；用户模板：祖先系统模板的序号） |
| mbbz | ut_bz | 模板标志(0：系统模板，不能停用或修改；1：用户模板) |
| memo | ut_memo | 备注 |

---

## BQ_YS_PANELSZK

**用途**: Panel设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号（BQ_YS_PANELSZK.xh） |
| caption | ut_mc32 | 名称(中文名称，表示Panel包含的内容性质) |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| name | ut_name | Panel的Name属性 |
| height | int | Panel的Height属性 |
| visible | ut_bz | Panel的Visible属性(0：可见；1：不可见) |
| taborder | ut_bz | Panel的TabOrder属性(>=0, 不能重复) |
| memo | ut_memo | 备注 |
| ntop | ut_bz | Panel的Top属性 |

---

## BQ_YS_COMPSZK

**用途**: Component设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号（BQ_YS_PANELSZK.xh） |
| name | ut_name | 控件的Name属性 |
| nleft | int | Left属性（坐标都是相对于父控件的坐标） |
| ntop | int | Top属性 |
| height | int | Height属性 |
| width | int | Width属性 |
| parent | ut_name | 所属父控件的名称 |
| taborder | ut_bz | TabOrder属性(>=0, 属于同一父控件时不能重复) |
| classtype | ut_memo | 控件的类型 |
| memo | ut_memo | 备注 |

---

## BQ_YS_SYJBK_T

**用途**: 首页基本库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 yydm | ut_dm12 | 医院代码 |
| bahm | ut_name | 病案号 |
| zyhm | ut_blh | 住院号码 |
| brxm | ut_name | 病人姓名 |
| py | ut_py | 拼音（病人姓名缩写） |
| wb | ut_py | 五笔（病人姓名缩写） |
| brxz | ut_dm4 | 病人性质（即 医疗付款方式）（BQ_YS_DMZDK.id, lb = 1） |
| brly | ut_dm4 | 病人来源（BQ_YS_DMZDK.id, lb = 2） |
| rycs | int | 入院次数 |
| brxb | ut_sex | 病人性别(性别都直接保存中文 男、女、未知，但保留对应的代码字典)（BQ_YS_DMZDK.id, lb = 3） |
| csny | ut_rq8 | 出生年月日 |
| brnl | int | 病人年龄（实际的年龄，格式为YYYYMMDD，YYYY表示年的数值，MM表示月的数值，DD表示日的数值） |
| xsnl | ut_name | 显示年龄（根据实际情况显示的年龄，如XXX年，XX月XX天，XX天） |
| sfzh | ut_sfzh | 身份证号 |
| hyzk | ut_dm4 | 婚姻状况（BQ_YS_DMZDK.id, lb = 4） |
| 🔗 zydm | ut_dm4 | 职业代码（YY_ZYDMK.id） |
| 🔗 sfdm | ut_dqdm | 省(市)代码(YY_DQDMK.id, lb = 0) |
| 🔗 qxdm | ut_dqdm | 区(县)代码(YY_DQDMK.id, lb = 1) |
| 🔗 mzdm | ut_dm4 | 民族代码(YY_MZDMK.id) |
| 🔗 gjdm | ut_dm4 | 国籍代码(YY_GJDMK.id) |
| gzdw | ut_ybdwdm | 工作单位(YY_YBDWBMK.id) |
| dwdz | ut_mc64 | 单位地址 |
| dwdh | ut_mc16 | 单位电话 |
| dwyb | ut_mc16 | 单位邮编 |
| hkdz | ut_mc64 | 户口地址 |
| hkdh | ut_mc16 | 户口电话 |
| hkyb | ut_mc16 | 户口邮编 |
| lxrm | ut_name | 联系人名 |
| lxgx | ut_dm4 | 联系关系(YY_SHGXK.id) |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| lxyb | ut_mc16 | 联系邮编 |
| sbkh | ut_cardno | 社保卡号 |
| bxkh | ut_cardno | 保险卡号 |
| qtkh | ut_cardno | 其他卡号 |
| ryqk | ut_dm4 | 入院时病情（BQ_YS_DMZDK.id, lb = 5） |
| ryks | ut_ksdm | 入院科室(YY_KSBMK.id) |
| rybq | ut_ksdm | 入院病区(ZY_BQDMK.id) |
| rych | ut_cwdm | 入院床号 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| zkcs | int | 转科次数 |
| zkks | ut_ksdm | 转科科室(YY_KSBMK.id) |
| zkbq | ut_ksdm | 转科病区(ZY_BQDMK.id) |
| zkch | ut_cwdm | 转科床号 |
| 📅 zkrq | ut_rq16 | 转科日期 |
| cyks | ut_ksdm | 出院科室(YY_KSBMK.id) |
| cybq | ut_ksdm | 出院病区(ZY_BQDMK.id) |
| cych | ut_cwdm | 出院床号 |
| 📅 cyrq | ut_rq16 | 出院日期 |
| zyts | int | 住院天数 |
| sqts | int | 术前天数 |
| shts | int | 术后天数 |
| mzzd | ut_zddm | 门诊诊断 BQ_YS_YYZDK.id) |
| ryzd | ut_zddm | 入院诊断 BQ_YS_YYZDK.id) |
| 📅 qzrq | ut_rq8 | 确诊日期 |
| qzts | int | 确诊天数 |
| qzlx | ut_bz | 确诊类型（BQ_YS_DMZDK.id, lb = 7） |
| zyzd | ut_zddm | 主要诊断 BQ_YS_YYZDK.id) |
| zljg | ut_dm4 | 主诊断治疗结果（BQ_YS_DMZDK.id, lb = 8） |
| bfz | ut_zddm | 并发症  BQ_YS_YYZDK.id) |
| bfjg | ut_dm4 | 并发症结果（BQ_YS_DMZDK.id, lb = 8） |
| yndygr | ut_zddm | 院内第一感染 BQ_YS_YYZDK.id) |
| dygrjg | ut_dm4 | 第一感染结果（BQ_YS_DMZDK.id, lb = 8） |
| yndegr | ut_zddm | 院内第二感染 BQ_YS_YYZDK.id) |
| degrjg | ut_dm4 | 第二感染结果（BQ_YS_DMZDK.id, lb = 8） |
| sszd | ut_zddm | 损伤中毒 BQ_YS_SSZDK.id) |
| zlbm | ut_zddm | 肿瘤编码 BQ_YS_ZLK.id) |
| blzd | ut_zddm | 病理诊断（BQ_YS_YYZDK.id） |
| blbh | ut_name | 病理编号（直接输入） |
| gmyw | ut_mc64 | 过敏药物（BQ_YS_DMZDK.id, lb = 10）（内容多选，最多3个，代码加','隔开） |
| 🔗 xxdm | ut_dm4 | 血型代码(YY_XXDMK.id) |
| qjcs | int | 抢救次数 |
| cgcs | int | 成功次数 |
| grcs | int | 感染次数 |
| szqk | int | 随诊情况(1：有随诊；2：否) |
| szqx | int | 随诊期限(随诊的时间长度) |
| szdw | ut_dm4 | 随诊单位（BQ_YS_DMZDK.id, lb = 11） |
| sjbl | ut_bz | 示教病历（1：有；2：否） |
| kybl | ut_bz | 科研病历（1：有；2：否） |
| crbg | ut_bz | 传染报告(1：有；2：否) |
| zlbg | ut_bz | 肿瘤报告（1：有；2：否） |
| xssw | ut_bz | 新生死亡（新生儿死亡报告）（1：是；2：否） |
| cfsw | ut_bz | 产妇死亡（孕产妇死亡报告）（1：是；2：否） |
| bazl | ut_dm4 | 病案质量（BQ_YS_DMZDK.id, lb = 16） |
| tbsy | ut_dm12 | 特别索引（最多选两个，用“,”隔开）（BQ_YS_DMZDK.id, lb = 9） |
| mcfh | ut_dm4 | 门出符合（BQ_YS_DMZDK.id, lb = 12）(1-符合,2-不符合,3-未知) |
| rcfh | ut_dm4 | 入出符合（BQ_YS_DMZDK.id, lb = 12） |
| qhfh | ut_dm4 | 手术前后符合（BQ_YS_DMZDK.id, lb = 12） |
| blfh | ut_dm4 | 病理符合（BQ_YS_DMZDK.id, lb = 12） |
| fsfh | ut_dm4 | 放射符合（BQ_YS_DMZDK.id, lb = 12） |
| ctfh | ut_dm4 | CT符合（BQ_YS_DMZDK.id, lb = 12） |
| sjqk | ut_bz | 尸检情况（1：有；2：否） |
| zlff | ut_mc32 | 治疗方法（BQ_YS_DMZDK.id, lb = 13） |
| qjff | ut_dm4 | 抢救方法（BQ_YS_DMZDK.id, lb = 14） |
| cyfs | ut_dm4 | 出院方式（BQ_YS_DMZDK.id, lb = 15） |
| sxqk | ut_bz | 输血情况（1：是；2：否） |
| sxfy | ut_bz | 输血反应（1：有；2：无） |
| sxpz1 | int | 输血品种1（红细胞，单位） |
| sxpz2 | int | 输血品种2（血小板，袋） |
| sxpz3 | int | 输血品种3（血浆，ml） |
| sxpz4 | int | 输血品种4（全血,ml） |
| sxpz5 | int | 输血品种5（其他,ml） |
| sycs | int | 输液次数 |
| syfy | int | 输液反应（1：有；2：无） |
| rsmdsc | ut_bz | 妊娠梅毒筛查（1：有；2：无） |
| mzys | ut_czyh | 门诊医生(VW_YSK.id, 除操作人员，医生等都从VW_YSK走) |
| zyys | ut_czyh | 住院医生 |
| zzys | ut_czyh | 主治医生 |
| zrys | ut_czyh | 主任医生 |
| kzr | ut_czyh | 科主任 |
| jxys | ut_czyh | 进修医师 |
| sxys1 | ut_czyh | 研究生实习医师 |
| sxys2 | ut_czyh | 实习医师 |
| bmy | ut_czyh | 编码员 |
| zkys | ut_czyh | 质控医师 |
| zkhs | ut_czyh | 质控护士 |
| 📅 barq | ut_rq8 | 质控日期 |
| zlry | ut_czyh | 整理人员 |
| hsz | ut_czyh | 护士长 |
| ssbz | ut_bz | 手术标志（1：是；2：否） |
| sfbrbz | ut_bz | 是否病人标志（1：是；2：否） |
| hy1 | ut_dm4 | 化验1(HBsAg)（BQ_YS_DMZDK.id, lb = 17） |
| hy2 | ut_dm4 | 化验2(HCV-Ab)（BQ_YS_DMZDK.id, lb = 17） |
| hy3 | ut_dm4 | 化验3(HIV-Ab)（BQ_YS_DMZDK.id, lb = 17） |
| rhjy | ut_dm4 | Rh检验（BQ_YS_DMZDK.id, lb = 17） |
| dyczl | ut_bz | 手术、治疗、检查、诊断本院第一例（1：是；2：否） |
| wysfzl | ut_bz | 入院前是否经外院治疗(1：有；2：无） |
| rytj | ut_dm4 | 入院途径（BQ_YS_DMZDK.id, lb = 6） |
| cyfs_zy | ut_dm4 | 出院方式（BQ_YS_DMZDK.id, lb = 19）(1.常规2.自动3.转院) |
| zllb | ut_dm4 | 治疗类别（BQ_YS_DMZDK.id, lb = 20）( 1.中2.西3.中西) |
| zzzyzj | ut_dm4 | 自制中药制剂（1：有；2：无） |
| mzzd_zy | ut_zddm | 门诊诊断(中医) BQ_YS_ZYZDK.id) |
| mzzh_zy | ut_zddm | 门诊症候（中医） BQ_YS_ZYZDK.id) |
| ryzd_zy | ut_zddm | 入院诊断（中医） BQ_YS_ZYZDK.id) |
| ryzh_zy | ut_zddm | 入院症候（中医） BQ_YS_ZYZDK.id) |
| zyzd_zy | ut_zddm | 主要诊断（中医）－主病 BQ_YS_ZYZDK.id) |
| zyzz_zy | ut_zddm | 主要主证（中医） BQ_YS_ZYZDK.id) |
| zgqk_zy | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |
| mcfh_zy | ut_dm4 | 门出符合情况(中医)（BQ_YS_DMZDK.id, lb = 12） |
| rcfh_zy | ut_dm4 | 入出符合情况(中医)（BQ_YS_DMZDK.id, lb = 12） |
| qjff_zy | ut_dm4 | 抢救方法（中医）（BQ_YS_DMZDK.id, lb = 20）(1.中2.西3.中西) |
| zywz | ut_bz | 住院危重（住院期间出现危重）(1：是；2：否) |
| zyjz | ut_bz | 住院急症（住院期间出现急症）(1：是；2：否) |
| zyyn | ut_bz | 住院疑难（住院期间出现疑难情况）(1.是2.否) |
| swzd | ut_zddm | 死亡诊断（中医专用）（BQ_YS_YYZDK.id） |
| zfy | ut_money | 总费用(住院费) |
| cwf | ut_money | 床位费 |
| xyf | ut_money | 西药费 |
| chengyf | ut_money | （中）成药费 |
| caoyf | ut_money | （中）草药费 |
| jcf | ut_money | 检查费 |
| zhilf | ut_money | 治疗费 |
| zhenlf | ut_money | 诊疗费 |
| fsf | ut_money | 放射费 |
| ssf | ut_money | 手术费 |
| hyf | ut_money | 化验费 |
| hlf | ut_money | 护理费 |
| sxf | ut_money | 输血费 |
| syf | ut_money | 输氧费 |
| jsf | ut_money | 接生费 |
| pcf | ut_money | 陪床费 |
| mzf | ut_money | 麻醉费 |
| yef | ut_money | 婴儿费 |
| qtf1 | ut_money | 其他费1 |
| qtf2 | ut_money | 其他费2 |
| qtf3 | ut_money | 其他费3 |
| gsrxm | ut_name | 供史人姓名 |
| gsrgx | ut_dm4 | 供史人关系(YY_SHGXK.id) |
| xjkkcd | ut_dm4 | 详尽可靠程度（BQ_YS_DMZDK.id, lb = 21） |
| whcd | ut_dm4 | 文化程度（精神专用）（BQ_YS_DMZDK.id, lb = 25） |
| jsyc | ut_zddm | 精神遗传（BQ_YS_JSYCK.id） |
| qbyy | ut_mc32 | 起病诱因（BQ_YS_DMZDK.id, lb = 22）（内容多选，最多3个，代码加','隔开） |
| lczz | ut_mc32 | 临床症状（BQ_YS_DMZDK.id, lb = 23）（内容多选，最多5个，代码加','隔开） |
| cyyy | ut_dm4 | 出院原因（BQ_YS_DMZDK.id, lb = 24） |
| cyzz | ut_mc64 | 出院症状（BQ_YS_DMZDK.id, lb = 23）（内容多选，最多5个，代码加','隔开） |
| swyy | ut_dm4 | 死亡原因（精神专用）（BQ_YS_DMZDK.id, lb = 36） |
| jccs | int | 检查次数(孕妇产前) |
| chcx | int | 产后出血(出血量，单位 毫升) |
| yebz | ut_bz | 婴儿标志（1：是；2：否） |
| yetb | ut_bz | 婴儿胎别(几胞胎) |
| yetc | ut_bz | 婴儿胎次(第几胎) |
| cfcc | ut_bz | 产妇产次（共生产几次） |
| plqk | ut_dm4 | 破裂情况（BQ_YS_DMZDK.id, lb = 31） |
| cfys | ut_dm4 | 产妇羊水（BQ_YS_DMZDK.id, lb = 37） |
| cfxy | ut_dm4 | 产妇血压（BQ_YS_DMZDK.id, lb = 38） |
| cfyz | int | 产妇孕周（单位周） |
| jsys | ut_czyh | 接生医生 |
| jbxz | ut_dm4 | 疾病性质 （BQ_YS_DMZDK.id, lb = 40） |
| ynzd | ut_dm4 | 院内诊断 （BQ_YS_DMZDK.id, lb = 99） |
| ⚠️ jlzt | ut_bz | 记录状态（0：正常；1：停用；2：已审核） |
| 📅 srrq | ut_rq16 | 输入病案日期 |
| czyid | ut_czyh | 操作员id号 |
| shry | ut_czyh | 审核人员 |
| 📅 shrq | ut_rq16 | 审核日期 |
| qybah | ut_name | 前一病案号 |
| scqz | ut_dm2 | 首次确诊(1：是；2：否) |
| ckbz | ut_dm2 | 产科标志(1：是；2：否) |
| srss | ut_bz | 三日手术标志（1：是；2：否） |
| ctph | ut_dm12 | CT片号 |
| xph | ut_dm12 | X片号 |
| qt0 | ut_money | 备用金额字段qt0 |
| qt1 | ut_money | 备用金额字段qt1 |
| qt2 | ut_money | 备用金额字段qt2 |
| qt3 | ut_money | 备用金额字段qt3 |
| qt4 | ut_money | 备用金额字段qt4 |
| qt5 | ut_money | 备用金额字段qt5 |
| qt6 | ut_money | 备用金额字段qt6 |
| qt7 | ut_money | 备用金额字段qt7 |
| qt8 | ut_money | 备用金额字段qt8 |
| qt9 | ut_money | 备用金额字段qt9 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_YS_SYSSK_T

**用途**: 首页手术库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| ssxh | ut_bz | 手术序号(第几个手术) |
| 📅 ssrq | ut_rq16 | 手术日期 |
| 🔗 ssdm | ut_zddm | 手术代码 BQ_YS_SSDMK.id) |
| ssmc | ut_mc64 | 手术名称 |
| qkdj | ut_dm4 | 切口等级（BQ_YS_DMZDK.id, lb = 27） |
| yhlb | ut_dm4 | 愈合类别（BQ_YS_DMZDK.id, lb = 28） |
| ssys | ut_czyh | 手术医生 |
| zdys | ut_czyh | 指导医师 |
| ssyz | ut_czyh | 手术一助 |
| ssez | ut_czyh | 手术二助 |
| sqzd | ut_zddm | 术前诊断 BQ_YS_YYZDK.id) |
| shzd | ut_zddm | 术后诊断 BQ_YS_YYZDK.id) |
| yyxss | ut_bz | 医源性手术（由于医院原因导致）（1：是；2：否） |
| ssly | ut_dm4 | 手术来源（是否本院）（1：是；2：否) |
| 🔗 mzdm | ut_dm4 | 麻醉代码（BQ_YS_DMZDK.id, lb = 29） |
| mzfy | ut_dm4 | 麻醉反应（BQ_YS_DMZDK.id, lb = 30） |
| mzys | ut_czyh | 麻醉医师 |
| ssbfz | ut_zddm | 手术并发症 BQ_YS_YYZDK.id) |
| sszh | ut_bz | 手术组号（用来标记同时做的手术） |
| zcbz | ut_bz | 主次标志（每个病人只有一条为1）（1：是；2：否） |
| wcss | ut_bz | 微创手术（1：是；2：否） |
| ssks | ut_ksdm | 手术科室 |
| ckbz | ut_bz | 产科标志 |

---

## BQ_YS_SYYEK_T

**用途**: 首页婴儿库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(同一胎次中第几个出生) |
| yexb | ut_sex | 婴儿性别（BQ_YS_DMZDK.id, lb = 3） |
| apg | int | APG计分 |
| yesc | ut_bz | 婴儿身长(单位 cm) |
| yetz | ut_bz | 婴儿体重(单位 g) |
| 📅 csrq | ut_rq16 | 出生日期 |
| ccqk | ut_dm4 | 产出情况（BQ_YS_DMZDK.id, lb = 32） |
| fmfs | ut_dm4 | 分娩方式（BQ_YS_DMZDK.id, lb = 33） |
| cyqk | ut_dm4 | (婴儿)出院情况（BQ_YS_DMZDK.id, lb = 34） |
| xsjb | ut_zddm | 新生（儿）疾病（BQ_YS_YYZDK.id） |
| qrsw | ut_bz | 七日死亡（1：是；2：否） |
| jc1 | ut_bz | 检查1（甲低）（1：是；2：否） |
| jc2 | ut_bz | 检查2（PKU）（1：是；2：否） |
| jc3 | ut_bz | 检查3（听力）（1：是；2：否） |
| yetx | ut_dm4 | 婴儿胎心（BQ_YS_DMZDK.id, lb = 39） |
| swsj | ut_rq16 | 死亡时间 |

---

## BQ_YS_SYYEZDK_T

**用途**: 首页婴儿诊断库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 BQ_YS_SYYEK.yexh) |
| zdxh | ut_bz | 诊断序号 |
| 🔗 zddm | ut_zddm | 诊断代码（BQ_YS_YYZDK.id） |
| zdmc | ut_mc32 | 诊断名称 BQ_YS_YYZDK.name) |
| zgqk | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |

---

## BQ_YS_SYZDK_T

**用途**: 首页诊断库（保存西医其他诊断）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zdxh | ut_bz | 诊断序号(第几个其他诊断) |
| 🔗 zddm | ut_zddm | 诊断代码 BQ_YS_YYZDK.id) |
| zdmc | ut_mc64 | 诊断名称 BQ_YS_YYZDK.name) |
| 🔗 zldm | ut_zddm | 肿瘤代码 BQ_YS_ZLK.id) |
| zlmc | ut_mc64 | 肿瘤名称 BQ_YS_ZLK.name) |
| zgqk | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |

---

## BQ_YS_SYZYZDK_T

**用途**: 首页中医诊断库（保存中医其他诊断）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zdxh | ut_bz | 诊断序号(第几个其他诊断) |
| 🔗 zddm | ut_zddm | 诊断代码(中医) BQ_YS_ZYZDK.id) |
| zdmc | ut_mc64 | 诊断名称(中医) BQ_YS_ZYZDK.name) |
| 🔗 zhdm | ut_zddm | 症候代码 BQ_YS_ZYZDK.id) |
| zhmc | ut_mc64 | 症候名称 BQ_YS_ZYZDK.name) |
| zgqk | ut_dm4 | 转归情况（BQ_YS_DMZDK.id, lb = 8） |

---

## BQ_YS_SYJSZLK_T

**用途**: 首页精神治疗库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zlxh | ut_bz | 治疗序号 |
| 🔗 zldm | ut_zddm | 治疗代码 BQ_YS_JSZLK.id) |
| zlmc | ut_mc64 | 治疗名称 BQ_YS_JSZLK.name) |
| zllx | ut_dm4 | 治疗疗效（BQ_YS_DMZDK.id, lb = 26） |

---

## BQ_YS_SYJSJCK_T

**用途**: 首页精神检查库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| jcxh | ut_bz | 检查序号 |
| 🔗 jcdm | ut_zddm | 检查代码 BQ_YS_JSJCK.id) |
| jcmc | ut_mc64 | 检查名称 BQ_YS_JSJCK.name) |

---

## BQ_YS_SYZBXXK_T

**用途**: 首页增补信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| cyjy | text | 出院建议（文本） |

---

## BQ_YS_ZLKMK

**用途**: 诊疗科目库（创志导数据用）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm12 | - |
| name | varchar(32) | - |
| lx | integer | 1、一级科目；2、二级科目 |
| xs | integer | 1、显示；0、不显示 |
| memo | ut_memo | - |
| def | integer | - |

---

## BQ_YS_LRMBTJK

**用途**: 录入模板条件库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 自增序号 |
| mbxh | ut_xh9 | 模板序号（BQ_YS_SYMBK.xh） |
| kjmc | ut_memo | 控件名称（BQ_YS_SYMBMXK.kjmc） |
| tjyj | varchar(255) | 条件语句 |
| dzyj | varchar(255) | 动作语句（条件成立时，执行！） |
| dzlx | ut_bz | 动作类型（0：赋值；1：校验） |

---

## BQ_YS_KJJCSZK

**用途**: 控件基础设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 自增序号 |
| kjmc | ut_name | 控件名称 |
| kjlx | ut_memo | 控件的TClass |
| dybm | ut_mc32 | 对应表名 |
| dyzd | ut_name | 对应字段 |
| xsmc | ut_mc32 | 显示名称（中文名称，显示给用户看） |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| zdlx | ut_bz | 字段类型（0：整型；1：浮点型；2：单选字符串；3：多选字符串；4：日期型） |
| zdsx | ut_bz | 只读属性（设为只读，所有属性用户都不能修改）（0：否；1：是） |
| yhkj | ut_bz | 用户可见（该控件用户是否可见）（0：否；1：是）（注：所有用户不可见的控件都会放到一个Panel上，所以此属性可暂不用） |
| xzyj | varchar(255) | 选择语句（showlist语句） |
| create | unique | - |

---

## BQ_YS_LRMBMXK

**用途**: 录入模板明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 自增序号 |
| mbxh | ut_xh9 | 模板序号（BQ_YS_PANELSZK.xh） |
| kjmc | ut_name | 控件名称（BQ_YS_KJJCSZK.kjmc） |
| yxsr | ut_bz | 允许输入（是否需要输入）（0：否；1：需要） |
| yxwk | ut_bz | 允许为空（0：否；1：是） |
| mrsrf | ut_bz | 默认输入法（是否使用默认输入法）（0：否；1：是） |
| mrz | varchar(255) | 默认值 |
| mrzlx | ut_bz | 默认值类型（0：直接赋值，如“0”、“abc”等； |
| xgzd | varchar(255) | 相关字段（保存在赋值语句中使用到本项的控件名称，用“,”隔开） |
| hint | varchar(255) | 提示 |

---

## BQ_YS_DMZDK

**用途**: 代码字典库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | ut_bz | 字典类别(类别为 0 的记录表示具体的分类) |
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| gsid | ut_dm4 | 归属代码（所属标准字典代码）（BA_BZZDK.id, lb相同） |
| def | ut_bz | 缺省值标志(0：否；1：是) |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | - |

---

## BQ_YS_SSDMK

**用途**: 手术代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 内码（通常为ICD9,保存数据时用） |
| bzbm | ut_zddm | 手术编码（现在使用的编码，只在显示代码时用） |
| name | ut_mc64 | 手术名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| bzlb | ut_dm4 | 病种类别 BQ_YS_BZSZ.id, lb = 0) |
| sslb | ut_bz | 手术类别（BA_DMZDK.id, lb = 18）（0：特大；1：中；2：小；3：大） |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_YS_TJKSK

**用途**: 统计科室库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_ksdm | 科室代码 |
| name | ut_mc32 | 科室名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| kslb | ut_bz | 科室类别 0全院 1住院 2门诊 |
| ksbz | ut_bz | 科室标志：0内科，1外科，2妇产科，3儿科，4眼科，5妇科，6产科，9其他 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |

---

## BQ_YS_BZZDK

**用途**: 标准字典库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| lb | ut_bz | 字典类别(类别为 0 的记录表示具体的分类) |
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | - |

---

## BQ_YS_ZYZDK

**用途**: 中医诊断库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 中医诊断编码 |
| name | ut_mc64 | 中医诊断名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| nbfl | ut_dm4 | 内部分类(预留字段) |
| bzlb | ut_dm4 | 所属单病种(预留字段) |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_YS_SSZDK

**用途**: 损伤中毒库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 内码（通常为ICD9,保存数据时用） |
| bzbm | ut_zddm | 损伤中毒编码（现在使用的编码，只在显示代码时用） |
| name | ut_mc64 | 损伤中毒名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| nbfl | ut_dm4 | 内部分类 |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_YS_ICDM

**用途**: 疾病诊断库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 标准编码 |
| name | ut_mc64 | 疾病名称 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| tjm | ut_dm4 | 所属统计分类 BQ_YS_BZSZ.id, lb = 1) |
| bzlb | ut_dm4 | 单病种代码 BQ_YS_BZSZ.id, lb = 0) |
| zlbm | ut_zddm | 肿瘤编码 BQ_YS_ZLK.bzbm) |
| ⚠️ jlzt | ut_bz | 记录状态(0：正常,1：停用) |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_XSEYMJZJL

**用途**: 新生儿疫苗接种库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh12 | - |
| 🔑 syxh | ut_syxh | 产妇首页序号 |
| 🔑 xh | ut_syxh | 新生儿首页序号 |
| cfxm | varchar(8) | 产妇姓名 |
| cwh | char(8) | 床位代码 |
| hbeag | varchar(8) | hbeag检测 |
| hbsag | varchar(8) | hbeag检测 |
| hk | varchar(8) | 户口 |
| hkdz | ut_memo | 户口地址 |
| xsexb | char(2) | 新生儿性别 |
| birth | ut_rq16 | 出生时间 |
| apgarpf | char(10) | apgar评分 |
| tz | ut_sl10 | 新生儿体重 |
| wzyy | ut_memo | 未种原因 |
| bz | ut_memo | 备注 |
| 📅 ygrq | ut_rq16 | 乙肝接种日期 |
| ygph | varchar(20) | 乙肝批号 |
| ygys | varchar(20) | 乙肝接种者 |
| 📅 qdbrq | ut_rq16 | 乙肝疫苗球蛋白接种日期 |
| qdbph | varchar(20) | 乙肝疫苗球蛋白批号 |
| qdbys | varchar(20) | 乙肝疫苗球蛋白接种者 |
| 📅 kjmrq | ut_rq16 | 卡介苗接种日期 |
| kjmph | varchar(20) | 卡介苗批号 |
| kjmys | varchar(20) | 卡介苗接种者 |
| lxdh | ut_mc16 | 病人联系电话 |

---

## BQ_ERHLJLD

**用途**: 婴儿病情护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| ms | ut_mc16 | 面色 |
| xrlmc | ut_mc16 | 吸入物 (入量饮食量) |
| xrljl | ut_mc32 | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 (入量治疗量) |
| xrljl2 | ut_mc32 | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3  (备用) |
| xrljl3 | ut_mc32 | 吸入物ml3 (备用) |
| xrlmc4 | ut_mc16 | 吸入物4  (备用) |
| xrljl4 | ut_mc32 | 吸入物ml4 (备用) |
| xrlmc5 | ut_mc16 | 吸入物5 (备用) |
| xrljl5 | ut_mc32 | 吸入物ml5 (备用) |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | ut_mc32 | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | ut_mc32 | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | ut_mc32 | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | ut_mc32 | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | ut_mc32 | 排出物ml5 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_ERHLJLDY

**用途**: 婴儿护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| ms | ut_mc16 | 面色 |
| xrlmc | ut_mc16 | 吸入物 (糖水) |
| xrljl | ut_mc32 | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 (奶量) |
| xrljl2 | ut_mc32 | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 (服药) |
| xrljl3 | ut_mc32 | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4  (一般治疗) |
| xrljl4 | ut_mc32 | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | ut_mc32 | 吸入物ml5 |
| pcwmc | ut_mc16 | 排出物  (呕吐质) |
| pcwjl | ut_mc32 | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 (呕吐量) |
| pcwjl2 | ut_mc32 | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | ut_mc32 | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | ut_mc32 | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | ut_mc32 | 排出物ml5 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_WZHLJLD

**用途**: 危重护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| tw | ut_mc16 | 体温 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| tx | ut_mc16 | 胎心 |
| xrlmc | ut_mc16 | 吸入物 |
| xrljl | text | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 |
| xrljl2 | text | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 |
| xrljl3 | text | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4 |
| xrljl4 | text | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | text | 吸入物ml5 |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | text | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | text | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | text | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | text | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | text | 排出物ml5 |
| ywzl | text | 药物治疗 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_TBHLJLD

**用途**: 特别护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| tw | ut_mc16 | 体温 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| tx | ut_mc16 | 胎心 |
| xrlmc | ut_mc16 | 吸入物 |
| xrljl | text | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 |
| xrljl2 | text | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 |
| xrljl3 | text | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4 |
| xrljl4 | text | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | text | 吸入物ml5 |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | text | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | text | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | text | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | text | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | text | 排出物ml5 |
| ywzl | text | 药物治疗 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_XGHLJLD

**用途**: 修改的护理记录单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 记录时间 |
| bcmc | ut_mc32 | 护理名称 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| memo | ut_memo | 备注 |
| notes | text | 护理录内容 |
| isbl | ut_bz | 1: 有不良反应,0:无不良反应 |
| bljl | ut_memo | 输液不良反应记录 |
| czyh | ut_czyh | - |
| create | clustered | - |

---

## BQ_XGWZHLJLD

**用途**: 修改的危重护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| tw | ut_mc16 | 体温 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| tx | ut_mc16 | 胎心 |
| xrlmc | ut_mc16 | 吸入物 |
| xrljl | text | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 |
| xrljl2 | text | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 |
| xrljl3 | text | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4 |
| xrljl4 | text | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | text | 吸入物ml5 |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | text | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | text | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | text | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | text | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | text | 排出物ml5 |
| ywzl | text | 药物治疗 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_XGTBHLJLD

**用途**: 修改的特别护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| tw | ut_mc16 | 体温 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| tx | ut_mc16 | 胎心 |
| xrlmc | ut_mc16 | 吸入物 |
| xrljl | text | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 |
| xrljl2 | text | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 |
| xrljl3 | text | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4 |
| xrljl4 | text | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | text | 吸入物ml5 |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | text | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | text | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | text | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | text | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | text | 排出物ml5 |
| ywzl | text | 药物治疗 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_XGERHLJLD

**用途**: 修改的婴儿病情护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| ms | ut_mc16 | 面色 |
| xrlmc | ut_mc16 | 吸入物 (入量饮食量) |
| xrljl | ut_mc32 | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 (入量治疗量) |
| xrljl2 | ut_mc32 | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3  (备用) |
| xrljl3 | ut_mc32 | 吸入物ml3 (备用) |
| xrlmc4 | ut_mc16 | 吸入物4  (备用) |
| xrljl4 | ut_mc32 | 吸入物ml4 (备用) |
| xrlmc5 | ut_mc16 | 吸入物5 (备用) |
| xrljl5 | ut_mc32 | 吸入物ml5 (备用) |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | ut_mc32 | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | ut_mc32 | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | ut_mc32 | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | ut_mc32 | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | ut_mc32 | 排出物ml5 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_XGERHLJLDY

**用途**: 修改的婴儿护理纪录单(新增)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| ms | ut_mc16 | 面色 |
| xrlmc | ut_mc16 | 吸入物 (糖水) |
| xrljl | ut_mc32 | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 (奶量) |
| xrljl2 | ut_mc32 | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 (服药) |
| xrljl3 | ut_mc32 | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4  (一般治疗) |
| xrljl4 | ut_mc32 | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | ut_mc32 | 吸入物ml5 |
| pcwmc | ut_mc16 | 排出物  (呕吐质) |
| pcwjl | ut_mc32 | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 (呕吐量) |
| pcwjl2 | ut_mc32 | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | ut_mc32 | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | ut_mc32 | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | ut_mc32 | 排出物ml5 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | text | 备注, (小结) |
| create | index | - |
| create | index | - |

---

## BQ_XGSHHLJLD

**用途**: 修改的术后护理记录单


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔑 yzxh | ut_xh12 | 医嘱序号 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| mb | ut_mc16 | 脉搏 |
| hx | ut_mc16 | 呼吸 |
| xy | ut_mc16 | 血压 |
| pcwmc | ut_mc16 | 排出物 |
| pcwjl | text | 排出物ml |
| pcwmc2 | ut_mc16 | 排出物2 |
| pcwjl2 | text | 排出物ml2 |
| pcwmc3 | ut_mc16 | 排出物3 |
| pcwjl3 | text | 排出物ml3 |
| pcwmc4 | ut_mc16 | 排出物4 |
| pcwjl4 | text | 排出物ml4 |
| pcwmc5 | ut_mc16 | 排出物5 |
| pcwjl5 | text | 排出物ml5 |
| xrlmc | ut_mc16 | 吸入物 |
| xrljl | text | 吸入物ml |
| xrlmc2 | ut_mc16 | 吸入物2 |
| xrljl2 | text | 吸入物ml2 |
| xrlmc3 | ut_mc16 | 吸入物3 |
| xrljl3 | text | 吸入物ml3 |
| xrlmc4 | ut_mc16 | 吸入物4 |
| xrljl4 | text | 吸入物ml4 |
| xrlmc5 | ut_mc16 | 吸入物5 |
| xrljl5 | text | 吸入物ml5 |
| bksm | text | 病况 |
| qmz | ut_czyh | 签名者 |
| qmzmc | ut_name | 签名者名称 |
| sjqmz | ut_czyh | 上级签名者 |
| czyh | ut_czyh | 操作员 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## BQ_YS_SQXJ

**用途**: 术前讨论、术前小结


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| jybq | text | 简要病情 |
| sqzd | text | 术前诊断: |
| sszz | text | 手术指正 |
| ssmc | text | 手术名称 |
| nsmzff | text | 拟施麻醉方法 |
| zysx | text | 注意事项 |
| sqtl | text | 术前讨论 |
| tlzcr | text | 讨论主持人 |
| ryzw | text | 参加讨论人员及专业技术职务: |
| zbqk | text | 讨论内容：术前准备情况: |
| ssfa | text | 手术方案: |
| ywcs | text | 可能出现的意外急防范措施T: |
| 📅 xjrq | ut_rq16 | 小结纪录日期 |
| jlqmr | ut_name | 记录签名人 |
| 🔗 ysdm | ut_czyh | 医生代码(上级医师) |
| ysxm | ut_name | 医生姓名 |
| 📅 czrq | ut_rq16 | 操作日期 |
| czyh | ut_czyh | 记录人(操作员号) |
| yexh | ut_syxh | 婴儿序号 |
| create | clustered | - |

---

## ZY_YS_RYPGB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| sex | ut_sex | 性别 |
| age | ut_mc16 | 年龄 |
| zymc | ut_mc16 | 职业名称 |
| mzmc | ut_mc16 | 民族 |
| jgmc | ut_mc16 | 籍贯 |
| hywh | ut_mc16 | 婚姻文化 |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| zgys | ut_mc16 | 主管医生 |
| zghs | ut_mc16 | 主管护士 |
| 📅 sjrq | ut_rq16 | 收集时间 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| ryfs | ut_mc16 | 入院方式 |
| ryzd | ut_mc16 | 入院诊断 |
| ryyy | ut_memo | 入院原因 |
| jbls | ut_memo | 疾病史 |
| yyqk | ut_mc16 | 用药情况 |
| gms | ut_mc16 | 过敏史 |
| jzs | ut_mc16 | 家族史 |
| jzsbz | ut_mc16 | 家族史备注. |
| jbss | ut_mc16 | 基本膳食 |
| jbssts | ut_mc16 | 基本膳食天数 |
| tzbh | ut_mc16 | 体重变化 |
| tzzj | ut_mc16 | 体重增加 |
| tzjs | ut_mc16 | 体重减少 |
| tzbhyy | ut_mc32 | 体重变化原因 |
| jjkn | ut_mc16 | 咀嚼困难 |
| jjknyy | ut_mc32 | 咀嚼困难原因 |
| tykn | ut_mc16 | 吞咽困难 |
| tyknyy | ut_mc32 | 吞咽困难原因 |
| smzt | ut_mc16 | 睡眠 |
| pbcs | ut_mc16 | 排便次数 |
| pbxz | ut_mc16 | 排便性状 |
| pbbz | ut_mc16 | 排便标志 |
| pbl | ut_mc16 | 排便量 |
| pbqt | ut_mc16 | 排便其它 |
| pnzt | ut_mc16 | 排尿标志 |
| pnqt | ut_mc16 | 排尿其它 |
| xyzt | ut_mc16 | 吸烟标志 |
| xyns | ut_mc16 | 吸烟年数 |
| xyjyns | ut_mc16 | 吸烟已戒年数 |
| yjbz | ut_mc16 | 饮酒标志 |
| hdzl | ut_mc16 | 活动自理标志 |
| hdnl | ut_mc16 | 活动能力标志 |
| tgjct | ut_mc16 | 体格检查T |
| tgjcp | ut_mc16 | 体格检查P |
| tgjcr | ut_mc16 | 体格检查R |
| tgjcbp0 | ut_mc16 | 体格检查BP 上 |
| tgjcbp1 | ut_mc16 | 体格检查BP 下 |
| tgjcsg | ut_mc16 | 体格检查身高 |
| tgjctz | ut_mc16 | 体格检查体重 |
| yszt | ut_mc16 | 意识型态 |
| yybd | ut_mc16 | 语言表达 |
| pfys | ut_mc16 | 皮肤颜色 |
| pfwd | ut_mc16 | 皮肤温度 |
| pfwzx | ut_mc16 | 皮肤完整性 |
| pfwzxqt | ut_mc16 | 皮肤完整性其它 |
| pfwzxfw | ut_mc16 | 皮肤完整性范围 |
| kqnm | ut_mc16 | 口腔粘膜 |
| hxkn | ut_mc16 | 呼吸困难 |
| ksbz | ut_mc16 | 咳嗽标志 |
| tzt | ut_mc16 | 痰状态 |
| tys | ut_mc16 | 痰颜色 |
| tl | ut_mc16 | 痰量 |
| tncd | ut_mc16 | 痰粘稠度 |
| xlbz | ut_mc16 | 心律标志 |
| xlcs | ut_mc16 | 心律次数 |
| szbz | ut_mc16 | 水肿标志 |
| xhxt | ut_mc16 | 消化系统 |
| otys | ut_mc16 | 呕吐颜色 |
| otxz | ut_mc16 | 呕吐性质 |
| otcs | ut_mc16 | 呕吐次数 |
| otzl | ut_mc16 | 呕吐总量 |
| szyj | ut_mc16 | 生殖月经 |
| szyjqt | ut_mc16 | 生殖其他 |
| ttbz | ut_mc16 | 疼痛标志 |
| ttjx | ut_mc16 | 疼痛急性 |
| ttmx | ut_mc16 | 疼痛慢性 |
| ttfzbw | ut_mc16 | 发作部位 |
| slbz | ut_mc16 | 视力标志 |
| slqt | ut_mc16 | 视力其他 |
| tlbz | ut_mc16 | 听力标志 |
| qxbz | ut_mc16 | 情绪标志 |
| qxqt | ut_mc16 | 情绪其他 |
| jybz | ut_mc16 | 就业标志 |
| jyqt | ut_mc16 | 就业其他 |
| zygl | ut_mc16 | 住院顾虑 |
| zyglqt | ut_mc16 | 住院顾虑其他 |
| synl | ut_mc16 | 适应能力 |
| jkxy | ut_mc16 | 健康需要 |
| cyxj | ut_memo | 出院小结 |
| czyh | ut_mc16 | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |

### 索引

`idx_sjrq`(sjrq), `idx_sjrq`(sjrq)

---

## ZY_YS_RYPGBMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别0用药情况1过敏史 |
| 🔑 id | ut_bz | id lb=1时 1为药物2为食物3为其它 |
| zd1 | ut_mc16 | 字段1 |
| zd2 | ut_mc16 | 字段2 |
| zd3 | ut_mc16 | 字段3 |

### 索引

`idx_syxh`(syxh), `idx_syxh`(syxh)

---

## ZY_YS_RYPGB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| sex | ut_sex | 性别 |
| age | ut_mc16 | 年龄 |
| zymc | ut_mc16 | 职业名称 |
| mzmc | ut_mc16 | 民族 |
| jgmc | ut_mc16 | 籍贯 |
| hywh | ut_mc16 | 婚姻文化 |
| lxdz | ut_mc64 | 联系地址 |
| lxdh | ut_mc16 | 联系电话 |
| zgys | ut_mc16 | 主管医生 |
| zghs | ut_mc16 | 主管护士 |
| 📅 sjrq | ut_rq16 | 收集时间 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| ryfs | ut_mc16 | 入院方式 |
| ryzd | ut_mc16 | 入院诊断 |
| ryyy | ut_memo | 入院原因 |
| jbls | ut_memo | 疾病史 |
| yyqk | ut_mc16 | 用药情况 |
| gms | ut_mc16 | 过敏史 |
| jzs | ut_mc16 | 家族史 |
| jzsbz | ut_mc16 | 家族史备注. |
| jbss | ut_mc16 | 基本膳食 |
| jbssts | ut_mc16 | 基本膳食天数 |
| tzbh | ut_mc16 | 体重变化 |
| tzzj | ut_mc16 | 体重增加 |
| tzjs | ut_mc16 | 体重减少 |
| tzbhyy | ut_mc32 | 体重变化原因 |
| jjkn | ut_mc16 | 咀嚼困难 |
| jjknyy | ut_mc32 | 咀嚼困难原因 |
| tykn | ut_mc16 | 吞咽困难 |
| tyknyy | ut_mc32 | 吞咽困难原因 |
| smzt | ut_mc16 | 睡眠 |
| pbcs | ut_mc16 | 排便次数 |
| pbxz | ut_mc16 | 排便性状 |
| pbbz | ut_mc16 | 排便标志 |
| pbl | ut_mc16 | 排便量 |
| pbqt | ut_mc16 | 排便其它 |
| pnzt | ut_mc16 | 排尿标志 |
| pnqt | ut_mc16 | 排尿其它 |
| xyzt | ut_mc16 | 吸烟标志 |
| xyns | ut_mc16 | 吸烟年数 |
| xyjyns | ut_mc16 | 吸烟已戒年数 |
| yjbz | ut_mc16 | 饮酒标志 |
| hdzl | ut_mc16 | 活动自理标志 |
| hdnl | ut_mc16 | 活动能力标志 |
| tgjct | ut_mc16 | 体格检查T |
| tgjcp | ut_mc16 | 体格检查P |
| tgjcr | ut_mc16 | 体格检查R |
| tgjcbp0 | ut_mc16 | 体格检查BP 上 |
| tgjcbp1 | ut_mc16 | 体格检查BP 下 |
| tgjcsg | ut_mc16 | 体格检查身高 |
| tgjctz | ut_mc16 | 体格检查体重 |
| yszt | ut_mc16 | 意识型态 |
| yybd | ut_mc16 | 语言表达 |
| pfys | ut_mc16 | 皮肤颜色 |
| pfwd | ut_mc16 | 皮肤温度 |
| pfwzx | ut_mc16 | 皮肤完整性 |
| pfwzxqt | ut_mc16 | 皮肤完整性其它 |
| pfwzxfw | ut_mc16 | 皮肤完整性范围 |
| kqnm | ut_mc16 | 口腔粘膜 |
| hxkn | ut_mc16 | 呼吸困难 |
| ksbz | ut_mc16 | 咳嗽标志 |
| tzt | ut_mc16 | 痰状态 |
| tys | ut_mc16 | 痰颜色 |
| tl | ut_mc16 | 痰量 |
| tncd | ut_mc16 | 痰粘稠度 |
| xlbz | ut_mc16 | 心律标志 |
| xlcs | ut_mc16 | 心律次数 |
| szbz | ut_mc16 | 水肿标志 |
| xhxt | ut_mc16 | 消化系统 |
| otys | ut_mc16 | 呕吐颜色 |
| otxz | ut_mc16 | 呕吐性质 |
| otcs | ut_mc16 | 呕吐次数 |
| otzl | ut_mc16 | 呕吐总量 |
| szyj | ut_mc16 | 生殖月经 |
| szyjqt | ut_mc16 | 生殖其他 |
| ttbz | ut_mc16 | 疼痛标志 |
| ttjx | ut_mc16 | 疼痛急性 |
| ttmx | ut_mc16 | 疼痛慢性 |
| ttfzbw | ut_mc16 | 发作部位 |
| slbz | ut_mc16 | 视力标志 |
| slqt | ut_mc16 | 视力其他 |
| tlbz | ut_mc16 | 听力标志 |
| qxbz | ut_mc16 | 情绪标志 |
| qxqt | ut_mc16 | 情绪其他 |
| jybz | ut_mc16 | 就业标志 |
| jyqt | ut_mc16 | 就业其他 |
| zygl | ut_mc16 | 住院顾虑 |
| zyglqt | ut_mc16 | 住院顾虑其他 |
| synl | ut_mc16 | 适应能力 |
| jkxy | ut_mc16 | 健康需要 |
| cyxj | ut_memo | 出院小结 |
| czyh | ut_mc16 | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |

### 索引

`idx_sjrq`(sjrq)

---

## ZY_YS_RYPGBMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别0用药情况1过敏史 |
| 🔑 id | ut_bz | id lb=1时 1为药物2为食物3为其它 |
| zd1 | ut_mc16 | 字段1 |
| zd2 | ut_mc16 | 字段2 |
| zd3 | ut_mc16 | 字段3 |

### 索引

`idx_syxh`(syxh)

---

## YJ_DMZDLBK

**用途**: 申请单代码字典类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc64 | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YJ_DMZDK

**用途**: 申请单代码字典库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | varchar(1000) | 描述 |
| py | ut_py | 拼音代码 |
| wb | ut_py | 五笔代码 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | text | 备注 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## YJ_SQDLBK

**用途**: 申请单类别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | 代码 |
| name | ut_mc32 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| memo | ut_memo | 备注 |

---

## YJ_SQDMBK

**用途**: 申请单模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| lb | ut_xmdm | 类别代码(YJ_SQDLBK.id) |
| name | ut_mc32 | 模板名称 |
| caption | ut_mc32 | 显示的名称 |
| xtbz | ut_bz | 类别 :0通用,1门诊 2住院 |
| ⚠️ jlzt | ut_bz | 记录状态（0：有效；1：停用） |
| yjlb | ut_xmdm | 医技类别 |
| zxks | ut_ksdm | 缺省执行科室 |
| shlb | t_bz | 0:申请单录入1：申请单审核2：申请单执行 |

### 索引

`idx_sqd_id`(lb)

---

## YJ_SQDSFDYK

**用途**: 申请单收费对应库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号(YJ_SQDMBK.xh) |
| 🔗 xmdm | ut_xmdm | 收费项目代码，或者临床项目代码 |
| lb | ut_bz | 类别,0收费项目 1临床项目 |
| pxbz | ut_xh9 | 排序设置 |

---

## YJ_SQDZYK

**用途**: 值域库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号(YJ_SQDMBK.xh) |
| name | ut_mc32 | 值域的名称 |
| caption | ut_mc32 | 显示的名称 |
| dymc | ut_mc32 | 打印时显示名称 |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选,5文本,6文本模版 |
| zdlb | ut_dm4 | 项目字典类别 (=YJ_DMZDK.id) |
| defval | ut_mc64 | 缺省值(zlx<>0时有效) |
| minval | ut_mc64 | 最小值(zlx=1,2时有效) |
| maxval | ut_mc64 | 最大值(zlx=1,2时有效) |
| jsgs | ut_mc64 | 计算公式(zlx=1,2时有效) |
| dw | ut_unit | 单位(cm,kg,mmHg等,zlx=1,2时有效) |
| sjxh | ut_xh9 | 上级项目内容的序号(null:表示该值域内容可以直接填入，否则由上级值域内容的值来决定是否有效,且上级值域内容的zlx必须=3) |
| sjval | varchar(255) | 使自己有效的上级值域的值 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| btbz | ut_bz | 必填标志：0该值域可以不填，1该值域必须填 |
| xbbz | ut_bz | 性别标志(0男女都可使用，1仅男性可用，2仅女性可用) |
| ⚠️ jlzt | ut_bz | 使用标志(0使用,1不使用) |
| memo | ut_memo | 备注 |
| getdatasql | text | 提取语句 |
| seldatasql | text | 检索语句 |
| xgbz | ut_bz | 修改标志 |

---

## YJ_SQDZYKJK

**用途**: 申请单值域控件库库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| mbxh | ut_xh9 | 模板序号(YJ_SQDMBK.xh) |
| zyxh | ut_xh9 | 值域序号(YJ_SQDZYK.xh) |
| classtype | ut_mc32 | 控件的类型(TdxEdit等等) |
| nleft | int | 在panel上的左上方的x坐标 |
| ntop | int | 在panel上的左上方的y坐标 |
| height | int | 在panel上的高度 |
| width | int | 在panel上的宽度 |
| taborder | ut_bz | TabOrder属性(>=0, 属于同一父控件时不能重复) |
| lb | ut_bz | 1：标题，2：值，3单位 |

### 索引

`idx_mbxh`(mbxh), `idx_zyxh`(zyxh)

---

## ZY_BRSQD

**用途**: 住院申请单库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 申请单序号 |
| 🔑 syxh | ut_xh12 | 首页序号 |
| mbxh | ut_xh9 | 模板序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| sqks | ut_ksdm | 申请科室 |
| zxks | ut_ksdm | 执行科室 |
| qrbz | ut_bz | 确认标志0:未确认1:已确认 |
| jszt | ut_bz | 0:未结算1:已结算 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| yjlb | ut_xmdm | 医技类别 |
| jzbz | ut_bz | 急诊标志 |
| zfczyh | ut_czyh | 作废操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| dybz | ut_bz | 打印标记 |
| fbbz | ut_bz | 发布标志 |
| sqdurl | ut_mc64 | - |
| yyxh | varchar(10) | 控件名称 |
| zysx | varchar(800) | 注意事项 |
| yexh | ut_xh12 | 婴儿序号 |
| pjxx | varchar(128) | 评价信息 |
| pjsj | ut_rq16 | 评价时间 |
| pjczy | ut_czyh | 评价操作员 |
| pjks | ut_ksdm | 评价科室代码 |
| kybz | ut_bz | 申请单科研标志（普通科研类申请单） |
| isschtml | ut_bz | html文件生成标志,0未检测，1检测过已经生成，2检测过并重新生成. |
| create | clustered | - |

---

## ZY_NBRSQD

**用途**: 住院年申请单库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 申请单序号 |
| 🔑 syxh | ut_xh12 | 首页序号 |
| mbxh | ut_xh9 | 模板序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| czyh | ut_czyh | 操作员 |
| sqks | ut_ksdm | 申请科室 |
| zxks | ut_ksdm | 执行科室 |
| qrbz | ut_bz | 确认标志0:未确认1:已确认 |
| jszt | ut_bz | 0:未结算1:已结算 |
| ⚠️ jlzt | ut_bz | 记录标志  0有效,1作废 |
| yjlb | ut_xmdm | 医技类别 |
| jzbz | ut_bz | 急诊标志 |
| zfczyh | ut_czyh | 作废操作员 |
| 📅 zfrq | ut_rq16 | 作废日期 |
| dybz | ut_bz | 打印标记 |
| fbbz | ut_bz | 发布标志 |
| sqdurl | ut_mc64 | - |
| yyxh | varchar(10) | 控件名称 |
| zysx | varchar(800) | 注意事项 |
| yexh | ut_xh12 | 婴儿序号 |
| pjxx | varchar(128) | 评价信息 |
| pjsj | ut_rq16 | 评价时间 |
| pjczy | ut_czyh | 评价操作员 |
| pjks | ut_ksdm | 评价科室代码 |
| kybz | ut_bz | 申请单科研标志（普通科研类申请单） |
| isschtml | ut_bz | html文件生成标志,0未检测，1检测过已经生成，2检测过并重新生成. |
| create | clustered | - |

---

## ZY_BRSQDMXK

**用途**: 住院申请单明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sqdxh | ut_xh12 | 申请单序号（=ZY_BRSQD.xh） |
| zyxh | ut_xh9 | 值域序号(=YJ_SQDZYK.xh) |
| caption | ut_mc32 | 打印时显示名称 |
| 🔗 valuedm | varchar(200) | 值域内容代码  当zlx=3，4 时有效 |
| value | varchar(1000) | 值域内容 |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选,5文本 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |
| lrczyh | ut_czyh | 录入人员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kybz | ut_bz | 申请单明细科研标志（普通用于科研） |

### 索引

`idx_sqdxh`(sqdxh)

---

## ZY_NBRSQDMXK

**用途**: 住院年申请单明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| sqdxh | ut_xh12 | 申请单序号（=ZY_BRSQD.xh） |
| zyxh | ut_xh9 | 值域序号(=YJ_SQDZYK.xh) |
| caption | ut_mc32 | 打印时显示名称 |
| 🔗 valuedm | varchar(200) | 值域内容代码  当zlx=3，4 时有效 |
| value | varchar(1000) | 值域内容 |
| zlx | ut_bz | 值的类型: 0字符串,1整数,2浮点数,3从项目字典中单选,4从项目字典中多选,5文本 |
| dw | ut_unit | 单位 |
| sjxh | ut_xh12 | 上级值域序号 |
| taborder | ut_bz | 打印顺序 |
| dykz | ut_bz | 打印控制: 0系统默认处理,1强制换行,2与前面一个值域一同打印 |
| ⚠️ jlzt | ut_bz | 记录状态 |
| memo | ut_memo | 备注 |
| lrczyh | ut_czyh | 录入人员 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| kybz | ut_bz | 申请单明细科研标志（普通用于科研） |

### 索引

`idx_sqdxh`(sqdxh)

---

## BQ_YS_YSJBDY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | - |
| jb | ut_bz | 0主任医生，1副主任医生，2主治医生，3床位医生 |
| 🔗 sjysdm | varchar(150) | 上级医生代码集合 |
| 🔗 xjysdm | varchar(150) | 下级医生代码集合 |

---

## BQ_CYYPK

**用途**: (病区)常用药品库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 idm | ut_xh9 | 药品idm |
| 🔗 ypdm | ut_xmdm | 药品代码 |
| 🔗 lcxmdm | ut_xmdm | 临床项目代码 |
| name | ut_mc32 | 常用药品名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| yzlb | ut_bz | 医嘱类别(0：常规药品,1：常规收费项目,2成套医嘱，3临床组套，5文字医嘱) |
| memo | ut_memo | 备注 |
| syfw | ut_bz | 范围 (0:全院 1:病区 2:个人) |
| ysgh | ut_czyh | 成套医嘱医生工号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |

### 索引

`idx_py`(py), `idx_wb`(wb)

---

## BQ_YS_ZDLBK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | int | 代码 |
| name | ut_mc32 | 名称 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | [0在用	1停用] |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## BQ_YS_BLDMK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 代码 |
| name | ut_mc32 | 名称 |
| xgxh | ut_mc32 | 相关序号（在生成病程记录时使用） |
| tabname | ut_mc32 | 对应的主表名称（用于检索病人的中西医标志时使用） |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | [0在用	1停用] |
| syzt | ut_bz | 使用状态	0使用老模式 1使用新模式 |
| showorder | int | 显示顺序可手工调整 |
| isyg | ut_bz | 是否阅改(0不阅改1阅改) |
| isscbc | ut_bz | 是否生成到病程(0不生成1生成) |
| isty | ut_bz | 通用表示，用于决定当前的病历是否通用模版 |
| syfw | ut_bz | 使用范围 0住院 1门诊 |
| xmltab | text | 用于存放病历代码的全局内存表的XML |
| filenames | varchar(100) | xml文件路径 |
| filename | ut_mc64 | - |
| ispdf | ut_bz | 是否生成pdf文件标志 |
| 🔑 ksdm | ut_ksdm | 病历对应科室，0为全院 |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |
| if | not | - |
| insert | into | - |

---

## BQ_YS_BLCONFIG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| groupxh | int | 成组序号，如果相同则显示在一个Panel上 |
| 🔑 ksdm | ut_ksdm | 科室代码（-1为全院，否则为科室代码） |
| frmcode | ut_xh9 | 表单代码 例如，首程记录001，住院病例002，病程记录003 等与BQ_YS_BLDMK的id关联 |
| mbbz | ut_bz | 模版标志(是否调用模版0不调用1调用 ，是则显示调用和保存的Button) |
| mblb | ut_bz | 模版类别	（和动态模版之间的接口）例如 0病史记录,1检查情况,2实验室及辅助诊断,3初步诊断,4诊断依据,5鉴别诊断,6诊疗计划7:病史加体格检查,8诊断依据,9诊断计划,10煎服法,11一般资料与流行病学史 |
| showorder | ut_bz | 显示顺序号 |
| frmname | ut_mc32 | 表单名称(例如，首程记录，住院病例，病程记录 等) 与BQ_YS_BLDMK的name关联 |
| ctrlcaption | ut_mc32 | 控件小标题(会为每个组件创建一个labei显示标题) |
| ctrltype | ut_bz | 控件类型 (0:memo录入框,1:诊断录入框，2:日期输入框，3:普通输入框4:选择按钮5:下拉框控件6:显示数据用DBGRID7:标签控件，8:带下划线的输入框,9:RechEdit文本录入框,10:图片录入框) |
| field_name | ut_mc16 | 对应字段 |
| lb | ut_bz | 诊断类别 根据BQ_YS_ZDLBK.id |
| select_sql | text | 对应数据检索语句 |
| show_sql | text | 对应的Showlist语句（注意ShowList语句为特殊格式） |
| table_name | ut_mc32 | 对应表名 |
| isdy | ut_bz | 是否参与打印（0不打印1打印[如果打印则生成相应的打印记录]） |
| isbc | ut_bz | 是否生成到病程（如果为0则不生成到病程[也不合并Note]，为1生成到病程） |
| bcorder | ut_bz | 合成到病程Note的顺序 |
| isshow | ut_bz | 是否显示[0显示1不显示 ] |
| issave | ut_bz | 是否需要保存[0无需保存1需要保存] |
| istext | ut_bz | 是否是text类型字段[0不是1是]，这类型字段需要单个保存 |
| btzdbz | ut_bz | 必填字段标志[0不判断1表示必填]  （通用校验函数会检索） |
| n_left | int | 坐标 |
| n_top | int | 坐标 |
| n_width | int | 坐标 |
| n_height | int | 坐标 |
| isztyz | ut_bz | 是否自动延展 |
| ⚠️ jlzt | ut_bz | 记录状态		0在用	1停用 |
| hint | ut_mc32 | hint状态 |
| zxybz | ut_bz | 中西医标志 0通用 1西医 2中医 |
| default_value | varchar(255) | 组件默认值 |
| bcqz | ut_mc32 | 病程前缀 |
| bchz | ut_mc32 | 病程后缀 |
| isret | ut_bz | 是否立即刷新 1立即刷新 0不刷新 |
| update_sql | text | 修改语句 |
| isxb | ut_bz | 性别区分 0通用 1男性 2女性 |
| savelb | ut_bz | memo保存专用类别 |
| fontname | ut_mc64 | 病历录入字体名称 |
| fontsize | int | 病历录入默认字体大小 |
| fontbold | ut_bz | 0正常 1粗体 |
| lineswidth | int | 每行多少个汉字 |
| linesheight | int | 每行间距（作用于续打模式） |
| func_sql | text | 病历功能性语句 |

---

## BQ_YS_BLDYSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| ctrlcaption | ut_mc32 | 当前组件的打印名称 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| cfgxh | ut_xh9 | 对应的设置序号 |
| frmcode | ut_xh9 | 对应的表单 |
| repoert | ut_mc32 | 对应的报表文件（男） |
| repoert2 | ut_mc32 | 对应的报表文件（女） |
| showorder | ut_bz | 显示顺序号 |
| isshow | ut_bz | 是否显示[0显示1不显示 2显示但有内容才打印] |
| mydyhs | ut_bz | 每页打印行数 |
| mysfts | ut_bz | 满页是否提示[0不提示，1提示] |
| mhdyzs | ut_bz | 每行打印字数 |
| btqkzs | ut_bz | 标题前空的字数 |
| btnrzh | ut_bz | 标题后和内容是否需要换行显示[0不换行1换行] |
| nrqkzs | ut_bz | 内容前开始空的字数 |
| nrzh | ut_bz | 有多个内容如诊断是否需要折行[=0 折行 > 0 不折行用几个空格隔开] |
| prnorder | ut_bz | 打印顺序号 |
| zmxdybz | ut_bz | 主明细打印标志[0明细1主] |
| printmode | ut_bz | 明细数据提取模式 0字段方式 1SQL提取 |
| zyreport | ut_mc32 | 中医报表模版男 |
| zyreport2 | ut_mc32 | 中医报表模版女 |
| printsql1 | text | SQL脚本 |
| printsql2 | text | SQL脚本 |
| printsql3 | text | SQL脚本 |
| printsql4 | text | SQL脚本 |
| printsql5 | text | SQL脚本 |
| printsql6 | text | SQL脚本 |
| printfmt | ut_bz | 打印格式 0.reportbuilder 1.fastreport |

---

## BQ_YS_BASIC


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_mc32 | - |
| name | ut_mc32 | - |
| lb | ut_bz | (1发病节气，2病史陈述者,3病程阶段小结专用,4) |
| memo | ut_memo | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |
| insert | into | - |

---

## YY_ZYZXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_zddm | 证型代码 |
| name | ut_mc32 | 证型名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| bzlb | ut_dm4 | 病种类别 |
| ⚠️ jlzt | ut_bz | 记录状态0:有效1:无效 |
| memo | ut_memo | 备注 |
| 🔗 zyzxdm | ut_zddm | 中医证型 |
| zyzxmc | ut_mc32 | 中医证型名称 |

---

## BQ_YS_ZZYSCF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| yexh | ut_syxh | - |

---

## BQ_YS_ZZYSCFMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_YS_ZZYSCF.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别 1目前诊断，2诊断依据，3鉴别诊断,必要的实验室检查，4中医辨证分析5治疗计划(原则)，6诊疗过程中应注意的问题，7向下级医生介绍治疗上的新进展 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| yexh | ut_syxh | - |

---

## BQ_YS_ZRYSCF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 记录日期 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| zybz | ut_bz | 1中医0其它 |
| memo | ut_memo | 注释 |
| yexh | ut_syxh | - |

---

## BQ_YS_ZRYSCFMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_YS_ZRYSCF.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| lb | ut_bz | 类别 (1)目前诊断;(2)诊断依据;(3)鉴别诊断,(必须鉴别的，三种以上);(4)中医辨证分析;(5)治疗方案(原则);(6)诊疗过程中应注意问题;(7)中医药学术进展及国内外医学新进展。 |
| memo | ut_memo | 注释 |
| notes | text | 内容 |
| yexh | ut_syxh | - |

---

## BQ_YS_24CRYJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zs | text | 主诉、 |
| ryqk | text | 入院情况、 |
| zljg | text | 诊疗经过、 |
| cyqk | text | 出院情况、 |
| cyyz | text | 出院医嘱、 |
| 🔗 ysdm | ut_czyh | 医师签名 |
| ysxm | ut_name | 医师签名 |
| yexh | ut_syxh | - |

---

## BQ_YS_24RYSWJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| zs | text | 主诉、 |
| ryqk | text | 入院情况、 |
| zljg | text | 诊疗经过、 |
| cyqk | text | 出院情况、 |
| cyyz | text | 出院医嘱、 |
| 🔗 ysdm | ut_czyh | 医师签名 |
| ysxm | ut_name | 医师签名 |
| yexh | ut_syxh | - |

---

## BQ_YS_SWBLTL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 tlrq | ut_rq16 | 讨论日期 |
| zcr | ut_czyh | 主持人， |
| cjry | text | 及参加人员姓名，专业技术职务 |
| tlyj | text | 讨论内容 |
| yexh | ut_syxh | - |

---

## BQ_YS_QJJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 📅 qjrq | ut_rq16 | 讨论日期 |
| zcr | ut_czyh | 主持人， |
| cjry | text | 及抢救人员姓名，专业技术职务 |
| bqbh | text | 病情变化情况 |
| qjcs | text | 抢救措施 |
| yexh | ut_syxh | - |

---

## BQ_YS_SQTLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| sqzbqk | text | 术前准备情况 |
| sszz | text | 手术指征 |
| ssfa | text | 手术方案 |
| ffcs | text | 可能出现的意外及防范措施 |
| cjtlz | text | 参加讨论者的姓名 |
| zyjszw | text | 专业技术职务 |
| 📅 tlrq | ut_rq16 | 讨论日期 |
| jlz | ut_czyh | 记录者的签名 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_SSTYS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| sqzd | ut_mc32 | 术前诊断名称 |
| ssmc | ut_mc32 | 手术名称 |
| bfz | text | 术前或术后可能出现的并发症 |
| ssfx | text | 手术风险 |
| hzqm | ut_name | 患者签名 |
| czyh | ut_czyh | 医生签名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_TSJCZLTYS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| tsjc | ut_mc32 | 特殊检查项目 |
| tszl | ut_mc32 | 特殊治疗项目 |
| zlmd | text | 治疗目的 |
| bfz | text | 可能出现的并发症及风险 |
| hzqm | ut_name | 患者签名 |
| czyh | ut_czyh | 医生签名 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_SWJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 ryrq | ut_rq16 | 入院、日期 |
| swsj | ut_rq16 | 死亡时间 |
| ryqk | text | 入院清框 |
| ryzd | ut_mc32 | 入院诊断 |
| zljg | text | 诊疗经过（重点记录病情演变、抢救经过） |
| swyy | text | 死亡原因 |
| swzd | ut_mc32 | 死亡诊断 |
| yexh | ut_syxh | - |

---

## BQ_YS_SSBLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 📅 ssrq | ut_rq16 | 手术日期 |
| sqzd | ut_mc32 | 术前诊断 |
| szzd | ut_mc32 | 术中诊断 |
| ssmc | ut_mc32 | 手术名称 |
| ssz | text | 手术者及其助手 |
| mzff | text | 麻醉方法 |
| ssjg | text | 手术经过 |
| szqk | text | 术中出现情况及处理 |
| yexh | ut_syxh | 增加婴儿序号 |
| nxss | ut_mc16 | 拟行手术标志 1为'有';2为'无' |
| yjss | ut_mc16 | 有菌手术标志 1为'有';2为'无' |
| xzsshs | ut_czyh | 协助手术护士 |
| xhhs | ut_czyh | 巡回护士 |

---

## BQ_YS_WZBRZRCF


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| dqzymd | text | 当前主要矛盾 |
| jjmdff | text | 解决矛盾的方法 |
| czyh | ut_czyh | 操作员号 |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_SHBCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | ut_xh9 | 病程序号，对应病程记录的序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| sssj | ut_rq16 | 手术时间 |
| szzd | ut_mc32 | 术中诊断 |
| mzfs | text | 麻醉方式 |
| ssfs | text | 手术方式 |
| ssjyjg | text | 手术简要经过 |
| shclcs | text | 术后处理措施 |
| shzysx | text | 术后应注意事项 |
| yexh | ut_syxh | 增加婴儿序号 |

---

## BQ_YS_ZLDMK

**用途**: 住院医生站质量评分标准代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 评分项目代码 |
| name | ut_mc64 | 评分项目名称 |
| xmsm | ut_memo | 评分项目说明 |
| mrpf | ut_pf | 默认评分 |
| zlbz | ut_pf | 标准分 |
| mrzb | ut_dm4 | 默认指标 |
| zbbz | ut_mc32 | 指标评分标准 |
| pflb | ut_bz | 评分类别（0-个人，1-科室，3-医务处） |
| pfbz | ut_memo | 评分标准 |
| rowno | ut_xh9 | 排列顺序 |
| 🔗 dydm | ut_dm4 | 对应评分大项目代码(BQ_YS_ZLDXDMK.id) |
| dymc | ut_mc64 | 对应评分大项目名称(BQ_YS_ZLDXDMK.name) |
| memo | ut_memo | 备注 |
| kfs | ut_sl10 | - |
| sxid | ut_dm4 | - |

---

## BQ_YS_ZLDXDMK

**用途**: 住院医生站质量评分标准大项设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 评分大项目代码 |
| name | ut_mc64 | 评分大项目名称 |
| dxmsm | ut_memo | 评分大项目说明 |
| rowno | ut_xh9 | 排列顺序 |
| pflb | ut_bz | 评分类别（0-个人，1-科室，3-医务处） |
| memo | ut_memo | 备注 |

---

## BQ_YS_ZLPFK

**用途**: 住院医生站质量评分信息库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| pflb | ut_bz | 评分类别（1-个人，2-科室，3-医务处） |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 ysdm | ut_czyh | 医生代码(住院医生代码) |
| pfry | ut_czyh | 评分人员代码 |
| xmid | ut_dm4 | 评分项目代码 |
| xmmc | ut_mc64 | 评分项目名称 |
| zlbz | ut_pf | 评分标准 |
| zlpf | ut_pf | 评分值 |
| zbpf | ut_dm4 | 指标评分 |
| note | ut_memo | 说明 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态(0-新增,1-保存) |
| kfs | ut_sl10 | - |
| sxid | ut_dm4 | - |

### 索引

`idx_syxh`(syxh), `idx_bqdm`(bqdm), `idx_ysdm`(ysdm), `idx_xmid`(xmid)

---

## BQ_YS_PROBLEM

**用途**: 问题汇总


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 自增列 |
| 🔑 syxh | ut_syxh | 首页序号 |
| pflb | ut_bz | 评分类别（0-个人，1-科室，3-医务处） |
| djid | ut_czyh | 登记工号 |
| djname | ut_name | 登记者姓名 |
| 📅 djrq | ut_rq16 | 登记日期 |
| 📅 wtrq | ut_rq16 | 问题发生日期 |
| xmid | ut_dm4 | 问题对应评分项目代码 |
| wtnr | text | 问题内容 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| dfry | ut_czyh | 答复操作员 |
| dfsj | ut_rq16 | 答复时间 |
| dfnr | text | 答复内容 |
| shry | ut_czyh | 审核操作员 |
| shsj | ut_rq16 | 审核时间 |
| shnr | text | 审核后答复内容 |
| ⚠️ jlzt | ut_bz | 记录状态(0-新增，1-提交，2-答复，3-审核, 4-作废) |
| wtfl | ut_dm4 | 问题分类 |
| wtflsm | ut_mc64 | 问题分类说明 |

### 索引

`bq_ys_problem`(djid,djrq)

---

## BQ_YS_SXDMK

**用途**: 病程时限代码库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| bcid | ut_mc16 | 病程代码 |
| sxmc | ut_mc32 | 病程名称 |
| 🔗 sjdm | ut_dm4 | 时间标志(对应BQ_YS_SJDMK.id) |
| bz_time | ut_sl10 | 标准时限(按小时计算) |
| wc_time | ut_sl10 | 误差时限(按小时计算) |
| yj_time | ut_sl10 | 预警时间(按小时计算) |
| kz_time | ut_sl10 | 控制时间(按小时计算) |
| xz_time | ut_sl10 | 限制时间(按小时计算) |
| note | ut_mc64 | 限制内容 |
| sx_sql | text | 时限控制的sql |
| kzbz | ut_bz | 控制标志(0-不控制，1-控制) |
| yjbz | ut_bz | 预警标志(0-不预警，1-预警) |
| xzbz | ut_bz | 限制标志(0-不限制，1-限制) |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态(0-有效,1-停用) |
| xzsjfw | ut_mc32 | 限制日期范围 |
| wc_sql | varchar(1000) | 完成医疗文书的sql |

---

## BQ_YS_SJDMK

**用途**: 病程记录时限库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| sjmc | ut_mc32 | 时间名称 |
| sj_sql | text | 限制内容 |
| memo | ut_memo | 备注 |
| ⚠️ jlzt | ut_bz | 记录状态(0-有效,1-停用) |
| xzsjfw | ut_mc32 | 限制日期范围 |

---

## BQ_YS_SXBJK

**用途**: 住院医生站时限报警库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcid | ut_mc16 | 病程代码 |
| sxid | ut_dm4 | 时限报警代码 |
| sxmc | ut_mc64 | 时限报警名称 |
| 📅 ksrq | ut_rq16 | 开始日期 |
| 📅 jsrq | ut_rq16 | 结束日期 |
| 📅 yjrq | ut_rq16 | 报警日期 |
| 📅 kzrq | ut_rq16 | 控制日期 |
| 📅 xzrq | ut_rq16 | 限制日期 |
| 📅 wcrq | ut_rq16 | 完成日期 |
| isxz | ut_bz | 是否限制 |
| iskz | ut_bz | 是否控制 |
| isyj | ut_bz | 是否预警 |
| jkry | ut_czyh | 解控人员 |
| 📅 jkrq | ut_rq16 | 解控日期 |
| jxry | ut_czyh | 解限人员 |
| 📅 jxrq | ut_rq16 | 解限日期 |
| note | text | 说明 |
| ⚠️ jlzt | ut_bz | 记录状态(0-未完成,1-已完成，2-超时完成) |

---

## BQ_YS_BLMBCXFS

**用途**: 住院医生站病历模板查询方式


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 序号 |
| name | ut_mc32 | 显示名称 |
| tabname | ut_mc32 | 数据来源 |
| cxsql | varchar(1000) | sql查询语句 |
| ⚠️ jlzt | ut_bz | 记录标志0有效1停用 |
| memo | ut_memo | - |

---

## ZY_BRSFTDXMDYK

**用途**: 病区直接确费的项目库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 内部序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| tdid | ut_xmdm | 特定项目id |
| tdmc | ut_mc32 | 特定项目名称 |
| tdsl | ut_sl10 | 特定项目数量 |
| tdje | ut_money | 特定项目金额 |
| spsl | ut_sl10 | 审批数量 |
| memo | ut_memo | 备注 |

### 索引

`idx_brsftdxmdyk_syxh`(syxh,yexh), `idx_brsftdxmdyk_tdid`(tdid)

---

## BQ_YS_BCJDJJ_JDXJ

**用途**: 阶段小结


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | int | 病程序号 |
| zsnr | text | 主诉内容 |
| ryqk | text | 入院情况 |
| mqqk | text | 目前情况 |
| zljg | text | 治疗经过 |
| jybzl | text | 进一步治疗 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_BCJDJJ_ZRXJ

**用途**: 转入小结


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | int | 病程序号 |
| zsnr | text | 主诉内容 |
| ryqk | text | 入院情况 |
| mqqk | text | 目前情况 |
| zljg | text | 治疗经过 |
| jybzl | text | 进一步治疗 |
| 🔑 ksdm | ut_ksdm | 转入科室 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_BCJDJJ_ZCXJ

**用途**: 转出小结


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | int | 病程序号 |
| zsnr | text | 主诉内容 |
| ryqk | text | 入院情况 |
| mqqk | text | 目前情况 |
| zljg | text | 治疗经过 |
| jybzl | text | 进一步治疗 |
| 🔑 ksdm | ut_ksdm | 转出科室 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_BCJDJJ_JBQK

**用途**: 病程交班记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | int | 病程序号 |
| zsnr | text | 主诉内容 |
| ryqk | text | 入院情况 |
| mqqk | text | 目前情况 |
| zljg | text | 治疗经过 |
| jybzl | text | 进一步治疗 |
| 🔑 ksdm | ut_ksdm | 交班科室 |
| yexh | ut_syxh | 婴儿序号 |

---

## BQ_YS_BCJDJJ_JBJL

**用途**: 病程接班记录


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| bcxh | int | 病程序号 |
| zsnr | text | 主诉内容 |
| ryqk | text | 入院情况 |
| mqqk | text | 目前情况 |
| zljg | text | 治疗经过 |
| jybzl | text | 进一步治疗 |
| 🔑 ksdm | ut_ksdm | 接班科室 |
| yexh | ut_syxh | 婴儿序号 |

---

## ZY_BRZDQKSUB

**用途**: 病人诊断情况明细库（住院病历明细对应使用）


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| subxh | ut_xh9 | 对应明细序号 |
| tabname | ut_mc32 | 对应表名 |
| zdlb | ut_bz | 诊断类别 |
| zdlx | ut_bz | 诊断类型 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| 📅 zdrq | ut_rq16 | 诊断日期 |
| 🔗 zdysdm | ut_czyh | 诊断医生代码 |
| memo | ut_memo | - |
| 🔗 zyzxdm | ut_zddm | 住院医生代码 |
| zyzxmc | ut_mc32 | 住院医生姓名 |
| yexh | ut_syxh | - |

---

## BQ_USERIP

**用途**: 住院医生IP登记库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysxm | ut_name | 医生姓名 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ipdz | ut_mc32 | IP地址 |

---

## BQ_MESSAGE

**用途**: 住院医生消息留言库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysxm | ut_name | 医生姓名 |
| msg | text | - |
| fssj | ut_rq16 | 发送时间 |
| czyh | ut_czyh | 发送操作员 |
| ipdz | ut_mc32 | 发送方的IP地址 |
| ydbz | ut_bz | 阅读标志	0未阅读 1已阅读 |

---

## BQ_YS_BLSCJLK

**用途**: 病历生成记录库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 唯一标识号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲内容>=1：婴儿内容，ZY_BABYSYK.xh) |
| blid | ut_xh9 | 表单代码 （例如，首程记录001，住院病例002，等与BQ_YS_BLDMK的id） |
| blxh | ut_xh12 | 病历序号（如BQ_YS_RYJL.xh 等） |
| czlb | ut_bz | 最新操作类别 |
| sdbz | ut_bz | 锁定标志（0正常1锁定） |
| sdczy | ut_czyh | 当前锁定操作员 |
| 📅 sdrq | ut_rq16 | 当前锁定日期 |
| ygjs | ut_xh9 | 阅改级数 |
| memo | ut_memo | 备注 |
| sxid | ut_dm4 | 时限代码 |
| sxmc | ut_mc32 | 时限名称 |
| 📅 sxksrq | ut_rq16 | 时限开始日期 |
| create | index | - |

---

## BQ_YS_BLSCJLKLOG

**用途**: 病历生成记录明细库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 唯一标识号 |
| zbxh | ut_xh12 | BQ_YS_BLSCJLK.xh |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲内容>=1：婴儿内容，ZY_BABYSYK.xh) |
| blid | ut_xh9 | 表单代码（例如，首程记录001，住院病例002，等与BQ_YS_BLDMK的id） |
| czlb | ut_bz | 操作类别（0录入1生成） |
| ⚠️ jlzt | ut_bz | 操作结果（0正常-1返回1完成） |
| blxh | ut_xh12 | 病历序号（如BQ_YS_RYJL.xh 等） |
| bcxh | ut_xh12 | 病程序号 |
| 📅 czrq | ut_rq16 | 操作日期 |
| czry | ut_czyh | 操作人员 |
| czsm | ut_memo | 操作说明 |
| memo | ut_memo | 备注 |
| sxid | ut_dm4 | 时限代码 |
| sxmc | ut_mc32 | 时限名称 |
| 📅 sxksrq | ut_rq16 | 时限开始日期 |
| hjsavexh | ut_xh9 | 痕迹一次修改的序号 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_YS_BLXGHJ

**用途**: 病历修改痕迹汇总表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_xh9 | 首页序号 |
| yexh | ut_xh9 | 婴儿序号 |
| xgxh | ut_xh9 | 相关序号 |
| blid | ut_xh9 | 病历代码 |
| mxid | ut_xh9 | 明细代码,如主诉、现病史等 |
| oldnotes | text | 原始内容 |
| lastnotes | text | 最近内容 |
| lastxgys | ut_czyh | 最近修改医生 |
| lastxgsj | ut_rq16 | 最近修改时间 |
| kjlb | ut_bz | 控件类别0文本框 1诊断表格类 2编辑框下拉框 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## BQ_YS_BLXGHJMX

**用途**: 病历修改痕迹明细表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| hjxh | ut_xh9 | 痕迹序号BQ_YS_BLXGHJ.xh |
| xgys | ut_czyh | 修改医生 |
| xgsj | ut_rq16 | 修改时间 |
| xgnr | text | 修改内容 |
| xgjl | text | 修改记录 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1以后是发回重改次数 |
| ysjb | ut_xh9 | 医生级别 |
| savexh | ut_xh9 | - |
| create | clustered | - |

---

## BQ_YS_BLXGZDHJ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| hjxh | ut_xh9 | 痕迹序号BQ_YS_BLXGHJ.xh |
| xgys | ut_czyh | 修改医生 |
| xgsj | ut_rq16 | 修改时间 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1以后是发回重改次数 |
| ysjb | ut_xh9 | 医生级别 |
| oldtext | text | - |
| newtext | text | - |
| savexh | ut_xh9 | - |
| create | clustered | - |

---

## BQ_YS_BLXGZDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| hjxh | ut_xh9 | 痕迹序号BQ_YS_BLXGHJ.xh |
| zdhj | ut_xh9 | 诊断痕迹BQ_YS_BLXGZDHJ.xh |
| zdlb | ut_bz | - |
| zdlx | ut_bz | - |
| 🔗 zddm | ut_zddm | - |
| zdmc | ut_mc64 | - |
| 📅 zdrq | ut_rq16 | - |
| memo | ut_memo | - |
| 🔗 zdysdm | ut_czyh | - |
| 🔗 zyzxdm | ut_zddm | - |
| zyzxmc | ut_mc32 | - |
| create | index | - |
| create | clustered | - |

---

## YY_YSJBK

**用途**: 医生级别库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| name | ut_mc32 | 级别描述 |
| ygbz | ut_bz | 该级别是否为阅改级别 |
| memo | ut_memo | 备注 |

---

## BQ_YS_QXKZK

**用途**: 医生权限控制库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| rymc | ut_name | 医生姓名 |
| jbid | ut_bz | 医生级别 |
| blid | ut_xh9 | 相关序号(如scjl,zybl) |
| isxz | ut_bz | 是否允许新增 |
| isgx | ut_bz | 是否允许修改 |
| isyg | ut_bz | 是否允许阅改 |
| iscx | ut_bz | 是否允许查看 |
| issc | ut_bz | 是否允许删除 |
| isdy | ut_bz | 是否允许打印 |
| memo | ut_memo | 备注 |

---

## BQ_YS_WTDMK

**用途**: 住院医生站问题类别设置库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 问题代码 |
| name | ut_mc64 | 问题名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| ⚠️ jlzt | ut_bz | 记录状态(0：使用，1：停用) |
| wtyzjb | ut_dm2 | - |
| wtmb | varchar(255) | - |

---

## BQ_YZLBDYK

**用途**: (医嘱类别对应库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_bz | 医嘱类别 |
| yzlb | ut_bz | 医嘱库中的yzlb值 |
| lbsm | ut_mc16 | 类别说明 |
| 🔗 dydm | ut_xmdm | 对应项目代码(针对文字类医嘱) |
| 🔗 dybldm | varchar(100) | 对应病历代码(针对病历医嘱联动) |
| blfirst | ut_bz | 0医嘱录入时进行对应操作1医嘱录入时判断对应病历不存在的对应操作 |
| dycz | ut_bz | 对应操作(0选择1提示2限制3选择停4停医嘱) |
| dytssm | varchar(100) | 对应操作提示限制选择内容 |
| isshow | ut_bz | 是否显示在医嘱录入分类中 |
| ypbz | ut_bz | 医嘱标志(0药品1项目2成套3手术) |
| xmlbjh | varchar(100) | 项目类别集合(用,分开如:1,) |
| memo | ut_mc32 | 备注 |
| ⚠️ jlzt | ut_bz | 状态(0有效1作废) |
| yxwybz | ut_bz | 是否唯一有效(0可多条有效1仅一条有效) |

---

## BQ_YS_BLPRINT

**用途**: (病历打印记录库)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| frmcode | ut_xh9 | 病历表单码 |
| ctrlcaption | ut_mc32 | 当前名称 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| rowno | ut_xh9 | 行号 |
| value | text | 内容 |
| type | ut_bz | 标志 0文本 1图像 |
| ⚠️ jlzt | ut_bz | 记录状态 0未打印 1已打印 |
| maxpage | ut_xh9 | 续打的最后页码 |
| bcxh | ut_xh12 | 增加记录已打印的病程最大序号 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| if | not | - |

---

## BQ_YS_NBLPRINT

**用途**: (医生站按钮权限)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| frmcode | ut_xh9 | 病历表单码 |
| ctrlcaption | ut_mc32 | 当前名称 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| rowno | ut_xh9 | 行号 |
| value | text | 内容 |
| type | ut_bz | 标志 0文本 1图像 |
| ⚠️ jlzt | ut_bz | 记录状态 0未打印 1已打印 |
| maxpage | ut_xh9 | 续打的最后页码 |
| bcxh | ut_xh12 | 增加记录已打印的病程最大序号 |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| if | not | - |

---

## BQ_YS_BTNQX

**用途**: (医生站按钮权限)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| gzgw | ut_dm2 | 岗位代码 |
| 🔗 zgdm | ut_czyh | 职工代码 |
| menu | ut_menu | 菜单代码 |
| ctrlname | ut_mc32 | 控件名称 |
| clsname | ut_mc32 | 控件类型 |
| state | ut_zt | 状态 1为允许使用 0 禁用 |
| runmode | ut_bz | 控制类型 |
| ctrlcation | ut_mc32 | 控件标题名称 |

---

## BQ_YS_MENU

**用途**: (医生站菜单)


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| menu | ut_menu | - |
| menu_name | ut_mc32 | - |
| dll | ut_mc32 | - |
| proc_name | ut_mc32 | - |
| apptype | ut_bz | - |
| frmcode | int | - |
| ico | ut_bz | - |
| ⚠️ jlzt | ut_bz | - |
| 🔗 xtdldm | ut_dm2 | 系统大类代码 |

---

## BQ_YS_GWQXDY

**用途**: 重点病人设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| menu | ut_menu | - |
| gzgw | ut_dm2 | - |
| 🔗 zgdm | ut_czyh | - |
| if | not | - |

---

## BQ_ZL_ZDBRSZ

**用途**: 重点病人设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 重点病人代码 |
| name | ut_mc64 | 重点病人名称 |
| sz_sql | varchar(1000) | 查询设置sql |
| ⚠️ jlzt | ut_bz | 记录状态(0-使用，1-不使用) |
| memo | ut_memo | 备注 |

---

## ZY_YS_WBXDSZ

**用途**: 医生站文本序打设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xh9 | 住院医生站病历代码BQ_YS_BLDMK.id |
| name | ut_mc32 | 住院医生站病历名称BQ_YS_BLDMK.name |
| rowcounts | int | 每页行数 |
| rowwidth | int | 每行长度(最多不超过400个字) |
| rowheight | int | 每行高度 |
| fontsize | int | 字体大小 |

---

## ZY_YS_WBXDZBSZ

**用途**: 医生站文本序打坐标设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码(内码) |
| xmmc | varchar | 名称 |
| x | ut_sl10 | 横坐标 |
| y | ut_sl10 | 纵坐标 |
| sfdy | ut_bz | 是否打印0打印，1不打印 |
| lb | ut_xh9 | ZY_YS_WBXDSZ.id |
| note | varchar | 备注 |

---

## ZY_YS_WBDYJLK

**用途**: 文本打印日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲内容>=1：婴儿内容，ZY_BABYSYK.xh) |
| pageno | int | 页号 |
| rowno | int | 行号 |
| rowofall | int | 在文本中的序号 |
| zwnr | varchar(800) | 正文内容 |
| dybz | ut_bz | 打印标志(0未打印，1打印完成) |
| zwlb | ut_xh9 | 正文类别 BQ_YS_BLDMK.id |
| nbxh | int | 内部序号 |
| create | index | - |

---

## ZY_YS_NWBDYJLK

**用途**: 文本打印日志


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号(0：母亲内容>=1：婴儿内容，ZY_BABYSYK.xh) |
| pageno | int | 页号 |
| rowno | int | 行号 |
| rowofall | int | 在文本中的序号 |
| zwnr | varchar(800) | 正文内容 |
| dybz | ut_bz | 打印标志(0未打印，1打印完成) |
| zwlb | ut_xh9 | 正文类别 BQ_YS_BLDMK.id |
| nbxh | int | 内部序号 |
| create | index | - |

---

## YJ_SQDCZK

**用途**: 申请单成组模板库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| mbmc | ut_mc32 | 模板名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| xtbz | ut_bz | 系统标志 0通用 1门诊2住院 |
| syfw | ut_bz | 使用范围 0全院1科室2个人 |
| 🔗 ksysdm | ut_czyh | syfw为1科室代码2医生工号 |
| 🔗 zddm | ut_zddm | 病种代码 |
| ⚠️ jlzt | ut_bz | 记录状态0有效1停用 |
| sqdxh | varchar(255) | 明细申请单号组合，由于一个模板对应多个申请单 |
| memo | ut_memo | 备注 |
| create | index | - |
| create | index | - |

---

## YJ_SQDCZMXK

**用途**: 申请单模板明细表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| mbxh | ut_xh9 | 模板序号YJ_SQDCZK.xh |
| sqdxh | ut_xh9 | 申请单序号，对应当前内容是那个申请单的 |
| zyxh | ut_xh9 | 值域序号 |
| 🔗 valuedm | varchar(200) | 值域内容代码  当zlx=3，4 时有效 |
| value | varchar(1000) | 值域内容 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YJ_SQDCZXMK

**用途**: 申请单模板项目表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| mbxh | ut_xh9 | 模板序号 |
| sqdxh | ut_xh9 | 申请单序号 |
| 🔗 xmdm | ut_xmdm | 收费项目代码，或者临床项目代码 |
| xmmc | ut_mc32 | 项目名称 |
| lb | ut_bz | 类别,0收费项目 1临床项目 |
| xmsl | ut_xh9 | 数量 |
| sqdsjxm | ut_xmdm | 申请单上级项目 |
| sqdxmbz | ut_mc64 | 申请单项目备注 |
| create | index | - |
| create | index | - |
| create | index | - |

---

## YJ_SQDZXKS

**用途**: 申请单执行科室库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| mbxh | ut_xh9 | 模板序号 |
| ksid | ut_ksdm | 科室代码 |
| ksmc | ut_mc32 | 科室名称 |
| xtbz | ut_bz | 系统标志 0通用 1门诊2住院 |

---

## BQ_YS_BLHJJLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_xh9 | 首页序号 |
| yexh | ut_xh9 | 婴儿序号 |
| xgxh | ut_xh9 | 相关序号 |
| blid | ut_xh9 | 病历代码 |
| xgys | ut_czyh | 最近修改医生 |
| ysjb | ut_bz | 医生级别 |
| xgsj | ut_rq16 | 最近修改时间 |
| create | clustered | - |

---

## BQ_YS_YCFMJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | - |
| fmgc | text | - |
| fmhjl | text | - |
| 🔗 jszdm | ut_czyh | - |
| 📅 jlrq | ut_rq16 | - |
| yexh | ut_syxh | - |

---

## BQ_YS_YLZXX

**用途**: 医疗组设置


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 代码 |
| name | ut_mc64 | 名称 |
| py | ut_py | 拼音 |
| wb | ut_py | 五笔 |
| bh | ut_xh9 | 编号   对应BQ_YS_YLXZXXB中的bh |
| 🔗 zyysdm | ut_czyh | 住院医生代码 |
| zyysmc | ut_name | 住院医生姓名 |
| 🔗 zzysdm | ut_czyh | 主治医生代码 |
| zzysmc | ut_name | 主治医生名称 |
| 🔗 fzrysdm | ut_czyh | 副主任医生代码 |
| fzrysmc | ut_name | 副主任医生名称 |
| 🔗 zrysdm | ut_czyh | 主任医生代码 |
| zrysmc | ut_name | 主任医生姓名 |
| ⚠️ jlzt | ut_bz | 0	有效 1 无效 |
| 🔗 bqdm | ut_ksdm | 病区编码 |

---

## BQ_YS_JSZLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_xmdm | - |
| name | ut_mc32 | - |
| py | ut_py | - |
| wb | ut_py | - |
| ⚠️ jlzt | ut_bz | - |

---

## BQ_YS_YLXZXXB

**用途**: 医疗小组信息表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| bh | ut_xh9 | 编号 |
| 🔑 ksdm | ut_ksdm | 科室代码 |
| 🔗 zzysdm | ut_czyh | 主诊医生代码 |
| ⚠️ jlzt | ut_bz | 记录状态   0：停止  1：启用 |
| name | ut_mc64 | 医疗小组名称 |
| 🔗 bqdm | ut_ksdm | 病区编码 |

---

## BQ_YS_YLXZCYXXB

**用途**: 医疗小组成员信息表


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| bh | ut_xh9 | 编号   对应BQ_YS_YLXZXXB中的bh |
| 🔗 ysdm | ut_czyh | 医生代码 |

---

## BQ_YS_BLGSXX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| navxh | ut_xh12 | 导航关键字序号，一般为 -1 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| 🔑 syxh | ut_xh12 | 病人关键字	  （门诊病历为挂号序号，住院病历为首页序号） |
| yexh | ut_xh12 | 病人婴儿序号 |
| frmcode | int | 表单代码 |
| doc | text | 原始信息（病历界面保存的原始文本信息，节点信息，选择节点信息） |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_YS_TYBLK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| frmcode | int | 病历代码 |
| 🔑 syxh | ut_syxh | 首页序号,住院=syxh 门诊=patid |
| yexh | ut_syxh | 婴儿序号 |
| syfw | ut_bz | 适用范围 0住院 1门诊 2护理 |
| ghxh | ut_xh12 | 挂号序号 门诊专用，住院=0 |
| 🔗 ysdm | ut_czyh | 医生代码 门诊专用 |
| doc | text | 病历内容XML |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |
| create | index | - |

---

## BQ_HS_HLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_HLJLD.xh  注意必须和主表同名 |
| hlinfo | text | 护理明细信息内容 |
| idx | int | 排序字段 |

---

## BQ_HS_HLPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| mz | ut_mc32 | 民族 |
| zy | ut_mc32 | 职业 |
| hy | ut_mc16 | 婚姻 |
| gjmc | ut_mc32 | 国家名称 |
| whcd | ut_mc16 | 文化程度 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| sjzlsj | ut_rq16 | 收集资料时间 |
| ryfs | ut_mc16 | 入院方式 |
| 🔗 ryzddm | ut_zddm | 入院诊断代码 |
| ryzdmc | ut_mc32 | 入院诊断名称 |
| jws | text | 既望史 |
| jzs | text | 家族史 |
| gms | text | 过敏史 |
| gmy | text | 过敏源 |
| hltj | text | 护理体检 |
| hltj_node | text | 护理体检(节点信息) |
| shzk | text | 生活状况 |
| shzk_node | text | 生活状况(节点信息) |
| xlshpg | text | 心理社会评估 |
| xlshpg_node | text | 心理社会评估(节点信息) |
| jyxqpg | text | 教育需求评估 |
| jyxqpg_node | text | 教育需求评估(节点信息) |
| yxzlms | text | 阳性资料描述 |
| zkjc | text | 专科检查 |
| cypj | ut_mc64 | 出院评价 |
| pgz | ut_name | 评估者 |
| cysj | ut_rq16 | 出院时间 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| xcwt | ut_bz | 现存问题 |
| cyzd | ut_bz | 出院指导 |
| qx | ut_mc32 | 去向 |
| hs | ut_name | 护士签名 |
| hsz | ut_name | 护士长签名 |

---

## BQ_HS_HLWS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 hsdm | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| wsmc | ut_mc64 | 标题 |
| wsnr | text | 文书内容 |

---

## BQ_HS_HLCFJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| lrczyh | ut_czyh | 录入操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| title | ut_mc64 | 标题 |
| note | text | 文书内容 |

---

## BQ_HS_HLJHD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| hlzd | text | 护理诊断 |
| xgys | text | 相关因素 |
| yqmb | text | 预期目标 |
| lrczyh | ut_czyh | 录入操作员号 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 hszdm | ut_czyh | 护士长代码 |
| hszxm | ut_name | 护士长姓名 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLJHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| subxh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| note | text | 计划内容 |

---

## BQ_HS_CYPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| 🔗 cyzddm | ut_zddm | 出院诊断代码 |
| cyzdmc | ut_mc32 | 出院诊断名称 |
| cyhzc | ut_mc64 | 出院后住处 |
| lxfs | ut_mc64 | 联系方式 |
| cypg | text | 出院评估 |
| cypg_node | text | 出院评估(节点) |
| cyzd | text | 出院指导 |
| cyzd_node | text | 出院指导(节点) |
| cydy | text | 出院带药 |
| hs | ut_name | 护士签名 |
| hsz | ut_name | 护士长签名 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLHZJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| note | text | 会诊原因 |
| hlwt | ut_mc64 | 护理问题 |
| 📅 hzrq | ut_rq16 | 会诊日期 |
| hzyy | ut_mc64 | 会诊医院 |
| hzhs | ut_name | 会诊护师 |
| zqz | ut_name | 征求者 |
| hslist | text | 会诊护士列表 |
| hshyj | text | 护士会意见 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_APGAR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| xl0 | ut_mc32 | 心率<1min |
| hx0 | ut_mc32 | 呼吸<1min |
| jzl0 | ut_mc32 | 肌张力<1min |
| fy0 | ut_mc32 | 反应<1min |
| pf0 | ut_mc32 | 皮肤<1min |
| sum0 | int | 得分<1min |
| pj0 | ut_mc64 | 评价<1min |
| xl1 | ut_mc32 | 心率=1min |
| hx1 | ut_mc32 | 呼吸=1min |
| jzl1 | ut_mc32 | 肌张力=1min |
| fy1 | ut_mc32 | 反应=1min |
| pf1 | ut_mc32 | 皮肤=1min |
| sum1 | int | 得分=1min |
| pj1 | ut_mc64 | 评价=1min |
| xl5 | ut_mc32 | 心率=5min |
| hx5 | ut_mc32 | 呼吸=5min |
| jzl5 | ut_mc32 | 肌张力=5min |
| fy5 | ut_mc32 | 反应=5min |
| pf5 | ut_mc32 | 皮肤=5min |
| sum5 | int | 得分=5min |
| pj5 | ut_mc64 | 评价=5min |
| xl15 | ut_mc32 | 心率=15min |
| hx15 | ut_mc32 | 呼吸=15min |
| jzl15 | ut_mc32 | 肌张力=15min |
| fy15 | ut_mc32 | 反应=15min |
| pf15 | ut_mc32 | 皮肤=15min |
| sum15 | int | 得分=15min |
| pj15 | ut_mc64 | 评价=15min |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_DZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_DZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_DZHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |

---

## BQ_HS_ICUWZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| rssj | ut_rq16 | 入室时间 |
| jxtq | ut_bz | 机械通气 |
| hxjms | ut_mc32 | 呼吸机模式 |
| qgcgr | ut_rq16 | 气管插管日 |
| qgqkr | ut_rq16 | 气管切开日 |
| wwjm | ut_bz | 外围静脉 |
| zxjmr | ut_rq16 | 中心静脉日 |
| lzdnr | ut_rq16 | 留置导尿日 |
| wg | ut_bz | 胃管 |
| qkfxq | ut_mc16 | 切口负吸球 |
| qtdg | text | 其他导管 |
| qtxx | text | 其他信息 |
| jt | int | 晶体 |
| jat | int | 胶体 |
| gs | int | 管饲 |
| szjt | int | 术中晶体 |
| szjti | int | 术中胶体 |
| nl | int | 尿量 |
| py | int | 脾引 |
| sx | int | 失血 |
| wgsc | ut_mc32 | 胃管输出 |
| yxgstg | ut_mc16 | 右胸管/双套管 |
| pfwz | ut_bz | 皮肤情况(完整) |
| pfws | ut_bz | 皮肤情况(外伤) |
| pfrc | ut_bz | 皮肤情况(褥疮) |
| rbms | text | 日班描述 |
| zbms | text | 中班描述 |
| ybms | text | 夜班描述 |
| rbcs | text | 日班措施 |
| zbcs | text | 中班措施 |
| ybcs | text | 夜班措施 |
| rmqm | ut_mc32 | 日班签名 |
| zbqm | ut_mc32 | 中班签名 |
| ybqm | ut_mc32 | 夜班签名 |

---

## BQ_HS_ICUWZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BBQ_HS_ICUWZHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |

---

## BQ_HS_NWKWZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_NWKWZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_NWKWZHLJLD.xh  注意必须和主表同名 |
| hlinfo | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_TWD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| dbcs | ut_mc16 | 大便次数 |
| xbcs | int | 小便次数 |
| xbl | ut_sl10 | 尿量 |
| tl | ut_sl10 | 痰量 |
| yll | ut_sl10 | 引流量 |
| otl | ut_sl10 | 呕吐量 |
| rl | ut_sl10 | 入量 |
| cl | ut_sl10 | 出量 |
| tz | ut_mc16 | 体重 |
| shts | ut_mc32 | 术后天数 |
| ryts | ut_mc32 | 入院天数 |
| xqyll | ut_sl10 | 胸腔引流 |
| fqyll | ut_sl10 | 腹腔引流 |
| tgyll | ut_sl10 | T管引流 |
| pqyll | ut_sl10 | 盆腔引流 |
| cxl | ut_mc16 | 出血量 |
| ywgm | ut_mc32 | 药物过敏 |
| wcjy | ut_sl10 | 胃肠减压 |
| sg | ut_sl10 | 身高 |
| fw | ut_sl10 | 胸围 |
| ylby1 | ut_sl10 | 引流备用1 |
| ylby2 | ut_sl10 | 引流备用2 |
| xy | ut_mc32 | 血压 |
| clhz | ut_sl10 | 总出量 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| mx | ut_mc32 | 脉象 |
| sx | ut_mc32 | 舌象 |
| fbjq | ut_mc16 | 发病节气 |
| memo | ut_memo | 备注 |
| memo1 | ut_memo | - |
| memo2 | ut_memo | - |
| memo1mc | ut_memo | - |
| memo2mc | ut_memo | - |

---

## BQ_HS_TWDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_TWD.xh  注意必须和主表同名 |
| cjsj | varchar(24) | 采集日期 |
| sj | ut_rq8 | 采集时间 |
| tw | numeric(5 | 体温 |
| mb | int | 脉搏 |
| hx | int | 呼吸 |
| xy | int | 血压 |
| xl | int | 心律 |
| wljw | numeric(5 | 物理降温 |
| sbsm | ut_mc64 | 上标说明 |
| xbsm | ut_mc64 | 下标说明 |
| qbxl | ut_mc16 | 起搏心律 |
| rghx | ut_mc16 | 人工呼吸 |
| kb | ut_mc16 | 口表 |
| yb | ut_mc16 | 腋表 |
| gw | ut_mc16 | 肛温 |

---

## BQ_HS_SQFSJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| fsczyh | ut_czyh | 访视护士签名 |
| fsczym | ut_name | 访视护士签名 |
| jsxm | ut_name | 家属签名 |
| 📅 fsrq | ut_rq16 | 访视日期 |
| ssxj | text | 手术宣教 |
| ssxj_node | text | 手术宣教 |
| hssqzb | text | 核实术前准备 |
| hssqzb_node | text | 核实术前准备 |

---

## BQ_HS_RYPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| hy | ut_mc16 | 婚姻 |
| ksmc | ut_mc32 | 科室名称 |
| cwh | ut_cwdm | 床位号 |
| bqmc | ut_mc32 | 病区名称 |
| blh | ut_blh | 病历号 |
| zghs | ut_czyh | 主管护士 |
| zghsxm | ut_name | 主管护士姓名 |
| jzys | ut_czyh | 经治医生 |
| jzysxm | ut_name | 经治医生姓名 |
| zy | ut_mc32 | 职业 |
| whcd | ut_mc16 | 文化程度 |
| mz | ut_mc32 | 民族 |
| zjxy | ut_mc32 | 宗教信仰 |
| csd | ut_mc32 | 出生地 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| rysl | ut_mc16 | 入院时令 |
| fbjq | ut_mc16 | 发病节气 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| gzdw | ut_mc64 | 工作单位 |
| jtdz | ut_mc64 | 家庭地址 |
| jjlxr | ut_mc16 | 紧急联系人 |
| hzgx | ut_mc16 | 与患者关系 |
| lxrdh | ut_mc16 | 联系人电话 |
| ryzdzy | ut_mc64 | 入院诊断(中医) |
| 🔗 zdzydm | ut_mc16 | 入院诊断代码(中医) |
| ryzdxy | ut_mc64 | 入院诊断(西医) |
| 🔗 zdxydm | ut_mc16 | 入院诊断代码(西医) |
| gqs | ut_mc64 | 过去史 |
| gms | ut_mc64 | 过敏史 |
| ryfs | ut_mc16 | 入院方式 |
| ryhs | ut_mc16 | 入院护送 |
| zly | ut_mc16 | 带入自理药（1、有  0、无） |
| qdh | ut_mc16 | 劝带回（1、是  0、否） |
| rydr | ut_mc16 | 入院带入（0、门诊卡  1、急诊病历  2、X线摄片） |
| bg | ut_mc16 | 保管（0、病历夹  1、医生  2、病人） |
| tgjc | text | 体格检查 |
| tgjc_node | text | 体格检查 |
| qt | text | 其他 |
| qt_node | text | 其他 |
| hszqm | ut_name | 护士长签名 |

---

## BQ_HS_BCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| navxh | ut_xh12 | 导航序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 病程录时间 |
| bcmc | ut_mc32 | 病程名称 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 xghsdm | ut_czyh | 修改护士代码 |
| xghsxm | ut_name | 修改护士姓名 |
| frmcode | ut_xh9 | 病历代码 |
| xgxh | ut_mc16 | 相关序号 |
| memo | ut_memo | 备注 |
| notes | text | 病程录内容(数据内容) |
| note_xml | text | 病程表单内容（表单原形业务数据内容XML结构） |
| ssbz | ut_bz | 手术标志 0 普通病程记录 1 术后病程开始记录(作为打印分页使用) |
| yexh | ut_syxh | 增加婴儿序号 |
| pageno | int | 页号 |
| rownum | int | 行号 |
| dybz | ut_bz | - |
| create | clustered | - |

---

## BQ_HS_SSHLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| sssj | ut_rq16 | 手术时间 |
| 🔗 ssdm | ut_mc32 | 手术代码 |
| ssmc | ut_mc64 | 手术名称 |
| ssbw | ut_mc64 | 手术部位 |
| ssfj | ut_mc64 | 手术室间 |
| hlqk | text | 护理情况 |
| hlqk_node | text | 护理情况节点 |

---

## BQ_HS_SSHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_SSHLJL.xh  注意必须和主表同名 |
| info | text | 手术护理明细信息内容 |

---

## BQ_HS_HLRYL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| mz | ut_mc32 | 民族 |
| jg | ut_mc32 | 籍贯 |
| csd | ut_mc64 | 出生地 |
| hy | ut_mc16 | 婚姻 |
| zy | ut_mc32 | 职业 |
| whcd | ut_mc16 | 文化程度 |
| zjxy | ut_mc32 | 宗教信仰 |
| dw | ut_mc64 | 单位 |
| zz | ut_mc64 | 住址 |
| yb | ut_mc16 | 邮编 |
| dh | ut_mc32 | 电话 |
| rysl | ut_mc16 | 入院时令 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| fbjq | ut_mc16 | 发病节气 |
| lxr | ut_mc32 | 联系人 |
| yhzgx | ut_mc32 | 与患者关系 |
| lxdh | ut_mc32 | 联系电话 |
| zs | text | 主诉 |
| zybq | text | 主要病情 |
| gqs | text | 过去史 |
| ryfs | text | 入院方式 |
| ryfs_node | text | 入院方式(节点) |
| ybtz | text | 一般体征 |
| ybtz_node | text | 一般体征(节点) |
| wz | text | 望诊 |
| wz_node | text | 望诊(节点) |
| wenz | text | 闻诊 |
| wenz_node | text | 闻诊(节点) |
| wenzhen | text | 问诊 |
| wenzhen_node | text | 问诊(节点) |
| qz | text | 切诊 |
| qz_node | text | 切诊(节点) |
| qt | text | 其他 |
| qt_node | text | 其他(节点) |
| ryxc | text | 入院宣传 |
| ryxc_node | text | 入院宣传(节点) |
| jlsj | ut_rq16 | 记录时间 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 hszdm | ut_czyh | 护士长代码 |
| hszxm | ut_name | 护士长姓名 |

---

## BQ_HS_SCHCL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| zybq | text | 主要病情 |
| zybq_node | text | 主要病情(节点) |
| byin | text | 病因 |
| byin_node | text | 病因 |
| bw | text | 病位 |
| bw_node | text | 病位 |
| bx | text | 病性 |
| bx_node | text | 病性 |
| shqj | text | 生活起居 |
| shqj_node | text | 生活起居(节点) |
| qztz | text | 情志调整 |
| qztz_node | text | 情志调整(节点) |
| ystj | text | 饮食调节 |
| ystj_node | text | 饮食调节(节点) |
| fyth | text | 服药调护 |
| fyth_node | text | 服药调护(节点) |
| bqgc | text | 病情观察 |
| bqgc_node | text | 病情观察(节点) |
| jkjy | text | 健康教育 |
| jkjy_node | text | 健康教育(节点) |
| qt | text | 其他 |
| qt_node | text | 其他(节点) |
| jlsj | ut_rq16 | 记录时间 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |

---

## BQ_HS_WZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| rbxj | text | 日班小结 |
| zbxj | text | 中班小结 |
| ybxj | text | 夜班小结 |
| rbczyh | ut_czyh | 日班小结操作员 |
| zbczyh | ut_czyh | 中班小结操作员 |
| ybczyh | ut_czyh | 夜班小结操作员 |

---

## BQ_HS_WZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_WZHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_RYXZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| kszrxh | ut_czyh | - |
| bqhszxh | ut_czyh | - |
| cwysxh | ut_czyh | - |
| cwhsxh | ut_czyh | - |
| xjhsxh | ut_czyh | - |
| 📅 lrrq | ut_rq16 | - |

---

## BQ_HLCYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| 🔗 zdhsdm | ut_czyh | - |
| 📅 lrrq | ut_rq16 | - |
| jkzd | text | - |
| fyzd | text | - |

---

## BQ_HS_HSJBJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jbrq | ut_rq16 | 交班日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| zbnr | text | 早班内容 |
| wbnr | text | 午班内容 |
| ybnr | text | 夜班内容 |
| 🔗 zbhsdm | ut_czyh | 早班护士代码 |
| 🔗 wbhsdm | ut_czyh | 午班护士代码 |
| 🔗 ybhsdm | ut_czyh | 夜班护士代码 |

---

## BQ_HS_HLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_HLJLD.xh  注意必须和主表同名 |
| hlinfo | text | 护理明细信息内容 |

---

## BQ_HS_HLPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| mz | ut_mc32 | 民族 |
| zy | ut_mc32 | 职业 |
| hy | ut_mc16 | 婚姻 |
| gjmc | ut_mc32 | 国家名称 |
| whcd | ut_mc16 | 文化程度 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| sjzlsj | ut_rq16 | 收集资料时间 |
| ryfs | ut_mc16 | 入院方式 |
| 🔗 ryzddm | ut_zddm | 入院诊断代码 |
| ryzdmc | ut_mc32 | 入院诊断名称 |
| jws | text | 既望史 |
| jzs | text | 家族史 |
| gms | text | 过敏史 |
| gmy | text | 过敏源 |
| hltj | text | 护理体检 |
| hltj_node | text | 护理体检(节点信息) |
| shzk | text | 生活状况 |
| shzk_node | text | 生活状况(节点信息) |
| xlshpg | text | 心理社会评估 |
| xlshpg_node | text | 心理社会评估(节点信息) |
| jyxqpg | text | 教育需求评估 |
| jyxqpg_node | text | 教育需求评估(节点信息) |
| yxzlms | text | 阳性资料描述 |
| zkjc | text | 专科检查 |
| cypj | ut_mc64 | 出院评价 |
| pgz | ut_name | 评估者 |
| cysj | ut_rq16 | 出院时间 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| xcwt | ut_bz | 现存问题 |
| cyzd | ut_bz | 出院指导 |
| qx | ut_mc32 | 去向 |
| hs | ut_name | 护士签名 |
| hsz | ut_name | 护士长签名 |

---

## BQ_HS_HLWS


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔗 hsdm | ut_czyh | 操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| wsmc | ut_mc64 | 标题 |
| wsnr | text | 文书内容 |

---

## BQ_HS_HLCFJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| lrczyh | ut_czyh | 录入操作员号 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| title | ut_mc64 | 标题 |
| note | text | 文书内容 |

---

## BQ_HS_HLJHD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| hlzd | text | 护理诊断 |
| xgys | text | 相关因素 |
| yqmb | text | 预期目标 |
| lrczyh | ut_czyh | 录入操作员号 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 hszdm | ut_czyh | 护士长代码 |
| hszxm | ut_name | 护士长姓名 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLJHMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| subxh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| note | text | 计划内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |
| gridname | ut_mc64 | 表格组件名称 |

---

## BQ_HS_CYPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| 🔗 cyzddm | ut_zddm | 出院诊断代码 |
| cyzdmc | ut_mc32 | 出院诊断名称 |
| cyhzc | ut_mc64 | 出院后住处 |
| lxfs | ut_mc64 | 联系方式 |
| cypg | text | 出院评估 |
| cypg_node | text | 出院评估(节点) |
| cyzd | text | 出院指导 |
| cyzd_node | text | 出院指导(节点) |
| cydy | text | 出院带药 |
| hs | ut_name | 护士签名 |
| hsz | ut_name | 护士长签名 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_HLHZJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| ksmc | ut_mc32 | 科室名称 |
| bqmc | ut_mc32 | 病区名称 |
| cwh | ut_cwdm | 床位号 |
| blh | ut_blh | 病历号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| note | text | 会诊原因 |
| hlwt | ut_mc64 | 护理问题 |
| 📅 hzrq | ut_rq16 | 会诊日期 |
| hzyy | ut_mc64 | 会诊医院 |
| hzhs | ut_name | 会诊护师 |
| zqz | ut_name | 征求者 |
| hslist | text | 会诊护士列表 |
| hshyj | text | 护士会意见 |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_APGAR


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| xl0 | ut_mc32 | 心率<1min |
| hx0 | ut_mc32 | 呼吸<1min |
| jzl0 | ut_mc32 | 肌张力<1min |
| fy0 | ut_mc32 | 反应<1min |
| pf0 | ut_mc32 | 皮肤<1min |
| sum0 | int | 得分<1min |
| pj0 | ut_mc64 | 评价<1min |
| xl1 | ut_mc32 | 心率=1min |
| hx1 | ut_mc32 | 呼吸=1min |
| jzl1 | ut_mc32 | 肌张力=1min |
| fy1 | ut_mc32 | 反应=1min |
| pf1 | ut_mc32 | 皮肤=1min |
| sum1 | int | 得分=1min |
| pj1 | ut_mc64 | 评价=1min |
| xl5 | ut_mc32 | 心率=5min |
| hx5 | ut_mc32 | 呼吸=5min |
| jzl5 | ut_mc32 | 肌张力=5min |
| fy5 | ut_mc32 | 反应=5min |
| pf5 | ut_mc32 | 皮肤=5min |
| sum5 | int | 得分=5min |
| pj5 | ut_mc64 | 评价=5min |
| xl15 | ut_mc32 | 心率=15min |
| hx15 | ut_mc32 | 呼吸=15min |
| jzl15 | ut_mc32 | 肌张力=15min |
| fy15 | ut_mc32 | 反应=15min |
| pf15 | ut_mc32 | 皮肤=15min |
| sum15 | int | 得分=15min |
| pj15 | ut_mc64 | 评价=15min |
| 📅 lrrq | ut_rq16 | 录入日期 |

---

## BQ_HS_DZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_DZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_DZHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |

---

## BQ_HS_ICUWZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| rssj | ut_rq16 | 入室时间 |
| jxtq | ut_bz | 机械通气 |
| hxjms | ut_mc32 | 呼吸机模式 |
| qgcgr | ut_rq16 | 气管插管日 |
| qgqkr | ut_rq16 | 气管切开日 |
| wwjm | ut_bz | 外围静脉 |
| zxjmr | ut_rq16 | 中心静脉日 |
| lzdnr | ut_rq16 | 留置导尿日 |
| wg | ut_bz | 胃管 |
| qkfxq | ut_mc16 | 切口负吸球 |
| qtdg | text | 其他导管 |
| qtxx | text | 其他信息 |
| jt | int | 晶体 |
| jat | int | 胶体 |
| gs | int | 管饲 |
| szjt | int | 术中晶体 |
| szjti | int | 术中胶体 |
| nl | int | 尿量 |
| py | int | 脾引 |
| sx | int | 失血 |
| wgsc | ut_mc32 | 胃管输出 |
| yxgstg | ut_mc16 | 右胸管/双套管 |
| pfwz | ut_bz | 皮肤情况(完整) |
| pfws | ut_bz | 皮肤情况(外伤) |
| pfrc | ut_bz | 皮肤情况(褥疮) |
| rbms | text | 日班描述 |
| zbms | text | 中班描述 |
| ybms | text | 夜班描述 |
| rbcs | text | 日班措施 |
| zbcs | text | 中班措施 |
| ybcs | text | 夜班措施 |
| rmqm | ut_mc32 | 日班签名 |
| zbqm | ut_mc32 | 中班签名 |
| ybqm | ut_mc32 | 夜班签名 |

---

## BQ_HS_ICUWZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BBQ_HS_ICUWZHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_NWKWZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_NWKWZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_NWKWZHLJLD.xh  注意必须和主表同名 |
| hlinfo | text | 护理明细信息内容 |

---

## BQ_HS_TWD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| dbcs | ut_mc16 | 大便次数 |
| xbcs | int | 小便次数 |
| xbl | ut_sl10 | 尿量 |
| tl | ut_sl10 | 痰量 |
| yll | ut_sl10 | 引流量 |
| otl | ut_sl10 | 呕吐量 |
| rl | ut_sl10 | 入量 |
| cl | ut_sl10 | 出量 |
| tz | ut_mc16 | 体重 |
| shts | ut_mc32 | 术后天数 |
| ryts | ut_mc32 | 入院天数 |
| xqyll | ut_sl10 | 胸腔引流 |
| fqyll | ut_sl10 | 腹腔引流 |
| tgyll | ut_sl10 | T管引流 |
| pqyll | ut_sl10 | 盆腔引流 |
| cxl | ut_mc16 | 出血量 |
| ywgm | ut_mc32 | 药物过敏 |
| wcjy | ut_sl10 | 胃肠减压 |
| sg | ut_sl10 | 身高 |
| fw | ut_sl10 | 胸围 |
| ylby1 | ut_sl10 | 引流备用1 |
| ylby2 | ut_sl10 | 引流备用2 |
| xy | ut_mc32 | 血压 |
| clhz | ut_sl10 | 总出量 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| mx | ut_mc32 | 脉象 |
| sx | ut_mc32 | 舌象 |
| fbjq | ut_mc16 | 发病节气 |
| memo | ut_memo | 备注 |
| memo1 | ut_memo | - |
| memo2 | ut_memo | - |
| memo1mc | ut_memo | - |
| memo2mc | ut_memo | - |

---

## BQ_HS_TWDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_TWD.xh  注意必须和主表同名 |
| cjsj | varchar(24) | 采集日期 |
| sj | ut_rq8 | 采集时间 |
| tw | numeric(5 | 体温 |
| mb | int | 脉搏 |
| hx | int | 呼吸 |
| xy | int | 血压 |
| xl | int | 心律 |
| wljw | numeric(5 | 物理降温 |
| sbsm | ut_mc64 | 上标说明 |
| xbsm | ut_mc64 | 下标说明 |
| qbxl | ut_mc16 | 起搏心律 |
| rghx | ut_mc16 | 人工呼吸 |
| kb | ut_mc16 | 口表 |
| yb | ut_mc16 | 腋表 |
| gw | ut_mc16 | 肛温 |

---

## BQ_HS_SQFSJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | syxh |
| yexh | ut_syxh | yexh |
| fsczyh | ut_czyh | 访视护士签名 |
| fsczym | ut_name | 访视护士签名 |
| jsxm | ut_name | 家属签名 |
| 📅 fsrq | ut_rq16 | 访视日期 |
| ssxj | text | 手术宣教 |
| ssxj_node | text | 手术宣教 |
| hssqzb | text | 核实术前准备 |
| hssqzb_node | text | 核实术前准备 |

---

## BQ_HS_RYPGD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| hzxm | ut_name | 患者姓名 |
| sex | ut_mc16 | 患者性别 |
| age | ut_mc16 | 患者年龄 |
| hy | ut_mc16 | 婚姻 |
| ksmc | ut_mc32 | 科室名称 |
| cwh | ut_cwdm | 床位号 |
| bqmc | ut_mc32 | 病区名称 |
| blh | ut_blh | 病历号 |
| zghs | ut_czyh | 主管护士 |
| zghsxm | ut_name | 主管护士姓名 |
| jzys | ut_czyh | 经治医生 |
| jzysxm | ut_name | 经治医生姓名 |
| zy | ut_mc32 | 职业 |
| whcd | ut_mc16 | 文化程度 |
| mz | ut_mc32 | 民族 |
| zjxy | ut_mc32 | 宗教信仰 |
| csd | ut_mc32 | 出生地 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| rysl | ut_mc16 | 入院时令 |
| fbjq | ut_mc16 | 发病节气 |
| 📅 jlrq | ut_rq16 | 记录日期 |
| gzdw | ut_mc64 | 工作单位 |
| jtdz | ut_mc64 | 家庭地址 |
| jjlxr | ut_mc16 | 紧急联系人 |
| hzgx | ut_mc16 | 与患者关系 |
| lxrdh | ut_mc16 | 联系人电话 |
| ryzdzy | ut_mc64 | 入院诊断(中医) |
| 🔗 zdzydm | ut_mc16 | 入院诊断代码(中医) |
| ryzdxy | ut_mc64 | 入院诊断(西医) |
| 🔗 zdxydm | ut_mc16 | 入院诊断代码(西医) |
| gqs | ut_mc64 | 过去史 |
| gms | ut_mc64 | 过敏史 |
| ryfs | ut_mc16 | 入院方式 |
| ryhs | ut_mc16 | 入院护送 |
| zly | ut_mc16 | 带入自理药（1、有  0、无） |
| qdh | ut_mc16 | 劝带回（1、是  0、否） |
| rydr | ut_mc16 | 入院带入（0、门诊卡  1、急诊病历  2、X线摄片） |
| bg | ut_mc16 | 保管（0、病历夹  1、医生  2、病人） |
| tgjc | text | 体格检查 |
| tgjc_node | text | 体格检查 |
| qt | text | 其他 |
| qt_node | text | 其他 |
| hszqm | ut_name | 护士长签名 |

---

## BQ_HS_BCJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| navxh | ut_xh12 | 导航序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 📅 jlrq | ut_rq16 | 病程录时间 |
| bcmc | ut_mc32 | 病程名称 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 xghsdm | ut_czyh | 修改护士代码 |
| xghsxm | ut_name | 修改护士姓名 |
| frmcode | ut_xh9 | 病历代码 |
| xgxh | ut_mc16 | 相关序号 |
| memo | ut_memo | 备注 |
| notes | text | 病程录内容(数据内容) |
| note_xml | text | 病程表单内容（表单原形业务数据内容XML结构） |
| ssbz | ut_bz | 手术标志 0 普通病程记录 1 术后病程开始记录(作为打印分页使用) |
| yexh | ut_syxh | 增加婴儿序号 |
| pageno | int | 页号 |
| rownum | int | 行号 |
| dybz | ut_bz | - |
| create | clustered | - |

---

## BQ_HS_SSHLJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| sssj | ut_rq16 | 手术时间 |
| 🔗 ssdm | ut_mc32 | 手术代码 |
| ssmc | ut_mc64 | 手术名称 |
| ssbw | ut_mc64 | 手术部位 |
| ssfj | ut_mc64 | 手术室间 |
| hlqk | text | 护理情况 |
| hlqk_node | text | 护理情况节点 |

---

## BQ_HS_SSHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_SSHLJL.xh  注意必须和主表同名 |
| info | text | 手术护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_HLRYL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| mz | ut_mc32 | 民族 |
| jg | ut_mc32 | 籍贯 |
| csd | ut_mc64 | 出生地 |
| hy | ut_mc16 | 婚姻 |
| zy | ut_mc32 | 职业 |
| whcd | ut_mc16 | 文化程度 |
| zjxy | ut_mc32 | 宗教信仰 |
| dw | ut_mc64 | 单位 |
| zz | ut_mc64 | 住址 |
| yb | ut_mc16 | 邮编 |
| dh | ut_mc32 | 电话 |
| rysl | ut_mc16 | 入院时令 |
| 📅 ryrq | ut_rq16 | 入院日期 |
| fbjq | ut_mc16 | 发病节气 |
| lxr | ut_mc32 | 联系人 |
| yhzgx | ut_mc32 | 与患者关系 |
| lxdh | ut_mc32 | 联系电话 |
| zs | text | 主诉 |
| zybq | text | 主要病情 |
| gqs | text | 过去史 |
| ryfs | text | 入院方式 |
| ryfs_node | text | 入院方式(节点) |
| ybtz | text | 一般体征 |
| ybtz_node | text | 一般体征(节点) |
| wz | text | 望诊 |
| wz_node | text | 望诊(节点) |
| wenz | text | 闻诊 |
| wenz_node | text | 闻诊(节点) |
| wenzhen | text | 问诊 |
| wenzhen_node | text | 问诊(节点) |
| qz | text | 切诊 |
| qz_node | text | 切诊(节点) |
| qt | text | 其他 |
| qt_node | text | 其他(节点) |
| ryxc | text | 入院宣传 |
| ryxc_node | text | 入院宣传(节点) |
| jlsj | ut_rq16 | 记录时间 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |
| 🔗 hszdm | ut_czyh | 护士长代码 |
| hszxm | ut_name | 护士长姓名 |

---

## BQ_HS_SCHCL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| yexh | ut_syxh | 婴儿序号 |
| zybq | text | 主要病情 |
| zybq_node | text | 主要病情(节点) |
| byin | text | 病因 |
| byin_node | text | 病因 |
| bw | text | 病位 |
| bw_node | text | 病位 |
| bx | text | 病性 |
| bx_node | text | 病性 |
| shqj | text | 生活起居 |
| shqj_node | text | 生活起居(节点) |
| qztz | text | 情志调整 |
| qztz_node | text | 情志调整(节点) |
| ystj | text | 饮食调节 |
| ystj_node | text | 饮食调节(节点) |
| fyth | text | 服药调护 |
| fyth_node | text | 服药调护(节点) |
| bqgc | text | 病情观察 |
| bqgc_node | text | 病情观察(节点) |
| jkjy | text | 健康教育 |
| jkjy_node | text | 健康教育(节点) |
| qt | text | 其他 |
| qt_node | text | 其他(节点) |
| jlsj | ut_rq16 | 记录时间 |
| 🔗 hsdm | ut_czyh | 护士代码 |
| hsxm | ut_name | 护士姓名 |

---

## BQ_HS_WZHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_WZHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_WZHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |

---

## BQ_RYXZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| kszrxh | ut_czyh | - |
| bqhszxh | ut_czyh | - |
| cwysxh | ut_czyh | - |
| cwhsxh | ut_czyh | - |
| xjhsxh | ut_czyh | - |
| 📅 lrrq | ut_rq16 | - |

---

## BQ_HLCYZD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 syxh | ut_syxh | - |
| yexh | ut_syxh | - |
| 🔗 zdhsdm | ut_czyh | - |
| 📅 lrrq | ut_rq16 | - |
| jkzd | text | - |
| fyzd | text | - |

---

## BQ_HS_HSJBJL


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 jbrq | ut_rq16 | 交班日期 |
| 📅 lrrq | ut_rq16 | 录入日期 |
| 🔗 bqdm | ut_ksdm | 病区代码 |
| zbnr | text | 早班内容 |
| wbnr | text | 午班内容 |
| ybnr | text | 夜班内容 |
| 🔗 zbhsdm | ut_czyh | 早班护士代码 |
| 🔗 wbhsdm | ut_czyh | 午班护士代码 |
| 🔗 ybhsdm | ut_czyh | 夜班护士代码 |

---

## BQ_HS_YHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 📅 hlrq | ut_rq16 | 护理日期 |
| rbxj | text | 日班小结 |
| rbxj_node | text | 日班小结 |
| zbxj | text | 中班小结 |
| zbxj_node | text | 中班小结 |
| ybxj | text | 夜班小结 |
| ybxj_node | text | 夜班小结 |
| rbczy | ut_name | 日班小结操作员 |
| zbczy | ut_name | 中班小结操作员 |
| ybczy | ut_name | 夜班小结操作员 |

---

## BQ_HS_YHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_YHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_SSHLSY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 📅 ssrq | ut_rq8 | 手术日期 |
| 🔗 ssdm | ut_xmdm | 手术日期 |
| ssmc | ut_mc32 | - |
| bp | ut_bz | - |
| bx | ut_bz | - |
| plky | char(4) | - |
| qms | char(4) | - |
| kf | ut_bz | - |
| gc | ut_bz | - |
| js | ut_bz | - |
| wz | ut_bz | - |
| tw | real | - |
| mb | real | - |
| hx | int | - |
| xy | char(8) | - |
| sqyy | ut_mc64 | - |
| fyk | ut_bz | - |
| qjy | ut_bz | - |
| szdy | ut_mc32 | - |
| bpqm | ut_name | - |
| bxqm | ut_name | - |
| ymqm | ut_name | - |
| kfqm | ut_name | - |
| gcqm | ut_name | - |
| jsqm | ut_name | - |
| wzqm | ut_name | - |
| twqm | ut_name | - |
| yyqm | ut_name | - |
| fyqm | ut_name | - |
| dyqm | ut_name | - |
| zysx1 | ut_bz | - |
| zysx2 | ut_bz | - |
| zysx3 | ut_bz | - |
| zysx4 | ut_bz | - |
| zysx5 | ut_bz | - |
| zysx6 | ut_bz | - |
| zysx7 | ut_bz | - |
| zysx8 | ut_bz | - |
| zysx9 | ut_bz | - |
| zysx10 | ut_bz | - |
| zysx11 | ut_bz | - |
| zysx12 | ut_bz | - |
| zysx13 | ut_bz | - |
| zysxqm | ut_name | - |

---

## BQ_HS_SSHLXY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_SSHLSY.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_SSHLSZ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 ssdm | ut_xmdm | 手术代码 |
| ssmc | ut_mc64 | 手术名称 |
| 📅 ssrq | ut_rq8 | 手术日期 |
| 🔗 mzdm | ut_xmdm | 麻醉代码 |
| mzmc | ut_mc64 | 麻醉名称 |
| ssys | char(100) | 手术医生 |
| xshs | ut_mc64 | 洗手护士 |
| fzhs | ut_mc64 | 辅助护士 |
| gyshs | ut_mc64 | 供应室护士 |
| hdhs | ut_mc64 | 核对护士 |
| cdgz | char(2) | 查对工作 |
| ywsy | char(200) | 药物使用 |
| aztw | char(2) | 安置体位 |
| twmc | ut_mc64 | 体位名称 |
| ddxh | ut_mc32 | 电刀型号 |
| ddpj | ut_mc64 | 电刀配件 |
| xbaf | ut_mc64 | 锌板安放 |
| ddzxy | ut_mc64 | 电动止血仪 |
| pfqk | ut_mc64 | 皮肤情况 |
| qkfl | ut_mc64 | 切口敷料 |
| brzg | text | 病人置管 |
| brzg_node | text | 病人置管 |
| bbmc | text | 标本名称 |
| bbmc_node | text | 标本名称 |
| scsd | char(2) | 四查四对 |
| qt | text | 其他 |
| qt_node | text | 其他 |

---

## BQ_HS_CBJHJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |

---

## BQ_HS_CBJHJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_CBJHJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_WKBRBZJY


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc32 | 诊断名称 |
| zdrq1 | ut_rq8 | 指导日期1 |
| zdrq2 | ut_rq8 | 指导日期2 |
| zdrq3 | ut_rq8 | 指导日期3 |
| zdrq4 | ut_rq8 | 指导日期4 |
| zdrq5 | ut_rq8 | 指导日期5 |
| zdrq6 | ut_rq8 | 指导日期6 |
| brqm1 | ut_name | 病人签名1 |
| brqm2 | ut_name | 病人签名2 |
| brqm3 | ut_name | 病人签名3 |
| brqm4 | ut_name | 病人签名4 |
| brqm5 | ut_name | 病人签名5 |
| brqm6 | ut_name | 病人签名6 |
| jdrq1 | ut_rq8 | 鉴定日期1 |
| jdrq2 | ut_rq8 | 鉴定日期2 |
| jdrq3 | ut_rq8 | 鉴定日期3 |
| jdrq4 | ut_rq8 | 鉴定日期4 |
| jdrq5 | ut_rq8 | 鉴定日期5 |
| jdrq6 | ut_rq8 | 鉴定日期6 |
| pj1 | char(4) | 评价1 |
| pj2 | char(4) | 评价2 |
| pj3 | char(4) | 评价3 |
| pj4 | char(4) | 评价4 |
| pj5 | char(4) | 评价5 |
| pj6 | char(4) | 评价6 |
| zdz1 | ut_name | 指导者1 |
| zdz2 | ut_name | 指导者2 |
| zdz3 | ut_name | 指导者3 |
| zdz4 | ut_name | 指导者4 |
| zdz5 | ut_name | 指导者5 |
| zdz6 | ut_name | 指导者6 |
| zghs | ut_name | 主管护士 |
| hsz | ut_name | 护士长 |

---

## BQ_HS_HZDDDJB


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| hljb | ut_mc16 | 护理级别 |
| tbrqm | ut_name | 填表人 |
| hszqm | ut_name | 护士长签名 |
| 📅 tbrq | ut_rq8 | 填表日期 |
| ddqk | text | 跌倒情况 |
| ddqk_node | text | 跌倒情况 |
| wxys | text | 跌倒危险因素 |
| wxys_node | text | 跌倒危险因素 |
| hjys | text | 跌倒环境因素 |
| hjys_node | text | 跌倒环境因素 |
| ddhtz | text | 跌倒后体征 |
| ddhtz_node | text | 跌倒后体征 |
| zcsh | text | 跌倒造成伤害 |
| zcsh_node | text | 跌倒造成伤害 |
| ddhcl | text | 跌倒后处理 |
| ddhcl_node | text | 跌倒后处理 |

---

## BQ_HS_RCJKJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| zdmc | ut_mc64 | 诊断 |
| 📅 bgrq | ut_rq8 | 报告日期 |
| qss | int | 70岁 |
| bss | int | 80岁 |
| tz | int | 体重 |
| tw | int | 体位 |
| dbsj | int | 大便失禁 |
| dxbsj | int | 大小便失禁 |
| pz | int | 皮疹 |
| jbhz | int | 局部红肿 |
| yzpfb | int | 严重皮肤病 |
| zdfz | int | 中度浮肿 |
| cdfz | int | 重度浮肿 |
| hs | int | 激素 |
| 🔗 szdm | int | 神志淡漠 |
| szsd | int | 神志躁动 |
| szhm | int | 神志昏迷 |
| gjss | int | 感觉丧失 |
| hdsx | int | 肢体活动受限 |
| jtpt | int | 截瘫 |
| yzpx | int | 严重贫血 |
| tnb | int | 糖尿病 |
| ddbx | int | 低蛋白血症 |
| zqsj | int | 脏器衰竭 |
| ebz | int | 恶病质 |
| lz | int | 临终 |
| zf | int | 总分 |
| bz | char(200) | 备注 |
| qdc | char(200) | 气垫床 |
| jbjy | char(200) | 局部减压 |
| gbtw | char(200) | 改变体位 |
| pfhl | char(200) | 皮肤护理 |
| zjhl | char(200) | 指甲护理 |
| cdw | char(200) | 床单位 |
| qt | char(200) | 其他 |
| bgr | ut_name | 报告人 |
| hsz | ut_name | 护士长 |
| khsz | ut_name | 科护士长 |
| hlbjc | ut_mc64 | 护理部检查 |

---

## BQ_HS_RCJKJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_RCJKJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_HLCCYWBG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |
| 🔗 zddm | ut_zddm | 诊断代码 |
| zdmc | ut_mc64 | 诊断名称 |
| 📅 bgrq | ut_rq8 | 报告日期 |
| xq | char(4) | 星期 |
| sj | char(8) | 时间 |
| bb | char(4) | 班别 |
| fxz | char(8) | 发现者 |
| xz | char(8) | 性质 |
| hzqk | text | 患者情况 |
| hzqk_node | text | 患者情况 |
| txz | ut_name | 填写者 |
| 📅 txrq | ut_rq8 | 填写日期 |
| clqk | text | 处理情况 |
| clqk_node | text | 处理情况 |
| hszyj | text | 护士长意见 |
| hszyj_node | text | 护士长意见 |
| hszqm | ut_name | 护士长签名 |
| rq1 | ut_rq8 | 日期1 |
| dsrcl | text | 当事人处理 |
| dsrcl_node | text | 当事人处理 |
| khszyj | text | 科护士长意见 |
| khszyj_node | text | 科护士长意见 |
| khszqm | ut_name | 科护士长签名 |
| rq2 | ut_rq8 | 日期2 |
| hlbyj | text | 护理部意见 |
| hlbyj_node | text | 护理部意见 |
| qm | ut_name | 签名 |
| rq3 | ut_rq8 | 日期3 |

---

## BQ_HS_SSQDD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_SSQDMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_SSQDD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_FJHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_FJHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_FJHLJLD.xh  注意必须和主表同名 |
| note | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_HS_ZBHLJLD


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| yexh | ut_syxh | 婴儿序号 |
| 📅 jlrq | ut_rq16 | 录入日期 |

---

## BQ_HS_ZBHLJLMX


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | BQ_HS_ZBHLJLD.xh  注意必须和主表同名 |
| hlinfo | text | 护理明细信息内容 |
| gridname | ut_mc64 | 表格组件名称 |
| idx | int | 排序字段 |

---

## BQ_YS_BLXGSQK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| 🔗 cwdm | ut_cwdm | 床位代码 |
| qqlb | ut_bz | 请求类别0-会诊，1-出院病人病历，2-借阅 |
| 📅 qqrq | ut_rq16 | 请求日期 |
| 🔗 qqbqdm | ut_ksdm | 请求病区 |
| 🔗 qqksdm | ut_ksdm | 请求科室 |
| 🔗 qqysdm | ut_czyh | 请求医生 |
| 📅 ksrq | ut_rq16 | 修改开始日期 |
| 📅 jsrq | ut_rq16 | 修改结束日期 |
| 📅 pzrq | ut_rq16 | 批准时间 |
| 🔗 pzksdm | ut_ksdm | 批准科室 |
| 🔗 pzysdm | ut_czyh | 批准人 |
| pzzt | ut_bz | 批准状态0请求，1批准，2不批准，3作废 |
| memo | ut_memo | 备注 |
| blid | varchar(255) | 病历代码 |
| shly | varchar(255) | 审核理由 |
| sqly | varchar(255) | 申请理由 |
| create | clustered | - |

---

## BQ_YS_BLXGSQ


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh9 | 申请序号 |
| 🔑 syxh | ut_syxh | 首页序号 |
| blid | ut_xh9 | 病历表单号 |
| 🔗 sqysdm | ut_czyh | 申请医生代码 |
| sqsj | ut_rq16 | 申请时间 |
| xqyy | text | 申请修改原因 |
| 🔗 shbqdm | ut_ksdm | 审核科室代码 |
| 🔗 shksdm | ut_ksdm | 审核科室代码 |
| 🔗 shysdm | ut_czyh | 审核医生代码 |
| shsj | ut_rq16 | 审核时间 |
| xgsjd | int | 允许修改时间段 |
| shly | text | 审批理由 |
| ⚠️ jlzt | ut_bz | 记录状态0-未审核，1-审核通过，2-审核不通过,3-取消申请 |
| memo | ut_memo | 备注 |

---

## BQ_YS_BLMBQXK


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 xh | ut_xh12 | 序号 |
| 🔗 ysdm | ut_czyh | 医生代码 |
| ysmc | ut_name | 医生姓名 |
| yslb | ut_bz | 医生类别(0-医生,1-护士) |
| dybz_gr | ut_bz | 调用个人模板权限标志(0-有权限，1-无权限） |
| dybz_ks | ut_bz | 调用科室模板权限标志(0-有权限，1-无权限） |
| dybz_qy | ut_bz | 调用全院模板权限标志(0-有权限，1-无权限） |
| bcbz_gr | ut_bz | 保存个人模板权限标志(0-有权限，1-无权限) |
| bcbz_ks | ut_bz | 保存科室模板权限标志(0-有权限，1-无权限) |
| bcbz_qy | ut_bz | 保存全院模板权限标志(0-有权限，1-无权限) |
| ⚠️ jlzt | ut_bz | 记录状态(0-有效，1-无效) |
| czyh | ut_czyh | 权限设置操作员工号 |
| 📅 czrq | ut_rq16 | 权限设置日期 |
| memo | ut_memo | 备注 |
| create | clustered | - |

---

## YY_CONFIG

**用途**: YY_CONFIG


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔑 id | ut_dm4 | 参数序号 |
| config | varchar(2000) | 设置参数值 |
| note | varchar(255) | 描述 |
| 🔗 xtdldm | char(1) | 所属系统 |
| rwbz | ut_zt | 读写标志("W"可写，"R"只读) |
| blbz | ut_bz | 变量标志(0:字符变量，1：日期，2：时间，3：数值int，4：数值float,5:是否选择框，6：颜色选择 ) |
| 📅 sqrq | ut_rq8 | 申请日期 |
| detail_note | text | 详细说明类型为text，前台才能全部显示 |

---

## hzpytmp

**用途**: 拼音库


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| bsm | char(1) | 拼音 |
| bhz | char(2) | 汉字 |
| wbm | char(1) | 五笔 |

---

## xtgzzt

**用途**: 系统工作状态


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 📅 xtrq | ut_rq8 | 系统日期 |
| ver | ut_dm12 | 版本号 |
| xtzt | ut_zt | 系统状态 |
| kzbz | ut_zt | 控制标志 |

---

## xtdldm

**用途**: 系统大类代码


### 字段列表

| 字段 | 类型 | 说明 |
|------|------|------|
| 🔗 xtdldm | char(1) | 系统大类代码 |
| xtdlmc | ut_mc16 | 系统大类名称 |
| 🔗 zgdm | ut_czyh | 职工代码 |
| bdsj | ut_rq16 | 登记时间 |
| vertion | ut_mc16 | 版本号 |

---
