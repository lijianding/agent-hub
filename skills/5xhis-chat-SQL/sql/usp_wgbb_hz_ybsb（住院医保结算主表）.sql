CREATE proc usp_wgbb_hz_ybsb
@ksrq ut_rq16,
@jsrq ut_rq16
as

--exec  usp_wgbb_hz_ybsb '2023010100:00:00','2025010100:00:00'
----汉中医保数据上报 sjl
select  
sy.syxh  syxh,
 convert(varchar(200),js.xh)  结算单据号	,--	唯一标识结算单据的编号
'H61060200375'  医疗机构编码	,--	医疗机构的唯一编码
'延安市第三人民医院' 医疗机构名称	,--	医疗机构的名称
'二级' 医保结算等级	,--	医保结算的等级
 convert(varchar(200),sy.blh)  住院号	,--	患者的住院编号
 convert(varchar(200),sy.blh)  病案号	,--	患者的病案编号
	 '住院'   医疗类别	,--	医疗服务的类别
 convert(varchar(200),insu.label)  险种类型	,--	医保险种类型
convert(varchar(200),yllb.label)  人员类型	,--	参保人员类型
''特殊患者标识	,--	特殊患者的标识
convert(varchar(200),ks.name) 出院科室	,--	患者出院科室
convert(varchar(200),ybjs.psn_name)  患者姓名	,--	患者的姓名
 convert(varchar(200),sy.sex) 患者性别	,--	患者的性别
convert(varchar(200),ybjs.certno)  身份证号	,--	患者的身份证号码
convert(varchar(200),jz.psn_no)    个人编码	,--	患者的个人医保编码
 convert(varchar(200), sy.birth) 患者出生日期	,--	患者的出生日期
convert(int,ybjs.age)  患者年龄	,--	患者的年龄
 convert(varchar(100),tc.ADMDVS_NAME)患者现住址	,--	患者的现住址
  convert(int,  case when js.zyts='0' then 1 else js.zyts end )住院天数	,--	患者的住院天数
convert(varchar(200), isnull( ryzd.zddm,jz.dscg_maindiag_code))入院诊断编码	,--	入院诊断的编码
  convert(varchar(500), isnull(ryzd.zdmc,jz.dscg_maindiag_name))入院诊断名称	,--	入院诊断的名称
 convert(varchar(200),isnull(cyzd.zddm,jz.dscg_maindiag_code))出院诊断编码	,--	出院诊断的编码
 convert(varchar(500), isnull(cyzd.zdmc,jz.dscg_maindiag_name))出院诊断名称	,--	出院诊断的名称
 convert(varchar(500), isnull(cyzd.zdmc,jz.dscg_maindiag_name)) 主要诊断名称	,--	主要诊断的名称
 convert(decimal(16,2),js.zje)  医疗总费用	,--	医疗总费用
 convert(decimal(16,2),ybjs.hifp_pay)基本统筹支付	,--	基本统筹支付金额
convert(decimal(16,2),hifmi_pay) 大病保险	,--	大病保险支付金额
  convert(decimal(16,2),ybjs.maf_pay) 医疗救助	,--	医疗救助金额
 convert(decimal(16,2),ybjs.cvlserv_pay)公务员医疗补助	,--	公务员医疗补助金额
  convert(decimal(16,2),0)  大额补充保险金额	,--	大额补充保险金额  大额补充
 convert(decimal(16,2),ybjs.psn_cash_pay)  个人现金支付	,--	个人现金支付金额
 convert(decimal(16,2),ybjs.acct_pay)个人账户支付	,--	个人账户支付金额
convert(decimal(16,2),0)个人自付	,--	个人自付金额
convert(decimal(16,2),0) 个人自费	,--	个人自费金额
 convert(decimal(16,2),ybjs.inscp_scp_amt) 符合基本医疗保险的费用	,--	符合基本医疗保险的费用金额
 SUBSTRING(sy.rqrq,1,4)+'-'+SUBSTRING(sy.rqrq,5,2)+'-'+SUBSTRING(sy.rqrq,7,2)+' '+SUBSTRING(sy.rqrq,9,8) 入院日期	,--	患者入院日期
 SUBSTRING(sy.cqrq,1,4)+'-'+SUBSTRING(sy.cqrq,5,2)+'-'+SUBSTRING(sy.cqrq,7,2)+' '+SUBSTRING(sy.cqrq,9,8)出院日期	,--	患者出院日期
	 convert(varchar(12), SUBSTRING(js.jsrq,1,4)+'-'+SUBSTRING(js.jsrq,5,2) )结算日期	,--	医保结算日期
