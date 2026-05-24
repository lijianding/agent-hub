# 住院相关表结构

## YY_SFDXMK (收费大项目库)

```sql
/* =================================================================
   表名：YY_SFDXMK (收费大项目库)
   ================================================================= */

CREATE TABLE YY_SFDXMK (
    id             ut_kmdm       NOT NULL,  -- 大项代码 (唯一)
    name           ut_mc16       NOT NULL,  -- 大项名称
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
   表名：YY_ZGBMK(收费项目信息库)
   ================================================================= */

CREATE TABLE YY_ZGBMK (
    id             ut_czyh   NOT NULL,  -- 职工编码 (唯一)
    name           ut_mc64   NOT NULL,  -- 职工姓名
    zglb	       ut_bz,	-- 职工类别(0：普通医生, 1：专家医生, 2：护士, 3：麻醉师, 4：其他) 
    ks_id			ut_ksdm,	-- 科室编码(YY_KSBMK.id)
	ks_mc			ut_mc32,	-- 科室名称(YY_KSBMK.name)
    yydm		   ut_dm2    NULL -- 院区代码(YY_JBCONFIG.id)
)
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

## ZY_BQDMK (病区代码库)

```sql
/* =================================================================
   表名：ZY_BQDMK (病区代码库)
   ================================================================= */

CREATE TABLE ZY_BQDMK (
    id             ut_ksdm       NOT NULL,  -- 病区编码
    name           ut_mc32       NOT NULL,  -- 病区名称
    yydm           ut_dm2        NOT NULL,  -- 医院代码 (yy_JBCONFIG.id)
    yymc           ut_mc32       NOT NULL,  -- 医院名称
    cws            int           NULL,      -- 床位数
    lb             ut_bz         NOT NULL,  -- (0:一般，1：急观，2：产房，3：ICU&CCU)
    jlzt           ut_bz         NOT NULL  -- 记录状态 (0：正常，1：停用)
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
    dqdm           ut_dqdm       NULL,      -- 地区代码
    CONSTRAINT PK_YY_JBCONFIG PRIMARY KEY (id)
);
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

## ZY_BRSYK (住院病人首页)
```sql
/* =================================================================
   表名：ZY_BRSYK (住院病人首页)
   ================================================================= */

CREATE TABLE ZY_BRSYK (
    syxh          ut_syxh       NOT NULL,  -- 首页序号（每次入院都不一致，入院记录的患者唯一标识）
    patid         ut_syxh       NOT NULL,  -- 病人标识
    blh           ut_blh        NOT NULL,  -- 住院号
    mzh           ut_blh        NULL,      -- 门诊号
    hzxm          ut_nmc64      NULL,      -- 姓名
    sfzh          ut_sfzh       NULL,      -- 身份证号
    sex           ut_sex        NULL,      -- 性别
    birth         ut_rq16       NULL,      -- 生日
    brzt          ut_bz         NOT NULL,  -- 病人状态 (0：入院登记 1：病区分床 2：病区出院 3：病人出院 4：取消结算 5：进入 ICU 6：进入产房 7：转科状态 8：数据转出 9：作废记录)
    ycqbz         ut_bz         NOT NULL,  -- 预出区标志 (0 正常，1 预出区)
    ksdm          ut_ksdm       NULL,      -- 科室代码（YY_KSBMK.id）
    bqdm          ut_ksdm       NULL,      -- 病区代码（ZY_BQDMK.id）
    ysdm          ut_czyh       NULL,      -- 医生代码（YY_ZGBMK.id）
    cwdm          ut_cwdm       NULL,      -- 床位
    hldm          ut_xmdm       NULL,      -- 护理代码
    ssdm          ut_xmdm       NULL,      -- 膳食代码
    czyh          ut_czyh       NULL,      -- 操作员（YY_ZGBMK.id）
    lrrq          ut_rq16       NULL,      -- 录入日期，格式字符型：yyyyMMddHH:mm:ss
    ryrq          ut_rq16       NULL,      -- 入院日期，格式字符型：yyyyMMddHH:mm:ss
    rqrq          ut_rq16       NULL,      -- 入区日期，格式字符型：yyyyMMddHH:mm:ss
    cyrq          ut_rq16       NULL,      -- 出院日期，格式字符型：yyyyMMddHH:mm:ss
    cqrq          ut_rq16       NULL,      -- 出区日期，格式字符型：yyyyMMddHH:mm:ss
    wzjb          ut_dm2        NULL,      -- 危重级别
    zddm          ut_zddm64     NULL,      -- 诊断代码
    ryfs          ut_dm2        NULL,      -- 入院方式
    cyfs          ut_dm2        NULL,      -- 出院方式
    gdxmrq        ut_rq8        NULL,      -- 固定项目执行日期
    jgbz          ut_bz         NOT NULL,  -- 急观标志 (0：住院 1：在观 2：出观)
    yebz          ut_bz         NOT NULL,  -- 婴儿标志
    ybdm          ut_ybdm       NOT NULL,  -- 医保代码
    brlx          ut_dm2        NULL,      -- 病人类型
    pzh           ut_pzh        NULL,      -- 凭证号
    cardno        ut_cardno     NULL,      -- 卡号
    cardtype      ut_dm2        NULL,      -- 卡类型
    sbkh          ut_cardno     NULL,      -- 社保卡号
    qtkh          ut_cardno     NULL,      -- 其它卡号
    dwbm          ut_ybdwdm     NULL,      -- 医保单位编码
    zhbz          ut_mc32       NULL,      -- 账户标志
    lxr           ut_mc64       NULL,      -- 联系人
    lxrgx         ut_dm2        NULL,      -- 联系人关系
    lxrdh         ut_mc16       NULL,      -- 联系人电话
    lxrdz         varchar(255)   NULL,      -- 联系人地址
    zycs          int           NULL DEFAULT 0,  -- 住院次数
    zhye          ut_money      NOT NULL,  -- 账户余额
    ybljje        ut_money      NOT NULL,  -- 医保累计金额
    tcljje        ut_money      NOT NULL,  -- 统筹累计金额
    memo          varchar(200)   NULL,      -- 备注
    gmxx          varchar(100)   NULL,      -- 病人过敏信息
    cyzddm        ut_zddm64     NULL,      -- 出院诊断代码
    cyzdmc        ut_zdmc       NULL,      -- 出院诊断名称
    qjcybz        ut_bz         NULL,      -- 病人请假出院标志
    yezcbz        ut_bz         NULL,      -- 婴儿转床标志 (0 一起转 1 不一起转)
    gbbz          ut_bz         NULL,      -- 干保标志
    mzzdys        ut_czyh       NULL,      -- 门诊诊断医生
    hlzdm         ut_dm4        NULL,      -- 护理组代码
    ylzdm         ut_ksdm       NULL,      -- 医疗组代码
    sfbrbz        ut_bz         NULL,      -- 随访病人标志
    hlyz          ut_mc64       NULL,      -- 护理医嘱
    tz            ut_mc16       NULL,      -- 体重
    rywzjb        ut_dm2        NULL,      -- 入院危重级别
    dbzzddm       ut_zddm64     NULL,      -- 单病种诊断代码
    tsbz          ut_bz         NULL,      -- 推算标志 (1 年龄为推算，0 实际年龄)
    islcljbz      ut_bz         NULL,      -- 临床路径标志（1：临床路径属性病人，非 1，走正常流程的病人）
    zcbz          ut_bz         NULL,      -- 转出标志
    ylxm          ut_dm2        NULL,      -- 入院登记时候选择的大病项目代码
    zrhsdm        ut_czyh       NULL,      -- 主任医生代码
    tclbz         ut_bz         NULL,      -- 统筹标志
    sfdh          varchar(32)   NULL,      -- 手机号
    gzbz          ut_bz         NULL,      -- 贵重标志
    jsr           ut_mc32       NULL,      -- 结算人
    sjysdm        ut_czyh       NULL,      -- 实际医生代码
    ecyhbz        ut_bz         NULL,      -- 二次医保标志
    ybjsbz        ut_bz         NULL,      -- 医保结算标志
    mzpatid       ut_xh12       NULL,      -- 门诊病人ID
    ylfffs        ut_dm2        NULL,      -- 医疗费费方式
    zyzd          ut_zddm64     NULL,      -- 主要诊断
    hzlb          ut_dm2        NULL,      -- 患者类别
    xyzfje        ut_money      NULL,      -- 限制支付金额
    trs           smallint      NULL      -- 天数
);
```

