# 门诊相关表结构

## GH_GHZDK (挂号账单库)

```sql
-- =================================================================
-- 表名：GH_GHZDK (挂号账单库)
-- =================================================================

CREATE TABLE GH_GHZDK (
    xh          ut_xh12      NOT NULL,  -- 序号 (唯一)
    jssjh       ut_sjh       NOT NULL,  -- 结算收据号(SF_BRJSK.sjh)
    patid       ut_xh12      NOT NULL,  -- 病人标识
    blh         ut_blh       NOT NULL,  -- 病历号
    ybdm        ut_ybdm      NOT NULL,  -- 医保代码
    cardno      ut_cardno    NULL,      -- 卡号
    yyxh        ut_xh12      NULL,      -- 预约序号(非预约的=0，预约的=GH_SH_GHYYK.xh)
    hzxm        ut_nmc64     NULL,      -- 病人姓名
    czyh        ut_czyh      NOT NULL,  -- 操作员(YY_ZGBMK.id)
    czrq        ut_rq16      NOT NULL,  -- 操作日期，格式字符型：yyyyMMddHH:mm:ss
    ghrq        ut_rq16      NOT NULL,  -- 挂号日期，格式字符型：yyyyMMddHH:mm:ss
    ksdm        ut_ksdm      NOT NULL,  -- 科室代码(YY_KSBMK.id)
    ksmc        ut_ksmc64    NULL,      -- 科室名称
    ysdm        ut_czyh      NOT NULL,  -- 医生代码(YY_ZGBMK.id)
    ysmc        ut_nmc64     NULL,      -- 医生名称
    ghhx        smallint     NOT NULL,  -- 挂号号序(需通过pbmxxh关联GH_YY_PBZBMX/GH_KM_PBZBMX主表确认后，再从对应的_HX表中获取ghhx(GH_YY_PBZBMX_HX.ghhx | GH_KM_PBZBMX_HX.ghhx))
    cfzbz       ut_bz        NOT NULL,  -- 初复诊标志 (0:初诊，1:复诊)
    lybz        ut_bz        NOT NULL,  -- 挂号来源标志 (0:普通挂号，1:预约挂号)
    ghlb        ut_bz        NOT NULL,  -- 挂号类别 (0:普通,1:急诊,2:专家,3:点名专家,4:特殊,5:义诊,6:外宾,7:免挂号费,8:免费挂号,9:预约)
    sfcs        int          NOT NULL,  -- 收费次数
    txh         ut_xh12      NULL,      -- 退挂号序号
    jlzt        ut_bz        NOT NULL,  -- 记录状态 (0:正常，1:退号，2:红冲，9:预算)
    fzbz        ut_bz        NOT NULL,  -- 分诊标志 (0:未分诊，1分诊，2就诊，3结束就诊)
    jzysdm      ut_czyh      NULL,      -- 就诊医生代码
    fzrq        ut_rq16      NULL,      -- 分诊日期
    fzczyh      ut_czyh      NULL,      -- 分诊操作员(YY_ZGBMK.id)
    jsbz        ut_bz        NOT NULL,  -- 结算标志 (0:未结算，1：结算)
    gfbz        ut_bz        NULL,      -- 膏方标志
    ghysdm      ut_czyh      NULL,      -- 挂号医生代码(YY_ZGBMK.id)
    ghksdm      ut_ksdm      NULL,      -- 挂号科室代码(YY_KSBMK.id)
    scjzysdm    ut_czyh      NULL,      -- 首次就诊医生代码(YY_ZGBMK.id)
    zdghbz      ut_bz        NULL,      -- 自动挂号标志 (0 非自动 1 医生站自动)
    jzsj        ut_rq16      NULL,      -- 医生结束就诊时间，格式字符型:yyyyMMddHH:mm:ss
    mfghyy      ut_dm2       NULL,      -- 免费挂号原因
    yjbz        ut_bz        NULL,      -- 预检标志 (0:未预检，1:预检完成)
    pbmxxh      ut_xh12      NULL      -- 排班明细序号(GH_YY_PBZBMX_HX.pbmxid | GH_KM_PBZBMX_HX.pbmxid)
);

```
### GH_GHZDK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_GH_GHZDK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_jssjh | CLUSTERED | 0 | 0 | jssjh |  |  |  |
| idx_ghrq | NONCLUSTERED | 0 | 0 | ghrq, ghlb, jlzt |  |  |  |
| idx_patid | NONCLUSTERED | 0 | 0 | patid |  |  |  |
| idx_pbmxxh | NONCLUSTERED | 0 | 0 | pbmxxh |  |  |  |
| idx_ybdm | NONCLUSTERED | 0 | 0 | ybdm |  |  |  |
| idx_ysdm | NONCLUSTERED | 0 | 0 | ysdm |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.GH_GHZDK
-- ADD CONSTRAINT PK_GH_GHZDK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_jssjh ON dbo.GH_GHZDK (jssjh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_ghrq   ON dbo.GH_GHZDK (ghrq, ghlb, jlzt);
-- CREATE NONCLUSTERED INDEX idx_patid  ON dbo.GH_GHZDK (patid);
-- CREATE NONCLUSTERED INDEX idx_pbmxxh ON dbo.GH_GHZDK (pbmxxh);
-- CREATE NONCLUSTERED INDEX idx_ybdm   ON dbo.GH_GHZDK (ybdm);
-- CREATE NONCLUSTERED INDEX idx_ysdm   ON dbo.GH_GHZDK (ysdm);
```


## GH_SH_GHYYK(挂号预约库)
```sql
-- =================================================================
-- 表名：GH_SH_GHYYK(挂号预约库)
-- =================================================================
create table GH_SH_GHYYK
(
    xh         ut_xh12   identity  not null,    --序号主键
    patid      ut_xh12             null,        --病人标识(SF_BRXXK.id)
    blh        ut_blh              not null,    --病历号(SF_BRXXK.blh)
    hzxm       ut_nmc64            not null,    --姓名
    ysdm       ut_czyh             null,        --预约医生代码(YY_ZGBMK.id)
    ksdm       ut_ksdm             null,        --预约科室代码(YY_KSBMK.id)
    lrrq       ut_rq16             not null,    --录入日期,格式字符型：(yyyyMMddHH:mm:ss)
    czyh       ut_czyh             not null,    --操作员(YY_ZGBMK.id)
    jlzt       ut_bz               not null,    --记录状态(0:正常，1:已挂号，2:已作废，3:已取消 8:爽约)
    memo       ut_memo             null,        --预约模式备注
    zjxh       ut_xh12             null,        --排班序号(GH_YY_PBZBMX.pbmxid | GH_KM_PBZBMX.pbmxid)
    yyrq       ut_rq16             not null,    --预约日期,格式字符型：(yyyyMMdd)
    yyxh       varchar(4)          null,        --预约序号(需通过zjxh关联GH_YY_PBZBMX/GH_KM_PBZBMX主表确认后，再从对应的_HX表中获取ghhx(GH_YY_PBZBMX_HX.ghhx | GH_KM_PBZBMX_HX.ghhx))
    sjd        ut_mc32             null,        --时间段（hh:mm）
    qrczyh     ut_czyh             null,        --确认操作员号（YY_ZGBMK.id）
    qrrq       ut_rq16             null,        --确认日期,格式字符型：(yyyyMMddHH:mm:ss)
    reason     ut_memo             null,        --取消预约原因
    bz         varchar(64)         null         --备注
)

```

### GH_SH_GHYYK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_GH_SH_GHYYK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_patid | CLUSTERED | 0 | 0 | patid |  |  |  |
| idx_yyrq | NONCLUSTERED | 0 | 0 | yyrq |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.GH_SH_GHYYK
-- ADD CONSTRAINT PK_GH_SH_GHYYK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_patid ON dbo.GH_SH_GHYYK (patid);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_yyrq ON dbo.GH_SH_GHYYK (yyrq);
```



## SF_BRJSK (门诊收费病人结算库)

```sql
-- =================================================================
-- 表名：SF_BRJSK (收费病人结算库)
-- =================================================================

CREATE TABLE SF_BRJSK (
    sjh          ut_sjh       NOT NULL,  -- 结算收据号 (唯一)
    patid        ut_xh12      NOT NULL,  -- 病人标识(SF_BRXXK.patid)
    ghsjh        ut_sjh       NULL,      -- 挂号收据号
    ghxh         ut_xh12      NULL,      -- 挂号序号(GH_GHZDK.xh)
    fph          bigint       NULL,      -- 发票号
    czyh         ut_czyh      NOT NULL,  -- 操作员(YY_ZGBMK.id)
    sfrq         ut_rq16      NULL,      -- 收费日期，格式字符型：yyyyMMddHH:mm:ss
    sfksdm       ut_ksdm      NOT NULL,  -- 收费科室代码(YY_KSBMK.id)
    ksdm         ut_ksdm      NOT NULL,  -- 科室代码(YY_KSBMK.id)
    hzxm         ut_nmc64     NULL,      -- 病人姓名
    blh          ut_blh       NOT NULL,  -- 病历号
    ybdm         ut_ybdm      NOT NULL,  -- 医保代码(YB_YBFLK.ybdm)
    pzh          ut_pzh       NULL,      -- 凭证号
    sfzh         ut_sfzh      NULL,      -- 身份证号
    ylxm         ut_dm2       NULL,      -- 医疗项目
    dnzhye       ut_money     NULL,      -- 当年账户余额
    lnzhye       ut_money     NULL,      -- 历年账户余额
    brlx         ut_dm2       NULL,      -- 病人类型
    zje          ut_money     NOT NULL,  -- 总金额
    zfyje        ut_money     NOT NULL,  -- 自费药品金额
    yhje         ut_money     NOT NULL,  -- 优惠金额
    deje         ut_money     NULL,      -- 定额金额
    zfje         ut_money     NOT NULL,  -- 自负金额
    zpje         ut_money     NOT NULL,  -- 支票金额
    zph          varchar(32)  NULL,      -- 支票号
    xjje         ut_money     NOT NULL,  -- 现金金额
    srje         ut_money     NOT NULL,  -- 舍入金额
    zxlsh        ut_lsh       NULL,      -- 中心流水号（医保流水号）
    jslsh        ut_lsh       NULL,      -- 计算流水号
    ybjszt       ut_bz        NOT NULL,  -- 医保结算状态 (0:未结算,1:预算, 2:结算)
    zhbz         ut_zhbz      NULL,      -- 帐户标志
    tsjh         ut_sjh       NULL,      -- 退收据号
    jlzt         ut_bz        NOT NULL,  -- 记录状态 (0:正常,1:退费，2:红冲)
    cardno       ut_cardno    NULL,      -- 卡号
    cardtype     ut_dm2       NOT NULL,  -- 卡类别
    ghsfbz       ut_bz        NOT NULL,  -- 挂号收费标志 (0:挂号,1:收费,2：家床)
    mjzbz        ut_bz        NULL,      -- 门急诊标志 (1:门诊,2：急诊,3：家床)
    jcxh         ut_xh12      NULL,      -- 家床序号
    tcljje       ut_money     NULL,      -- 统筹累计金额
    zytcljje     ut_money     NULL,      -- 住院统筹累计金额
    centerid     ut_lsh       NULL,      -- 医保中心编号 (外地医保)
    qfbsje       ut_money     NULL,      -- 欠款补收金额
    memo         ut_memo      NULL,      -- 备注
    tjbz         ut_bz        NULL,      -- 统计标志
    flzfje       ut_money     NULL,      -- 分类自负金额
    tsghyhje     ut_money     NULL,      -- 特殊挂号优惠金额
    tszlyhje     ut_money     NULL,      -- 特殊诊疗优惠金额
    tsyhje       ut_money     NULL,      -- 特殊优惠金额
    gbje         ut_money     NULL,      -- 干保金额
    gbbz         ut_bz        NULL,      -- 干保标志
    gbtsbz       ut_bz        NULL,      -- 干保特殊医疗费用标志
    gbfwwje      ut_money     NULL,      -- 干保范围外金额
    zlje         ut_money     NULL,      -- 找零金额
    jmje         ut_money     NULL,      -- 减免金额
    yzje         ut_money     NULL      -- 原总金额
);
```

### SF_BRJSK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_SF_BRJSK | CLUSTERED | 1 | 1 | sjh |  |  | 主键 |
| idx_fph | NONCLUSTERED | 0 | 0 | fph |  |  |  |
| idx_ghsjh | NONCLUSTERED | 0 | 0 | ghsjh |  |  |  |
| idx_ghxh | NONCLUSTERED | 0 | 0 | ghxh, ghsfbz |  |  |  |
| idx_patid | NONCLUSTERED | 0 | 0 | patid |  |  |  |
| idx_sfrq | NONCLUSTERED | 0 | 0 | sfrq |  |  |  |
| idx_tsjh | NONCLUSTERED | 0 | 0 | tsjh |  |  |  |

#### 索引 DDL

```sql
-- PK（聚集、唯一）
-- ALTER TABLE dbo.SF_BRJSK
-- ADD CONSTRAINT PK_SF_BRJSK PRIMARY KEY CLUSTERED (sjh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_fph   ON dbo.SF_BRJSK (fph);
-- CREATE NONCLUSTERED INDEX idx_ghsjh ON dbo.SF_BRJSK (ghsjh);
-- CREATE NONCLUSTERED INDEX idx_ghxh  ON dbo.SF_BRJSK (ghxh, ghsfbz);
-- CREATE NONCLUSTERED INDEX idx_patid ON dbo.SF_BRJSK (patid);
-- CREATE NONCLUSTERED INDEX idx_sfrq  ON dbo.SF_BRJSK (sfrq);
-- CREATE NONCLUSTERED INDEX idx_tsjh  ON dbo.SF_BRJSK (tsjh);
```
## SF_MZCFK（收费门诊处方库）

```sql
/* =================================================================
   表名：SF_MZCFK (门诊处方库)
   ================================================================= */

CREATE TABLE SF_MZCFK (
    xh              ut_xh12      NOT NULL,  -- 序号 (唯一)
    jssjh           ut_sjh       NOT NULL,  -- 结算收据号(SF_BRJSK.sjh)
    hjxh            ut_xh12      NULL,      -- 划价序号
    cfxh            int          NOT NULL,  -- 处方序号
    czyh            ut_czyh      NOT NULL,  -- 操作员(YY_ZGBMK.id)
    lrrq            ut_rq16      NOT NULL,  -- 录入日期，格式字符型：yyyyMMddHH:mm:ss
    patid           ut_xh12      NOT NULL,  -- 病人标识
    hzxm            ut_nmc64     NULL,      -- 患者姓名
    ybdm            ut_ybdm      NOT NULL,  -- 医保代码
    ysdm            ut_czyh      NOT NULL,  -- 医生代码(YY_ZGBMK.id)
    ksdm            ut_ksdm      NOT NULL,  -- 科室代码(YY_KSBMK.id)
    yfdm            ut_ksdm      NOT NULL,  -- 药房代码(YY_ZGBMK.id)
    qrczyh          ut_czyh      NULL,      -- 确认(发药)操作员(YY_ZGBMK.id)
    qrrq            ut_rq16      NULL,      -- 确认(发药)日期，格式字符型：yyyyMMddHH:mm:ss
    qrksdm          ut_ksdm      NULL,      -- 确认科室代码(YY_KSBMK.id)
    pyczyh          ut_czyh      NULL,      -- 配药操作员(YY_ZGBMK.id)
    pyrq            ut_rq16      NULL,      -- 配药日期
    cfts            smallint     NOT NULL,  -- 处方贴数
    txh             ut_xh12      NULL,      -- 退处方序号
    sfckdm          ut_dm2       NULL,      -- 收费窗口代码
    pyckdm          ut_dm2       NULL,      -- 配药窗口代码
    fyckdm          ut_dm2       NOT NULL,  -- 发药窗口代码
    jsbz            ut_bz        NOT NULL,  -- 结算标志 (0:未结算, 1:结算)
    jlzt            ut_bz        NOT NULL,  -- 记录状态 (0:正常, 1:退方, 2:红冲, 3:家床取消, 4:家床取消红冲, 9:预算)
    fybz            ut_bz        NOT NULL,  -- 发药标志 (0:未发药, 1:已发药或医技确认, 2:中间状态)
    cflx            ut_bz        NOT NULL,  -- 处方类型 (1:西药处方, 2:中药处方, 3:草药处方, 4:治疗处方, 5:医技模块增加, 6:体检处方, 7:自动挂号产生挂号收费信息)
    zje             ut_money     NULL,      -- 总金额
    zfyje           ut_money     NULL,      -- 自费药品金额
    yhje            ut_money     NULL,      -- 优惠金额
    zfje            ut_money     NULL,      -- 自负金额
    srje            ut_money     NULL,      -- 舍入金额
    tfbz            ut_bz        NULL,      -- 退费标志
    tfje            ut_money     NULL,      -- 退费金额
    pyqr            ut_bz        NULL,      -- 配药确认标志
    sqdxh           ut_xh12      NULL,      -- 申请单序号
    ghxh            ut_xh12      NULL      -- 挂号序号(GH_GHZDK.xh)
);

```

### SF_MZCFK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_SF_MZCFK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_jssjh | CLUSTERED | 0 | 0 | jssjh |  |  |  |
| idx_fph | NONCLUSTERED | 0 | 0 | fph |  |  |  |
| idx_hjxh | NONCLUSTERED | 0 | 0 | hjxh |  |  |  |
| idx_lrrq | NONCLUSTERED | 0 | 0 | lrrq |  |  |  |
| idx_patid | NONCLUSTERED | 0 | 0 | patid |  |  |  |
| idx_yfdm | NONCLUSTERED | 0 | 0 | yfdm, pyckdm, pybz |  |  |  |
| idx_yflsh | NONCLUSTERED | 0 | 0 | yflsh |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.SF_MZCFK
-- ADD CONSTRAINT PK_SF_MZCFK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_jssjh ON dbo.SF_MZCFK (jssjh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_fph   ON dbo.SF_MZCFK (fph);
-- CREATE NONCLUSTERED INDEX idx_hjxh  ON dbo.SF_MZCFK (hjxh);
-- CREATE NONCLUSTERED INDEX idx_lrrq  ON dbo.SF_MZCFK (lrrq);
-- CREATE NONCLUSTERED INDEX idx_patid ON dbo.SF_MZCFK (patid);
-- CREATE NONCLUSTERED INDEX idx_yfdm  ON dbo.SF_MZCFK (yfdm, pyckdm, pybz);
-- CREATE NONCLUSTERED INDEX idx_yflsh ON dbo.SF_MZCFK (yflsh);
```

## SF_CFMXK (处方明细库)

```sql
/* =================================================================
   表名：SF_CFMXK (处方明细库)
   ================================================================= */

CREATE TABLE SF_CFMXK (
    xh              VARCHAR(9)      NOT NULL,  -- 序号 (唯一)
    cfxh            VARCHAR(9)      NOT NULL,  -- 处方序号(SF_MZCFK.xh)
    cd_idm          VARCHAR(5)      NOT NULL,  -- 产地idm(YK_YPCDMLK)
    gg_idm          VARCHAR(5)      NOT NULL,  -- 规格idm
    dxmdm           VARCHAR(6)      NOT NULL,  -- 大项目代码(YY_SFDXMK.id)
    ypmc            NVARCHAR(64)    NOT NULL,  -- 药品名称
    ypdm            VARCHAR(12)     NOT NULL,  -- 药品代码(idm=0:YY_SFXXMK.id,idm!=0:YK_YPCDMLK.ypdm)
    ypgg            NVARCHAR(32)    NULL,      -- 药品规格
    ypdw            VARCHAR(8)      NOT NULL,  -- 药品单位
    dwxs            DECIMAL(9,2)    NOT NULL,  -- 药品系数
    ykxs            DECIMAL(9,2)    NOT NULL,  -- 药库系数
    ypfj            DECIMAL(18,2)   NOT NULL,  -- 批发价
    ylsj            DECIMAL(18,2)   NOT NULL,  -- 零售价
    ypsl            DECIMAL(10,2)   NOT NULL,  -- 数量
    ts              SMALLINT        NOT NULL,  -- 天数
    cfts            SMALLINT        NOT NULL,  -- 处方贴数
    zfdj            DECIMAL(18,2)   NOT NULL,  -- 自费单价
    yhdj            DECIMAL(18,2)   NOT NULL,  -- 优惠单价
    shbz            VARCHAR(2)      NULL,      -- 审核标志
    memo            NVARCHAR(24)    NULL,      -- 备注
    flzfdj          DECIMAL(18,2)   NULL,      -- 分类自负金额
    txbl            DECIMAL(5,2)    NULL,      -- 特需比例
    lcxmdm          VARCHAR(12)     NULL,      -- 临床项目代码
    lcxmmc          NVARCHAR(64)    NULL,      -- 临床项目名称
    zbz             VARCHAR(2)      NULL,      -- 主标志 (1不是0是，对于一临床项目对应一个或多个收费项目，收费项目有一个项目是主项目，这条记录在SF_CFMXK中就是主记录zbz为0，这里是历史原因导致zbz为0是主标记)
    yjqrbz          VARCHAR(2)      NULL,      -- 医技确认收费标志 (0:没有确认收费, 1:已确认收费, 2:退费)
    qrksdm          VARCHAR(4)      NULL,      -- 确认科室代码
    clbz            VARCHAR(2)      NULL,      -- 超量标志 (0:正常, 1:超量)
    hjmxxh          VARCHAR(9)      NULL,      -- 划价明细序号
    hy_idm          VARCHAR(5)      NULL,      -- 换药idm
    hy_pdxh         VARCHAR(5)      NULL,      -- 换药由CFMXK的xh生成的盘点帐单的zd_xh
    gbfwje          DECIMAL(18,2)   NULL,      -- 干保范围金额
    gbfwwje         DECIMAL(18,2)   NULL,      -- 干保范围外金额
    gbtsbz          VARCHAR(2)      NULL,      -- 干保特殊标志
    btsbl           DECIMAL(5,2)    NULL,      -- 干保特殊自负比例
    hzlybz          VARCHAR(2)      NULL,      -- 汇总领药标志 (等同于住院的zy_brfymxk.hzlybz，在植入材料取数据后会置为2)
    bgdh            NVARCHAR(64)    NULL,      -- 报告单号
    bgzt            VARCHAR(2)      NULL,      -- 报告状态
    txzt            VARCHAR(2)      NULL,      -- 图像状态
    bglx            VARCHAR(20)     NULL,      -- 报告类型
    fpzh            SMALLINT        NOT NULL,  -- 发票号
    lcxmsl          DECIMAL(10,2)   NULL,      -- 临床项目数量
    dydm            VARCHAR(32)     NULL,      -- 医保系统中药品与小项目的代码
    yyrq            VARCHAR(16)     NULL,      -- 预约日期
    yydd            NVARCHAR(64)    NULL,      -- 预约执行地点
    zysx            VARCHAR(100)    NULL,      -- 注意事项
    yylsj           DECIMAL(18,2)   NULL,      -- 原药零售价，存YK_YPCDMLK.ylsj(ylsj存lcjsdj)
    yjspbz          VARCHAR(2)      NULL,      -- 医技审批标志 (0:未审批, 1:医技主任审批, 2:财务主任审批)
    sqdgroupno      INT             NULL,      -- 组号
    ssbfybz         VARCHAR(2)      NULL,      -- 手术不发药标志
    zje             DECIMAL(18,2)   NULL,      -- 总金额
    tmxxh           VARCHAR(9)      NULL      -- 退明细序号
);

```

### SF_CFMXK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_SF_CFMXK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_cfxh | CLUSTERED | 0 | 0 | cfxh |  |  |  |
| idx_hjmxxh | NONCLUSTERED | 0 | 0 | hjmxxh |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.SF_CFMXK
-- ADD CONSTRAINT PK_SF_CFMXK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_cfxh ON dbo.SF_CFMXK (cfxh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_hjmxxh ON dbo.SF_CFMXK (hjmxxh);
```

## SF_BRXXK (病人信息库)

```sql
/* =================================================================
   表名：SF_BRXXK (病人信息库)
   ================================================================= */

CREATE TABLE SF_BRXXK (
    patid           ut_xh12      NOT NULL,  -- 病人内码 (唯一)
    blh             ut_blh       NOT NULL,  -- 病人门诊病历号
    hzxm            ut_nmc64     NULL,      -- 姓名
    wb              ut_py        NULL,      -- 五笔
    py              ut_py        NULL,      -- 拼音
    cardno          ut_cardno    NOT NULL,  -- 卡号
    zypatid         ut_xh12      NULL,      -- 关联住院病人内码
    sbh             ut_cardno    NULL,      -- 社保号
    qtkh            ut_cardno    NULL,      -- 其它卡号
    sfzh            ut_sfzh      NULL,      -- 身份证号
    sex             ut_sex       NOT NULL,  -- 性别
    birth           ut_rq16      NULL,      -- 出生年月，格式:20000101
    lxdz            varchar(256) NULL,      -- 联系地址
    lxdh            ut_mc16      NULL,      -- 联系电话
    lxr             ut_name      NULL,      -- 联系人
    ybdm            ut_ybdm      NOT NULL,  -- 医保代码
    pzh             ut_pzh       NULL,      -- 凭证号
    zhje            ut_money     NOT NULL,  -- 帐户金额
    ljje            ut_money     NOT NULL,  -- 累计金额
    czyh            ut_czyh      NOT NULL,  -- 操作员
    lrrq            ut_rq16      NOT NULL,  -- 录入日期
    tybz            ut_bz        NOT NULL,  -- 停用标志 (1：停用)
    cardtype        ut_dm2       NOT NULL,  -- 卡类别 (0:无卡，1:磁卡，2:保障卡，3:ic 卡)
    zhbz            ut_zhbz      NULL,      -- 账户标志
    memo            ut_memo      NULL,      -- 备注
    ylxm            ut_dm2       NULL      -- 医疗项目
);

```

## SF_BRXXK_FZ(门诊病人基本信息辅助库)

```sql
/* =================================================================
   表名：SF_BRXXK_FZ (门诊病人基本信息辅助库)
   ================================================================= */
CREATE TABLE SF_BRXXK_FZ
(
    patid	ut_xh12	NOT NULL,  -- 病人内码 (唯一)
    TwoAbnPsnFlag	varchar(32)	null	--监控人员标志 0：否 1：是
)
```



## SF_BRJSMXK (病人结算明细库)

```sql
/* =================================================================
   表名：SF_BRJSMXK (病人结算明细库)
   ================================================================= */

CREATE TABLE SF_BRJSMXK (
    jssjh          ut_sjh        NOT NULL,  -- 结算收据号 (SF_BRJSK.sjh)
    dxmdm          ut_kmdm       NOT NULL,  -- 大项代码(YY_SFDXMK.id)
    dxmmc          ut_mc16       NOT NULL,  -- 大项名称(YY_SFDXMK.name)
    fpxmdm         ut_kmdm       NOT NULL,  -- 发票项目代码
    fpxmmc         ut_mc16       NOT NULL,  -- 发票项目名称
    xmje           ut_money      NOT NULL,  -- 项目金额
    zfje           ut_money      NOT NULL,  -- 自负金额
    zfyje          ut_money      NOT NULL,  -- 自费药金额
    yhje           ut_money      NOT NULL,  -- 优惠金额
    memo           ut_memo       NULL,      -- 备注
    flzfje         ut_money      NULL,      -- 分类自负金额
    tsyhje         ut_money      NULL,      -- 特殊优惠金额
    gbzfje         ut_money      NULL,      -- 干保支付金额
    gbfwje         ut_money      NULL,      -- 干保自费 1 范围金额
    gbfwwje        ut_money      NULL,      -- 干保范围外金额
    gbtsfwje       ut_money      NULL,      -- 干保特殊费用范围金额
    gbtsfwwje      ut_money      NULL,      -- 干保特殊费用范围外金额
    gbtszfje       ut_money      NULL,      -- 干保特殊费用支付金额
    jmje           ut_money      NULL,      -- 减免金额
    yxmje          ut_money      NULL,      -- 原项目金额，根据 SF_CFMXK.yylsj 来算
    lcyhje         ut_money      NULL,      -- 临床优惠金额
    syldyhje       ut_money      NULL      -- 四医联动优惠金额
);
```

### SF_BRJSMXK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_SF_BRJSMXK | CLUSTERED | 1 | 1 | jssjh, dxmdm |  |  | 主键 |

#### 索引 DDL

```sql
-- PK（聚集、唯一，复合键）
-- ALTER TABLE dbo.SF_BRJSMXK
-- ADD CONSTRAINT PK_SF_BRJSMXK PRIMARY KEY CLUSTERED (jssjh, dxmdm);
```

## YY_SFDXMK (收费大项目库)

```sql
/* =================================================================
   表名：YY_SFDXMK (收费大项目库)    
   ================================================================= */

CREATE TABLE YY_SFDXMK (
    id             ut_kmdm       NOT NULL,  -- 大项代码 (唯一)
    name           ut_mc16       NOT NULL,  -- 大项名称
    py             ut_py         NULL,      -- 拼音
    wb             ut_py         NULL,      -- 五笔
    xtbz           ut_bz         NOT NULL,  -- 系统标志 (0:门诊 1:住院)
    mzfp_id        ut_fldm       NULL,      -- 门诊发票项目
    mzfp_mc        ut_mc16       NULL,      -- 门诊发票项目名称
    zyfp_id        ut_fldm       NULL,      -- 住院发票项目
    zyfp_mc        ut_mc16       NULL,      -- 住院发票项目名称
    mzkj_id        ut_fldm       NULL,      -- 门诊会计项目
    mzkj_mc        ut_mc16       NULL,      -- 门诊会计项目名称
    zykj_id        ut_fldm       NULL,      -- 住院会计项目
    zykj_mc        ut_mc16       NULL,      -- 住院会计项目名称
    hsxm_id        ut_fldm       NULL,      -- 核算项目
    hsxm_mc        ut_mc16       NULL,      -- 核算项目名称
    baxm_id        ut_fldm       NULL,      -- 病案项目
    baxm_mc        ut_mc16       NULL,      -- 病案项目名称
    ypbz           ut_bz         NOT NULL,  -- 药品标志 (0:非药品,1:西药,2:成药,3:草药)
    tsbz           ut_bz         NOT NULL,  -- 特殊自费标志 (0 正常，1 医保特殊自费 (如乙类药品等))
    mzyb_id        ut_fldm       NULL,      -- 门诊医保项目
    mzyb_mc        ut_mc16       NULL,      -- 门诊医保项目名称
    zyyb_id        ut_fldm       NULL,      -- 住院医保项目
    zyyb_mc        ut_mc16       NULL,      -- 住院医保项目名称
    yptjbz         ut_bz         NULL,      -- 药品统计标志 (0：其他，1：西药，2：中成药，3：中草药，4：检查，5：手术，6：治疗)
);

```

## YY_SFXXMK (收费小项目信息库)

```sql
/* =================================================================
   表名：YY_SFXXMK (收费项目信息库)
   ================================================================= */

CREATE TABLE YY_SFXXMK (
    id             ut_xmdm       NOT NULL,  -- 项目代码 (唯一)
    name           ut_mc256      NOT NULL,  -- 项目名称
    py             ut_py         NULL,      -- 拼音
    wb             ut_py         NULL,      -- 五笔
    dxmdm          ut_kmdm       NOT NULL,  -- 大项代码(YY_SFDXMK.id)
    xmdw           ut_unit       NULL,      -- 单位
    xmgg           ut_mc256      NULL,      -- 规格
    xmdj           ut_money      NOT NULL,  -- 单价
    sxjg           ut_money      NOT NULL,  -- 上限价格
    yhbl           ut_zfbl       NOT NULL,  -- 优惠比例
    txbl           ut_zfbl       NOT NULL,  -- 特需比例
    mzzfbz         ut_bz         NOT NULL,  -- 门诊自费标志
    mzzfbl         ut_zfbl       NOT NULL,  -- 门诊自费比例
    zyzfbz         ut_bz         NOT NULL,  -- 住院自费标志
    zyzfbl         ut_zfbl       NOT NULL,  -- 住院自费比例
    xmlb           ut_bz         NOT NULL,  -- 项目类别 参见 (YY_SFXMLBK.lb)
    yjqrbz         ut_bz         NOT NULL,  -- 医技确认标志 (0：非医技 1：医技确认 2：化验确认)
    sybz           ut_bz         NOT NULL,  -- 使用标志 (0：停用，1：使用)
    yjbz           ut_bz         NOT NULL,  -- 医技标志 (0:不使用，1:使用)
    mzbz           ut_bz         NOT NULL,  -- 门诊标志 (0:不使用，1:使用)
    zybz           ut_bz         NOT NULL,  -- 住院标志 (0:不使用，1:使用)
    yzxm           ut_bz         NOT NULL,  -- 是否纯医嘱项目 (0：不是，1：是（单价为 0）)
    yzgl           ut_bz         NOT NULL,  -- 医嘱管理标志 (0：普通 1：医嘱录入时不显示 2：不用于长期医嘱)
    cgyzbz         ut_bz         NOT NULL,  -- 常规医嘱标志 (0=普通，1=常规医嘱)
    zxks_id        ut_ksdm       NULL,      -- 缺省科室代码
    memo           varchar(2000)  NULL,      -- 备注
    flzfbz         ut_bz         NULL,      -- 门诊分类自负标志
    zyflzfbz       ut_bz         NULL,      -- 住院分类自负标志
    dydm           varchar(32)    NULL,      -- 对应代码 (外地医保)
    mzyjqrbz       ut_bz         NULL,      -- 门诊医技确认标志 (0：非医技 1：医技确认 2：化验确认)
    bxbz           ut_bz         NULL,      -- 报销标志
    ssicdm         ut_zddm       NULL,      -- 手术 icd 码
    ybkzbz         ut_bz         NULL,      -- 医保控制标志 (用于审批)
    cwxmbz         ut_bz         NULL,      -- 除外项目标志 (0：非除外项目 1：除外项目)
    zcxmbz         ut_bz         NULL,      -- 主从项目标志 (0:普通 1：主项目 2：子项目)
    sfxmlb1        ut_xmdm       NULL,      -- 项目类别第一节点
    sfxmlb2        ut_xmdm       NULL,      -- 项目类别第二节点
    xmnh           varchar(4000)  NULL,      -- 项目内涵
    xmsm           varchar(255)   NULL,      -- 说明
    tsbjzbz        ut_bz         NULL,      -- 特殊补记账标志 (0-非特殊补记账项目 1-特殊补记账项目)
    govprice       ut_money      NULL,      -- 政府价格
    syfw           ut_bz         NULL,      -- 使用范围 (0 全院使用 1 自费使用 2 医保使用)
    zdscrq         ut_rq16       NULL,      -- 自动生成日期 (暂时物资使用)
    ghsdm          ut_cjdm       NULL,      -- 供货商代码
    ghsmc          ut_mc64       NULL,      -- 供货商名称
    zsqyrq         ut_rq16       NULL,      -- 正式启用日期 (暂时物资使用)
    czyh           ut_czyh       NULL      -- 操作员
);
```

## YY_ZGBMK(职工编码库)

```sql
/* =================================================================
   表名：YY_ZGBMK (职工编码库)
   ================================================================= */

CREATE TABLE YY_ZGBMK (
    id             ut_czyh      NOT NULL,  -- 职工编码 (唯一)
    name           ut_nmc64     NOT NULL,  -- 职工姓名
    zglb           ut_bz        NULL,      -- 职工类别(YY_ZGLB.lb)
    ks_id          ut_ksdm      NULL,      -- 科室编码(YY_KSBMK.id)
    ks_mc          ut_mc32      NULL,      -- 科室名称(YY_KSBMK.name)
    yydm           ut_dm12      NULL,          -- 院区代码(YY_JBCONFIG.id)
    sfzh	       varchar(50) NULL,       -- 身份证号
    zxysdm	varchar	14	NULL              -- 中心医师代码
);
```

## YY_ZGLBK(职工类别库)

```sql
/* =================================================================
   表名：YY_ZGLBK(职工类别库)
   ================================================================= */

CREATE TABLE YY_ZGLBK (
    lb          smallint NOT NULL,  --类别编码
    name        ut_mc16     NOT NULL    --类别名称
);
/**
lb	name
0	普通医生
1	专家医生
2	护士
3	麻醉医师
4	其他
5	进修医师
6	规培医师
7	研究生实习医师
8	医技人员
9	实习医师
10	智能设备
11	虚拟员工
*/
```

## YY_KSBMK(科室编码库)

```sql
/* =================================================================
   表名：YY_KSBMK (科室编码库)
   ================================================================= */

CREATE TABLE YY_KSBMK (
    id             ut_ksdm       NOT NULL,  -- 科室编码 (唯一)
    name           ut_ksmc64     NOT NULL,  -- 科室名称
    yydm           ut_dm2        NULL,      -- 医院代码 (YY_JBCONFIG.id)
    yjks_id        ut_ksdm       NOT NULL,  -- 一级科室编码 (YY_YJKSK.id)
    yjks_mc        ut_mc32       NULL,      -- 一级科室名称 (YY_YJKSK.name)
    ybks_id        ut_kmdm       NULL,      -- 医保科室编码 (YY_YBKSK.id)
    ybks_mc        ut_mc32       NULL,      -- 医保科室名称 (YY_YBKSK.name)
    ejks_id        ut_ksdm       NOT NULL,  -- 二级科室代码 (YY_EJKSK.id)
    ejks_mc        ut_mc32       NULL,      -- 二级科室名称 (YY_EJKSK.name)
    tjks_id        ut_ksdm       NULL,      -- 统计科室代码（BA_TJKSK.id）
    tjks_mc        ut_mc32       NULL,      -- 统计科室名称（BA_TJKSK.name）
    kslb           ut_bz         NOT NULL,  -- 科室类别 (YY_KSLBK.lb) 0:临床科室 1：医技科室，2：药剂科室，3：机关科室，4：其他科室
    ksbz           ut_bz         NOT NULL,  -- 科室标志 (0：普通，1：手术室，2：产房，3：ICU&CCU)
    yfbz           ut_bz         NULL       -- 药房标志
);
```

## YY_JBCONFIG (医院基本情况)

```sql
/* =================================================================
   表名：YY_JBCONFIG (医院基本情况)
   ================================================================= */

CREATE TABLE YY_JBCONFIG (
    id             ut_dm2        NOT NULL,  -- 医院代码 (唯一)
    name           ut_mc32       NOT NULL,  -- 医院名称
    sqm            ut_dm12       NULL,      -- 授权码
    dqdm           ut_dqdm       NULL      -- 地区代码
);
```

## GH_GHMXK (挂号明细库)

```sql
/* =================================================================
   表名：GH_GHMXK (挂号明细库)
   ================================================================= */

CREATE TABLE GH_GHMXK (
    xh              ut_xh12       NOT NULL,  -- 序号 (唯一)
    ghxh            ut_xh12       NOT NULL,  -- 挂号序号 (GH_GHZDK.xh)
    xmdm            ut_xmdm       NOT NULL,  -- 项目代码(YY_SFXXMK.id)
    xmmc            ut_mc256      NOT NULL,  -- 项目名称
    xmdj            ut_money      NOT NULL,  -- 单价
    xmsl            ut_sl10       NOT NULL,  -- 数量
    dxmdm           ut_kmdm       NOT NULL,  -- 大项目代码(YY_SFXXMK.id)
    dxmmc           ut_mc32       NOT NULL,  -- 大项目名称
    zfdj            ut_money      NOT NULL,  -- 自费单价
    yhdj            ut_money      NOT NULL,  -- 优惠单价
    memo            ut_memo       NULL,      -- 备注
    gbfwje          ut_money      NULL,      -- 干保范围金额
    gbfwwje         ut_money      NULL,      -- 干保范围外金额
    gbtsbz          ut_bz         NULL,      -- 干保特殊标志
    gbtsbl          ut_zfbl       NULL,      -- 干保特殊自负比例
    isghf           ut_bz         NULL      -- 挂号费标志（1.挂号费,2.诊查费,3.加收挂号费）
);

```

### GH_GHMXK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_GH_GHMXK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_ghxh | CLUSTERED | 0 | 0 | ghxh |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.GH_GHMXK
-- ADD CONSTRAINT PK_GH_GHMXK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_ghxh ON dbo.GH_GHMXK (ghxh);
```

## YY_YBFLK(医保分类库)

```sql
/* =================================================================
   表名：YY_YBFLK(医保分类库)
   ================================================================= */
CREATE TABLE YY_YBFLK (
	ybdm ut_ybdm not null,	-- 医保代码
    ybsm ut_mc32 not null,	-- 医保说明
    pzlx ut_dm2	 not null	-- 凭证类型代码 YY_PZLXK.id
);
```

## YK_YPCDMLK (药品产地目录库)

```sql
/* =================================================================
   表名：YK_YPCDMLK (药品产地目录库)
   ================================================================= */
CREATE TABLE YK_YPCDMLK (
    idm             ut_xh9        NOT NULL,  -- idm (唯一)
    gg_idm          ut_xh9        NOT NULL,  -- gg_idm
    lc_idm          ut_xh9        NOT NULL,  -- lc_idm
    yplh            ut_kmdm       NOT NULL,  -- 药品类号 (01,02,03)
    ypmc            ut_nmc64      NOT NULL,  -- 药品名称 (商品名)
    ypdm            ut_xmdm       NULL,      -- 药品代码
    ypdm1           ut_xmdm       NULL,      -- 药品代码 1
    ypdm2           varchar(32)    NULL,      -- 药品代码 2
    ypgg            ut_mc32       NULL,      -- 药品规格
    jxdm            ut_jxdm       NOT NULL,  -- 剂型代码
    fldm            ut_fldm       NOT NULL,  -- 分类代码
    zxdw            ut_unit       NOT NULL,  -- 最小单位
    ggdw            ut_unit       NOT NULL,  -- 规格单位
    ggxs            ut_dwxs       NOT NULL,  -- 规格系数
    cjdm            ut_cjdm       NULL,      -- 厂家代码
    cjmc            ut_mc256      NULL,      -- 厂家名称
    yxq             int           NULL,      -- 缺省有效期 (月份为单位)
    ykdw            ut_unit       NOT NULL,  -- 药库单位
    ykxs            ut_dwxs       NOT NULL,  -- 药库系数
    jhdw            ut_unit       NOT NULL,  -- 进货单位
    jhxs            ut_dwxs       NOT NULL,  -- 进货系数
    mzdw            ut_unit       NOT NULL,  -- 门诊单位
    mzxs            ut_dwxs       NOT NULL,  -- 门诊系数
    zydw            ut_unit       NOT NULL,  -- 住院单位
    zyxs            ut_dwxs       NOT NULL,  -- 住院系数
    ylsj            ut_money      NOT NULL,  -- 零售价 (药库单位)
    zfbz            ut_bz         NOT NULL,  -- 自费标志 0:不自费 1:自费
    zfbl            ut_zfbl       NOT NULL,  -- 自费比例
    zyzfbz          ut_bz         NOT NULL,  -- 住院自费标志 0:不自费 1:自费
    zyzfbl          ut_zfbl       NOT NULL,  -- 住院自费比例
    gzbz            ut_bz         NOT NULL,  -- 贵重药品标志 0:普通 1:贵重
    tsbz            ut_bz         NOT NULL,  -- 特殊药品标志 (0:普通，1 麻醉，2 精神，3 剧毒，4 危险，5 化试，6 胰岛素，9 抗菌素)
    psbz            ut_bz         NOT NULL,  -- 皮试标志 (0：普通 1：皮试 (有时间限制) 2：皮试 (永久有效))
    tybz            ut_bz         NOT NULL,  -- 停用标志 0:正常 1：停用
    ybxzbz          ut_bz         NOT NULL,  -- 医保限制标志 0：正常，1：限制使用
    ybkzbz          ut_bz         NOT NULL,  -- 医保控制标志 0：正常，1：控制使用
    zmlb            ut_dm2        NOT NULL,  -- 帐目类别
    ghdw_id         ut_ghdwdm     NULL,      -- 供货单位代码
    ghdw_mc         ut_mc256      NULL,      -- 供货单位名称
    yply            ut_dm2        NULL,      -- 药品来源
    pzwh            ut_mc64       NULL,      -- 批准文号
    czyh            ut_czyh       NULL,      -- 操作员
    czrq            ut_rq16       NULL,      -- 操作日期
    zbdw            ut_mc64       NULL,      -- 招标单位
    ekdw            ut_unit       NULL,      -- 儿科单位
    ekxs            ut_dwxs       NULL,      -- 儿科系数
    flzfbz          ut_bz         NULL,      -- 门诊分类自负标志
    zyflzfbz        ut_bz         NULL,      -- 住院分类自负标志
    memo            varchar(2000)  NULL,      -- 备注
    basicdrug_flag  int           NULL,      -- 国基(0.否，1.是)
    sjbywml			ut_bz			NULL,	   -- 省基(0.否，1.是)
    jbywml_shi  	ut_bz		    NULL,      -- 市基(0.否，1.是)
);
```

## YK_YPCDMLKZK (药品产地目录库扩展库)

```sql
/* =================================================================
   表名：YK_YPCDMLKZK (药品产地目录库扩展库)
   ================================================================= */

CREATE TABLE YK_YPCDMLKZK (
    idm          ut_xh9      NOT NULL,  -- YK_YPCDMLK.idm
    kssgljb      ut_dm2      NULL,      -- 抗生素管理级别 (YY_JBZDSZK.szlb=3
    fzyybz		 ut_bz			 NULL		-- 辅助用药标志(0.否，1.是)
);
```

## SF_JEMXK(金额明细库)

```sql
/* ============================================================ */
/*   Table: SF_JEMXK(金额明细库)                              */
/* ============================================================ */
create table SF_JEMXK
(
    jssjh      ut_sjh              not null,	-- 结算收据号（SF_BRJSK.jssjh）
    lx         ut_dm4              not null,	-- 金额类型
    mc         ut_mc32             not null,	-- 金额名称
    je         ut_money            not null,	-- 金额
    memo       ut_memo             null    		-- 备注
)
go

/**
lx		mc
01  	当年账户支付金额
02  	历年账户支付金额
03  	自负段现金支付金额
04  	统筹段历年帐户支付
05  	统筹段现金支付
06  	统筹段统筹支付
07  	附加段历年帐户支付
08  	附加段现金支付
09  	附加段地方附加支付
10  	自负段历年账户支付金额
11  	大病减负金额
40  	共济账户支付数
41  	自负段共济帐户支付数
42  	统筹段共济帐户支付数
43  	附加段共济帐户支付数
44  	钱包帐户支付数
45  	自负段钱包帐户支付数
46  	统筹段钱包帐户支付数
47  	附加段钱包帐户支付数
48  	购药钱包帐户支付数
49  	门诊钱包帐户支付数
ZP05	商保垫付金额
Z01 	发票总额
Z02 	可报总金额
Z03 	自费金额
Z04 	自负总额
Z05 	一次补偿总额
Z06 	征地救助金额
Z07 	总补偿额
Z08 	提示信息
*/
```

## SF_YS_MZBLZDK (门诊病历诊断库)

```sql
/* =================================================================
   表名：SF_YS_MZBLZDK 门诊病历诊断库
   ================================================================= */

CREATE TABLE SF_YS_MZBLZDK (
	ghxh ut_xh12 not null,		--挂号序号(GH_GHZDK.xh)
	ysdm ut_czyh not null,      --医生代码(YY_ZGBMK.id)
	zddm ut_zddm not null,		--诊断代码
	zdmc ut_mc64 not null, 		--诊断名称
    zdlx ut_bz   not null, 		--诊断类型(0:主要诊断,1:第一辅诊,2:第二辅诊,N:第N辅诊)	
    memo ut_mc64     null,      --备注
    zdlb ut_bz 		not null,	--诊断类别;0:西医诊断,1:中医诊断
    fbrq ut_rq8         null,	--发病日期    
	lrrq 		ut_rq16		null	--录入日期，格式字符型：yyyyMMddHH:mm:ss
)
```

## YK_YKZKC(药库总库存)

```sql
/* =================================================================
   表名：YK_YKZKC(药库总库存)
   ================================================================= */
   create table YK_YKZKC(
    cd_idm       ut_xh9              not null,				--产地idm(YK_YPCDMLK.idm)
    ksdm         ut_ksdm             not null,				--药库代码(YK_YKDMK.id)
    kcsl         ut_sl10             not null,				--库存数量
    kzbz         ut_bz               not null,				--控制标志;0:不控制,1:控制
    tybz         ut_bz               null,				    --停用标志;0:不停用,1:停用
    djsl 	 	 ut_sl10 	     	 null				    --冻结数量
)
```

## YK_YKDMK(药库代码库)

```SQL
/* =================================================================
   表名:YK_YKDMK(药库代码库)
   ================================================================= */   
create table YK_YKDMK
(
    id           ut_ksdm             not null,		--药库代码
    name         ut_mc16             not null,		--药库名称
    xybz         ut_bz               not null,		--西药标志，是否可以处理该药品类别;0:否,1:是
    zybz         ut_bz               not null,		--中药标志，是否可以处理该药品类别;0:否,1:是
    cybz         ut_bz               not null		--草药标志，是否可以处理该药品类别;0:否,1:是
)
```



## YF_YFZKC(药房总库存)

```sql
/* =================================================================
   表名：YF_YFZKC(药房总库存)
   ================================================================= */
create table YF_YFZKC
(
    cd_idm       ut_xh9              not null,				--产地idm(YK_YPCDMLK.idm)
    ksdm         ut_ksdm             not null,				--药房代码(YF_YFDMK.id)
    ypmc         ut_mc64             not null,				--药品名称
    kcsl2        ut_sl10             not null,				--库存数量2
    kcsl3        ut_sl10             not null,				--库存数量3
    djsl         ut_sl10             not null				--冻结数量
)
```

## YF_YFDMK(药房代码库)

```sql
/* =================================================================
   表名：YF_YFDMK(药房代码库)
   ================================================================= */
   
create table YF_YFDMK
(
    id		ut_ksdm not null,	--药房代码
    name	ut_mc32 not null,	--药房名称
    xtbz	ut_bz	not null	--系统标志;0:门诊,1:住院
)
```



# 关联路径

1. SF_BRJSK.sjh ->  SF_BRJSMXK.jssjh (一对多，一个收据对应多个结算明细)
2. SF_BRJSK.sjh -> SF_MZCFK.jssjh (一对多，一个收据对应多个处方)
3. SF_MZCFK.xh -> SF_CFMXK.cfxh (一对多，一个处方对应多个处方明细)
4. GH_GHZDK.jssjh-> SF_BRJSK.sjh (一对一，一个挂号账单对应一个收据记录)
5. SF_BRJSK.sjh -> SF_JEMXK.jssjh (一对多，医保患者一个收据对应多个结算金额信息)



# 业务逻辑

* 如果报表是是查询的时间跨度大的，部分业务表都使用视图:
  * GH_GHZDK->VW_GHZDK，SF_BRJSK->VW_MZBRJSK，SF_MZCFK->VW_MZCFK,SF_CFMXK->VW_MZCFMXK，SF_BRJSMXK->VW_MZBRJSMXK，SF_JEMXK->VW_MZJEMXK，SF_YS_MZBLZDK->VW_SF_YS_MZBLZDK
* 当使用SF_BRJSK的时候必加条件，ybjszt=2,jlzt in(0,1,2)，
* 金额细粒度优先级:SF_CFMXK.zje->SF_MZBRJSMXK.xmje->SF_BRJSK.zje

# 存储过程示例

## 门诊费用统计

```sql
create proc [dbo].[usp_report_mzzt_mzfytj_5X]
  @ksrq ut_rq8,
  @jsrq ut_rq8,
  @ksjb ut_bz=3, --1 一级科室 2 二级科室 3三级科室
  @ksdm varchar(8000)='-1',
  @ysdm varchar(8000)='-1', 
  @bz ut_bz,   ----0  主表（按科室）  1 下转报表（按医生）
  @xmlx ut_bz=0, --0门诊会计 1核算项目 2大项目 3门诊发票项目
  @yydm ut_dm2='-1' --医院代码 -1全部
AS
/***********
[功能说明]门诊费用统计
[口径说明]
1.按收费日期统计
3.以开单科室和开单医生统计
[调用实例]
exec [usp_report_mzzt_mzfytj_5X] '20260308','20260318',@ksjb=3,@bz=1 
[修改说明]
**********/
  
set nocount on 

--费用中是否包含优惠金额
declare @bhyhje char(1)--:0:包含优惠金额 1：不包含优惠金额
select @bhyhje=case when config='是' then 0 else 1 end from YY_CONFIG WHERE id='Z001'

  --收费数据  
  select case when @ksjb=1 then e.yjks_id when @ksjb=2 then e.ejks_id else b.ksdm end ksdm,
		case when @ksjb=1 then e.yjks_mc when @ksjb=2 then e.ejks_mc else e.name end ksmc,b.ysdm,
		case when @xmlx=0 then d.mzkj_id when @xmlx=1 then d.hsxm_id when @xmlx=2 then d.id when @xmlx=3 then d.mzfp_id end id,
		case when @xmlx=0 then d.mzkj_mc when @xmlx=1 then d.hsxm_mc when @xmlx=2 then d.name when @xmlx=3 then d.mzfp_mc end name,
		sum(convert(numeric(14,2),case when @bhyhje=0 then c.ypsl*c.ylsj *c.cfts*c.ts/c.ykxs else c.ypsl*(c.ylsj-c.yhdj)*c.cfts*c.ts/c.ykxs end )) je
  into #temp
  from VW_MZBRJSK a(nolock) 
        inner join VW_MZCFK b(nolock) on a.sjh=b.jssjh
		inner join VW_MZCFMXK c(nolock) on b.xh=c.cfxh 
		left  join YY_SFDXMK d(nolock) on c.dxmdm=d.id
		left  join YY_KSBMK e(nolock) on b.ksdm=e.id
  where a.sfrq between @ksrq and @jsrq+'24'
		and (exists(select 1 from dbo.fun_subset(@ksdm,',') where subset=case when @ksjb=1 then e.yjks_id when @ksjb=2 then e.ejks_id else b.ksdm end) or @ksdm='-1')
	    and (exists(select 1 from dbo.fun_subset(@ysdm,',') where subset=b.ysdm) or @ysdm='-1')
	    and a.ybjszt=2 and a.ghsfbz>0 and a.jlzt in(0,1,2)
		and (e.yydm=@yydm or @yydm='-1') 
  group by case when @ksjb=1 then e.yjks_id when @ksjb=2 then e.ejks_id else b.ksdm end,
		case when @ksjb=1 then e.yjks_mc when @ksjb=2 then e.ejks_mc else e.name end,b.ysdm,
		case when @xmlx=0 then d.mzkj_id when @xmlx=1 then d.hsxm_id when @xmlx=2 then d.id when @xmlx=3 then d.mzfp_id end,
		case when @xmlx=0 then d.mzkj_mc when @xmlx=1 then d.hsxm_mc when @xmlx=2 then d.name when @xmlx=3 then d.mzfp_mc end

  --挂号数据
  insert into #temp
  select case when @ksjb=1 then e.yjks_id when @ksjb=2 then e.ejks_id else b.ghksdm end,
		case when @ksjb=1 then e.yjks_mc when @ksjb=2 then e.ejks_mc else e.name end,
		case when isnull(b.scjzysdm,'')='' then isnull(b.jzysdm,'') else b.scjzysdm end ghysdm, 
		case when @xmlx=0 then d.mzkj_id when @xmlx=1 then d.hsxm_id when @xmlx=2 then d.id when @xmlx=3 then d.mzfp_id end id,
		case when @xmlx=0 then d.mzkj_mc when @xmlx=1 then d.hsxm_mc when @xmlx=2 then d.name when @xmlx=3 then d.mzfp_mc end name,
		sum(case when @bhyhje=0 then c.xmje else c.xmje-c.yhje end) je
  from VW_MZBRJSK  a(nolock) 
        inner join VW_GHZDK b(nolock) on a.sjh=b.jssjh
		inner join VW_MZBRJSMXK  c(nolock) on a.sjh=c.jssjh
		left  join YY_SFDXMK d(nolock) on c.dxmdm=d.id
		left  join YY_KSBMK e(nolock) on b.ghksdm=e.id
  where a.sfrq between @ksrq and @jsrq+'24'
		and (exists(select 1 from dbo.fun_subset(@ksdm,',') where subset=case when @ksjb=1 then e.yjks_id when @ksjb=2 then e.ejks_id else b.ghksdm end) or @ksdm='-1')
	    and (exists(select 1 from dbo.fun_subset(@ysdm,',') where subset=case when isnull(b.scjzysdm,'')='' then isnull(b.jzysdm,'') else b.scjzysdm end) or @ysdm='-1')
        and a.ybjszt=2 and a.ghsfbz=0 and a.jlzt in(0,1,2)
		and (e.yydm=@yydm or @yydm='-1') 
  group by case when @ksjb=1 then e.yjks_id when @ksjb=2 then e.ejks_id else b.ghksdm end,
		case when @ksjb=1 then e.yjks_mc when @ksjb=2 then e.ejks_mc else e.name end,
		case when isnull(b.scjzysdm,'')='' then isnull(b.jzysdm,'') else b.scjzysdm end,
		case when @xmlx=0 then d.mzkj_id when @xmlx=1 then d.hsxm_id when @xmlx=2 then d.id when @xmlx=3 then d.mzfp_id end,
		case when @xmlx=0 then d.mzkj_mc when @xmlx=1 then d.hsxm_mc when @xmlx=2 then d.name when @xmlx=3 then d.mzfp_mc end
 

---------------------挂号人次:科室
select case when @ksjb='1' then c.yjks_id when @ksjb='2' then c.ejks_id else b.ghksdm end 挂号科室代码,
	sum(case when b.jlzt IN(0,1) then 1 when b.jlzt=2 then -1 else 0 end) 挂号人次,
	sum(case when b.ghlb<>1 then case when b.jlzt IN(0,1) then 1 when b.jlzt=2 then -1 else 0 end else 0 end) 门诊人次,
	sum(case when b.ghlb=1 then case when b.jlzt IN(0,1) then 1 when b.jlzt=2 then -1 else 0 end else 0 end) 急诊人次
into #ksghrclsb
from VW_GHZDK b(nolock)  
	left  join YY_KSBMK c(nolock) on b.ghksdm=c.id
where b.ghrq between @ksrq and @jsrq+'24'
	and (c.yydm=@yydm or @yydm='-1')
	and (exists(select 1 from dbo.fun_subset(@ksdm,',') where subset=case when @ksjb='1' then c.yjks_id when @ksjb='2' then c.ejks_id else b.ghksdm end) or @ksdm='-1')
	and (case when isnull(b.scjzysdm,'')='' then case when isnull(b.jzysdm,'')='' then 'wjz' else jzysdm end else b.scjzysdm end=@ysdm or @ysdm='-1')
group by case when @ksjb='1' then c.yjks_id when @ksjb='2' then c.ejks_id else b.ghksdm end

---------------------挂号人次:医生
select CASE when isnull(b.scjzysdm,'')='' then case when isnull(b.jzysdm,'')='' then 'wjz' else jzysdm end else b.scjzysdm end 挂号医生代码,
	sum(case when b.jlzt IN(0,1) then 1 when b.jlzt=2 then -1 else 0 end) 挂号人次,
	sum(case when b.ghlb<>1 then case when b.jlzt IN(0,1) then 1 when b.jlzt=2 then -1 else 0 end else 0 end) 门诊人次,
	sum(case when b.ghlb=1 then case when b.jlzt IN(0,1) then 1 when b.jlzt=2 then -1 else 0 end else 0 end) 急诊人次
into #ysghrclsb
from VW_GHZDK b(nolock)  
	left join YY_KSBMK c(nolock) on b.ghksdm=c.id
WHERE b.ghrq between @ksrq and @jsrq+'24'
	and (c.yydm=@yydm or @yydm='-1')
	AND (case when isnull(b.scjzysdm,'')='' then case when isnull(b.jzysdm,'')='' then 'wjz' else jzysdm end else b.scjzysdm end=@ysdm or @ysdm='-1')
GROUP by CASE when isnull(b.scjzysdm,'')='' then case when isnull(b.jzysdm,'')='' then 'wjz' else jzysdm end else b.scjzysdm end


declare @sql nvarchar(max),@cols nvarchar(max)

if @bz='0'
begin 
	SELECT b.id 科室代码,b.name 科室名称,gh.挂号人次,gh.门诊人次,gh.急诊人次,a.id 代码,a.name 名称,SUM(a.je) 金额
	into #result_ks
	FROM YY_KSBMK b(nolock)
	full join #temp a on b.id=a.ksdm 
	full join #ksghrclsb gh on b.id=gh.挂号科室代码
	where a.id is not null
	GROUP BY b.id,b.name,gh.挂号人次,gh.门诊人次,gh.急诊人次,a.id,a.name
	ORDER BY b.id

	----大项目名称为列，动态纵横转换
	select @cols=isnull(@cols+',','')+'max(case when 代码='''+REPLACE(代码,' ','')+''' then 金额 end ) as '+QUOTENAME(名称) from #result_ks where 代码 is not null group by 代码,名称 order by 代码

	set @sql ='select 科室代码,科室名称,挂号人次,门诊人次,急诊人次,'+@cols+' from #result_ks group by 科室代码,科室名称,挂号人次,门诊人次,急诊人次'

	EXEC sp_executesql @sql
end

if @bz='1'
begin 

	select CASE WHEN ysdm='' THEN 'wjz' ELSE ysdm end as ysdm,a.id ,a.name ,SUM(a.je) je
	into #temp_ys
	from #temp a
	group by CASE WHEN ysdm='' THEN 'wjz' ELSE ysdm end ,a.id ,a.name

	select id ,name  into #YY_ZGBMK
	from YY_ZGBMK
	union all
	select 'wjz','未接诊'

	SELECT b.id 医生代码,b.name 医生名称,
		isnull(sum(gh.挂号人次),0) 挂号人次,isnull(sum(gh.门诊人次),0) 门诊人次,isnull(sum(gh.急诊人次),0) 急诊人次,
		a.id 代码,a.name 名称,SUM(a.je) 金额
	into #tempjgj_ys
	FROM #YY_ZGBMK b(NOLOCK) 
	full join #temp_ys a ON a.ysdm=b.id
	full join #ysghrclsb gh on b.id=gh.挂号医生代码
	GROUP BY b.id,b.name,a.id,a.name

	----大项目名称为列，动态纵横转换
	select @cols=isnull(@cols+',','')+'max(case when 代码='''+REPLACE(代码,' ','')+''' then 金额 end ) as '+QUOTENAME(名称) from #tempjgj_ys 
	where isnull(挂号人次,0)<>0 and  (金额 is null or isnull(金额,0)<>0) group by 代码,名称

	set @sql ='select 医生代码,医生名称,挂号人次,门诊人次,急诊人次,'+@cols+' from #tempjgj_ys where isnull(挂号人次,0)<>0 and  (金额 is null or isnull(金额,0)<>0 )
	group by 医生代码,医生名称,挂号人次,门诊人次,急诊人次'

	EXEC sp_executesql @sql

	drop table #tempjgj_ys
	drop table #YY_ZGBMK

END

DROP TABLE #temp
DROP TABLE #ysghrclsb
DROP TABLE #ksghrclsb
```

## 按时间段统计挂号人次和未就诊人次

```sql
create proc [dbo].[usp_report_mzzt_ghrc_sjd_5X]
	@ksrq ut_rq8,       --起始日期
	@jsrq ut_rq8,       --终止日期
	@vflag varChar(1),  --分类
	@yydm ut_dm2='-1'  --医院代码 -1全部
as 
/***********
[作    者]ai
[功能说明]
	按时间段统计挂号人次和未就诊人次
[口径说明]
1.按挂号日期统计
[调用实例]
	exec [usp_report_mzzt_ghrc_sjd_5X] '20190321','20190322','2','-1'
[修改说明]
**********/
set nocount on


--每天的挂号人次和未接诊人次
if @vflag='1'
begin
	SELECT CASE DATEPART(weekday,CONVERT(VARCHAR(8),a.ghrq,110))-1 WHEN 0 THEN 7 
		ELSE DATEPART(weekday,CONVERT(VARCHAR(8),a.ghrq,110))-1 END '星期(数字)',
		DATENAME(weekday,CONVERT(VARCHAR(8),a.ghrq,110)) '星期(汉字)',
		SUM(case when a.jlzt in (0,1) then 1 when a.jlzt=2 then -1 else 0 end) 挂号数,
		SUM(CASE WHEN case when isnull(a.scjzysdm,'')='' then isnull(a.jzysdm,'') else a.scjzysdm END='' AND a.jlzt=0 THEN 1 ELSE 0 end) 未接诊
	FROM VW_GHZDK a(nolock) LEFT JOIN dbo.YY_KSBMK b(NOLOCK) ON a.ghksdm=b.id
	WHERE ghrq BETWEEN @ksrq AND @jsrq+'24'
		AND a.jlzt <> 9
		AND (b.yydm=@yydm OR @yydm='-1')
	group by  datepart(weekday,convert(varchar(8),a.ghrq,110)),
		datename(weekday,convert(varchar(8),a.ghrq,110))
	order by '星期(数字)'
end

--每个时间段的挂号人次和未接诊人次
if @vflag='2'
begin
	SELECT SUBSTRING(a.ghrq,9,2)+':00 ~ '+SUBSTRING(a.ghrq,9,2)+':59 ' 时间段,
		SUM(case when a.jlzt in (0,1) then 1 when a.jlzt=2 then -1 else 0 end)  挂号数,
		SUM(CASE WHEN case when isnull(a.scjzysdm,'')='' then isnull(a.jzysdm,'') else a.scjzysdm END='' AND a.jlzt=0 THEN 1  ELSE 0 end) 未接诊
	FROM VW_GHZDK a(nolock) LEFT JOIN dbo.YY_KSBMK b(NOLOCK) ON a.ghksdm=b.id
	WHERE a.ghrq BETWEEN @ksrq AND @jsrq+'24'
		AND a.jlzt <> 9
		AND (b.yydm=@yydm OR @yydm='-1')
	group by substring(a.ghrq,9,2)
	order by substring(a.ghrq,9,2)

end
```

## 门诊药占比

```sql
CREATE proc [dbo].[usp_report_mzzt_mzysyzb_5X]        
	@ksrq ut_rq8,          
	@jsrq ut_rq8,
	@ksdm varchar(8000)='',
	@ysdm varchar(8000)='',
	@xslb ut_bz   ='0',  --显示类别：0:科室，1：医生 2科室+医生
	@kslb ut_bz =1, ----1开单科室 2医生所属科室
	@yydm ut_dm2='-1' --医院代码 -1全部
as   
/***********
[作    者] AI 
[功能说明]
	门诊药占比
[口径说明]
	1.按收费日期统计
[调用实例]
	exec usp_report_mzzt_mzysyzb_5X '20190101','20190101','','',2,1,'-1',0
**********/       
set nocount ON

--费用中是否包含优惠金额
declare @bhyhje int--:0:包含优惠金额 1：不包含优惠金额
select @bhyhje=case when config='是' then 0 else 1 end from YY_CONFIG WHERE id='Z001'

--门诊收费数据
SELECT sjh,zje,patid,ghxh,yhje
INTO #mzbrjsk
FROM VW_MZBRJSK a(NOLOCK) 
WHERE sfrq BETWEEN @ksrq AND @jsrq + '24'
	AND ybjszt=2
 
--门诊统计
--收费
select sum(convert(numeric(14,2),CASE WHEN f.yptjbz IN(1,2,3) THEN (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) ELSE 0 END)) zyf,
	sum(convert(numeric(14,2),CASE WHEN f.yptjbz IN(1,2) THEN (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) ELSE 0 END)) xcyf,
	sum(convert(numeric(14,2),CASE WHEN f.yptjbz IN(1) THEN (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) ELSE 0 END)) xyf,
	sum(convert(numeric(14,2),CASE WHEN f.yptjbz IN(2) THEN (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) ELSE 0 END)) chengyf,
	sum(convert(numeric(14,2),CASE WHEN f.yptjbz IN(3) THEN (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) ELSE 0 END)) cyf,
	sum(convert(numeric(14,2),case when (c.jbywml_shi=1 or c.sjbywml=1 or c.basicdrug_flag=1)  
	then (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) else 0 end )) jyf,
	sum(convert(numeric(14,2),case when h.fzyybz=1 THEN (case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end) else 0 end )) fzyy,
	sum(convert(numeric(14,2),(case when @bhyhje=0 then d.ypsl*d.ylsj*d.ts*d.cfts/d.ykxs else d.ypsl*(d.ylsj-d.yhdj)*d.ts*d.cfts/d.ykxs end))) zje,
	a.ksdm,a.ysdm   
into #mzyzb_1    
from VW_MZCFK a(nolock) 
    inner join VW_MZCFMXK d(nolock) on a.xh=d.cfxh  
	left  join YK_YPCDMLK c(nolock) ON d.cd_idm=c.idm 
	inner join #mzbrjsk e on e.sjh=a.jssjh 
	left  join dbo.YY_SFDXMK f(NOLOCK) ON d.dxmdm=f.id
	left  join YY_KSBMK g(nolock) ON a.ksdm=g.id
	left  join YK_YPCDMLKZK h(NOLOCK) ON d.cd_idm=h.idm
where (g.yydm =@yydm or @yydm='-1') 
group by a.ksdm,a.ysdm   

--挂号
insert into #mzyzb_1
select 0,0,0,0,0,0,0,sum(case when @bhyhje=0 then b.zje else b.zje-b.yhje end),
       a.ghksdm,case when isnull(a.scjzysdm,'')='' then isnull(a.jzysdm,'') else a.scjzysdm end
from dbo.VW_GHZDK a(NOLOCK) 
inner join #mzbrjsk b ON a.jssjh=b.sjh
left  join YY_KSBMK c(nolock) ON a.ghksdm=c.id
where (c.yydm =@yydm or @yydm='-1')
group by a.ghksdm,case when isnull(a.scjzysdm,'')='' then isnull(a.jzysdm,'') else a.scjzysdm end

select ksdm,ysdm,sum(jyf) jyf,sum(zyf) zyf,sum(xcyf) xcyf,sum(xyf) xyf,sum(chengyf) chengyf,sum(cyf) cyf,sum(fzyy) fzyy,sum(zje) zje
into #mzyzb
from #mzyzb_1
group by ksdm,ysdm

--输出结果
--1.开单科室
if @kslb=1
begin 
	select case when @xslb in(0,2) then ksdm else '' end 科室代码,
		case when @xslb in(0,2) then b.name else '' end 科室名称,
		case when @xslb in(1,2) then isnull(ysdm,'wjz') else '' end 医生代码,
		case when @xslb in(1,2) then isnull(c.name,'未接诊') else '' end 医生名称
		,isnull(sum(convert(numeric(14,2),jyf)),0)'门诊基药'
		,sum(convert(numeric(14,2),zyf))'门诊总药费'
		,isnull(sum(convert(numeric(14,2),xcyf)),0)'门诊西成药'
		,isnull(sum(convert(numeric(14,2),xyf)),0)'门诊西药'
		,isnull(sum(convert(numeric(14,2),chengyf)),0)'门诊成药'
		,isnull(sum(convert(numeric(14,2),cyf)),0)'门诊草药'
		,isnull(sum(convert(numeric(14,2),a.fzyy)),0)'门诊辅助用药'
		,isnull(sum(convert(numeric(14,2),zje)),0)'门诊总金额'
		,convert(numeric(14,4),case when sum(zyf)=0 then 0 else isnull(sum(jyf),0)/sum(zyf) end)  '门诊基药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(zyf),0)/sum(zje) end)  '门诊药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(xcyf),0)/sum(zje) end)  '门诊西成药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(xyf),0)/sum(zje) end)  '门诊西药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(chengyf),0)/sum(zje) end)  '门诊成药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(cyf),0)/sum(zje) end)  '门诊草药占比'
		,convert(numeric(14,4),case when sum(zyf)=0 then 0 else isnull(sum(fzyy),0)/sum(zyf) end)  '门诊辅助用药占比'
	from #mzyzb a 
	left join YY_KSBMK b(nolock) ON a.ksdm=b.id
	left join YY_ZGBMK c(NOLOCK) ON a.ysdm=c.id
	where ((exists(select 1 from dbo.fun_subset(@ksdm,',') where ksdm=subset) or @ksdm='') and @xslb in(0))
		or ((exists(select 1 from dbo.fun_subset(@ysdm,',') where ysdm=subset) or @ysdm='') and @xslb in(1))
		or ((exists(select 1 from dbo.fun_subset(@ksdm,',') where ksdm=subset) or @ksdm='')
			and (exists(select 1 from dbo.fun_subset(@ysdm,',') where ysdm=subset) or @ysdm='') and @xslb in(2))
	group by case when @xslb in(0,2) then ksdm else '' end,
		case when @xslb in(0,2) then b.name else '' end,
		case when @xslb in(1,2) then isnull(ysdm,'wjz') else '' end,
		case when @xslb in(1,2) then isnull(c.name,'未接诊') else '' end
end
  
if @kslb=2 --医生所属科室
begin 
	select case when @xslb in(0,2) then b.ks_id else '' end 科室代码,
		case when @xslb in(0,2) then b.ks_mc else '' end 科室名称,
		case when @xslb in(1,2) then isnull(ysdm,'wjz') else '' end 医生代码,
		case when @xslb in(1,2) then isnull(b.name,'未接诊') else '' end 医生名称
		,isnull(sum(convert(numeric(14,2),jyf)),0)'门诊基药'
		,sum(convert(numeric(14,2),zyf))'门诊总药费'
		,isnull(sum(convert(numeric(14,2),xcyf)),0)'门诊西成药'
		,isnull(sum(convert(numeric(14,2),xyf)),0)'门诊西药'
		,isnull(sum(convert(numeric(14,2),chengyf)),0)'门诊成药'
		,isnull(sum(convert(numeric(14,2),cyf)),0)'门诊草药'
		,isnull(sum(convert(numeric(14,2),a.fzyy)),0)'门诊辅助用药'
		,isnull(sum(convert(numeric(14,2),zje)),0)'门诊总金额'
		,convert(numeric(14,4),case when sum(zyf)=0 then 0 else isnull(sum(jyf),0)/sum(zyf) end)  '门诊基药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(zyf),0)/sum(zje) end)  '门诊药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(xcyf),0)/sum(zje) end)  '门诊西成药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(xyf),0)/sum(zje) end)  '门诊西药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(chengyf),0)/sum(zje) end)  '门诊成药占比'
		,convert(numeric(14,4),case when sum(zje)=0 then 0 else isnull(sum(cyf),0)/sum(zje) end)  '门诊草药占比'
		,convert(numeric(14,4),case when sum(zyf)=0 then 0 else isnull(sum(fzyy),0)/sum(zyf) end)  '门诊辅助用药占比'
	from #mzyzb a 
	left join YY_ZGBMK b(nolock) on a.ysdm=b.id
	where ((exists(select 1 from dbo.fun_subset(@ksdm,',') where b.ks_id=subset) or @ksdm='') and @xslb in(0))
		or ((exists(select 1 from dbo.fun_subset(@ysdm,',') where ysdm=subset) or @ysdm='') and @xslb in(1))
		or ((exists(select 1 from dbo.fun_subset(@ksdm,',') where b.ks_id=subset) or @ksdm='')
			and (exists(select 1 from dbo.fun_subset(@ysdm,',') where ysdm=subset) or @ysdm='') and @xslb in(2))
	group by case when @xslb in(0,2) then b.ks_id else '' end,
		case when @xslb in(0,2) then b.ks_mc else '' end,
		case when @xslb in(1,2) then isnull(ysdm,'wjz') else '' end,
		case when @xslb in(1,2) then isnull(b.name,'未接诊') else '' end
end
 
drop table #mzyzb
drop table #mzyzb_1
drop table #mzbrjsk

```

## 门急诊基药

```sql
create proc usp_report_ypzt_mz_jyzb_5X
    @ksrq ut_rq8,
    @jsrq ut_rq8,
    @yydm ut_dm2 = '-1',
    @xslb char(2) = 0, --显示类别：0:科室，1：医生 2科室+医生
    @ksdm VARCHAR(8000) = '',
    @ysdm VARCHAR(8000) = '',
	@kslb ut_bz  --1开单科室 2医生所属科室
as
/*****    
【作者】：AI
【报表描述】：门诊就诊病人基药（国基+省市基）费用及人均费用
【统计口径】：   
 1.处方交费日期
 2.总金额 特指处方金额不含挂号金额
【调用实例】： 
exec usp_report_ypzt_mz_jyzb_5X '20190101','20190113','-1','0','','',2
【修改说明】：
*****/ 
SET NOCOUNT ON

--费用中是否包含优惠金额
declare @bhyhje int--:0:包含优惠金额 1：不包含优惠金额
select @bhyhje=case when config='是' then 0 else 1 end from YY_CONFIG WHERE id='Z001'


--将数据插入临时表中
select b.ksdm,b.ysdm,c.ts,c.cfts,c.ylsj,c.yhdj,c.ypsl,c.ykxs,f.basicdrug_flag,f.sjbywml,f.jbywml_shi
into #yp
from dbo.VW_MZBRJSK a (NOLOCK) 
inner join dbo.VW_MZCFK b(NOLOCK) ON a.sjh=b.jssjh
inner join dbo.VW_MZCFMXK c (NOLOCK) ON b.xh=c.cfxh
left  join YY_KSBMK d(NOLOCK) ON b.ksdm=d.id
left  join dbo.YY_SFDXMK e(NOLOCK) ON c.dxmdm=e.id
inner join dbo.YK_YPCDMLK f(NOLOCK) ON c.cd_idm=f.idm
left  join dbo.YY_ZGBMK g(NOLOCK) ON b.ysdm=g.id
where a.sfrq between @ksrq and @jsrq+'24' 
	and a.ybjszt=2 
	and (d.yydm=@yydm or @yydm='-1')
	and e.yptjbz in(1,2,3)

--输出结果
--1.开单科室
if @kslb=1
select case when @xslb in(0,2) then ksdm else '' end 科室代码,
	case when @xslb in(0,2) then b.name else '' end 科室名称,
	case when @xslb in(1,2) then ysdm else '' end 医生代码,
	case when @xslb in(1,2) then c.name else '' end 医生名称,
	sum(convert(numeric(12,2),case when @bhyhje=0 then a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs else a.ts*a.cfts*a.ypsl*(a.ylsj-a.yhdj)/a.ykxs end)) 总药费,
	sum(case when a.basicdrug_flag=1 or a.sjbywml=1 or a.jbywml_shi=1 
	         then convert(numeric(12,2),case when @bhyhje=0 then a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs else a.ts*a.cfts*a.ypsl*(a.ylsj-a.yhdj)/a.ykxs end) else 0 end) 基药金额,
	sum(case when a.basicdrug_flag=1 
	        then convert(numeric(12,2),case when @bhyhje=0 then a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs else a.ts*a.cfts*a.ypsl*(a.ylsj-a.yhdj)/a.ykxs end) else 0 end) 国基金额,
	sum(case when a.sjbywml=1 then convert(numeric(12,2),case when @bhyhje=0 then a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs else a.ts*a.cfts*a.ypsl*(a.ylsj-a.yhdj)/a.ykxs end) else 0 end) 省基金额,
	sum(case when a.jbywml_shi=1 then convert(numeric(12,2),case when @bhyhje=0 then a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs else a.ts*a.cfts*a.ypsl*(a.ylsj-a.yhdj)/a.ykxs end) else 0 end) 市基金额,
	sum(case when a.sjbywml=1 or a.jbywml_shi=1 then convert(numeric(12,2),case when @bhyhje=0 then a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs else a.ts*a.cfts*a.ypsl*(a.ylsj-a.yhdj)/a.ykxs end) else 0 end) 省市基金额
from #yp a 
left join dbo.YY_KSBMK b(nolock) on a.ksdm=b.id
left join dbo.YY_ZGBMK c(nolock) on a.ysdm=c.id
where ((exists(select 1 from dbo.fun_subset(@ksdm,',') where ksdm=subset) or @ksdm='') and @xslb in(0))
	or ((exists(select 1 from dbo.fun_subset(@ysdm,',') where ysdm=subset) or @ysdm='') and @xslb in(1))
	or ((exists(select 1 from dbo.fun_subset(@ksdm,',') where ksdm=subset) or @ksdm='')
		and (exists(select 1 from dbo.fun_subset(@ysdm,',') where ysdm=subset) or @ysdm='') and @xslb in(2))
group by case when @xslb in(0,2) then ksdm else '' end,
	case when @xslb in(0,2) then b.name else '' end,
	case when @xslb in(1,2) then ysdm else '' end,
	case when @xslb in(1,2) then c.name else '' end

--2.医生所属科室
IF @kslb=2
SELECT CASE WHEN @xslb IN(0,2) THEN b.ks_id ELSE '' END 科室代码,
	CASE WHEN @xslb IN(0,2) THEN b.ks_mc ELSE '' END 科室名称,
	CASE WHEN @xslb IN(1,2) THEN ysdm ELSE '' END 医生代码,
	CASE WHEN @xslb IN(1,2) THEN b.name ELSE '' END 医生名称,
	SUM(CONVERT(NUMERIC(12,2),a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs)) 总药费,
	SUM(CASE WHEN a.basicdrug_flag=1 OR a.sjbywml=1 OR a.jbywml_shi=1 THEN CONVERT(NUMERIC(12,2),a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs) ELSE 0 END) 基药金额,
	SUM(CASE WHEN a.basicdrug_flag=1 THEN CONVERT(NUMERIC(12,2),a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs) ELSE 0 END) 国基金额,
	SUM(CASE WHEN a.sjbywml=1 THEN CONVERT(NUMERIC(12,2),a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs) ELSE 0 END) 省基金额,
	SUM(CASE WHEN a.jbywml_shi=1 THEN CONVERT(NUMERIC(12,2),a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs) ELSE 0 END) 市基金额,
	SUM(CASE WHEN a.sjbywml=1 OR a.jbywml_shi=1 THEN CONVERT(NUMERIC(12,2),a.ts*a.cfts*a.ypsl*a.ylsj/a.ykxs) ELSE 0 END) 省市基金额
FROM #yp a LEFT JOIN dbo.YY_ZGBMK b(NOLOCK) ON a.ysdm=b.id
WHERE ((EXISTS(SELECT 1 FROM dbo.fun_subset(@ksdm,',') WHERE b.ks_id=subset) OR @ksdm='') AND @xslb IN(0))
	OR ((EXISTS(SELECT 1 FROM dbo.fun_subset(@ysdm,',') WHERE ysdm=subset) OR @ysdm='') AND @xslb IN(1))
	OR ((EXISTS(SELECT 1 FROM dbo.fun_subset(@ksdm,',') WHERE b.ks_id=subset) OR @ksdm='')
		AND (EXISTS(SELECT 1 FROM dbo.fun_subset(@ysdm,',') WHERE ysdm=subset) OR @ysdm='') AND @xslb IN(2))
GROUP BY CASE WHEN @xslb IN(0,2) THEN b.ks_id ELSE '' END,
	CASE WHEN @xslb IN(0,2) THEN b.ks_mc ELSE '' END,
	CASE WHEN @xslb IN(1,2) THEN ysdm ELSE '' END,
	CASE WHEN @xslb IN(1,2) THEN b.name ELSE '' END

DROP TABLE #yp

```

## 药品消耗统计
```sql
CREATE proc usp_report_ypzt_ypxhtj_5X
	@ksrq datetime,
	@jsrq datetime,
	@lb ut_bz=0 --0:全院；1：门诊；2：急诊；3：住院；4：门急诊
	,@idm ut_xh12
	,@xzbz ut_bz='0',
	@yydm ut_dm2='-1'
as

/***********
[创建时间]2019.5.14
[作    者]AI 
[功能说明]
	药品主题-药品消耗统计 
[口径说明]
1.按照收费日期统计
[结果集、排序] 药品消耗数量
[调用实例]
exec usp_report_ypzt_ypxhtj_5X '2019-01-01','2019-01-01','0','0','1','-1','0' 
**********/
set noCount on 


declare @ksrq1 ut_rq16
		,@jsrq1 ut_rq16
select @ksrq1=convert(varchar(8),@ksrq,112)+'00:00:00'
	,@jsrq1=convert(varchar(8),@jsrq,112)+'23:59:59' 

create table #tempzx(
					idm ut_xh9
					,ypmc varchar(256)
					,ypgg varchar(64)
					,cjmc varchar(256)
					,ysdm ut_czyh
					,ypdm varchar(32)
					,ypsl numeric(14,2)
					,ypdw varchar(32)
					,ylsj ut_money
					,ypje ut_money
					,yfdm ut_ksdm
					,ksdm ut_ksdm
					
					)

select sjh,mjzbz
into #vw_mzbrjsk
from VW_MZBRJSK (nolock)
WHERE sfrq between @ksrq1 and @jsrq1
	and ybjszt='2'
	and ghsfbz in ('1','2')
	
if @lb in ('0','4')
begin
	insert into #tempzx
	select c.cd_idm,d.ypmc,d.ypgg,d.cjmc,ysdm,c.ypdm
		,SUM(convert(numeric(14,2),c.ypsl*c.cfts*c.ts/c.ykxs)) ypsl
		,d.ykdw ypdw
		,c.ylsj
		,SUM(convert(numeric(14,2),c.ypsl*c.cfts*c.ts*c.ylsj/c.ykxs)) ypje 
		,b.yfdm
		,b.ksdm
	from #vw_mzbrjsk a
		,VW_MZCFK b(nolock)
		,VW_MZCFMXK c(nolock)
		,YK_YPCDMLK d(nolock)
	where a.sjh=b.jssjh
		and b.xh=c.cfxh
		and c.cd_idm=d.idm
		and exists(select 1 from YY_KSBMK ks(nolock) where b.ksdm=ks.id and  (ks.yydm=@yydm or @yydm='-1'))
	group by c.cd_idm,d.ypgg,d.cjmc,d.ykdw,d.ypmc,c.ylsj,ysdm,c.ypdm,b.yfdm
		,b.ksdm
end
if @lb in ('1')
begin
	insert into #tempzx
	select c.cd_idm,d.ypmc,d.ypgg,d.cjmc,ysdm,c.ypdm
		,SUM(convert(numeric(14,2),c.ypsl*c.cfts*c.ts/c.ykxs)) ypsl
		,d.ykdw ypdw
		,c.ylsj
		,SUM(convert(numeric(14,2),c.ypsl*c.cfts*c.ts*c.ylsj/c.ykxs)) ypje 
		,b.yfdm
		,b.ksdm
	from #vw_mzbrjsk a
		,VW_MZCFK b(nolock)
		,VW_MZCFMXK c(nolock)
		,YK_YPCDMLK d(nolock)
	where a.mjzbz='1'
		and a.sjh=b.jssjh
		and b.xh=c.cfxh
		and c.cd_idm=d.idm
		and exists(select 1 from YY_KSBMK ks(nolock) where b.ksdm=ks.id and  (ks.yydm=@yydm or @yydm='-1'))
	group by c.cd_idm,d.ypgg,d.cjmc,d.ykdw,d.ypmc,c.ylsj,ysdm,c.ypdm,b.yfdm
		,b.ksdm
	
end

if @lb in ('2')
begin
	insert into #tempzx
	select c.cd_idm,d.ypmc,d.ypgg,d.cjmc,ysdm,c.ypdm
		,SUM(convert(numeric(14,2),c.ypsl*c.cfts*c.ts/c.ykxs)) ypsl
		,d.ykdw ypdw
		,c.ylsj
		,SUM(convert(numeric(14,2),c.ypsl*c.cfts*c.ts*c.ylsj/c.ykxs)) ypje
		,b.yfdm
		,b.ksdm 
	from #vw_mzbrjsk a
		,VW_MZCFK b(nolock)
		,VW_MZCFMXK c(nolock)
		,YK_YPCDMLK d(nolock)
	where a.mjzbz='2'
		and a.sjh=b.jssjh
		and b.xh=c.cfxh
		and c.cd_idm=d.idm
		and exists(select 1 from YY_KSBMK ks(nolock) where b.ksdm=ks.id and  (ks.yydm=@yydm or @yydm='-1'))
	group by  c.cd_idm,d.ypgg,d.cjmc,d.ykdw,d.ypmc,c.ylsj,ysdm,c.ypdm,b.yfdm
		,b.ksdm
end

if @lb in ('0','3')
begin
	select idm,ypgg,ypdj,ypsl,zje,ykxs,ysdm,b.ypdm,zxks yfdm,ksdm 
	into #vw_brfymxk 
	from ZY_BRFYMXK b(nolock)
	where b.lrrq between @ksrq1 and @jsrq1 
		and exists(select 1 from YY_KSBMK ks(nolock) where b.ksdm=ks.id and  (ks.yydm=@yydm or @yydm='-1'))
	
	insert into #vw_brfymxk
	select idm,ypgg,ypdj,ypsl,zje,ykxs ,ysdm,b.ypdm ,zxks yfdm,ksdm
	from ZY_NBRFYMXK b(nolock)
	where b.lrrq between @ksrq1 and @jsrq1 
		and exists(select 1 from YY_KSBMK ks(nolock) where b.ksdm=ks.id and  (ks.yydm=@yydm or @yydm='-1'))

	insert into #tempzx
	select  b.idm,c.ypmc,b.ypgg,c.cjmc,ysdm,b.ypdm 
		,SUM(ypsl/b.ykxs) ypsl,c.ykdw,b.ypdj
		,SUM(zje) ypje
		,yfdm,ksdm
	from #vw_brfymxk b(nolock)
		,YK_YPCDMLK c(nolock)
	where b.idm=c.idm
	group by b.idm,b.ypgg,c.cjmc,c.ykdw,c.ypmc,b.ypdj,ysdm,b.ypdm ,yfdm,ksdm
end

	if @xzbz='0'
	begin

		select a.idm '药品IDM',ypdm 药品代码,ypmc '药品名称'
			,ypgg '药品规格'
			,cjmc '厂家' 
			,SUM(ypsl) '数量'
			,ypdw '单位'
			,ylsj '零售价'
			,SUM(ypje) '金额'
 
		from #tempzx a
		where (a.idm=@idm
				or @idm='0')
		group by a.idm,ypmc,ypgg,cjmc,ypdw,ylsj,ypdm
		order by SUM(ypje) desc
	end

	if @xzbz='1'
	begin
 
		select a.ksdm 科室代码,b.name 科室名称,a.idm '药品IDM',ypdm 药品代码,ypmc '药品名称'
			,ypgg '药品规格'
			,cjmc '厂家' 
			,SUM(ypsl) '数量'
			,ypdw '单位'
			,ylsj '零售价'
			,SUM(ypje) '金额'
 
		from #tempzx a
			,YY_KSBMK b(nolock)
		where a.ksdm=b.id
			and (a.idm=@idm
				or @idm='0')
		group by a.ksdm,b.name,a.idm,ypmc,ypgg,cjmc,ypdw,ylsj,ypdm
		order by SUM(ypsl) desc
	end

drop table #tempzx

```

## 上海市城镇职工医疗保险门急诊 

```sql
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER OFF
GO
CREATE proc [dbo].[usp_yy_bb_yybb_mz_5X]       
 @ksrq ut_rq8,      
 @jsrq ut_rq8,      
 @stryydm varchar(11)=''      
as      
/**********         
[描述]上海医保报表-上海市城镇职工医疗保险门急诊    
**********/      
set nocount on      
      
declare @mzzlf numeric(10,2), --门诊诊疗费      
 @zyzlf numeric(10,2), --住院诊疗费      
 @zycwf numeric(10,2), --住院床位费      
 @jgcwf numeric(10,2), --急观床位费      
 @jczlf numeric(10,2), --家床床位费      
 @jssj varchar(16),  --结束时间      
 @yyid char(11),   --医院代码      
 @daa char(7)   --年月      


select @jssj=@jsrq+'24'      
if @stryydm<>''      
 select @yyid=substring(yydm,1,11), @daa=substring(@ksrq,1,4)+"."+substring(@ksrq,5,2) from YY_JBCONFIG where yydm=@stryydm      
else      
 select @yyid=substring(yydm,1,11), @daa=substring(@ksrq,1,4)+"."+substring(@ksrq,5,2) from YY_JBCONFIG where lb=0      
     
 create table #mzybtemp(      
 xh int identity not null,  /*序号*/      
 hzxm char(32) null,  /*患者姓名*/      
 pzh char(10) null,  /*凭证号*/      
 jzks char(5) null,  /*就诊科室*/      
 ksmc char(10) null,  /*科室名称*/      
 jzrq char(8) null,  /*就诊日期*/      
 jzcs numeric(2) default 1,  /*就诊次数*/      
 zje numeric(10,2) default 0, /*交易费用总额*/      
 xjze numeric(10,2) default 0, /*现金总额*/      
 dnzhze numeric(10,2) default 0, /*当年帐户总额*/      
 lnzhze numeric(10,2) default 0, /*历年帐户总额*/      
 fjze numeric(10,2) default 0, /*附加总额*/      
 zddm char(11) null,    /*诊断*/      
 zlf numeric(10,2) default 0, /*诊疗费*/      
 zlf1 numeric(10,2) default 0, /*治疗费*/      
 scf numeric(10,2) default 0, /*手术材料费*/      
 jcf numeric(10,2) default 0, /*检查费*/      
 hyf numeric(10,2) default 0, /*化验费*/      
 spf numeric(10,2) default 0, /*摄片费*/      
 tsf numeric(10,2) default 0, /*透视费*/      
 xyf numeric(10,2) default 0, /*西药费*/      
 zyf numeric(10,2) default 0, /*中成药费*/      
 cyf numeric(10,2) default 0, /*中草药费*/      
 qtf numeric(10,2) default 0, /*其他*/      
 ybdm char(4) null,  /*医保代码*/      
 sjh ut_sjh null, /*收据号*/      
 zzbz char(1) null,  /*在职标志*/      
 bjqk char(1) null,  /*保健情况*/      
 sfzh char(18) null,  /*身份证号*/      
 --tony 2003.7.7      
 ZDNAME char(20) null,  /*诊断*/      
 DAA CHAR(7) NULL,  /*上报年月*/      
 YYID CHAR(11) NULL,  /*医院法人码*/      
 --2003.09.24 tony add      
 ybjsje numeric(10,2) default 0, /*医保结算费用总额*/      
 flzfje numeric(10,2) default 0, /*分类自负总额*/      
 flzfzlf numeric(10,2) default 0, /*分类自负诊疗费*/      
 flzfzlf1 numeric(10,2) default 0, /*分类自负治疗费*/      
flzfscf numeric(10,2) default 0, /*分类自负手术材料费*/      
 flzfjcf numeric(10,2) default 0, /*分类自负检查费*/      
 flzfhyf numeric(10,2) default 0, /*分类自负化验费*/      
 flzfspf numeric(10,2) default 0, /*分类自负摄片费*/      
 flzftsf numeric(10,2) default 0, /*分类自负透视费*/      
 flzfxyf numeric(10,2) default 0, /*分类自负西药费*/      
 flzfzyf numeric(10,2) default 0, /*分类自负中成药费*/      
 flzfcyf numeric(10,2) default 0, /*分类自负中草药费*/      
 flzfqtf numeric(10,2) default 0, /*分类自负其他*/      
 zfje numeric(10,2) default 0, /*自费金额*/      
 zxlsh char(16) null,  /*中心流水号*/      
 ghsfbz ut_bz not null,  /*挂号收费标志*/      
 lqjybz ut_bz not null,    /*六期交易标志 0 五期 1 六期*/    --医保六期修改第1.1处      
 tsjh ut_sjh null,  /*退收据号*/ --医保六期修改,      
 grzfg numeric(10,2) default 0, /*个人账户共*/ -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 第一处}      
 tczf  numeric(10,2) default 0   /*统筹基金支付*/ -- { TODO -maoyong -c2022-11-24 : 地方附加基金补充保障功能}      
 )      
 
 create clustered index tmpsjh_id on #mzybtemp(sjh)          

 insert #mzybtemp      
  (hzxm,pzh,jzks,jzrq,jzcs,zje,ybdm,sjh,zzbz,sfzh,zddm,bjqk,ybjsje,flzfje,zfje,zxlsh,YYID,DAA,ghsfbz,lqjybz,tsjh) --医保六期修改第1.1.1处      
 select hzxm,case when a.sfzh=a.cardno then '' else substring(a.cardno,1,10) end,ksdm,substring(sfrq,1,8),0,a.zje-a.zfyje-a.yhje-a.jmje,      
  a.ybdm,sjh,substring(a.zhbz,1,1),substring(sfzh,1,18),zddm,substring(a.zhbz,2,1),      
  a.zje-a.zfyje-a.yhje+a.flzfje-a.jmje,a.flzfje,a.zfyje-a.flzfje+a.jmje,a.zxlsh,@yyid,@daa,a.ghsfbz,0,a.tsjh  --医保六期修改第1.1.2处      
    from SF_BRJSK a (nolock),YY_YBFLK b(nolock)      
  where sfrq between @ksrq and @jssj and ybjszt=2 and ghsfbz in (0,1) and substring(a.zhbz,4,1)='0'      
  and a.ybdm=b.ybdm      
  and (substring(a.zhbz,12,1)='0' or substring(a.zhbz,12,1)='1')      
  and a.gbbz = 0      
  and (b.pzlx='10'       
      or (b.pzlx in ('11','18') and a.ghsfbz=1 
	  and exists (select 1 from YY_YBJYMX c(nolock) where a.zxlsh=c.zxlsh and ( (c.jslx not like '3%' and b.pzlx<>'18' ) or (c.jslx like '3%' and  isnull(c.jylx,0) in (1,2)))  ))      
      )  /*补丁三医保五期修改第一处*/      
  and (@stryydm='' or exists(select 1 from YY_YBJYMX c(nolock)       
   where a.zxlsh=c.zxlsh and c.yydm=@stryydm))      
        
 insert #mzybtemp      
  (hzxm,pzh,jzks,jzrq,jzcs,zje,ybdm,sjh,zzbz,sfzh,zddm,bjqk,ybjsje,flzfje,zfje,zxlsh,YYID,DAA,ghsfbz,lqjybz,tsjh) --医保六期修改第1.1.3处      
 select hzxm,case when a.sfzh=a.cardno then '' else substring(a.cardno,1,10) end,ksdm,substring(sfrq,1,8),0,a.zje-a.zfyje-a.yhje-a.jmje,      
  a.ybdm,sjh,substring(a.zhbz,1,1),substring(sfzh,1,18),zddm,substring(a.zhbz,2,1),      
  a.zje-a.zfyje-a.yhje+a.flzfje-a.jmje,a.flzfje,a.zfyje-a.flzfje+a.jmje,a.zxlsh,@yyid,@daa,a.ghsfbz,0,tsjh  --医保六期修改第1.1.4处      
    from SF_NBRJSK a (nolock),YY_YBFLK b(nolock)      
  where sfrq between @ksrq and @jssj and a.ybjszt=2 and ghsfbz in (0,1) and substring(a.zhbz,4,1)='0'      
  and a.ybdm=b.ybdm      
  and (substring(a.zhbz,12,1)='0' or substring(a.zhbz,12,1)='1')      
  and a.gbbz = 0      
  and (b.pzlx='10'       
      or (b.pzlx in ('11','18') and a.ghsfbz=1 
	  and exists (select 1 from YY_YBJYMX c(nolock) where a.zxlsh=c.zxlsh and  ((c.jslx not like '3%' and b.pzlx<>'18') or (c.jslx like '3%' and  isnull(c.jylx,0) in (1,2)) )))      
   )  /*补丁三医保五期修改第一处*/      
  and (@stryydm='' or exists(select 1 from YY_YBJYMX c(nolock)       
   where a.zxlsh=c.zxlsh and c.yydm=@stryydm))      
 --医保六期修改第1.2处      
 delete #mzybtemp where len(zxlsh)<>16  --16位 是五期的数据 防止 @stryydm 传空时 重复生成六期的数据      

 insert #mzybtemp      
  (hzxm,pzh,jzks,jzrq,jzcs,zje,ybdm,sjh,zzbz,sfzh,zddm,bjqk,ybjsje,flzfje,zfje,zxlsh,YYID,DAA,ghsfbz,lqjybz,tsjh) --医保六期修改第1.1.3处      
 select hzxm,case when a.sfzh=a.cardno then '' else substring(a.cardno,1,10) end,ksdm,substring(sfrq,1,8),0,a.zje-a.zfyje-a.yhje-a.jmje,      
  a.ybdm,sjh,substring(a.zhbz,1,1),substring(sfzh,1,18),zddm,substring(a.zhbz,2,1),      
  a.zje-a.zfyje-a.yhje+a.flzfje-a.jmje,a.flzfje,a.zfyje-a.flzfje+a.jmje,a.zxlsh,@yyid,@daa,a.ghsfbz,1,tsjh      
    from SF_BRJSK a (nolock),YY_YBFLK b(nolock),YB_GJYB_MZJSK c(nolock)      
  where sfrq between @ksrq and @jssj and ybjszt=2 and a.ghsfbz in (0,1) and substring(a.zhbz,4,1)='0'      
  and a.ybdm=b.ybdm and a.sjh=c.jssjh      
  and (substring(a.zhbz,12,1)='0' or substring(a.zhbz,12,1)='1')      
  and a.gbbz = 0 and c.jsbz=1      
  and (b.pzlx='10'       
       or (b.pzlx='11' and a.ghsfbz=1 and c.med_type='11') --医保六期修改第五稿      
      )  /*补丁三医保五期修改第一处*/      
  and (@stryydm='' or       
  exists( select 1 from YB_GJYB_YYCONFIG f(nolock) ,YY_JBCONFIG d(nolock)       
          where c.fixmedins_code=f.fixmedins_code and  f.id=d.id and d.yydm=@stryydm      
     )      
        )       
             
 insert #mzybtemp      
  (hzxm,pzh,jzks,jzrq,jzcs,zje,ybdm,sjh,zzbz,sfzh,zddm,bjqk,ybjsje,flzfje,zfje,zxlsh,YYID,DAA,ghsfbz,lqjybz,tsjh) --医保六期修改第1.2处      
 select hzxm,case when a.sfzh=a.cardno then '' else substring(a.cardno,1,10) end,ksdm,substring(sfrq,1,8),0,a.zje-a.zfyje-a.yhje-a.jmje,      
  a.ybdm,sjh,substring(a.zhbz,1,1),substring(sfzh,1,18),zddm,substring(a.zhbz,2,1),      
  a.zje-a.zfyje-a.yhje+a.flzfje-a.jmje,a.flzfje,a.zfyje-a.flzfje+a.jmje,a.zxlsh,@yyid,@daa,a.ghsfbz,1,tsjh --医保六期第四稿修改      
    from SF_NBRJSK a (nolock),YY_YBFLK b(nolock),YB_GJYB_MZJSK c(nolock)      
  where sfrq between @ksrq and @jssj and a.ybjszt=2 and a.ghsfbz in (0,1) and substring(a.zhbz,4,1)='0'      
  and a.ybdm=b.ybdm and a.sjh=c.jssjh      
  and (substring(a.zhbz,12,1)='0' or substring(a.zhbz,12,1)='1')      
  and a.gbbz = 0 and c.jsbz=1      
  and (b.pzlx='10'       
      or (b.pzlx='11' and a.ghsfbz=1 and c.med_type='11')  --医保六期修改第五稿 med_type 结算类型 11 是普通门诊      
      )  /*补丁三医保五期修改第一处*/      
  and (@stryydm='' or       
  exists( select 1 from YB_GJYB_YYCONFIG f(nolock) ,YY_JBCONFIG d(nolock)       
          where c.fixmedins_code=f.fixmedins_code and  f.id=d.id and d.yydm=@stryydm      
     )      
        )       
    --医保六期修改第1.2处      
      
 --医保六期修改第1.3处      
 select b.* into #mzybtemp_hcjl FroM #mzybtemp a,#mzybtemp b, VW_MZBRJSK c(nolock) --医保六期第三稿修改        
 where a.sjh=b.tsjh and b.sjh=c.sjh and a.lqjybz=1 and a.jzrq=b.jzrq 
 and isnull(b.tsjh,'')<>'' 
 and b.zje<=0 and c.jlzt=2 --医保六期第二稿修改第1处 --医保六期第三稿修改 --医保六期第四稿修改      

 delete  b  from #mzybtemp_hcjl a ,#mzybtemp b where a.tsjh=b.sjh      
 delete  b  from #mzybtemp_hcjl a ,#mzybtemp b where a.sjh=b.sjh       

 --医保六期修改第1.3处      
 select b.jssjh,sum(case when b.jlzt in (0,1) then 1 when b.jlzt in (2) then -1 end) ybrc into #ybrc1      
 from #mzybtemp a,VW_GHZDK b where a.sjh=b.jssjh and a.ybdm=b.ybdm      
 group by b.jssjh      

 update #mzybtemp set jzcs=b.ybrc from #mzybtemp a,#ybrc1 b where a.sjh=b.jssjh       

 update #mzybtemp set jzks=convert(varchar(5),b.ybks_id),ksmc=convert(varchar(10),b.ybks_mc)       
  from #mzybtemp a, YY_KSBMK b (nolock)      
  where a.jzks=b.id      

 --减去挂号诊疗费的自费部分      
 update #mzybtemp set zfje=a.zfje-b.zfje       
 from #mzybtemp a (nolock), (select jssjh,isnull(sum(zfyje-flzfje),0) zfje from VW_MZBRJSMXK (nolock)       
  where dxmdm in (select id from YY_SFDXMK (nolock) where mzyb_id<>'00')      
  group by jssjh ) b      
 where a.ghsfbz=0 and b.jssjh=a.sjh       
      
 select jssjh, c.mzyb_id as fpxmdm, sum(xmje-zfyje-yhje+a.flzfje-a.jmje) xmje, sum(a.flzfje) flzfje      
  into #mzybxm from SF_BRJSMXK a (nolock),YY_SFDXMK c (nolock)      
  where exists(select 1 from #mzybtemp b where a.jssjh=b.sjh and b.ghsfbz=0) and a.dxmdm=c.id      
  and c.mzyb_id in ('01','00')      
  group by jssjh, c.mzyb_id      
  having(sum(xmje-zfyje-yhje+a.flzfje-a.jmje) <> 0)      
 create clustered index idx_jssjh on #mzybxm(jssjh)      
      
 insert into #mzybxm       
 select jssjh, c.mzyb_id as fpxmdm, sum(xmje-zfyje-yhje+a.flzfje-a.jmje) xmje, sum(a.flzfje) flzfje      
  from SF_NBRJSMXK a (nolock),YY_SFDXMK c (nolock)      
  where exists(select 1 from #mzybtemp b where a.jssjh=b.sjh and b.ghsfbz=0) and a.dxmdm=c.id      
  and c.mzyb_id in ('01','00')      
  group by jssjh, c.mzyb_id      
  having(sum(xmje-zfyje-yhje+a.flzfje-a.jmje) <> 0)

 --医保六期修改第1.4处       
 insert into #mzybxm       
 select jssjh, c.mzyb_id as fpxmdm, sum(xmje-zfyje-yhje+a.flzfje) xmje, sum(a.flzfje) flzfje      
  from SF_BRJSMXK a (nolock),YY_SFDXMK c (nolock)      
  where exists(select 1 from #mzybtemp b where a.jssjh=b.sjh and b.ghsfbz<>0 and lqjybz=0) and a.dxmdm=c.id      
  group by jssjh, c.mzyb_id
      
 insert into #mzybxm       
 select jssjh, c.mzyb_id as fpxmdm, sum(xmje-zfyje-yhje+a.flzfje) xmje, sum(a.flzfje) flzfje      
  from SF_NBRJSMXK a (nolock),YY_SFDXMK c (nolock)      
  where exists(select 1 from #mzybtemp b where a.jssjh=b.sjh and b.ghsfbz<>0 and lqjybz=0) and a.dxmdm=c.id      
  group by jssjh, c.mzyb_id      
    --医保六期修改第1.4处      

 --医保六期修改第七稿 开始      
 --医保六期修改第1.5处       
 insert into #mzybxm       
 select a.sjh, c.shybxmid as fpxmdm, sum(b.inscp_scp_amt+b.preselfpay_amt) xmje, sum(b.preselfpay_amt) flzfje       
  from #mzybtemp a (nolock),YB_GJYB_MZFYMXK b (nolock),YB_GJYB_DXMDYK_MZ c(nolock)      
  where a.sjh=b.jssjh and b.med_chrgitm_type=c.id and a.lqjybz=1 and a.ghsfbz<>0       
  and b.jlzt=0 and substring(b.memo,2,1)=0 and substring(b.memo,10,1)=0 and substring(b.memo,6,1)=0 and b.comb_no='' --医保六期第二稿修改 2022-05-03修改      
  group by a.sjh,c.shybxmid      
         
 -- 高价药 造口袋取明细,组套项目      
 select convert(varchar(30),c.xh) xh, c.ylsj,c.zfdj,c.flzfdj,c.yhdj,c.ypsl,c.cfts,c.ykxs into #cfmxk       
 from  #mzybtemp a(nolock),VW_MZCFK b(nolock),VW_MZCFMXK c(nolock) where a.sjh=b.jssjh and b.xh=c.cfxh
       
 --跨月退费问题      
 insert into #cfmxk(xh,ylsj,zfdj,flzfdj,yhdj,ypsl,cfts,ykxs)      
 select convert(varchar(30),c.xh) xh, c.ylsj,c.zfdj,c.flzfdj,c.yhdj,c.ypsl,c.cfts,c.ykxs       
 from  #mzybtemp a(nolock),VW_MZCFK b(nolock),VW_MZCFMXK c(nolock),VW_MZBRJSK d(nolock)       
 where a.tsjh=b.jssjh and b.xh=c.cfxh and a.sjh=d.sjh and isnull(a.tsjh,'')<>''       
 and b.lrrq not like substring(@ksrq,1,6)+'%' and d.jlzt=2      
       
 insert into #mzybxm       
 select a.sjh, c.shybxmid as fpxmdm, sum(round((d.ylsj-d.zfdj+d.flzfdj-d.yhdj)*d.ypsl*d.cfts/d.ykxs,2)) as xmje, sum(round(d.flzfdj*d.ypsl*d.cfts/d.ykxs,2)) flzfje --,sum(round((d.zfdj-d.flzfdj)*d.ypsl*d.cfts/d.ykxs,2)) zfyje      
 from #mzybtemp a (nolock),YB_GJYB_MZFYMXK b (nolock),YB_GJYB_DXMDYK_MZ c(nolock) ,#cfmxk d(nolock)      
 where a.sjh=b.jssjh and b.feedetl_sn=d.xh and b.med_chrgitm_type=c.id and a.lqjybz=1 and a.ghsfbz<>0 and b.jlzt=0       
 and (substring(b.memo,2,1)=1 or substring(b.memo,10,1)=1 or substring(b.memo,6,1)=1  or  b.comb_no<>'')--医保六期第二稿修改 2022-05-03修改      
 group by a.sjh,c.shybxmid      
        
 --红冲记录 没有明细所以要关联原记录取明细数据      
 insert into #mzybxm       
 select a.sjh, c.shybxmid as fpxmdm, -sum(b.inscp_scp_amt+b.preselfpay_amt) xmje, -sum(b.preselfpay_amt) flzfje  
  from #mzybtemp a (nolock),YB_GJYB_MZFYMXK b (nolock),YB_GJYB_DXMDYK_MZ c(nolock)       
  where a.tsjh=b.jssjh and b.med_chrgitm_type=c.id and a.lqjybz=1 and isnull(tsjh,'')<>''      
  and a.ghsfbz<>0 and b.jlzt=0 and substring(b.memo,2,1)=0 and substring(b.memo,10,1)=0 and substring(b.memo,6,1)=0 and  b.comb_no=''  --医保六期第二稿修改 2022-05-03修改      
  group by a.sjh,c.shybxmid --医保六期第二稿修改       
 -- 高价药 造口袋取明细,组套项目       
 insert into #mzybxm       
    select a.sjh, c.shybxmid as fpxmdm, -sum(round((d.ylsj-d.zfdj+d.flzfdj-d.yhdj)*d.ypsl*d.cfts/d.ykxs,2)) as xmje, -sum(round(d.flzfdj*d.ypsl*d.cfts/d.ykxs,2)) flzfje
  from #mzybtemp a (nolock),YB_GJYB_MZFYMXK b (nolock),YB_GJYB_DXMDYK_MZ c(nolock) ,#cfmxk d(nolock)      
  where a.tsjh=b.jssjh and b.feedetl_sn=convert(varchar(30),d.xh) and b.med_chrgitm_type=c.id and a.lqjybz=1 and isnull(tsjh,'')<>''and a.ghsfbz<>0       
  and b.jlzt=0 and (substring(b.memo,2,1)=1 or substring(b.memo,10,1)=1 or substring(b.memo,6,1)=1  or  b.comb_no<>'')--医保六期第二稿修改 2022-05-03修改      
  group by a.sjh,c.shybxmid --医保六期第二稿修改       
 --医保六期修改第七稿 结束       
 drop  table #cfmxk      
      
 select jssjh, sum(case when fpxmdm in ('00', '01') then xmje else 0 end) as zlf,       
  sum(case fpxmdm when '02' then xmje else 0 end) as zlf1,      
  sum(case fpxmdm when '03' then xmje else 0 end) as scf,      
  sum(case fpxmdm when '04' then xmje else 0 end) as jcf,      
  sum(case fpxmdm when '05' then xmje else 0 end) as hyf,      
  sum(case fpxmdm when '06' then xmje else 0 end) as spf,      
  sum(case fpxmdm when '07' then xmje else 0 end) as tsf,      
  sum(case fpxmdm when '08' then xmje else 0 end) as xyf,      
  sum(case fpxmdm when '09' then xmje else 0 end) as zyf,      
  sum(case fpxmdm when '10' then xmje else 0 end) as cyf,      
  sum(case fpxmdm when '11' then xmje else 0 end) as qtf,      
  sum(case fpxmdm when '01' then flzfje else 0 end) as flzfzlf,       
  sum(case fpxmdm when '02' then flzfje else 0 end) as flzfzlf1,      
  sum(case fpxmdm when '03' then flzfje else 0 end) as flzfscf,      
  sum(case fpxmdm when '04' then flzfje else 0 end) as flzfjcf,      
  sum(case fpxmdm when '05' then flzfje else 0 end) as flzfhyf,      
  sum(case fpxmdm when '06' then flzfje else 0 end) as flzfspf,      
  sum(case fpxmdm when '07' then flzfje else 0 end) as flzftsf,      
  sum(case fpxmdm when '08' then flzfje else 0 end) as flzfxyf,      
  sum(case fpxmdm when '09' then flzfje else 0 end) as flzfzyf,      
  sum(case fpxmdm when '10' then flzfje else 0 end) as flzfcyf,      
  sum(case fpxmdm when '11' then flzfje else 0 end) as flzfqtf      
  into #mzybxm1      
  from #mzybxm group by jssjh      
      
 update #mzybtemp set zlf=b.zlf,      
  zlf1=b.zlf1,      
  scf=b.scf,      
  jcf=b.jcf,      
  hyf=b.hyf,      
  spf=b.spf,      
  tsf=b.tsf,      
  xyf=b.xyf,      
  zyf=b.zyf,      
  cyf=b.cyf,      
  qtf=b.qtf,      
  flzfzlf=b.flzfzlf,      
  flzfzlf1=b.flzfzlf1,      
  flzfscf=b.flzfscf,      
  flzfjcf=b.flzfjcf,      
  flzfhyf=b.flzfhyf,      
  flzfspf=b.flzfspf,      
  flzftsf=b.flzftsf,      
  flzfxyf=b.flzfxyf,      
  flzfzyf=b.flzfzyf,      
  flzfcyf=b.flzfcyf,      
  flzfqtf=b.flzfqtf      
  from #mzybtemp a, #mzybxm1 b      
  where a.sjh=b.jssjh      
       
 select jssjh, sum(case when lx in ('03','05','08') then je else 0 end) as xjze,       
  sum(case when lx in ('01') then je else 0 end) as dnzhze,       
        sum(case when (lx in ('02','04','07') or (lx = '10' and mc = '自负段历年账户支付金额')) then je else 0 end) as lnzhze,  -----医保5期修改      
  sum(case when lx in ('09') then je else 0 end) as fjze,      
  sum(case when lx in ('40') then je else 0 end) as gjzhzfsdn,  -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 第二处}      
        sum(case when lx in ('41','42','43') then je else 0 end) as gjzhzfsln, -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 第二处}      
  sum(case when lx in ('06') then je else 0 end) as TCZF  -- { TODO -maoyong -c2022-11-24 : 地方附加基金补充保障功能}      
  into #mzybje      
  from VW_MZJEMXK a (nolock) where exists(select 1 from #mzybtemp b where a.jssjh=b.sjh)      
  group by jssjh      
      
        
 update #mzybtemp set xjze=b.xjze,        
  dnzhze=b.dnzhze-b.gjzhzfsdn,   -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 第二处}      
  lnzhze=b.lnzhze-b.gjzhzfsln,   -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 第二处}      
  grzfg=b.gjzhzfsdn+b.gjzhzfsln, -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 第二处}      
  fjze=b.fjze      
  ,tczf = b.TCZF  -- { TODO -maoyong -c2022-11-24 : 地方附加基金补充保障功能}      
  from #mzybtemp a, #mzybje b      
  where a.sjh=b.jssjh      
      
 update #mzybtemp set ZDNAME=convert(char(20),b.name)       
  from #mzybtemp a,YY_YBZDDMK b where a.zddm=b.id      

   select hzxm as '患者姓名',sfzh as '身份证',pzh as '凭证号',jzks as '就诊科室编码',ksmc as '科室名称',jzrq as '就诊日期',      
  jzcs as '就诊次数',      
  zzbz as GRXZ,zje as '交易费用总额',xjze as '现金总额',dnzhze as '当年帐户总额',lnzhze as '历年帐户总额',fjze as '附加总额', ybjsje as '医保结算费用总额',      
  zlf as FY00,zlf1 as FY01,scf as FY02,jcf as FY03,hyf as FY04,spf as FY05,tsf as FY06,xyf as FY07,zyf as FY08,      
  cyf as FY09,qtf as FY10,flzfje as FLGRZF,flzfzlf as FY20,flzfzlf1 as FY21,flzfscf as FY22,flzfjcf as FY23,      
  flzfhyf as FY24,flzfspf as FY25,flzftsf as FY26,flzfxyf as FY27,flzfzyf as FY28,flzfcyf as FY29,flzfqtf as FY30,      
  zfje as '自费金额',zddm as '诊断代码',ZDNAME '诊断名称',bjqk as '保健情况',DAA '上报年月',YYID '医院法人码',zxlsh as '中心流水号',grzfg as '个人账户共'      
  ,tczf as '统筹基金支付'   -- { TODO -maoyong -c2022-11-24 : 地方附加基金补充保障功能}      
  from #mzybtemp  order by jzrq   
```

