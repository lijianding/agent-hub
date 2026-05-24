CREATE
proc usp_wgbb_hz_ybsb_mx_mz
@ksrq  ut_rq8,
@jsrq ut_rq8

as



select  
cfmx.cd_idm,
				cfmx.ypdm,
				cfmx.hjmxxh,
				cfmx.dxmdm,
				cfmx.xh as cfxh,


'H61060200375'  HOSPITAL_ID	,--	医疗机构编码
'延安市第三人民医院'  HOSPITAL_NAME	,--	医疗机构名称
js.sjh  HISID	,--	结算单据号
jz.psn_no   PATIENT_ID	,--	个人编码
 CONVERT(varchar(200),kd.id)  DISCHARGE_DEPT_ID	,--	开单科室编码
 CONVERT(varchar(200),kd.name) DISCHARGE_DEPT_NAME	,--	开单科室名称
 SUBSTRING(cf.lrrq,1,4)+'-'+SUBSTRING(cf.lrrq,5,2)+'-'+SUBSTRING(cf.lrrq,7,2)+' '+SUBSTRING(cf.lrrq,9,8) BILLING_TIME	,--	项目开单时间
 CONVERT(varchar(200),zx.id) EXCUTE_DEPT_ID	,--	执行科室编码
  CONVERT(varchar(200),zx.name) EXCUTE_DEPT_NAME	,--	执行科室名称
 SUBSTRING(js.sfrq,1,4)+'-'+SUBSTRING(js.sfrq,5,2)+'-'+SUBSTRING(js.sfrq,7,2)+' '+SUBSTRING(js.sfrq,9,8) USAGE_DATE	,--	项目执行时间
 CONVERT(varchar(200),zg.id)DOCTOR_ID	,--	开单医师编码
 CONVERT(varchar(200),zg.name)DOCTOR_NAME	,--	开单医师姓名
SUBSTRING(js.sfrq,1,4)+'-'+SUBSTRING(js.sfrq,5,2)+'-'+SUBSTRING(js.sfrq,7,2)+' '+SUBSTRING(js.sfrq,9,8) BILL_DATE	,--	结算日期
 convert(varchar(600),cf.xh) PRESCRIPTION	,--	处方号
--P_CATEGORY	,--	费用类别
 convert(varchar(200),cfmx.ypdm) ITEM_ID_HOSP	,--	医院项目编码
 convert(varchar(200),cfmx.ypmc) ITEM_NAME_HOSP	,--	医院项目名称
 CONVERT(varchar(200),'')  ITEM_ID	,--	医保项目编码
 CONVERT(varchar(200),'')  ITEM_NAME	,--	医保项目名称
 cfmx.ypgg DRUG_SPEC	,--	规格
''DOSAGE_FORM	,--	剂型
cfmx.ypdw PACKAGE_UNIT	,--	计价单位
CAST((cfmx.ylsj-cfmx.yhdj)cfmx.dwxscfmx.ykxs AS NUMERIC(16,2))  UNIT_PRICE	,--	单价
CAST(cfmx.ypslcfmx.cftscfmx.dwxs AS decimal(16,2)) NUM	,--	数量
convert(decimal(16,2),cfmx.zje)  COST	,--	金额
0 SELF_PAY_LIMIT	,--	拒付金额
convert(decimal(16,2),cfmx.zje) BMI_CONVERED_AMOUNT	,--	医保范围内金额
CONVERT(varchar(30),'')P_TYPE	,--	支付类别
CONVERT(varchar(30),'')P_TYPE_PCT	,--	报销比例
''REFUND_FLAG_TYPE	,--	处方退费标识
''REFUND_HISID	--	退费冲销原结算单据号
 into #hzmx
from    VW_MZBRJSK js(nolock) join YY_GZXYB_MZJZJLK jz(nolock) on js.sjh=jz.jssjh
                              join YY_GZXYB_MZJSXXJLK ybjs(nolock) on jz.jssjh=ybjs.sjh
							  join SF_BRXXK xx(nolock) on js.patid=xx.patid
							  join VW_MZCFK cf(nolock) on js.sjh=cf.jssjh
							  join VW_MZCFMXK cfmx(nolock) on cf.xh=cfmx.cfxh
							  left join YY_SFDXMK dxm(nolock) on cfmx.dxmdm=dxm.id
							  left join YK_YPCDMLK cd(nolock) on cfmx.cd_idm=cd.idm
							  left join YK_YPJXK jx(nolock) on cd.jxdm=jx.id
							  left join YY_ZGBMK zg(nolock) on cf.ysdm=zg.id
							  left join YY_KSBMK zx(nolock) on cf.yfdm=zx.id
							  left join YY_KSBMK kd(nolock) on cf.ksdm=kd.id

where js.sfrq between  @ksrq and   @jsrq+'24'
and ybjszt=2 and js.jlzt=0
and js.ybdm1
and ghsfbz=1


--更新医保代码
update  a set  a.ITEM_ID=b.dydm_gzxyb ,a.ITEM_NAME=b.ypmc from  #hzmx a,YK_YPCDMLK b where a.cd_idm=b.idm
update  a set  a.ITEM_ID=b.dydm_gzxyb ,  a.ITEM_NAME=b.name from #hzmx a,YY_SFXXMK b where a.ypdm=b.id
--耗材代码


 --甲乙类、自付比例
 update a set  a.P_TYPE_PCT=b.selfpay_prop,a.P_TYPE=case when b.chrgitm_lv='01' then '甲类'
	                      when b.chrgitm_lv='02' then '乙类'
						  when b.chrgitm_lv='03' then '丙类' end
 from  #hzmx a join YY_GZXYB_MZCFJGJLK b(nolock) on a.HISID=b.sjh and a.cfxh=b.feedetl_sn


select 
HOSPITAL_ID,HOSPITAL_NAME,HISID,PATIENT_ID,DISCHARGE_DEPT_ID,DISCHARGE_DEPT_NAME,BILLING_TIME,
EXCUTE_DEPT_ID,EXCUTE_DEPT_NAME,USAGE_DATE,DOCTOR_ID,DOCTOR_NAME,BILL_DATE,PRESCRIPTION,ITEM_ID_HOSP,ITEM_NAME_HOSP,ITEM_ID,
ITEM_NAME,DRUG_SPEC,DOSAGE_FORM,PACKAGE_UNIT,UNIT_PRICE,NUM,COST,SELF_PAY_LIMIT,BMI_CONVERED_AMOUNT,P_TYPE,P_TYPE_PCT,
REFUND_FLAG_TYPE,REFUND_HISID

from   #hzmx 


 drop table #hzmx


完成时间 2026-04-22T121908.9136227+0800