## ZY_BRJSK (住院病人结算主表)
```sql
/* =================================================================
   表名：ZY_BRJSK (住院病人结算主表)
   ================================================================= */

CREATE TABLE ZY_BRJSK (
    xh            ut_xh12       NOT NULL,  -- 序号
    syxh          ut_syxh       NOT NULL,  -- 首页序号（ZY_BRSYK.syxh 每次入院都不一致，入院记录的患者唯一标识）
    fph           bigint        NULL,      -- 发票号
    fpjxh         ut_xh12       NULL,      -- 发票卷序号
    hzxm          ut_nmc64      NOT NULL,  -- 患者姓名
    patid         ut_syxh       NOT NULL,  -- 病人标识
    blh           ut_blh        NOT NULL,  -- 病历号
    djrq          ut_rq16       NULL,      -- 登记日期，格式字符型：yyyyMMddHH:mm:ss
    djczyh        ut_czyh       NULL,      -- 登记操作员
    jsrq          ut_rq16       NULL,      -- 结算日期，格式字符型：yyyyMMddHH:mm:ss
    jsczyh        ut_czyh       NULL,      -- 结算操作员(YY_ZGBMK.id)
    zyts          numeric(9)    NOT NULL DEFAULT 0,  -- 住院天数
    ybdm          ut_ybdm       NOT NULL,  -- 医保代码（YY_YBFLK.ybdm）
    sfzh          ut_sfzh       NULL,      -- 身份证号
    dwbm          ut_ybdwdm     NULL,      -- 单位代码
    brlx          ut_dm2        NULL,      -- 病人类型
    pzh           ut_pzh        NULL,      -- 凭证号
    cardno        ut_cardno     NULL,      -- 主要卡号
    cardtype      ut_dm2        NULL,      -- 卡类别
    deje          ut_money      NOT NULL,  -- 医保定额
    zje           ut_money      NOT NULL,  -- 总金额
    zfyje         ut_money      NOT NULL,  -- 自费金额
    yhje          ut_money      NOT NULL,  -- 优惠金额
    zfje          ut_money      NOT NULL,  -- 自负金额
    srje          ut_money      NOT NULL,  -- 舍入金额
    qfbz          ut_bz         NOT NULL,  -- 欠费标志
    qfje          ut_money      NOT NULL,  -- 欠费金额
    jszt          ut_bz         NOT NULL,  -- 结算状态 (0：未结算，1：在院结算，2：出院结算)
    ybjszt        ut_bz         NOT NULL,  -- 医保结算状态 (0：未结算，1：结算 1，2：结算 2)
    jlzt          ut_bz         NOT NULL,  -- 记录状态 (0：正常，1：红冲，2：被红冲，3:作废)
    hcxh          ut_xh12       NULL,      -- 红冲序号
    zhbz          ut_mc32       NULL,      -- 账户标志
    zddm          ut_zddm64     NULL,      -- 诊断代码
    dnzhye        ut_money      NULL,      -- 当年账户余额
    lnzhye        ut_money      NULL,      -- 历年账户余额
    zxlsh         ut_lsh        NULL,      -- 中心流水号
    jslsh         ut_lsh        NULL,      -- 计算流水号
    memo          varchar(200)   NULL,      -- 备注
    flzfje        ut_money      NOT NULL,  -- 分类自负金额
    ksrq          ut_rq16       NULL,      -- 开始日期
    jzrq          ut_rq16       NULL,      -- 结束日期
    zyjslb        ut_bz         NULL,      -- 在院结算类别 (0 正常，1 单项目)
    isztjz        ut_bz         NULL,      -- 预交金是否中途结转 (0:否 1:是)
    tsyhje        ut_money      NULL,      -- 特殊优惠金额
    spzlx         ut_dm2        NULL,      -- 商品类型
    gbbz          ut_bz         NULL,      -- 干保标志
    gbje          ut_money      NULL,      -- 干保支付标志
    gbtsbz        ut_bz         NULL,      -- 干保特殊医疗费用标志
    gbfwwje       ut_money      NULL,      -- 干保范围外金额
    shbz          ut_bz         NULL,      -- 审核标志 (0 未审核或未复核，1 审核、复核均通过，2 未通过 (需要 2 审复核))
    kzbz          ut_bz         NULL,      -- 控制标志 (0 未控制 (不允许改变费用), 1 控制 (允许改变费用))
    ksdm          ut_ksdm       NULL,      -- 科室代码(YY_KSBMK.id)
    bqdm          ut_ksdm       NULL,      -- 病区代码(ZY_BQDMK.id)
    pzh2          ut_pzh        NULL,      -- 第二凭证号
    sfksdm        ut_ksdm       NULL,      -- 收费科室代码
    zph           ut_mc32       NULL,      -- 票号
    zpje          ut_money      NULL,      -- 票金额
    yszje         ut_money      NULL,      -- 原收金额
    sxjmje        ut_money      NULL      -- 现金减免金额
);
```
### ZY_BRJSK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_ZY_BRJSK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_syxh | CLUSTERED | 0 | 0 | syxh |  |  |  |
| idx_jsrq | NONCLUSTERED | 0 | 0 | jsrq |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.ZY_BRJSK
-- ADD CONSTRAINT PK_ZY_BRJSK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_syxh ON dbo.ZY_BRJSK (syxh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_jsrq ON dbo.ZY_BRJSK (jsrq);
```


## ZY_BRJSMXK (住院病人结算明细)
```sql
/* =================================================================
   表名：ZY_BRJSMXK (住院病人结算明细)
   ================================================================= */
CREATE TABLE ZY_BRJSMXK (
    jsxh          ut_xh12       NOT NULL,  -- 结算序号(ZY_BRJSK.xh)
    dxmdm         ut_kmdm       NOT NULL,  -- 大项代码(YY_SFDXMK.id)
    dxmmc         ut_mc16       NOT NULL,  -- 大项名称
    fpxmdm        ut_kmdm       NOT NULL,  -- 发票项目代码
    fpxmmc        ut_mc16       NOT NULL,  -- 发票项目名称
    xmje          ut_money      NOT NULL,  -- 项目金额
    zfje          ut_money      NOT NULL,  -- 自费金额
    yhje          ut_money      NOT NULL,  -- 优惠金额
    yeje          ut_money      NOT NULL,  -- 婴儿金额
    memo          ut_memo       NULL,      -- 备注
    flzfje        ut_money      NOT NULL,  -- 分类自负金额
    tsyhje        ut_money      NULL,      -- 特殊优惠金额
    gbzfje        ut_money      NULL,      -- 干保支付金额
    gbfwje        ut_money      NULL,      -- 干保范围金额
    gbfwwje       ut_money      NULL,      -- 干保范围外金额
    gbtsfwje      ut_money      NULL,      -- 干保特殊费用范围金额
    gbtsfwwje     ut_money      NULL,      -- 干保特殊费用范围外金额
    gbtszfje      ut_money      NULL,      -- 干保特殊费用支付金额
    yxmje         ut_money      NULL      -- 原项目金额，根据 ZY_BRFYMXK.yylsj 来算
);
```
### ZY_BRJSMXK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_ZY_BRJSMXK | CLUSTERED | 1 | 1 | jsxh, dxmdm |  |  | 主键 |

#### 索引 DDL

```sql
-- PK（聚集、唯一）
-- ALTER TABLE dbo.ZY_BRJSMXK
-- ADD CONSTRAINT PK_ZY_BRJSMXK PRIMARY KEY CLUSTERED (jsxh, dxmdm);
```


## ZY_BRFYMXK(住院病人费用明细)
```sql
/* =================================================================
   表名：ZY_BRFYMXK(住院病人费用明细)
   ================================================================= */
CREATE TABLE ZY_BRFYMXK (
    xh            ut_xh12         NOT NULL,  -- 序号
    syxh          ut_syxh         NOT NULL,  -- 首页序号（ZY_BRSYK.syxh）
    zxrq          ut_rq16         NOT NULL,  -- 执行时间，格式字符型：yyyyMMddHH:mm:ss
    czyh          ut_czyh         NOT NULL,  -- 操作员(YY_ZGBMK.id)
    yzxh          ut_xh12         NULL,      -- 医嘱序号
    qqxh          ut_xh12         NULL,      -- 请求序号
    qqrq          ut_rq16         NULL,      -- 请求日期，格式字符型：yyyyMMddHH:mm:ss
    bqdm          ut_ksdm         NULL,      -- 病区代码(ZY_BQDMK.id)
    ksdm          ut_ksdm         NULL,      -- 科室代码(YY_KSBMK.id)
    ysdm          ut_czyh         NULL,      -- 医生代码(YY_ZGBMK.id)
    idm           ut_xh9          NOT NULL,  -- 药品idm(YK_YPCDMLK.idm)
    ypdm          ut_xmdm         NULL,      -- 药品代码(idm=0,YY_SFXXMK.id;idm!=0,YK_YPCDMLK.ypdm)
    ypmc          ut_mc256        NULL,      -- 药品名称
    dxmdm         ut_kmdm         NULL,      -- 大项代码（YY_SFDXMK.id）
    zxks          ut_ksdm         NULL,      -- 执行科室(YY_KSBMK.id)
    ypgg          ut_mc256        NULL,      -- 药品规格
    ypdw          ut_unit         NULL,      -- 药品单位
    dwxs          ut_dwxs         NOT NULL,  -- 单位系数
    ykxs          ut_dwxs         NOT NULL,  -- 药库系数
    ypsl          ut_sl10         NOT NULL,  -- 药品数量
    ypdj          ut_money        NOT NULL,  -- 药品单价
    zfdj          ut_money        NOT NULL,  -- 自费单价
    yhdj          ut_money        NOT NULL,  -- 优惠单价
    zje           ut_money        NOT NULL,  -- 金额
    zfje          ut_money        NOT NULL,  -- 自费金额
    yhje          ut_money        NOT NULL,  -- 优惠金额
    fylb          ut_bz           NOT NULL,  -- 费用类别 (0:临时医嘱 1:长期医嘱 3:医技 4:固定 5:退药 6:非医嘱 7:手术 8:出院带药 9:婴儿 10:小处方 11:其它)
    yexh          ut_syxh         NULL,      -- 婴儿序号
    jsxh          ut_xh12         NULL,      -- 结算序号(ZY_BRJSK.xh [WHERE ZY_BRJSK.jlzt=0])
    jszt          ut_bz           NOT NULL,  -- 结算状态 (0 未结算，1 已结算)
    jlzt          ut_bz           NOT NULL,  -- 记录状态 (0 有效记录，1 作废记录，2 退费记录)
    scbz          VARCHAR(2)      NOT NULL,  -- 上传标志 (外地医保)
    memo          ut_memo         NULL,      -- 备注
    cwdm          ut_cwdm         NULL,      -- 床位代码
    flzfje        ut_money        NOT NULL,  -- 分类自负金额
    ybshbz        ut_bz           NULL,      -- 医保审核标志 (0 不用审核 1 审核通过 2 审核不能过)
    ybspbz        ut_bz           NULL,      -- 医保审批标志
    ybspbh        ut_mc32         NULL,      -- 医保审批编号
    qrks          ut_ksdm         NULL,      -- 确认科室
    xzks_id       ut_ksdm         NULL,      -- 行政科室编码
    zrysdm        ut_czyh         NULL,      -- 主任医生
    zzysdm        ut_czyh         NULL,      -- 主治医生
    prnxh         ut_xh12         NULL,      -- 打印序号
    zxmdm         ut_dm15         NULL,      -- 主项目代码
    lcxmdm        ut_xmdm         NULL,      -- 临床项目代码
    spsl          ut_sl10         NULL,      -- 审批数量
    spzfbl        DECIMAL(5,2)    NULL,      -- 审批自负比例
    spzfce        DECIMAL(18,2)   NULL,      -- 审批自负金额差额
    txbl          ut_zfbl         NULL,      -- 特需比例
    ybscbz        ut_bz           NULL,      -- 医保上传标志
    yylsj         ut_money        NULL,      -- 原药零售价/原始单价
    clbz          ut_bz           NULL,      -- 超量标志 (0:正常 1:超量)
    tdxmxh        ut_rq16         NULL,      -- 特定项目序号
    hzlybz        ut_bz           NULL,      -- 汇总领用标志 (0 未汇总 1 已汇总 2 已确认领用)
    ysks          ut_ksdm         NULL,      -- 医师科室
    czybq         ut_ksdm         NULL,      -- 操作病区
    gbfwje        ut_money        NULL,      -- 干保范围金额
    gbfwwje       ut_money        NULL,      -- 干保范围外金额
    gbtsbz        ut_bz           NULL,      -- 干保特殊标志
    gbtsbl        ut_zfbl         NULL,      -- 干保特殊自负比例
    lcxmmc        ut_mc64         NULL,      -- 临床项目名称
    qqmxxh        ut_xh12         NULL,      -- 请求明细序号
    dydm          varchar(32)     NULL,      -- 医保系统中药品与小项目的代码
    jzbz          ut_bz           NULL,      -- 记账标志
    tfxh          ut_xh12         NULL,      -- 退费序号
    zfyy          varchar(100)    NULL,      -- 作废原因
    yzlb          ut_bz           NULL,      -- 医嘱类别 (0 临时 1 长期)
    jfbz          ut_bz           NULL      -- 减负标志 (1 不减负 0 减负)
);
```
### ZY_BRFYMXK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_ZY_BRFYMXK | NONCLUSTERED | 1 | 1 | xh |  |  | 主键 |
| idx_syxh | CLUSTERED | 0 | 0 | syxh |  |  |  |
| idx_jsxh | NONCLUSTERED | 0 | 0 | jsxh |  |  |  |
| idx_lrrq | NONCLUSTERED | 0 | 0 | lrrq |  |  |  |
| idx_qqxh | NONCLUSTERED | 0 | 0 | qqxh |  |  |  |
| idx_zxrq | NONCLUSTERED | 0 | 0 | zxrq |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.ZY_BRFYMXK
-- ADD CONSTRAINT PK_ZY_BRFYMXK PRIMARY KEY NONCLUSTERED (xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_syxh ON dbo.ZY_BRFYMXK (syxh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_jsxh ON dbo.ZY_BRFYMXK (jsxh);
-- CREATE NONCLUSTERED INDEX idx_lrrq ON dbo.ZY_BRFYMXK (lrrq);
-- CREATE NONCLUSTERED INDEX idx_qqxh ON dbo.ZY_BRFYMXK (qqxh);
-- CREATE NONCLUSTERED INDEX idx_zxrq ON dbo.ZY_BRFYMXK (zxrq);
```


## ZY_BRFYMXK_QXJS (住院大病病人费用明细原始记录)
```sql
/* =================================================================
   表名：ZY_BRFYMXK_QXJS (住院大病病人费用明细原始记录)
   ================================================================= */

CREATE TABLE ZY_BRFYMXK_QXJS (
    xh            VARCHAR(9)      NOT NULL,  -- 序号
    syxh          INT             NOT NULL,  -- 首页序号（ZY_BRSYK.syxh）
    zxrq          VARCHAR(16)     NOT NULL,  -- 执行时间，格式字符型：yyyyMMddHH:mm:ss
    czyh          VARCHAR(6)      NOT NULL,  -- 操作员(YY_ZGBMK.id)
    yzxh          VARCHAR(9)      NULL,      -- 医嘱序号
    qqxh          VARCHAR(9)      NULL,      -- 请求序号
    qqrq          VARCHAR(16)     NULL,      -- 请求日期，格式字符型：yyyyMMddHH:mm:ss
    bqdm          VARCHAR(4)      NULL,      -- 病区代码(ZY_BQDMK.id)
    ksdm          VARCHAR(4)      NULL,      -- 科室代码(YY_KSBMK.id)
    ysdm          VARCHAR(6)      NULL,      -- 医生代码(YY_ZGBMK.id)
    idm           VARCHAR(5)      NOT NULL,  -- 药品idm(YK_YPCDMLK.idm)
    ypdm          VARCHAR(12)     NULL,      -- 药品代码(idm=0,YY_SFXXMK.id;idm!=0,YK_YPCDMLK.ypdm)
    ypmc          NVARCHAR(64)    NULL,      -- 药品名称
    dxmdm         VARCHAR(6)      NULL,      -- 大项代码（YY_SFDXMK.id）
    zxks          VARCHAR(4)      NULL,      -- 执行科室(YY_KSBMK.id)
    ypgg          NVARCHAR(32)    NULL,      -- 药品规格
    ypdw          VARCHAR(8)      NULL,      -- 药品单位
    dwxs          DECIMAL(9,2)    NOT NULL,  -- 单位系数
    ykxs          DECIMAL(9,2)    NOT NULL,  -- 药库系数
    ypsl          DECIMAL(10,2)   NOT NULL,  -- 药品数量
    ypdj          DECIMAL(18,2)   NOT NULL,  -- 药品单价
    zfdj          DECIMAL(18,2)   NOT NULL,  -- 自费单价
    yhdj          DECIMAL(18,2)   NOT NULL,  -- 优惠单价
    zje           DECIMAL(18,2)   NOT NULL,  -- 金额
    zfje          DECIMAL(18,2)   NOT NULL,  -- 自费金额
    yhje          DECIMAL(18,2)   NOT NULL,  -- 优惠金额
    fylb          VARCHAR(2)      NOT NULL,  -- 费用类别 (0:临时医嘱 1:长期医嘱 3:医技 4:固定 5:退药 6:非医嘱 7:手术 8:出院带药 9:婴儿 10:小处方 11:其它)
    yexh          INT             NULL,      -- 婴儿序号
    jsxh          VARCHAR(9)      NULL,      -- 结算序号(ZY_BRJSK.xh [WHERE ZY_BRJSK.jlzt IN (1, 2)]）
    jszt          VARCHAR(2)      NOT NULL,  -- 结算状态 (0 未结算，1 已结算)
    jlzt          VARCHAR(2)      NOT NULL,  -- 记录状态 (0 有效记录，1 作废记录，2 退费记录)
    scbz          VARCHAR(2)      NOT NULL,  -- 上传标志 (外地医保)
    memo          NVARCHAR(24)    NULL,      -- 备注
    cwdm          VARCHAR(8)      NULL,      -- 床位代码
    flzfje        DECIMAL(18,2)   NOT NULL,  -- 分类自负金额
    ybshbz        VARCHAR(2)      NULL,      -- 医保审核标志 (0 不用审核 1 审核通过 2 审核不能过)
    ybspbz        VARCHAR(2)      NULL,      -- 医保审批标志
    ybspbh        NVARCHAR(32)    NULL,      -- 医保审批编号
    qrks          VARCHAR(4)      NULL,      -- 确认科室
    zrysdm        VARCHAR(6)      NULL,      -- 主任医生
    zzysdm        VARCHAR(6)      NULL,      -- 主治医生
    prnxh         VARCHAR(9)      NULL,      -- 打印序号
    zxmdm         VARCHAR(15)     NULL,      -- 主项目代码
    lcxmdm        VARCHAR(12)     NULL,      -- 临床项目代码
    spsl          DECIMAL(10,2)   NULL,      -- 审批数量
    spzfbl        DECIMAL(5,2)    NULL,      -- 审批自负比例
    spzfce        DECIMAL(18,2)   NULL,      -- 审批自负金额差额
    txbl          DECIMAL(5,2)    NULL,      -- 特需比例
    ybscbz        VARCHAR(2)      NULL,      -- 医保上传标志
    yylsj         DECIMAL(18,2)   NULL,      -- 原药零售价
    clbz          VARCHAR(2)      NULL,      -- 超量标志 (0:正常 1:超量)
    tdxmxh        VARCHAR(16)     NULL,      -- 特定项目序号
    hzlybz        VARCHAR(2)      NULL,      -- 汇总领用标志 (0 未汇总 1 已汇总 2 已确认领用)
    ysks          VARCHAR(4)      NULL,      -- 医师科室
    czybq         VARCHAR(4)      NULL,      -- 操作病区
    gbfwje        DECIMAL(18,2)   NULL,      -- 干保范围金额
    gbfwwje       DECIMAL(18,2)   NULL,      -- 干保范围外金额
    gbtsbz        VARCHAR(2)      NULL,      -- 干保特殊标志
    gbtsbl        DECIMAL(5,2)    NULL,      -- 干保特殊自负比例
    lcxmmc        NVARCHAR(64)    NULL,      -- 临床项目名称
    qqmxxh        VARCHAR(9)      NULL,      -- 请求明细序号
    dydm          VARCHAR(32)     NULL,      -- 医保系统中药品与小项目的代码
    jzbz          VARCHAR(2)      NULL,      -- 记账标志
    tfxh          VARCHAR(9)      NULL,      -- 退费序号
    zfyy          VARCHAR(100)    NULL,      -- 作废原因
    yzlb          VARCHAR(2)      NULL,      -- 医嘱类别 (0 临时 1 长期)
    jfbz          VARCHAR(2)      NULL       -- 减负标志
);
```
### ZY_BRFYMXK_QXJS 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_ZY_BRFYMXK_QXJS | NONCLUSTERED | 1 | 1 | jsxh, xh |  |  | 主键 |
| idx_syxh | CLUSTERED | 0 | 0 | syxh |  |  |  |
| idx_zxrq | NONCLUSTERED | 0 | 0 | zxrq |  |  |  |

#### 索引 DDL

```sql
-- PK（非聚集、唯一）
-- ALTER TABLE dbo.ZY_BRFYMXK_QXJS
-- ADD CONSTRAINT PK_ZY_BRFYMXK_QXJS PRIMARY KEY NONCLUSTERED (jsxh, xh);

-- 聚集索引
-- CREATE CLUSTERED INDEX idx_syxh ON dbo.ZY_BRFYMXK_QXJS (syxh);

-- 二级索引
-- CREATE NONCLUSTERED INDEX idx_zxrq ON dbo.ZY_BRFYMXK_QXJS (zxrq);
```


## ZY_BRZDQK (住院病人诊断情况)
```sql
/* =================================================================
   表名：ZY_BRZDQK (住院病人诊断情况)
   ================================================================= */
CREATE TABLE ZY_BRZDQK (
    syxh          ut_syxh         NOT NULL,  -- 首页序号
    zdlb          ut_bz           NOT NULL,  -- 诊断类别 (0：门诊诊断，1：入院诊断，2：出院诊断，3:中医入院诊断，4:中医出院诊断)
    zdlx          ut_bz           NOT NULL,  -- 诊断类型 (0：主要诊断，1：第一辅诊，2：第二辅诊。。。)
    zddm          ut_zddm64       NOT NULL,  -- 诊断代码
    zdmc          ut_zdmc         NOT NULL,  -- 诊断名称
    zdrq          ut_rq16         NULL,      -- 诊断日期
    zdysdm        ut_czyh         NULL,      -- 诊断医生代码
    memo          varchar(200)    NULL,      -- 备注
    zyzxdm        ut_zddm64       NULL,      -- 中医证型代码
    zyzxmc        ut_mc32         NULL,      -- 中医证型名称
    yexh          ut_syxh         NULL,      -- 婴儿序号
    bsdm          VARCHAR(20)     NULL      -- 诊断维护是否保存病理生理状态    
);
```
### ZY_BRZDQK 索引

#### 索引清单

| index_name | index_type | is_primary_key | is_unique | key_columns | include_columns | filter_definition | notes |
|---|---|---:|---:|---|---|---|---|
| PK_ZY_BRZDQK | CLUSTERED | 1 | 1 | syxh, zdlb, zdlx, yexh |  |  | 主键 |

#### 索引 DDL

```sql
-- PK（聚集、唯一）
-- ALTER TABLE dbo.ZY_BRZDQK
-- ADD CONSTRAINT PK_ZY_BRZDQK PRIMARY KEY CLUSTERED (syxh, zdlb, zdlx, yexh);
```

## ZY_YPYFK （住院药品用法库）

```sql
/* =================================================================
   表名：ZY_YPYFK (住院药品用法库)
   ================================================================= */
CREATE TABLE ZY_YPYFK (
    id		ut_dm2 NOT NULL, --用法编码
    name	ut_mc64 NOT NULL --用法名称
)
```

## ZY_YZPCK (住院频次库)

```sql
/* =================================================================
   表名：ZY_YZPCK (住院频次库)
   ================================================================= */
CREATE TABLE ZY_YZPCK (
    id		ut_dm2 NOT NULL, --频次编码
    name	ut_mc32 NOT NULL --频次名称
)
```

## BQ_LSYZK (病区临时医嘱库)

```sql
/* =================================================================
   表名：BQ_LSYZK (住院临时医嘱库)
   ================================================================= */

CREATE TABLE BQ_LSYZK (
    xh              ut_xh12         IDENTITY(1,1) NOT NULL,  -- 序号
    syxh            ut_syxh         NOT NULL,  -- 首页序号(ZY_BRSYK.syxh)
    fzxh            ut_xh12         NOT NULL,  -- 分组序号
    bqdm            ut_ksdm         NOT NULL,  -- 病区代码(ZY_BQDMK.id)
    ksdm            ut_ksdm         NOT NULL,  -- 科室代码(YY_KSBMK.id)
    ysdm            ut_czyh         NOT NULL,  -- 医生代码(YY_ZGBMK.id)
    lrrq            ut_rq16         NOT NULL,  -- 录入日期,格式字符型：yyyyMMddHH:mm:ss
    lrczyh          ut_czyh         NOT NULL,  -- 录入操作员(YY_KSBMK.id)
    shrq            ut_rq16         NULL,  -- 审核日期,格式字符型：yyyyMMddHH:mm:ss
    shczyh          ut_czyh         NULL,  -- 审核操作员(YY_KSBMK.id)
    zxrq            ut_rq16         NULL,  -- 执行日期,格式字符型：yyyyMMddHH:mm:ss
    zxczyh          ut_czyh         NULL,  -- 执行操作员(YY_KSBMK.id)
    dcczyh          ut_czyh         NULL,  -- 取消操作员(YY_KSBMK.id)
    ksrq            ut_rq16         NULL,  -- 开始日期,格式字符型：yyyyMMddHH:mm:ss
    pcdm            ut_dm2          NOT NULL,  -- 频次 (ZY_YZPCK.id)
    idm             ut_xh9          NOT NULL,  -- 药品idm (YK_YPCDMLK.idm)
    gg_idm          ut_xh9          NOT NULL,  -- 规格idm
    lc_idm          ut_xh9          NOT NULL,  -- 临床idm
    ypdm            ut_xmdm         NOT NULL,  -- 药品代码 (idm=0,YY_SFXXMK.id;idm!=0,YK_YPCDMLK.ypdm)
    ypmc            ut_mc64         NULL,  -- 药品名称
    ypjl            ut_sl14_3       NULL,  -- 剂量
    jldw            ut_unit         NULL,  -- 剂量单位
    ypsl            ut_sl10         NOT NULL,  -- 药品数量
    ypgg            ut_mc32         NULL,  -- 药品规格
    zxdw            ut_unit         NULL,  -- 最小单位
    ztnr            VARCHAR(100)    NULL,  -- 嘱托
    yznr            ut_mc64         NULL,  -- 医嘱内容
    ypyf            ut_dm2          NULL,  -- 药品用法(ZY_YPYFK.id)
    zxksdm          ut_ksdm         NULL,  -- 执行科室(YY_KSBMK.id)
    yzlb            ut_bz           NOT NULL,  -- 医嘱类别(0:药品, 1:治疗, 2:手术, 3:膳食, 4:输血, 5:护理, 6:检查, 7:检验, 8:输液, 9:停止医嘱, 10:转科, 11:出院, 12:出院带药, 13:转床 14:小处方 15:草药 23:死亡医嘱)
    cgyzbz          ut_bz           NOT NULL,  -- 常规医嘱 (0:普通,1:常规医嘱)
    yjqrbz          ut_bz           NOT NULL,  -- 医技确认标志 (0:普通,1:医技确认)
    tzxh            ut_xh12         NULL,  -- 停止序号
    tzrq            ut_rq16         NULL,  -- 停止日期,格式字符型：yyyyMMddHH:mm:ss
    yzzt            ut_bz           NOT NULL,  -- 医嘱状态(-1:实习医生 -2:术中医嘱  -3:出院带药, 0:待审, 1:审核, 2:执行, 3:取消(DC), 4:停止)
    zbybz           ut_bz           NOT NULL,  -- 自备药标志 (0:普通,1:自备,2:PRN)
    dcysdm          ut_czyh         NULL,  -- 取消医生代码(YY_ZGBMK.id)
    djfl            ut_dm4          NOT NULL,  -- 医嘱单据分类代码(BQ_YZDJFLK.id)
    zxczyh_hs       ut_rq16         NULL,  -- 执行操作员 (给病人执行医嘱的护士，由护士自己填)
    zxrq_hs         ut_rq16         NULL,  -- 执行时间 (护士给病人执行医嘱的时间，由护士自己填)
    ybshbz          ut_bz           NULL,  -- 医保审核标志 (0:不用审核,1:审核通过,2:审核不能过)
    ybspbh          ut_mc32         NULL,  -- 医保审批编号
    memo            ut_memo         NULL,  -- 备注
    sqdxh           ut_xh12         NULL  -- 医技申请单序号
)
```

## BQ_CQYZK (病区长期医嘱库)

```sql
/* =================================================================
   表名：BQ_CQYZK (住院长期医嘱库)
   ================================================================= */

CREATE TABLE BQ_CQYZK (
    xh              ut_xh12         IDENTITY(1,1) NOT NULL,  -- 序号
    syxh            ut_syxh         NOT NULL,  -- 首页序号(ZY_BRSYK.syxh)
    hzxm            ut_name         NULL,  -- 患者姓名
    fzxh            ut_xh12         NOT NULL,  -- 分组序号
    bqdm            ut_ksdm         NOT NULL,  -- 病区代码(ZY_BQDMK.id)
    ksdm            ut_ksdm         NOT NULL,  -- 科室代码(YY_KSBMK.id)
    ysdm            ut_czyh         NOT NULL,  -- 医生代码(YY_ZGBMK.id)
    tzysdm          ut_czyh         NULL,  -- 停止医生代码(YY_ZGBMK.id)
    lrrq            ut_rq16         NOT NULL,  -- 录入日期,格式字符型：yyyyMMddHH:mm:ss
    lrczyh          ut_czyh         NOT NULL,  -- 录入操作员
    shrq            ut_rq16         NULL,  -- 审核日期,格式字符型：yyyyMMddHH:mm:ss
    shczyh          ut_czyh         NULL,  -- 审核操作员(YY_ZGBMK.id)
    tzczyh          ut_czyh         NULL,  -- 停止操作员(YY_ZGBMK.id)
    dcczyh          ut_czyh         NULL,  -- 取消操作员(YY_ZGBMK.id)
    ksrq            ut_rq16         NOT NULL,  -- 开始日期,格式字符型：yyyyMMddHH:mm:ss
    zxrq            ut_rq8          NULL,  -- 当前执行日期,格式字符型：yyyyMMdd
    dqzxsj          ut_rq16         NULL,  -- 当前执行时间,格式字符型：yyyyMMddHH:mm:ss
    yzxrq           ut_rq8          NULL,  -- 预执行日期,格式字符型：yyyyMMddHH:mm:ss
    tzrq            ut_rq16         NULL,  -- 停止日期,格式字符型：yyyyMMddHH:mm:ss
    pcdm            ut_dm2          NOT NULL,  -- 频次 (ZY_YZPCK.id)
    zxcs            int             NOT NULL DEFAULT 1,  -- 执行次数
    zxzq            int             NOT NULL DEFAULT 1,  -- 执行周期
    zxzqdw          ut_bz           NOT NULL,  -- 执行周期时间单位 (-1:不规则周期，0：天，1：小时，2：分钟)
    zdm             char(7)         NOT NULL,  -- 周代码
    zxsj            ut_mc64         NULL,  -- 执行时间,格式字符型：yyyyMMddHH:mm:ss
    idm             ut_xh9          NOT NULL,  -- 药品idm (YK_YPCDMLK.idm)
    gg_idm          ut_xh9          NOT NULL,  -- 规格idm
    lc_idm          ut_xh9          NOT NULL,  -- 临床idm
    ypdm            ut_xmdm         NOT NULL,  -- 药品 (项目) 代码 (idm=0,YY_SFXXMK.id;idm!=0,YK_YPCDMLK.ypdm)
    ypmc            ut_mc64         NULL,  -- 药品名称
    ypjl            ut_sl14_3       NULL,  -- 剂量
    jldw            ut_unit         NULL,  -- 剂量单位
    ypsl            ut_sl10         NOT NULL,  -- 药品数量
    ypgg            ut_mc32         NULL,  -- 药品规格
    zxdw            ut_unit         NULL,  -- 最小单位
    ztnr            VARCHAR(100)    NULL,  -- 嘱托
    yznr            ut_mc64         NULL,  -- 医嘱内容
    ypyf            ut_dm2          NULL,  -- 药品用法(ZY_YPYFK.id)
    zxksdm          ut_ksdm         NULL,  -- 执行科室(YY_KSBMK.id)
    yzlb            ut_bz           NOT NULL,  -- 医嘱类别(0:药品, 1:治疗, 3:膳食, 4:输血, 5:护理, 6:检查, 7:检验, 8:输液, 14:术后医嘱, 15:产后医嘱)
    yzzt            ut_bz           NOT NULL,  -- 医嘱状态(-1:实习医生,-2:术中医嘱,-3:出院带药, 0:待审, 1:审核, 2:执行, 3:取消(DC), 4:停止)
    cgyzbz          ut_bz           NOT NULL,  -- 常规医嘱 (0:普通，1:常规医嘱)
    yjqrbz          ut_bz           NOT NULL,  -- 医技确认标志 (0:普通，1:医技确认)
    zbybz           ut_bz           NOT NULL,  -- 自备药标志 (0:普通,1:自备药,2:PRN)
    djfl            ut_dm4          NOT NULL,  -- 医嘱单据分类代码(BQ_YZDJFLK.id)
    ybshbz          ut_bz           NULL,  -- 医保审核标志 (0:不用审核,1:审核通过,2:审核不能过)
    ybspbh          ut_mc32         NULL,  -- 医保审批编号
    memo            ut_memo         NULL  -- 备注
);
```

## ZYB_BRYJK (住院病人预交金库)

```sql
/* =================================================================
   表名：ZYB_BRYJK (住院病人预交金库)
   ================================================================= */

CREATE TABLE ZYB_BRYJK (
    xh              ut_xh12         NOT NULL,  -- 序号
    fph             int             NOT NULL,  -- 收据号 (发票号)
    syxh            ut_syxh         NOT NULL,  -- 首页序号(ZY_BRYSK.syxh)
    czyh            ut_czyh         NOT NULL,  -- 操作员号(YY_ZGBMK.id)
    czym            ut_mc64         NOT NULL,  -- 操作员名
    lrrq            ut_rq16         NOT NULL,  -- 录入日期,格式字符型：yyyyMMddHH:mm:ss
    jje             ut_money        NOT NULL,  -- 借金额
    dje             ut_money        NOT NULL,  -- 贷金额
    yje             ut_money        NOT NULL,  -- 余额
    zffs            varchar(10)     NULL,      -- 支付方式
    zph             ut_mc32         NULL,      -- 支票号
    czlb            ut_bz           NOT NULL,  -- 操作类别 (0：预交金收 1：预交金红冲 2：结算收退款 3：在院结算结转 4：取消结算结转 5：取消结算红冲 6：取消结算收退 8：结算收入 9：取消结算收入)
    jsxh            ut_xh12         NULL,      -- 结算序号
    hcxh            ut_xh12         NULL,      -- 红冲序号
    jlzt            ut_bz           NOT NULL,  -- 记录状态 (0 正常，1 被红冲，2:作废)
    jszt            ut_bz           NOT NULL,  -- 结算状态 (0 正常状态，1 已结算)
    jsrq            ut_rq16         NULL,      -- 结算日期,格式字符型：yyyyMMddHH:mm:ss
    memo            ut_memo         NULL,      -- 备注
    zpdw            ut_mc64         NULL,      -- 支票单位
    yjsxh           ut_xh12         NULL,      -- 原结算序号
    yjjclb          int             NOT NULL  -- 押金缴存类别 (0:追缴 1:住院处入院时缴纳)
)
```



# 关联路径

1. ZY_BRJSK.xh ->  ZY_BRJSMXK.jsxh (一对多，一个收据对应多个结算明细)
2. ZY_BRJSK.xh[jlzt=0] -> ZY_BRFYMXK.jsxh (一对多，一个收据对应多个费用明细)
3. ZY_BRJSK.xh[jlzt in (1,2)] -> ZY_BRFYMXK_QXJS.jsxh (一对多，一个收据对应多个费用明细)
4. ZY_BRSYK.syxh -> ZY_BRZDQK.syxh (一对多，一条住院记录对应多个诊断信息)
5. ZY_BRSYK.syxh -> BQ_LSYZK.syxh (一条住院记录对应多条临时医嘱)
6. ZY_BRSYK.syxh -> BQ_CQYZK.syxh (一条住院记录对应多条长期医嘱)

# 业务逻辑

* 如果报表是是查询的时间跨度大的，部分业务表都使用视图:
  * ZY_BRFYMXK->VW_BRFYMXK
  * ZY_BRFYMXK_QXJS -> VW_BRFYMXK_QXJS
  * BQ_LSYZK -> VW_LSYZK
  * BQ_CQYZK -> VW_CQYZK
* 当使用ZY_BRJSK的时候必加条件，ybjszt=2,jlzt in(0,1,2)
* 金额细粒度优先级:ZY_BRFYMXK.zje->ZY_BRJSMXK.xmje->ZY_BRJSK.zje

# 存储过程示例

## 住院药占比

```sql
create proc [dbo].[usp_report_zyzt_zyysyzb_5X]        
	@ksrq ut_rq8,          
	@jsrq ut_rq8,
	@ksdm ut_ksdm='-1',
	@ysdm ut_czyh='-1',
	@bz ut_bz   ='0',  ---0 总表 1 下转 
	@yydm ut_dm2='-1', --医院代码
	@tjfl ut_bz = '0',--0 发生  1 结算
	@scfl ut_bz = '0'--0 开单科室  1 医生所属科室

as   
/***********
[作    者]AI
[功能说明]
	住院药占比
[口径说明]
	1.按收费日期统计
********/       
set nocount on
 
declare @sql varchar(100), @sql2 varchar(2000) , @sql3 varchar(2000)  
		, @sql4 varchar(50)  , @sql_js varchar(200) 
DECLARE @configz001 VARCHAR(32),@sql_zje varchar(50)
SELECT @configz001=config FROM YY_CONFIG WHERE id='Z001'

select idm,basicdrug_flag,jbywml_shi,sjbywml into #YK_YPCDMLK from YK_YPCDMLK(nolock)

if @configz001 ='否'
begin
	set @sql_zje = ' ,(a.zje-a.yhje ) zje  '
end
else 
begin
	set @sql_zje = ' ,(a.zje ) zje  '
end


if @scfl='0'--0 开单科室  
begin 
	set  @sql = ' select a.ksdm,a.ysdm,a.idm,a.dxmdm ' +@sql_zje
	set  @sql4= ' a.ksdm,a.ysdm,a.idm,a.dxmdm '
end
else if @scfl='1'-- 1 医生所属科室
begin
	set  @sql ='select zg.ks_id as ksdm,a.ysdm,a.idm,a.dxmdm '+@sql_zje
	set  @sql4 ='  zg.ks_id ,a.ysdm,a.idm,a.dxmdm '
end

if @tjfl='0'--0 发生  
begin 
	set @sql_js = ' '
	set  @sql2 = @sql+ ' into #VW_BRFYMXK  from VW_BRFYMXK a(nolock)  
					left join YY_ZGBMK zg(nolock) on a.ysdm = zg.id 
					where a.lrrq between '''+@ksrq+'''  and '''+@jsrq + '24'' '	
end
else if @tjfl='1'-- 1 结算
begin 
	set @sql_js = ' select xh,jlzt into #ZY_BRJSK from ZY_BRJSK(nolock) where jsrq  between '''+@ksrq+'''  and '''+@jsrq + '24'' '
				 +' and ybjszt=2  '
	set  @sql2 =@sql+ ' into #VW_BRFYMXK  from VW_BRFYMXK a(nolock)  
				 inner join #ZY_BRJSK js  on a.jsxh= js.xh 
				 left join YY_ZGBMK zg(nolock) on a.ysdm = zg.id 
				 where  js.jlzt=0 '
				+' insert into #VW_BRFYMXK  '
				+@sql+' from ZY_BRFYMXK_QXJS a(nolock)  
				 inner join #ZY_BRJSK js  on a.jsxh= js.xh 
				 left join YY_ZGBMK zg(nolock) on a.ysdm = zg.id 
				 where  js.jlzt in(1,2) '

end
 
set @sql3 = ' select a.ksdm,a.ysdm,
    sum(convert(numeric(14,2),CASE WHEN c.yptjbz IN(1,2,3) THEN a.zje ELSE 0 END)) zyf,
	sum(convert(numeric(14,2),CASE WHEN c.yptjbz IN(1,2) THEN a.zje ELSE 0 END)) xcyf,
	sum(convert(numeric(14,2),CASE WHEN c.yptjbz IN(3) THEN a.zje ELSE 0 END)) cyf,
	sum(convert(numeric(14,2),case when (b.jbywml_shi=1 or b.sjbywml=1 or b.basicdrug_flag=1)  
		then a.zje else 0 end )) jyf,
	sum(convert(numeric(14,2),a.zje)) zje
  into #zyyzb
from #VW_BRFYMXK a(nolock) 
	LEFT join #YK_YPCDMLK  b ON a.idm=b.idm 
	LEFT JOIN dbo.YY_SFDXMK c(NOLOCK) ON a.dxmdm=c.id
	LEFT JOIN dbo.YY_KSBMK d(NOLOCK) ON a.ksdm=d.id
where  1=1 '
if @ksdm <>'-1'
begin 
	set @sql3 = @sql3+' and a.ksdm = '+ @ksdm
end 
if @yydm <>'-1'
begin 
	set @sql3 = @sql3+' and d.yydm = '+ @yydm
end 
if @ysdm <>'-1'
begin 
	set @sql3 = @sql3+' and a.ysdm = '+ @ysdm
end 
 
set @sql3 = @sql3 + ' group by a.ksdm,a.ysdm  '

declare @sql_sc varchar(2000),@sql_select varchar(200),@sql_group varchar(200)

if @bz=0 
begin 
	set @sql_select  = ' SELECT a.ksdm 科室代码 ,b.name 科室名称  '
	set @sql_group = ' group by b.name,a.ksdm  order by ksdm '

end
 
if @bz='1'
begin 
	set @sql_select  = ' SELECT a.ksdm 科室代码 ,b.name 科室名称 ,a.ysdm 医生代码 ,c.name 医生姓名 '
	set @sql_group = ' LEFT JOIN YY_ZGBMK c(nolock) ON a.ysdm=c.id
						group by b.name,c.name,a.ksdm,a.ysdm
						order by a.ksdm,a.ysdm ' 
end

set @sql_sc = @sql_select+' ,isnull(sum(convert(numeric(14,2),jyf)),0) 住院基药
		,sum(convert(numeric(14,2),zyf)) 住院总药费
		,isnull(sum(convert(numeric(14,2),xcyf)),0) 住院西成药
		,isnull(sum(convert(numeric(14,2),cyf)),0) 住院草药
		,isnull(sum(convert(numeric(14,2),zje)),0) 住院总金额
		,CONVERT(NUMERIC(14,4),case when sum(zyf)=0 then 0 else ISNULL(sum(jyf),0)/sum(zyf) end)  住院基药占比
		,CONVERT(NUMERIC(14,4),case when sum(zje)=0 then 0 else ISNULL(sum(zyf),0)/sum(zje) end)  住院药占比
		,CONVERT(NUMERIC(14,4),case when sum(zje)=0 then 0 else ISNULL(sum(xcyf),0)/sum(zje) end) 住院西成药占比
		,CONVERT(NUMERIC(14,4),case when sum(zje)=0 then 0 else ISNULL(sum(cyf),0)/sum(zje) end)  住院草药占比
	from #zyyzb a LEFT JOIN YY_KSBMK b(nolock) ON a.ksdm=b.id '
	+@sql_group
	+'TRUNCATE TABLE #VW_BRFYMXK
	  TRUNCATE TABLE #zyyzb
       DROP TABLE #VW_BRFYMXK
	   DROP TABLE #zyyzb '


exec(@sql_js+@sql2+@sql3+@sql_sc)

```

## 住院药品消耗排名

```sql
CREATE proc usp_report_zyzt_zyxmpm_5X
	@ksrq ut_rq8,
	@jsrq ut_rq8,
	@ksdm ut_ksdm='-1', --出院科室
	@yydm ut_dm2='-1',  --医院代码
	@tjlb ut_bz=0,  --统计类别 0西成药 1草药 2药品 3材料
	@top INT=10,    --前N位
	@px ut_bz=0,    --排名方式 0金额 1数量
	@dyfs ut_bz=0   --调用方式
AS
/***********
[作    者]AI
[功能说明]
	住院项目排名（科室为全部时取每个科室的前N位）
[口径说明]
	1.按费用发生日期统计
**********/
SET NOCOUNT ON

CREATE TABLE #pm(
	序号 INT,
	科室代码 varchar(16),
	科室名称 ut_mc256,
	--医生代码 ut_czyh,
	--医生名称 ut_mc32,
	项目代码 varchar(16),
	项目名称 ut_mc256,
	项目单价 ut_money,
	项目规格 ut_mc64,
	数量 NUMERIC(12,2),
	单位 ut_mc16,
	金额 NUMERIC(12,2)
)

IF @tjlb=3 --材料
BEGIN
	SELECT a.ksdm,d.name ksmc,--a.ysdm,e.name ysmc,
		b.id ypdm,b.name ypmc,b.xmdj ypdj,b.xmgg ypgg,sum(convert(NUMERIC(12,2),a.ypsl/a.ykxs)) ypsl,
		b.xmdw ypdw,sum(a.zje) zje         
	into #clpm                               
	from VW_BRFYMXK a (nolock) INNER JOIN YY_SFXXMK b (nolock) ON a.ypdm=b.id
		LEFT JOIN dbo.YY_SFDXMK c(NOLOCK) ON a.dxmdm=c.id   
		LEFT JOIN dbo.YY_KSBMK d(NOLOCK) ON a.ksdm=d.id
		LEFT JOIN dbo.YY_ZGBMK e(NOLOCK) ON a.ysdm=e.id
	where a.lrrq between @ksrq and @jsrq+'24'  
		AND (a.ksdm=@ksdm or @ksdm='-1')   
		AND (d.yydm=@yydm or @yydm='-1')  
		AND c.yptjbz=7--材料           
	group by b.id,b.name,b.xmdj,b.xmdw,a.ksdm,b.xmgg,d.name

	SELECT DISTINCT ksdm
	INTO #ksdm
	FROM #clpm
	ORDER BY ksdm

	DECLARE @ksdm1 ut_ksdm
	SELECT @ksdm1=MIN(ksdm) 
	FROM #ksdm

	WHILE ISNULL(@ksdm1,'')<>''
	BEGIN
		EXEC('
		insert into #pm
		SELECT top '+@top+' row_number()over(order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc) ''序号'',
			ksdm ''科室代码'',ksmc ''科室名称'',ypdm ''项目代码'',ypmc ''项目名称''
			,ypdj ''项目单价'',ypgg ''项目规格'',ypsl ''数量'',ypdw ''单位'',zje ''金额''
		FROM #clpm
		where ksdm='+@ksdm1+'
		order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc
		')

		DELETE FROM #ksdm WHERE ksdm=@ksdm1

		SELECT @ksdm1=MIN(ksdm) 
		FROM #ksdm
	END

	SELECT * FROM #pm
    
	TRUNCATE TABLE #clpm
	TRUNCATE TABLE #ksdm
	DROP TABLE #clpm
	DROP TABLE #ksdm

END

IF @tjlb=2 --药品
BEGIN
	SELECT a.ksdm,d.name ksmc,--a.ysdm,e.name ysmc,
		b.ypdm,b.ypmc,b.ylsj ypdj,b.ypgg,sum(convert(NUMERIC(12,2),a.ypsl/a.ykxs)) ypsl,
		b.ykdw,sum(a.zje) zje         
	into #yppm                              
	from VW_BRFYMXK a (nolock) INNER JOIN dbo.YK_YPCDMLK b (nolock) ON a.idm=b.idm
		LEFT JOIN dbo.YY_SFDXMK c(NOLOCK) ON a.dxmdm=c.id   
		LEFT JOIN dbo.YY_KSBMK d(NOLOCK) ON a.ksdm=d.id
		LEFT JOIN dbo.YY_ZGBMK e(NOLOCK) ON a.ysdm=e.id
	where a.lrrq between @ksrq and @jsrq+'24' 
		AND (a.ksdm=@ksdm or @ksdm='-1')   
		AND (d.yydm=@yydm or @yydm='-1')      
	group by b.ypdm,b.ypmc,b.ylsj,b.ykdw,a.ksdm,b.ypgg,d.name

	SELECT DISTINCT ksdm
	INTO #ksdm_yp
	FROM #yppm
	ORDER BY ksdm

	DECLARE @ksdm2 ut_ksdm
	SELECT @ksdm2=MIN(ksdm) 
	FROM #ksdm_yp

	WHILE ISNULL(@ksdm2,'')<>''
	BEGIN
		EXEC('
		insert into #pm
		SELECT top '+@top+' row_number()over(order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc) ''序号'',
			ksdm ''科室代码'',ksmc ''科室名称'',ypdm ''项目代码'',ypmc ''项目名称''
			,ypdj ''项目单价'',ypgg ''项目规格'',ypsl ''数量'',ykdw ''单位'',zje ''金额''
		FROM #yppm
		where ksdm='+@ksdm2+'
		order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc
		')

		DELETE FROM #ksdm_yp WHERE ksdm=@ksdm2

		SELECT @ksdm2=MIN(ksdm) 
		FROM #ksdm_yp
	END

	SELECT * FROM #pm
    
	TRUNCATE TABLE #yppm
	TRUNCATE TABLE #ksdm_yp
	DROP TABLE #yppm
	DROP TABLE #ksdm_yp

END

IF @tjlb=1 --草药
BEGIN
	SELECT a.ksdm,d.name ksmc,--a.ysdm,e.name ysmc,
		b.ypdm,b.ypmc,b.ylsj ypdj,b.ypgg,sum(convert(NUMERIC(12,2),a.ypsl/a.ykxs)) ypsl,
		b.ykdw,sum(a.zje) zje         
	into #cypm                              
	from VW_BRFYMXK a (nolock) INNER JOIN dbo.YK_YPCDMLK b (nolock) ON a.ypdm=b.ypdm
		LEFT JOIN dbo.YY_SFDXMK c(NOLOCK) ON a.dxmdm=c.id   
		LEFT JOIN dbo.YY_KSBMK d(NOLOCK) ON a.ksdm=d.id
		LEFT JOIN dbo.YY_ZGBMK e(NOLOCK) ON a.ysdm=e.id
	where a.lrrq between @ksrq and @jsrq+'24' 
		AND (a.ksdm=@ksdm or @ksdm='-1')   
		AND (d.yydm=@yydm or @yydm='-1')  
		AND c.yptjbz=3    
	group by b.ypdm,b.ypmc,b.ylsj,b.ykdw,a.ksdm,b.ypgg,d.name

	SELECT DISTINCT ksdm
	INTO #ksdm_cy
	FROM #cypm
	ORDER BY ksdm

	DECLARE @ksdm3 ut_ksdm
	SELECT @ksdm3=MIN(ksdm) 
	FROM #ksdm_cy

	WHILE ISNULL(@ksdm3,'')<>''
	BEGIN
		EXEC('
		insert into #pm
		SELECT top '+@top+' row_number()over(order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc) ''序号'',
			ksdm ''科室代码'',ksmc ''科室名称'',ypdm ''项目代码'',ypmc ''项目名称''
			,ypdj ''项目单价'',ypgg ''项目规格'',ypsl ''数量'',ykdw ''单位'',zje ''金额''
		FROM #cypm
		where ksdm='+@ksdm3+'
		order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc
		')

		DELETE FROM #ksdm_cy WHERE ksdm=@ksdm3

		SELECT @ksdm3=MIN(ksdm) 
		FROM #ksdm_cy
	END

	SELECT * FROM #pm
    
	TRUNCATE TABLE #cypm
	TRUNCATE TABLE #ksdm_cy
	DROP TABLE #cypm
	DROP TABLE #ksdm_cy
END

IF @tjlb=0 --西成药
BEGIN
	SELECT a.ksdm,d.name ksmc,--a.ysdm,e.name ysmc,
		b.ypdm,b.ypmc,b.ylsj ypdj,b.ypgg,sum(convert(NUMERIC(12,2),a.ypsl/a.ykxs)) ypsl,
		b.ykdw,sum(a.zje) zje         
	into #xcypm                              
	from VW_BRFYMXK a (nolock) INNER JOIN dbo.YK_YPCDMLK b (nolock) ON a.ypdm=b.ypdm
		LEFT JOIN dbo.YY_SFDXMK c(NOLOCK) ON a.dxmdm=c.id   
		LEFT JOIN dbo.YY_KSBMK d(NOLOCK) ON a.ksdm=d.id
		LEFT JOIN dbo.YY_ZGBMK e(NOLOCK) ON a.ysdm=e.id
	where a.lrrq between @ksrq and @jsrq+'24' 
		AND (a.ksdm=@ksdm or @ksdm='-1')   
		AND (d.yydm=@yydm or @yydm='-1')   
		AND c.yptjbz IN(1,2)            
	group by b.ypdm,b.ypmc,b.ylsj,b.ykdw,a.ksdm,b.ypgg,d.name

	SELECT DISTINCT ksdm
	INTO #ksdm_xcy
	FROM #xcypm
	ORDER BY ksdm

	DECLARE @ksdm4 ut_ksdm
	SELECT @ksdm4=MIN(ksdm) 
	FROM #ksdm_xcy

	WHILE ISNULL(@ksdm4,'')<>''
	BEGIN
		EXEC('
		insert into #pm
		SELECT top '+@top+' row_number()over(order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc) ''序号'',
			ksdm ''科室代码'',ksmc ''科室名称'',ypdm ''项目代码'',ypmc ''项目名称''
			,ypdj ''项目单价'',ypgg ''项目规格'',ypsl ''数量'',ykdw ''单位'',zje ''金额''
		FROM #xcypm
		where ksdm='+@ksdm4+'
		order by case when '+@px+'=0 then zje when '+@px+'=1 then ypsl end desc
		')

		DELETE FROM #ksdm_xcy WHERE ksdm=@ksdm4

		SELECT @ksdm4=MIN(ksdm) 
		FROM #ksdm_xcy
	END

	SELECT * FROM #pm

	DROP TABLE #xcypm
	DROP TABLE #ksdm_xcy
END

DROP TABLE #pm

```

## 出院病人数按医保类型统计

```sql
CREATE proc usp_report_zyzt_cyrcalxtj_5X
 @ksrq ut_rq8,  
 @jsrq ut_rq8,  
 @ksdm ut_ksdm='-1', --出院科室  
 @yydm ut_dm2='-1',  --医院代码  
 @xz ut_bz = 0  ,  
 @ybdm varchar(8) = ''  
AS  
/***********  
[作    者]AI
[功能说明]  
 出院病人数按医保类型统计  
[口径说明]  
 1.按出院结算日期统计  
[返回值]  
**********/  
SET NOCOUNT ON  

--费用中是否包含优惠金额
declare @bhyhje char(1)--:0:包含优惠金额 1：不包含优惠金额
select @bhyhje=case when config='是' then 0 else 1 end from YY_CONFIG WHERE id='Z001'
   

declare @sql varchar(8000)  
set @sql = ''  

 create table #cybr
(
   syxh ut_syxh,
   jsxh  ut_xh12,
   ksrq  ut_rq16,
   jzrq  ut_rq16,
   jlzt  ut_bz,
   zyts   numeric(12,2),
   ybdm ut_ybdm,
   ksdm ut_ksdm

)
insert into #cybr
 select a.syxh,a.xh as jsxh,b.ryrq ksrq,a.jzrq,a.jlzt,zyts,a.ybdm,a.ksdm
 from ZY_BRJSK a(nolock),ZY_BRSYK b(nolock)
 where a.syxh = b.syxh and jszt = 2 and ybjszt = 2   
	 and jsrq between @ksrq and @jsrq + '24'  
 
   
select @sql = @sql  + ''  
+'SELECT a.jsxh,a.syxh,e.blh,e.hzxm,  
    a.ybdm,f.ybsm,  
 CASE WHEN a.jlzt IN(0,2) THEN 1 WHEN a.jlzt=1 THEN -1 ELSE 0 END rc,  
 CASE WHEN a.jlzt IN(0,2) THEN DATEDIFF(d,SUBSTRING(rqrq,1,8),SUBSTRING(e.cqrq,1,8)) WHEN a.jlzt IN(1) THEN -DATEDIFF(d,SUBSTRING(rqrq,1,8),SUBSTRING(e.cqrq,1,8)) end zyts,  
  SUM(CASE WHEN a.jlzt in (0,1)  THEN b.yhje
           when a.jlzt in (2)   THEN -b.yhje  ELSE 0 END) yhje
          , 0 srje,
  SUM(CASE WHEN a.jlzt in (0,1)  THEN  (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)
          when a.jlzt in (2)   THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) zje, 
  SUM(CASE WHEN a.jlzt in (0,1)  THEN b.zfje
          when a.jlzt in (2)   THEN -b.zfje  ELSE 0 END) zfje,  
 SUM(CASE WHEN a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when a.jlzt in (2)   THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) zje1,  
 SUM(CASE WHEN d.yptjbz in (1,2,3) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when d.yptjbz in (1,2,3) and a.jlzt in (2) THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) zyf,  
 SUM(CASE WHEN d.yptjbz in (7) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
           WHEN d.yptjbz in (7) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) clf,  
 SUM(CASE WHEN d.yptjbz in (4,8) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when  d.yptjbz in (4,8) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) jcjyf,  
 SUM(CASE WHEN d.yptjbz in (4) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when  d.yptjbz in (4) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) ELSE 0 END) jcf,  
 SUM(CASE WHEN d.yptjbz in (8) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when  d.yptjbz in (8) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) jyf  
INTO #ksfy  
FROM dbo.#cybr a(NOLOCK) INNER JOIN VW_BRFYMXK b(NOLOCK) ON a.jsxh=b.jsxh and b.lrrq between a.ksrq and a.jzrq
 LEFT JOIN dbo.YY_KSBMK c(NOLOCK) ON a.ksdm=c.id  
 JOIN dbo.YY_SFDXMK d(NOLOCK) ON b.dxmdm=d.id  
 INNER JOIN dbo.ZY_BRSYK e(NOLOCK) ON a.syxh=e.syxh  
 LEFT JOIN dbo.YY_YBFLK f(NOLOCK) ON a.ybdm=f.ybdm  
WHERE  
		(a.ksdm='''+@ksdm+''' OR '''+@ksdm+'''=''-1'')  
 AND (c.yydm='''+@yydm+''' OR '''+@yydm+'''=''-1'')  '  
+case when @xz = 0 then '' else ' and a.ybdm = '''+@ybdm+'''' end  
+'GROUP BY a.jsxh,a.syxh,e.blh,e.hzxm,a.ybdm,f.ybsm,a.jlzt,e.rqrq,e.cqrq 
  

 union all  

 SELECT a.jsxh,a.syxh,e.blh,e.hzxm,  
    a.ybdm,f.ybsm,  
 CASE WHEN a.jlzt IN(0,2) THEN 1 WHEN a.jlzt=1 THEN -1 ELSE 0 END rc,  
 CASE WHEN a.jlzt IN(0,2) THEN DATEDIFF(d,SUBSTRING(rqrq,1,8),SUBSTRING(e.cqrq,1,8)) WHEN a.jlzt IN(1) THEN -DATEDIFF(d,SUBSTRING(rqrq,1,8),SUBSTRING(e.cqrq,1,8)) end zyts,  
  SUM(CASE WHEN a.jlzt in (0,1)  THEN b.yhje
           when a.jlzt in (2)   THEN -b.yhje  ELSE 0 END) yhje
          , 0 srje,
  SUM(CASE WHEN a.jlzt in (0,1)  THEN  (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)
          when a.jlzt in (2)   THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) zje, 
  SUM(CASE WHEN a.jlzt in (0,1)  THEN b.zfje
          when a.jlzt in (2)   THEN -b.zfje  ELSE 0 END) zfje,  
 SUM(CASE WHEN a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when a.jlzt in (2)   THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) zje1,  
 SUM(CASE WHEN d.yptjbz in (1,2,3) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when d.yptjbz in (1,2,3) and a.jlzt in (2) THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) zyf,  
 SUM(CASE WHEN d.yptjbz in (7) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
           WHEN d.yptjbz in (7) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) clf,  
 SUM(CASE WHEN d.yptjbz in (4,8) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when  d.yptjbz in (4,8) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) jcjyf,  
 SUM(CASE WHEN d.yptjbz in (4) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when  d.yptjbz in (4) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) ELSE 0 END) jcf,  
 SUM(CASE WHEN d.yptjbz in (8) and a.jlzt in (0,1)  THEN (case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end) 
          when  d.yptjbz in (8) and a.jlzt in (2)  THEN -(case when '+@bhyhje+'=0 then b.zje else b.zje-b.yhje end)  ELSE 0 END) jyf  
FROM dbo.#cybr a(NOLOCK) INNER JOIN ZY_BRFYMXK_QXJS b(NOLOCK) ON a.jsxh=b.jsxh and a.jlzt in(1,2)--and b.lrrq between a.ksrq and a.jzrq
 LEFT JOIN dbo.YY_KSBMK c(NOLOCK) ON a.ksdm=c.id  
 JOIN dbo.YY_SFDXMK d(NOLOCK) ON b.dxmdm=d.id  
 INNER JOIN dbo.ZY_BRSYK e(NOLOCK) ON a.syxh=e.syxh  
 LEFT JOIN dbo.YY_YBFLK f(NOLOCK) ON a.ybdm=f.ybdm  
WHERE  
		(a.ksdm='''+@ksdm+''' OR '''+@ksdm+'''=''-1'')  
 AND (c.yydm='''+@yydm+''' OR '''+@yydm+'''=''-1'')  '  
+case when @xz = 0 then '' else ' and a.ybdm = '''+@ybdm+'''' end 
+'GROUP BY a.jsxh,a.syxh,e.blh,e.hzxm,a.ybdm,f.ybsm,a.jlzt,e.rqrq,e.cqrq 




--按医保类型  
SELECT '  
+case when @xz = 0 then ''   
      else 'a.blh,a.hzxm,'    end   
   
+' a.ybdm 医保代码,b.ybsm 医保类型,CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(zyts)/SUM(rc*1.00) ELSE 0 END) 均次天数,  
 SUM(rc) 人次,SUM(zyts) 住院天数,  
 SUM(zje) 总金额,SUM(a.zfje) 自付金额,SUM(yhje) 优惠金额,SUM(srje) 舍入金额,SUM(zje-zfje-(case when '+@bhyhje+'=0 then yhje else 0 end)+srje) 医保支付,  
 CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(zje)/SUM(rc) ELSE 0 END) 均次费,  
 SUM(zyf) 药费,  
 CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(zyf)/SUM(rc) ELSE 0 END) 均次药费,  
 CONVERT(NUMERIC(12,4),CASE WHEN SUM(zje)<>0 THEN SUM(zyf)/SUM(zje) ELSE 0 END) 药占比,  
 SUM(clf) 材料费,  
 CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(clf)/SUM(rc) ELSE 0 END) 均次材料费,  
 CONVERT(NUMERIC(12,4),CASE WHEN SUM(zje)<>0 THEN SUM(clf)/SUM(zje) ELSE 0 END) 材料占比,  
 SUM(jcf) 检查费,  
 CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(jcf)/SUM(rc) ELSE 0 END) 均次检查费,  
 CONVERT(NUMERIC(12,4),CASE WHEN SUM(zje)<>0 THEN SUM(jcf)/SUM(zje) ELSE 0 END) 检查占比,  
 SUM(jyf) 检验费,  
 CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(jyf)/SUM(rc) ELSE 0 END) 均次检验费,  
 CONVERT(NUMERIC(12,4),CASE WHEN SUM(zje)<>0 THEN SUM(jyf)/SUM(zje) ELSE 0 END) 检验占比,  
 SUM(jcjyf) 检查检验费,  
 CONVERT(NUMERIC(12,2),CASE WHEN SUM(rc)<>0 THEN SUM(jcjyf)/SUM(rc) ELSE 0 END) 均次检查检验费,  
 CONVERT(NUMERIC(12,4),CASE WHEN SUM(zje)<>0 THEN SUM(jcjyf)/SUM(zje) ELSE 0 END) 检查检验占比  
FROM #ksfy a LEFT JOIN dbo.YY_YBFLK b(NOLOCK) ON a.ybdm=b.ybdm  '
+'GROUP BY a.ybdm,b.ybsm '  
+case when @xz = 0 then '' else ',a.blh,a.hzxm ' end   
+'ORDER BY a.ybdm  
'  

exec(@sql)  

```

## 上海市城镇职工医疗保险住院

```sql
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER OFF
GO
create proc [dbo].[usp_yy_bb_yybb_ZY_5X]
 @ksrq ut_rq8,      
 @jsrq ut_rq8,      
 @stryydm varchar(11)=''      
as      
/**********      
[描述]上海市城镇职工医疗保险住院
[功能说明]      
上海市城镇职工医疗保险住院
**********/      
set nocount on      
      
declare 
 @jssj varchar(16),  --结束时间      
 @yyid char(11),   --医院代码      
 @daa char(7)   --年月      

select @jssj=@jsrq+'24'
if @stryydm<>''      
 select @yyid=substring(yydm,1,11), @daa=substring(@ksrq,1,4)+"."+substring(@ksrq,5,2) from YY_JBCONFIG where yydm=@stryydm      
else      
 select @yyid=substring(yydm,1,11), @daa=substring(@ksrq,1,4)+"."+substring(@ksrq,5,2) from YY_JBCONFIG where lb=0      
 
     
 create table #zyybtemp      
 (      
 xh int identity not null, /*序号*/      
 ZYID char(10) null,   /*住院号*/      
 NAME char(32) null,   /*患者姓名*/      
 BXID char(18) null,   /*患者姓名*/      
 YBID char(10) null,   /*凭证号*/      
 CYDATE char(8) null,  /*出院日期*/      
 ZYDNUM numeric(10,2) default 0, /*住院天数*/      
 ZYJGBZ char(1) null,  /*项目*/      
 KSID char(5) NULL,   /*科室代码*/      
 KSNA char(10) null,   /*就诊科室*/      
 GRXZ char(1) null,      
 TOTFY numeric(10,2) default 0, /*总金额*/      
 GRXJD numeric(10,2) default 0, /*现金定额*/      
 GRXJQ numeric(10,2) default 0, /*现金其余*/      
 TCZF numeric(10,2) default 0, /*统筹支付*/      
 GRZFLD numeric(10,2) default 0, /*历年帐户定额*/      
 GRZFLQ numeric(10,2) default 0, /*历年帐户其余*/      
 FJBX numeric(10,2) default 0, /*附加支付*/      
 FY01 numeric(10,2) default 0, /*住院费*/      
 FY02 numeric(10,2) default 0, /*诊疗费*/      
 FY03 numeric(10,2) default 0, /*治疗费*/      
 FY04 numeric(10,2) default 0, /*护理费*/      
 FY05 numeric(10,2) default 0, /*手术材料费*/      
 FY06 numeric(10,2) default 0, /*检查费*/      
 FY07 numeric(10,2) default 0, /*化验费*/      
 FY08 numeric(10,2) default 0, /*摄片费*/      
 FY09 numeric(10,2) default 0, /*透视费*/      
 FY10 numeric(10,2) default 0, /*输血费*/      
 FY11 numeric(10,2) default 0, /*输氧费*/      
 FY12 numeric(10,2) default 0, /*西药费*/      
 FY13 numeric(10,2) default 0, /*中成药费*/      
 FY14 numeric(10,2) default 0, /*中草药费*/      
 FY15 numeric(10,2) default 0, /*其他*/      
 ZDICD char(11) null,  /*诊断*/      
 ZDNAME char(20) null,  /*诊断*/      
 BJQK CHAR(1) NULL,  /*保健情况*/      
 DAA CHAR(7) NULL,  /*上报年月*/      
 YYID CHAR(11) NULL,      
 ybdm char(4) null,  /*医保代码*/      
 syxh ut_syxh null,      
 jsxh ut_xh12 null,      
 --2003.09.24 tony add      
 JYTOTFY numeric(10,2) default 0,/*医保结算费用总额*/      
 FLGRZF numeric(10,2) default 0, /*分类自负总额*/      
 FY20 numeric(10,2) default 0, /*分类自负住院费*/      
 FY21 numeric(10,2) default 0, /*分类自负诊疗费*/      
 FY22 numeric(10,2) default 0, /*分类自负治疗费*/      
 FY23 numeric(10,2) default 0, /*分类自负护理费*/      
 FY24 numeric(10,2) default 0, /*分类自负手术材料费*/      
 FY25 numeric(10,2) default 0, /*分类自负检查费*/      
 FY26 numeric(10,2) default 0, /*分类自负化验费*/      
 FY27 numeric(10,2) default 0, /*分类自负摄片费*/      
 FY28 numeric(10,2) default 0, /*分类自负透视费*/      
 FY29 numeric(10,2) default 0, /*分类自负输血费*/      
 FY30 numeric(10,2) default 0, /*分类自负输氧费*/      
 FY31 numeric(10,2) default 0, /*分类自负西药费*/      
 FY32 numeric(10,2) default 0, /*分类自负中成药费*/      
 FY33 numeric(10,2) default 0, /*分类自负中草药费*/      
 FY34 numeric(10,2) default 0, /*分类自负其他*/      
 ZF numeric(10,2) default 0,  /*自费金额*/      
 LSH char(16) null,  /*中心流水号*/      
 lqjybz ut_bz not null,    /*六期交易标志 0 五期 1 六期*/    --医保六期修改第3.1处      
 txh ut_xh12 null,  /*退收据号*/      
 jsrq ut_rq8 null /*结算日期*/      
 ,GRZFG numeric(10,2) default 0, /*个人账户共*/ -- { TODO -wnagyf -c2022-08-01 : 共济账户改造}      
 )      
 create clustered index idx_zyyb_jsxh on #zyybtemp(jsxh)      
      
 insert #zyybtemp      
  (ZYID,NAME,BXID,YBID,CYDATE,ZYDNUM,ZYJGBZ,KSID,GRXZ,JYTOTFY,ZDICD,ZDNAME,BJQK,ybdm,syxh,jsxh,DAA,      
  YYID,TOTFY,FLGRZF,ZF,LSH,lqjybz,txh,jsrq) --医保六期修改第3.1.1处      
 select stuff('0000000000',11-datalength(rtrim(convert(char(10),b.blh))),datalength(rtrim(convert(char(10),b.blh))),convert(char(10),b.blh)),      
  b.hzxm,substring(b.sfzh,1,18),case when b.sfzh=b.cardno then '' else substring(b.cardno,1,10) end,substring(isnull(b.cyrq,a.jsrq),1,8),      
  a.zyts,(case when b.jgbz=0 then "1" else "2" end),b.ksdm,substring(a.zhbz,1,1),a.zje-a.zfyje-a.yhje,      
  substring(isnull(b.cyzddm,''),1,11),convert(char(20),b.cyzdmc),      
  substring(a.zhbz,2,1),b.ybdm,b.syxh,a.xh,substring(@ksrq,1,4)+"."+substring(@ksrq,5,2),      
  @yyid,a.zje-a.zfyje-a.yhje+a.flzfje,a.flzfje,a.zfyje-a.flzfje,a.zxlsh,0,hcxh,substring(jsrq,1,8) --医保六期修改第3.1.2处      
    from ZY_BRJSK a (nolock), ZY_BRSYK b (nolock)      
  where a.jsrq between @ksrq and @jssj and a.jlzt in (0,1,2) and a.ybjszt=2       
  and substring(a.zhbz,4,1)='0'       
  and (substring(a.zhbz,12,1)='0' or substring(a.zhbz,12,1)='1')      
  and b.syxh=a.syxh and b.brzt<>9       
  and exists(select 1 from YY_YBFLK c (nolock) where c.ybdm=a.ybdm and c.pzlx='12')      
  and a.gbbz = 0      
  and (@stryydm='' or exists(select 1 from YY_YBJYMX d(nolock)       
   where a.zxlsh=d.zxlsh and d.yydm=@stryydm))   
   
 --医保六期修改第3.2处      
 delete #zyybtemp where len(LSH)<>16  --16位 是五期的数据 防止 @stryydm 传空时 重复生成六期的数据  
 
 insert #zyybtemp      
  (ZYID,NAME,BXID,YBID,CYDATE,ZYDNUM,ZYJGBZ,KSID,GRXZ,JYTOTFY,ZDICD,ZDNAME,BJQK,ybdm,syxh,jsxh,DAA,      
  YYID,TOTFY,FLGRZF,ZF,LSH,lqjybz,txh,jsrq)        
 select stuff('0000000000',11-datalength(rtrim(convert(char(10),b.blh))),datalength(rtrim(convert(char(10),b.blh))),convert(char(10),b.blh)),      
  b.hzxm,substring(b.sfzh,1,18),case when b.sfzh=b.cardno then '' else substring(b.cardno,1,10) end,substring(isnull(b.cyrq,a.jsrq),1,8),      
  a.zyts,(case when b.jgbz=0 then "1" else "2" end),b.ksdm,substring(a.zhbz,1,1),a.zje-a.zfyje-a.yhje,      
  substring(isnull(b.cyzddm,''),1,11),convert(char(20),b.cyzdmc),      
  substring(a.zhbz,2,1),b.ybdm,b.syxh,a.xh,substring(@ksrq,1,4)+"."+substring(@ksrq,5,2),      
  @yyid,a.zje-a.zfyje-a.yhje+a.flzfje,a.flzfje,a.zfyje-a.flzfje,a.zxlsh,1,hcxh,substring(jsrq,1,8)      
    from ZY_BRJSK a (nolock), ZY_BRSYK b (nolock),YB_GJYB_ZYJSK c(nolock)      
  where a.xh=c.jsxh and a.jsrq between @ksrq and @jssj and a.jlzt in (0,1,2) and a.ybjszt=2       
  and substring(a.zhbz,4,1)='0'        
  and (substring(a.zhbz,12,1)='0' or substring(a.zhbz,12,1)='1')      
  and b.syxh=a.syxh and b.brzt<>9       
  and exists(select 1 from YY_YBFLK c (nolock) where c.ybdm=a.ybdm and c.pzlx='12')      
  and a.gbbz = 0      
  and c.jsbz =1  ----医保六期修改第八稿      
  and (@stryydm='' or       
  exists( select 1 from YB_GJYB_YYCONFIG f(nolock) ,YY_JBCONFIG d(nolock)       
          where c.fixmedins_code=f.fixmedins_code and  f.id=d.id and d.yydm=@stryydm      
     )      
        )

 --医保六期修改第3.2处      
    --医保六期修改第3.3处      
 select b.* into #mzybtemp_hcjl_3 FroM #zyybtemp a,#zyybtemp b 
 where a.jsxh=b.txh 
 and a.lqjybz=1 
 and a.jsrq=b.jsrq 
 and isnull(b.txh,0)<>0 --医保六期修改第七稿      

 delete  b  from #mzybtemp_hcjl_3 a ,#zyybtemp b where a.txh=b.jsxh --医保六期修改第七稿         
 delete  b  from #mzybtemp_hcjl_3 a ,#zyybtemp b where a.xh=b.xh       
 --医保六期修改第3.3处      
      
 select jsxh, c.zyyb_id as fpxmdm, sum(xmje-zfje-yhje+a.flzfje) xmje, sum(a.flzfje) flzfje       
  into #zyybxm from ZY_BRJSMXK a (nolock),YY_SFDXMK c (nolock)      
  where exists(select 1 from #zyybtemp b where a.jsxh=b.jsxh and lqjybz=0) and a.dxmdm=c.id --医保六期修改第3.4处      
  group by jsxh, c.zyyb_id      
      
 --医保六期修改第七稿 开始      
  select distinct  b.jsxh,b.jlzt,      
  case when ISNUMERIC (feedetl_sn)=1 then  b.feedetl_sn   --第九稿      
  else substring(feedetl_sn,1,CHARINDEX ('_',feedetl_sn,0)-1) end  feedetl_sn,med_chrgitm_type       
  into #YB_GJYB_ZYFYMXK_zyyb      
  from  #zyybtemp a,YB_GJYB_ZYFYMXK b where a.jsxh=b.jsxh      
  and b.jlzt<>-1      
 
  insert into #YB_GJYB_ZYFYMXK_zyyb(jsxh,jlzt,feedetl_sn,med_chrgitm_type)      
  select distinct  b.jsxh,b.jlzt,      
  case when ISNUMERIC (feedetl_sn)=1 then  b.feedetl_sn   --第九稿      
  else substring(feedetl_sn,1,CHARINDEX ('_',feedetl_sn,0)-1) end  feedetl_sn,med_chrgitm_type       
  from  #zyybtemp a,YB_GJYB_ZYFYMXK b,ZY_BRJSK c(nolock) where a.txh = c.xh and  b.jsxh=c.xh      
  and b.jlzt<>-1 and isnull(a.txh,0)>0 and c.jzrq not like SUBSTRING(@ksrq,1,6) +'%'      
 --正记录      
 insert into #zyybxm          
 select a.jsxh, c.shybxmid as fpxmdm, sum(d.zje-d.zfje+d.flzfje) xmje, sum(d.flzfje) flzfje      
 from #zyybtemp a (nolock),#YB_GJYB_ZYFYMXK_zyyb b (nolock),YB_GJYB_DXMDYK_ZY c(nolock),VW_BRFYMXK d(nolock),ZY_BRJSK jsk(nolock)   --医保六期修改第六稿  --医保六期修改第七稿      
 where a.jsxh=b.jsxh and a.jsxh=jsk.xh and b.feedetl_sn=d.xh  and b.jsxh=d.jsxh and b.med_chrgitm_type=c.id and a.lqjybz=1 and b.jlzt<>-1 and jsk.jlzt=0      
 and b.jsxh=d.jsxh -- 医保六期修改第八稿      
 group by a.jsxh,c.shybxmid            
      
 --红冲记录      
 insert into #zyybxm        
 select a.jsxh, c.shybxmid as fpxmdm, sum(d.zje-d.zfje+d.flzfje) xmje, sum(d.flzfje) flzfje      
 from #zyybtemp a (nolock),#YB_GJYB_ZYFYMXK_zyyb b (nolock),YB_GJYB_DXMDYK_ZY c(nolock),VW_BRFYMXK_QXJS d(nolock),ZY_BRJSK jsk(nolock)   --医保六期修改第六稿  --医保六期修改第七稿      
 where a.jsxh=b.jsxh and a.jsxh=jsk.xh and b.feedetl_sn=d.xh and b.jsxh=d.jsxh and b.med_chrgitm_type=c.id and a.lqjybz=1 and b.jlzt<>-1 and jsk.jlzt=2      
 and b.jsxh=d.jsxh -- 医保六期修改第八稿      
 group by a.jsxh,c.shybxmid      
 ----红冲记录 没有明细所以要关联原记录取明细数据      
  insert into #zyybxm       
 select a.jsxh, c.shybxmid as fpxmdm, -sum(d.zje-d.zfje+d.flzfje) xmje, -sum(d.flzfje) flzfje ---医保六期修改第八稿      
 from #zyybtemp a (nolock),#YB_GJYB_ZYFYMXK_zyyb b (nolock),YB_GJYB_DXMDYK_ZY c(nolock),VW_BRFYMXK_QXJS d(nolock),ZY_BRJSK jsk(nolock) --医保六期修改第六稿 --医保六期修改第七稿      
 where a.txh=b.jsxh and a.jsxh=jsk.xh and b.feedetl_sn=d.xh  and b.jsxh=d.jsxh and b.med_chrgitm_type=c.id and a.lqjybz=1 and isnull(txh,0)>0  and b.jlzt<>-1      
 and jsk.jlzt=1 ---医保六期修改第八稿      
 group by a.jsxh,c.shybxmid      
       
 drop table #YB_GJYB_ZYFYMXK_zyyb       
 --医保六期修改第七稿 结束      
 select jsxh, sum(case fpxmdm when '01' then xmje else 0 end) as FY01,       
  sum(case fpxmdm when '02' then xmje else 0 end) as FY02,      
  sum(case fpxmdm when '03' then xmje else 0 end) as FY03,      
  sum(case fpxmdm when '04' then xmje else 0 end) as FY04,      
  sum(case fpxmdm when '05' then xmje else 0 end) as FY05,      
  sum(case fpxmdm when '06' then xmje else 0 end) as FY06,      
  sum(case fpxmdm when '07' then xmje else 0 end) as FY07,      
  sum(case fpxmdm when '08' then xmje else 0 end) as FY08,      
  sum(case fpxmdm when '09' then xmje else 0 end) as FY09,      
  sum(case fpxmdm when '10' then xmje else 0 end) as FY10,      
  sum(case fpxmdm when '11' then xmje else 0 end) as FY11,      
  sum(case fpxmdm when '12' then xmje else 0 end) as FY12,      
  sum(case fpxmdm when '13' then xmje else 0 end) as FY13,      
  sum(case fpxmdm when '14' then xmje else 0 end) as FY14,      
  sum(case fpxmdm when '15' then xmje else 0 end) as FY15,      
  sum(case fpxmdm when '01' then flzfje else 0 end) as FY20,       
  sum(case fpxmdm when '02' then flzfje else 0 end) as FY21,      
  sum(case fpxmdm when '03' then flzfje else 0 end) as FY22,      
  sum(case fpxmdm when '04' then flzfje else 0 end) as FY23,      
  sum(case fpxmdm when '05' then flzfje else 0 end) as FY24,      
  sum(case fpxmdm when '06' then flzfje else 0 end) as FY25,      
  sum(case fpxmdm when '07' then flzfje else 0 end) as FY26,      
  sum(case fpxmdm when '08' then flzfje else 0 end) as FY27,      
  sum(case fpxmdm when '09' then flzfje else 0 end) as FY28,      
  sum(case fpxmdm when '10' then flzfje else 0 end) as FY29,      
  sum(case fpxmdm when '11' then flzfje else 0 end) as FY30,      
  sum(case fpxmdm when '12' then flzfje else 0 end) as FY31,      
  sum(case fpxmdm when '13' then flzfje else 0 end) as FY32,      
  sum(case fpxmdm when '14' then flzfje else 0 end) as FY33,      
  sum(case fpxmdm when '15' then flzfje else 0 end) as FY34      
  into #zyybxm1      
  from #zyybxm group by jsxh      
      
 update #zyybtemp set FY01=b.FY01,      
  FY02=b.FY02,      
  FY03=b.FY03,      
  FY04=b.FY04,      
  FY05=b.FY05,      
  FY06=b.FY06,      
  FY07=b.FY07,      
  FY08=b.FY08,      
  FY09=b.FY09,      
  FY10=b.FY10,      
  FY11=b.FY11,      
  FY12=b.FY12,      
  FY13=b.FY13,      
  FY14=b.FY14,      
  FY15=b.FY15,      
  FY20=b.FY20,      
  FY21=b.FY21,      
  FY22=b.FY22,      
  FY23=b.FY23,      
  FY24=b.FY24,      
  FY25=b.FY25,      
  FY26=b.FY26,      
  FY27=b.FY27,      
  FY28=b.FY28,      
  FY29=b.FY29,      
  FY30=b.FY30,      
  FY31=b.FY31,      
  FY32=b.FY32,      
  FY33=b.FY33,      
  FY34=b.FY34      
  from #zyybtemp a, #zyybxm1 b      
  where a.jsxh=b.jsxh      
       
 select jsxh, sum(case when lx in ('03') then je else 0 end) as GRXJD,      
  sum(case when lx in ('05','08') then je else 0 end) as GRXJQ,      
  sum(case when lx in ('06') then je else 0 end) as TCZF,      
  sum(case when lx in ('02') then je else 0 end) as GRZFLD,      
  sum(case when lx in ('04','07') then je else 0 end) as GRZFLQ,      
  sum(case when lx in ('09') then je else 0 end) as FJBX,      
  sum(case when lx in ('40') then je else 0 end) as gjzhzfsdn,  -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 }      
        sum(case when lx in ('41','42') then je else 0 end) as gjzhzfsln -- { TODO -wnagyf -c2022-08-01 : 共济账户改造 }      
  into #zyybje      
  from ZY_BRJSJEK a (nolock) where exists(select 1 from #zyybtemp b where a.jsxh=b.jsxh)      
  group by jsxh      
      
  update #zyybtemp set GRXJD=b.GRXJD,      
  GRXJQ=b.GRXJQ,       
  TCZF=b.TCZF,       
  GRZFLD=b.GRZFLD-b.gjzhzfsdn,--{ TODO -wnagyf -c2022-08-01 : 共济账户改造 }      
  GRZFLQ=b.GRZFLQ-b.gjzhzfsln,--{ TODO -wnagyf -c2022-08-01 : 共济账户改造 }      
        GRZFG=b.gjzhzfsdn+b.gjzhzfsln,--{ TODO -wnagyf -c2022-08-01 : 共济账户改造 }      
  FJBX=b.FJBX      
  from #zyybtemp a, #zyybje b      
  where a.jsxh=b.jsxh      
      
update #zyybtemp set KSID=convert(varchar(5),b.ybks_id),KSNA=convert(varchar(10),b.ybks_mc)       
from #zyybtemp a, YY_KSBMK b (nolock) where a.KSID=b.id      
      
 
update a set ZDICD=convert(char(11),isnull(c.ybzddm,b.zddm)),      
ZDNAME=convert(char(11),isnull(c.ybzdmc,b.zdmc))      
from #zyybtemp a       
left join ZY_BRZDQK b(nolock) on a.syxh=b.syxh and b.zdlb=1 and b.zdlx=0      
inner join YY_ZDDMK c(nolock) on b.zddm=c.id      
where isnull(a.ZDICD,'')=''      
      
 select ZYID as '住院号',NAME as '患者姓名',BXID,YBID as '凭证号',CYDATE as '出院日期',ZYDNUM as '住院天数'
 ,ZYJGBZ as '项目',KSID as '科室代码',KSNA as '就诊科室',GRXZ,
  JYTOTFY as '医保结算费用总额',GRXJD as '现金定额',GRXJQ as '现金其余',TCZF as '统筹支付',GRZFLD as '历年帐户定额'
  ,GRZFLQ as '历年帐户其余',FJBX as '附加支付',TOTFY as '总金额',FY01 as '住院费',FY02 as '诊疗费',FY03 as '治疗费',FY04 as '护理费',
  FY05 as '手术材料费',FY06 as '检查费',FY07 as '化验费',FY08 as '摄片费',FY09 as '透视费',FY10 as '输血费',FY11 as '输氧费',
  FY12 as '西药费',FY13 as '中成药费',FY14 as '中草药费',FY15 as '其他',FLGRZF as '分类自负总额',FY20 as '分类自负住院费',
  FY21 as '分类自负诊疗费',FY22 as '分类自负治疗费',FY23 as '分类自负护理费',      
  FY24 as '分类自负手术材料费',FY25 as '分类自负检查费',FY26 as '分类自负化验费',FY27 as '分类自负摄片费',FY28 as '分类自负透视费',
  FY29 as '分类自负输血费',FY30 as '分类自负输氧费',FY31 as '分类自负西药费',FY32 as '分类自负中成药费',FY33 as '分类自负中草药费',FY34 as '分类自负其他',ZF as '自费金额',      
  ZDICD as '诊断代码',ZDNAME '诊断名称',BJQK as '保健情况',DAA as '上报年月'
  ,YYID as '医院法人码',LSH as '中心流水号',GRZFG as '个人账户共'
 from #zyybtemp      
 order by ZYJGBZ, CYDATE, YBID, jsxh      

```

## 住院收入统计

```sql
create PROC usp_report_cwzt_srtj_zy_5X
    @ksrq ut_rq8 ,
    @jsrq ut_rq8 ,
	@yydm VARCHAR(12) = '-1',
	@tjfs ut_bz = 1 , --默认按照结算制 0 结算制 1发生制
	@tjkj ut_bz =1,-- 1开单科室 2执行科室 3病区 4 开单医生 5 医保代码 6 病人明细
    @ksjb ut_bz = 3 ,  -- 默认按明细科室统计
    @xmlx ut_bz =1--项目类型 1大项目 2发票项目 3会计项目 4核算项目

AS /***********

[作    者]AI
[功能说明] 住院相关收入统计
[参数说明]@ksrq 开始日期
		  @jsrq 结束日期
		  @xmlx 项目类型 1大项目 2发票项目 3会计项目 4核算项目
		  @tjkj 统计口径 1开单科室 2执行科室 3病区 4 开单医生 5 医保代码 6 病人明细
		  @ksjb 1按一级科室统计2按二级科室统计3按明细科室统计 
		  @tjfs 0 结算制 1发生制	
**********/
 
set nocount on

--费用中是否包含优惠金额
declare @bhyhje char(1)--:0:包含优惠金额 1：不包含优惠金额
select @bhyhje=case when config='是' then '0' else '1' end from YY_CONFIG WHERE id='Z001'

DECLARE @sql NVARCHAR(max);
SELECT @sql = ''

declare @cxnr varchar(8000)
declare @groupnr varchar(8000)

	 begin 
	 --开始正文
            CREATE TABLE #temp
                ( 
                  tjkjid VARCHAR(128) ,
                  tjkj VARCHAR(128) ,
                  xmlxid VARCHAR(64) ,
                  xmlx VARCHAR(64) ,
				  yptjbz VARCHAR(12),
                  zje NUMERIC(12, 2)
                );
		 select @cxnr  = 
		        ' insert into #temp select '
				 + CASE WHEN @tjkj = 1 AND @ksjb = 1 THEN 'c.yjks_id 一级开单科室代码,c.yjks_mc 一级开单科室名称,'
						WHEN @tjkj = 1 AND @ksjb = 2 THEN 'c.ejks_id 二级开单科室代码,c.ejks_mc 二级开单科室名称,'
						WHEN @tjkj = 1 AND @ksjb = 3 THEN 'c.id 开单科室代码,c.name 开单科室名称, '
						WHEN @tjkj = 2 AND @ksjb = 1 THEN 'd.yjks_id 一级执行科室代码,d.yjks_mc 一级执行科室名称,'
						WHEN @tjkj = 2 AND @ksjb = 2 THEN 'd.ejks_id 二级执行科室代码,d.ejks_mc 二级执行科室名称,'
						WHEN @tjkj = 2 AND @ksjb = 3 THEN 'd.id 执行科室代码,d.name 执行科室名称,'
						WHEN @tjkj = 7  THEN 'g.bh 医疗组代码, g.name 医疗组名称,'
						WHEN @tjkj = 3 THEN 'f.id 病区代码,f.name 病区名称,'
						WHEN @tjkj = 4 THEN 'e.id 开单医生代码,e.name 开单医生姓名,'
						WHEN @tjkj = 5 THEN 'p.ybdm 医保代码,yb.ybsm 医保类型,' 
						WHEN @tjkj = 6 then 'p.blh 病历号,p.hzxm 患者姓名,'
						else '' END
				 + CASE WHEN @xmlx = 1 THEN ' h.id 大项目代码,h.name 大项目名称,'
						WHEN @xmlx = 3 THEN ' h.zykj_id 住院会计代码,h.zykj_mc 住院会计名称,'
						WHEN @xmlx = 2 THEN ' h.zyfp_id 住院发票代码,h.zyfp_mc 住院发票名称,'
						WHEN @xmlx = 4 THEN ' hsxm_id 核算项目代码,hsxm_mc 核算项目名称,' 
						else '' END
				 +'h.yptjbz  as ''药品统计标志'','   
								

		select @groupnr = 	' group by '			    
				 + CASE WHEN @tjkj = 1 AND @ksjb = 1 THEN 'c.yjks_id ,c.yjks_mc ,'
						WHEN @tjkj = 1 AND @ksjb = 2 THEN 'c.ejks_id ,c.ejks_mc ,'
						WHEN @tjkj = 1 AND @ksjb = 3 THEN 'c.id ,c.name , '
						WHEN @tjkj = 2 AND @ksjb = 1 THEN 'd.yjks_id ,d.yjks_mc ,'
						WHEN @tjkj = 2 AND @ksjb = 2 THEN 'd.ejks_id ,d.ejks_mc ,'
						WHEN @tjkj = 2 AND @ksjb = 3 THEN 'd.id ,d.name ,'
						WHEN @tjkj = 3 THEN 'f.id ,f.name ,'
						WHEN @tjkj = 7 THEN 'g.bh ,g.name ,'
						WHEN @tjkj = 4 THEN 'e.id  ,e.name ,'
						WHEN @tjkj = 5 THEN 'p.ybdm ,yb.ybsm ,' 
						WHEN @tjkj = 6 then 'p.blh ,p.hzxm ,'
						else '' END
				 + CASE WHEN @xmlx = 1 THEN ' h.id ,h.name ,'
						WHEN @xmlx = 3 THEN ' h.zykj_id ,h.zykj_mc ,'
						WHEN @xmlx = 2 THEN ' h.zyfp_id ,h.zyfp_mc ,'
						WHEN @xmlx = 4 THEN ' hsxm_id ,hsxm_mc ,' 
						else '' END
				 +' h.yptjbz '   
 
	 end 

 declare @gltj varchar(8000)
 select @gltj = ''

	if @yydm <> '-1' --院区统计
	begin 
		select @gltj=@gltj +' and j.id = '''+@yydm +''''
	end

	 select @sql = @sql + @cxnr 
	        +' sum(case when '+@bhyhje+'="0" then a.zje else a.zje-a.yhje end) 总金额 '  
			+' from VW_BRFYMXK a(nolock) '
			+case when @tjfs = 0 then ' join ZY_BRJSK js(nolock) on a.jsxh = js.xh and js.ybjszt= 2 and js.jlzt = 0    '
				  when @tjfs = 1 then '   ' END 
			+ ' left join YY_KSBMK c(nolock) on a.ksdm = c.id 
				left join YY_KSBMK d(nolock) on a.zxks = d.id 
				left join ZY_BQDMK f(nolock) on a.bqdm = f.id
				left join YY_ZGBMK e(nolock) on a.ysdm = e.id
				left join YY_KSBMK ss(nolock) on e.ks_id = ss.id 
				left join BQ_YS_YLZXX g(nolock) on a.ylxzdm=g.id
				join ZY_BRSYK p(nolock) on a.syxh = p.syxh 
				left join YY_YBFLK yb(nolock) on p.ybdm = yb.ybdm
				'		 
			select @sql = @sql + ' join YY_SFDXMK h(nolock) on a.dxmdm = h.id '
 
			if @yydm <> '-1'
			begin 
				select @sql = @sql  + case when @tjkj = 2 then ' join YY_JBCONFIG j(nolock) on d.yydm = j.id'			                           
				                           else ' join YY_JBCONFIG j(nolock) on c.yydm = j.id ' end
			end 
    --开始查询条件
	select @sql = @sql+
	case when @tjfs = 0 then ' where js.jsrq  between ''' + @ksrq + ''' and ''' + @jsrq + ''' + ''24'' and  js.ybjszt = 2'
	when @tjfs = 1 then ' where a.lrrq between ''' + @ksrq + ''' and ''' + @jsrq + ''' + ''24''' end 
--开始过滤条件	 		  
	select @sql = @sql + @gltj
	select @sql = @sql + @groupnr		 
	 	
    if @tjfs=0
	   begin 

	   
--住院日表
	 select @sql = @sql + @cxnr
	        +' sum(case when '+@bhyhje+'="0"  then a.zje else a.zje-a.yhje end) 总金额 '  
			+' from VW_BRFYMXK_QXJS a(nolock) '
			+case when @tjfs = 0 then ' join ZY_BRJSK js(nolock) on a.jsxh = js.xh and js.ybjszt= 2 and js.jlzt in (1,2)    '
				  when @tjfs = 1 then '   ' END 
			+ ' left join YY_KSBMK c(nolock) on a.ksdm = c.id 
				left join YY_KSBMK d(nolock) on a.zxks = d.id 
				left join ZY_BQDMK f(nolock) on a.bqdm = f.id
				left join YY_ZGBMK e(nolock) on a.ysdm = e.id
				left join YY_KSBMK ss(nolock) on e.ks_id = ss.id 
               left join BQ_YS_YLZXX g(nolock) on a.ylxzdm=g.id
				join ZY_BRSYK p(nolock) on a.syxh = p.syxh 
				left join YY_YBFLK yb(nolock) on p.ybdm = yb.ybdm
				'		 
			select @sql = @sql + ' join YY_SFDXMK h(nolock) on a.dxmdm = h.id '
 
			if @yydm <> '-1'
			begin 
				select @sql = @sql  + case when @tjkj = 2 then ' join YY_JBCONFIG j(nolock) on d.yydm = j.id'			                           
				                           else ' join YY_JBCONFIG j(nolock) on c.yydm = j.id ' end
			end 

    --开始查询条件
			select @sql = @sql+
				 case when @tjfs = 0 then ' where js.jsrq  between ''' + @ksrq + ''' and ''' + @jsrq + ''' + ''24'' and  js.ybjszt = 2'
					  when @tjfs = 1 then ' where a.lrrq between ''' + @ksrq + ''' and ''' + @jsrq + ''' + ''24''' END  
    --开始过滤条件	 		  
			 select @sql = @sql + @gltj
    --开始group by			 
			 select @sql = @sql + @groupnr
  
 end

exec(@sql)

declare @cols nvarchar(max)

----统计口径为列，动态纵横转换
select @cols=isnull(@cols+',','')+'sum(case when xmlxid='''+REPLACE(xmlxid,' ','')+''' then zje end ) as '+QUOTENAME(xmlx) from #temp 
group by xmlxid,xmlx

set @sql ='select tjkjid 统计口径代码,tjkj 统计口径,'+@cols+' from #temp
group by tjkjid ,tjkj'

EXEC sp_executesql @sql

drop table #temp
```