convert(varchar(200),ks.name)  患者入院科室	,--	患者入院科室
convert(varchar(200),ks.name)  患者出院科室	,--	患者出院科室
 convert(varchar(200), cyfs.name) 离院方式	,--	患者离院方式
 convert(varchar(200),'')  次要诊断	,--	患者的次要诊断信息
''报销比例	--	医保报销比例
 into  #hzb
from  ZY_BRSYK sy(nolock) join  ZY_BRJSK js(nolock) on sy.syxh=js.syxh
                          join  YY_GZXYB_ZYJZJLK jz(nolock) on js.xh=jz.jsxh and jz.syxh=js.syxh
						  join  YY_GZXYB_ZYJSXXJLK ybjs(nolock) on  jz.jsxh=ybjs.jsxh and jz.syxh=ybjs.syxh
						  left join YY_GZXYB_SJZD  insu(nolock) on ybjs.insutype=insu.value and  insu.type='INSUTYPE'
						  LEFT JOIN YY_GZXYB_SJZD  yllb(nolock) on ybjs.med_type=yllb.value and  yllb.type='MED_TYPE'
						  left join VW_BRZDQK ryzd(nolock) on sy.syxh=ryzd.syxh and ryzd.zdlb=1 and ryzd.zdlx=0
						  left join VW_BRZDQK cyzd(nolock) on sy.syxh=cyzd.syxh and cyzd.zdlb=2 and cyzd.zdlx=0
						  left join YY_KSBMK ks(nolock) on sy.ksdm=ks.id
						  left join YY_ZGBMK zg(nolock) on sy.ysdm=zg.id
						  left join  YY_GZXYB_YBQH tc(nolock) on jz.insuplc_admdvs=tc.ADMDVS
					--	  left join ZY_BRXXK xx(nolock) on sy.blh=xx.blh and sy.patid=xx.patid
						  left join ZYB_CYFSK cyfs(nolock) on sy.cyfs=cyfs.id

where  js.jlzt=0 and js.ybjszt=2
and js.jsrq between   @ksrq and @jsrq
and js.ybdm not in ('201')
order by js.xh




--处理诊断描述
	select  a.syxh,zdmc=(stuff((select '；' + zdmc 
from VW_BRZDQK(nolock) where syxh = 
    a.syxh and zdlb=2  for xml path('')),1,1,'')) 
	into #zdmc  --诊断描述
    from VW_BRZDQK a(nolock)  join ZY_BRJSK js(nolock) on a.syxh=js.syxh
	where  js.ybjszt=2 and js.jlzt=0 and js.jsrq between @ksrq and @jsrq
 
	group by a.syxh


	 update  a set  a.次要诊断=b.zdmc  from #hzb a,#zdmc b where a.syxh=b.syxh

	 --update  a  set in_hosp_diagnosis_code=zd.zddm,in_hosp_diagnosis_name=zd.zdmc
	 --from #hzb a,VW_BRZDQK zd(nolock) where a.visit_no=zd.syxh and zd.zdlb=0 and zd.zdlx=0  and ISNULL(a.in_hosp_diagnosis_code,'')=''

    
   --更新电话 住址
     UPDATE  a  set  患者现住址=ba.XZZSF+ba.XZZCS+ba.XZZXQ+ba.XZZXXDZ
	 from  #hzb a join  CIS.CISDB.dbo.CPOE_BRSYK sy with(NOLOCK) on a.syxh=sy.SYXH
	                                join  CIS.CISDB.dbo.EMR_CPOE_BA_SYK ba with(NOLOCK) on sy.EMRXH=ba.EMRXH



 
		 select *
	 from  #hzb



	 drop table  #hzb
	 drop table  #zdmc



完成时间: 2026-04-22T12:19:52.8285482+08:00
