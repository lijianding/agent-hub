Text
---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

create  proc [dbo].usp_wgbb_hz_mz
@ksrq ut_rq8
,@jsrq ut_rq8
as
/*

 exec usp_wgbb_hz_ybsb_zd '20240101','20240105'
*/
select  

'H61060200375'  HOSPITAL_ID	,--	医疗机构编码
'延安市第三人民医院' HOSPITAL_NAME	,--	医疗机构名称
js.sjh HISID	,--	结算单据号
'2'P_LEVEL	,--	医保结算等级
 SUBSTRING(js.sfrq,1,4)+'-'+SUBSTRING(js.sfrq,5,2)+'-'+SUBSTRING(js.sfrq,7,2)+' '+SUBSTRING(js.sfrq,9,8) BILL_DATE	,--	结算日期
SUBSTRING(js.sfrq,1,4) YEAR	,--	结算年份
SUBSTRING(js.sfrq,5,2) MONTH	,--	结算月份
jz.psn_no  PATIENT_ID	,--	个人编码
convert(varchar(200),ybjs.certno)  SOCIAL_ID	,--	患者社会保障号码
insu.label  BENEFIT_TYPE	,--	险种类型
yllb.label  BENEFIT_GROUP_ID	,--	人员类别
js.blh  MZH	,--	门诊号
 js.ksdm ADMISSION_DEPT_ID	,--	就诊科室编码
 ks.name ADMISSION_DEPT_NAME	,--	就诊科室名称
 (select top 1 ysdm from   VW_MZCFK cf(nolock) where js.sjh=cf.jssjh   )  DOCTOR_ID	,--	医师编码
 (select top 1 cfys.name from   VW_MZCFK cf(nolock) ,YY_ZGBMK cfys  where js.sjh=cf.jssjh  and cf.ysdm=cfys.id  ) DOCTOR_NAME	,--	医师名称
 js.sfzh  ID_CARD	,--	身份证号
xx.sex  PATIENT_GENDER	,--	患者性别
xx.birth PATIENT_BIRTHDAY	,--	患者出生日期
replace(ybjs.age,'.00','')  PATIENT_AGE	,--	患者年龄
 yllb.label  CLAIM_TYPE	,--	就医类型
--IF_LOCAL_FLAG	,--	异地标志
 SUBSTRING(js.sfrq,1,4)+'-'+SUBSTRING(js.sfrq,5,2)+'-'+SUBSTRING(js.sfrq,7,2)+' '+SUBSTRING(js.sfrq,9,8)  ADMISSION_DATE	,--	就诊日期
 convert(varchar(200),  (select top 1 zddm from   VW_SF_YS_MZBLZDK zd(nolock) where js.ghxh=zd.ghxh  and  zdlx=0))  OUTPATIENT_DISEASE_ID	,--	诊断编码
convert(varchar(500), (select top 1 zdmc from   VW_SF_YS_MZBLZDK zd(nolock) where js.ghxh=zd.ghxh  and  zdlx=0) ) ADMISSION_DISEASE_NAME	,--	诊断名称
 js.zje TOTAL_AMOUNT	,--	医疗总费用
convert(decimal(16,2),ybjs.hifp_pay)  BMI_PAY_AMOUNT	,--	基本统筹支付
 convert(decimal(16,2),ybjs.psn_cash_pay) CASH	,--	现金支付
  convert(decimal(16,2),ybjs.acct_pay) SELF_PAY_AMOUNT	,--	个人账户支付
 convert(decimal(16,2),ybjs.inscp_scp_amt) BMI_CONVERED_AMOUNT	,--	符合基本医疗保险的费用
''HOSPITAL_AREA	,--	院区
'0'MEDICAL_INSURANCE_FLAG	,--	医保结算与非医保结算标志
''REFUND_FLAG_TYPE	,--	退费标识
''REFUND_HISID	--	退费冲销原结算单据号

 into #hzb
from    VW_MZBRJSK js(nolock) join YY_GZXYB_MZJZJLK jz(nolock) on js.sjh=jz.jssjh
                              join YY_GZXYB_MZJSXXJLK ybjs(nolock) on jz.jssjh=ybjs.sjh
							  join SF_BRXXK xx(nolock) on js.patid=xx.patid
							  left join YY_GZXYB_SJZD  insu(nolock) on ybjs.insutype=insu.value and  insu.type='INSUTYPE'
							  LEFT JOIN YY_GZXYB_SJZD  yllb(nolock) on ybjs.med_type=yllb.value and  yllb.type='MED_TYPE' and yllb.jlzt=0
							  left join YY_KSBMK ks(nolock) on js.ksdm=ks.id
							--  left join VW_MZCFK cf(nolock) on js.sjh=cf.jssjh
							--  left join YY_ZGBMK zg(nolock) on cf.ysdm=zg.id
							  left join  YY_GZXYB_YBQH tc(nolock) on jz.insuplc_admdvs=tc.ADMDVS
where js.sfrq between   @ksrq and  @jsrq +'24'
and ybjszt=2 and js.jlzt=0
and js.ybdm<>1


select  * from   #hzb


