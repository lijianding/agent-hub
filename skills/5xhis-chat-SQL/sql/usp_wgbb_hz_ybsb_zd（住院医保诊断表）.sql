Text
---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

CREATE  proc [dbo].usp_wgbb_hz_ybsb_zd
@ksrq ut_rq8
,@jsrq ut_rq8
as
/*

 exec usp_wgbb_hz_ybsb_zd '20240101','20240105'
*/
select 
 convert(varchar(400),a.xh) 结算单据号	,
a.syxh medical_record_id	                   ---病案首页号	varchar2(50)	Y	与病案的关联编码（唯一性） 
,'H61060200375'       medical_code      --定点机构编码	medical_code	varchar2(50)	Y	医院码
,'延安市第三人民医院'         medical_name      --定点机构名称	medical_name	varchar2(200)	Y	医院名称
,b.certno             social_card       --社会保障卡号	social_card	varchar2(50)	Y	
,b.certno             card_id           --证件号码	card_id	varchar2(50)	Y	身份证统一转为18位，其他证件号不变
,b.psn_name           patient_name      --姓名	patient_name	varchar2(50)	Y	
,a.blh                hospital_no                             ---	住院号	varchar2(50)	Y	参保人在医院的住院号
,convert(varchar(250),'')                   company_name      --单位名称	company_name	varchar2(100)	Y	刷卡时所对应的所在单位
,case when b.insutype='310' then '职工基本医疗保险'  when  b.insutype='390' then '城乡居民基本医疗保险' else '其他' end    benefit_type --险种类型	benefit_type	varchar2(100)	Y	城镇职工、城乡居保或其他
,yllb.label                  medical_mode      --医疗类别	medical_mode	varchar2(100)	Y	普通门诊、门慢、门特、住院
,b.medfee_sumamt          money	----医疗总费用	NUMBER(8)	Y
,d.psn_no
,a.syxh 
into #temp
FROM ZY_BRJSK a(nolock)
left join YY_GZXYB_ZYJSXXJLK b (nolock) on a.xh=b.jsxh
left join ZY_BRSYK c(nolock)on a.syxh=c.syxh
left join YY_GZXYB_ZYJZJLK d(nolock) on d.jsxh=a.xh and a.syxh=d.syxh and b.mdtrt_id=d.mdtrt_id
left join YY_GZXYB_SJZD yllb (nolock)on yllb.value=d.med_type and yllb.type='MED_TYPE'
left join YY_GZXYB_SJZD clr_way (nolock)on clr_way.value=b.clr_way and yllb.type='CLR_WAY'
where a.jlzt=0 and a.ybjszt=2
and a.jsrq between @ksrq and @jsrq+'24'
and a.ybdm<>'201'
 
 update  a set a.company_name=b.emp_name from  #temp a, YY_GZXYB_INSUREINFO b 
 where a.psn_no=b.psn_no --and a.area_person_code=b.insuplc_admdvs

  select * into #TPATIENTVISIT from  [ZTBA].[bagl_java].dbo.[TPATIENTVISIT] WHERE FZYID in(select syxh from #temp )
  select * into #TOPERATION from  [ZTBA].[bagl_java].[dbo].[TOPERATION] a where  exists (select 1 from  #TPATIENTVISIT b where a.FPRN=b.FPRN and a.FTIMES=b.FTIMES)
  select * into #TDIAGNOSE  from  [ZTBA].[bagl_java].[dbo].[TDIAGNOSE] a where  exists (select 1 from  #TPATIENTVISIT b where a.FPRN=b.FPRN and a.FTIMES=b.FTIMES)


   
  select 
  case when FSEXBH='1' THEN '男' when FSEXBH='2' THEN '女' else  '其他' end sex  ---患者性别	varchar2(50)	Y	参保人性别
,a.FCURRADDR  address	                ---患者家庭住址	varchar2(200)	Y	参保人家庭住址
,a.FBIRTHDAY birthday	 -----患者出生日期	date	Y	参保人出生日期
,a.FRYDATE in_time	           ---      患者入院时间	date	N	精确到“时分秒”
,a.FCYDATE out_time	          ---   患者出院时间	date	N	精确到“时分秒”
,a.FRYDEPT division_in	      ---  患者入院科室	varchar2(200)	N	
,a.FZKDEPT division_switch1	          --转入科室1	varchar2(200)	Y	
,'' division_switch2	          --转入科室2	varchar2(200)	Y	
,'' division_switch3	          --转入科室3	varchar2(200)	Y	
,a.FCYDEPT division_out	          ---患者出院科室	varchar2(200)	Y	如只有一个科室，默认为出院科室
,b.FICDM   diagnose_code	    ---主要诊断编码	varchar2(200)	Y	病案出院诊断编码
,b.FJBNAME diagnose_name	    ---主要诊断名称	varchar2(200)	Y	病案出院诊断名称
,b1.FICDM   diagnose_code1	    ---副诊断编码1	varchar2(200)	Y	
,b1.FJBNAME diagnose_name1	    ---副诊断名称1	varchar2(200)	Y	
,b2.FICDM   diagnose_code2	    ---副诊断编码2	varchar2(200)	Y	
,b2.FJBNAME diagnose_name2	    ---副诊断名称2	varchar2(200)	Y	
,b3.FICDM   diagnose_code3	    ---副诊断编码3	varchar2(200)	Y	
,b3.FJBNAME diagnose_name3	    ---副诊断名称3	varchar2(200)	Y	
,b4.FICDM   diagnose_code4	    ---副诊断编码4	varchar2(200)	Y	
,b4.FJBNAME diagnose_name4	    ---副诊断名称4	varchar2(200)	Y	
,b5.FICDM   diagnose_code5	    ---副诊断编码5	varchar2(200)	Y	
,b5.FJBNAME diagnose_name5	    ---副诊断名称5	varchar2(200)	Y	
,b6.FICDM   diagnose_code6	    ---副诊断编码6	varchar2(200)	Y	
,b6.FJBNAME diagnose_name6	    ---副诊断名称6	varchar2(200)	Y	
,b7.FICDM   diagnose_code7	    ---副诊断编码7	varchar2(200)	Y	
,b7.FJBNAME diagnose_name7	    ---副诊断名称7	varchar2(200)	Y	
,b8.FICDM   diagnose_code8	  ---副诊断编码8	varchar2(200)	Y	
,b8.FJBNAME diagnose_name8	    ---副诊断名称8	varchar2(200)	Y	
,b9.FICDM   diagnose_code9	    ---副诊断编码9	varchar2(200)	Y	
,b9.FJBNAME diagnose_name9	    ---副诊断名称9	varchar2(200)	Y	
,b10.FICDM   diagnose_code10	---副诊断编码10	varchar2(200)	Y	
,b10.FJBNAME diagnose_name10	---副诊断名称10	varchar2(200)	Y	
,b11.FICDM   diagnose_code11	---副诊断编码11	varchar2(200)	Y	
,b11.FJBNAME diagnose_name11	---副诊断名称11	varchar2(200)	Y	
,b12.FICDM   diagnose_code12	---副诊断编码12	varchar2(200)	Y	
,b12.FJBNAME diagnose_name12	---副诊断名称12	varchar2(200)	Y	
,b13.FICDM   diagnose_code13	---副诊断编码13	varchar2(200)	Y	
,b13.FJBNAME diagnose_name13	---副诊断名称13	varchar2(200)	Y	
,b14.FICDM   diagnose_code14	---副诊断编码14	varchar2(200)	Y	
,b14.FJBNAME diagnose_name14	---副诊断名称14	varchar2(200)	Y	
,b15.FICDM   diagnose_code15	---副诊断编码15	varchar2(200)	Y	
,b15.FJBNAME diagnose_name15	---副诊断名称15	varchar2(200)	Y	
,c.FOPCODE operation_code	     ---主要手术编码	varchar2(200)	Y	
,c.FOP     operation_name	     ---主要手术名称	varchar2(200)	Y	
,c1.FOPCODE operation_code1	 ---其他手术编码1	varchar2(200)	Y	
,c1.FOP     operation_name1	 ---其他手术名称1	varchar2(200)	Y	
,c2.FOPCODE operation_code2	 ---其他手术编码2	varchar2(200)	Y	
,c2.FOP     operation_name2	 ---其他手术名称2	varchar2(200)	Y	
,c3.FOPCODE operation_code3	 ---其他手术编码3	varchar2(200)	Y	
,c3.FOP     operation_name3	 ---其他手术名称3	varchar2(200)	Y	
,c4.FOPCODE operation_code4	 ---其他手术编码4	varchar2(200)	Y	
,c4.FOP     operation_name4	 ---其他手术名称4	varchar2(200)	Y	
,c5.FOPCODE operation_code5	 ---其他手术编码5	varchar2(200)	Y	
,c5.FOP     operation_name5	 ---其他手术名称5	varchar2(200)	Y	
,c6.FOPCODE operation_code6	 ---其他手术编码6	varchar2(200)	Y	
,c6.FOP     operation_name6	 ---其他手术名称6	varchar2(200)	Y	
,c7.FOPCODE operation_code7	 ---其他手术编码7	varchar2(200)	Y	
,c7.FOP     operation_name7	 ---其他手术名称7	varchar2(200)	Y	
,c8.FOPCODE operation_code8	 ---其他手术编码8	varchar2(200)	Y	
,c8.FOP     operation_name8	 ---其他手术名称8	varchar2(200)	Y	
,c9.FOPCODE operation_code9	 ---其他手术编码9	varchar2(200)	Y	
,c9.FOP     operation_name9	 ---其他手术名称9	varchar2(200)	Y	
,c10.FOPCODE operation_code10	 ---其他手术编码10	varchar2(200)	Y	
,c10.FOP     operation_name10	 ---其他手术名称10	varchar2(200)	Y	
,FLYFS out_type  	             ---离院方式	varchar2(200)	Y	
,FCSTZ weight_birth	             ---新生儿出生体重	NUMBER(8)	Y	以“g”为单位
,FRYTZ weight_in	             ---新生儿入院体重	NUMBER(8)	Y	以“g”为单位
--money	医疗总费用	NUMBER(8)	Y	
,0 BM_hours	                       --呼吸机使用时长	NUMBER(8)	Y	小时
,'' ICU_type	                       --重症监护病房类型	varchar2(200)	Y	填写CCU、NICU、EICU、SICU、PICU、RICU，如未进入重症监护病房，则为空
,0 ICU_hours	                       --重症监护病房使用时长	NUMBER(8)	Y	小时
,FPHZDNUM  pathology_id	            ---病理号	varchar2(50)	N	
,a.FPHZD pathology_diagnose	                ---病理诊断	varchar2(2000)	N	
,a.FZYID syxh
INTO #BA
   from #TPATIENTVISIT a
   LEFT JOIN #TDIAGNOSE b  on a.FPRN=b.FPRN and a.FTIMES=b.FTIMES       and  b.FZDLX='1'  and  b.FPX='1'
   LEFT JOIN #TDIAGNOSE b1  on a.FPRN=b1.FPRN and a.FTIMES= b1.FTIMES  and  b1.FZDLX='2'  and  b1.FPX='1'
   LEFT JOIN #TDIAGNOSE b2  on a.FPRN=b2.FPRN and a.FTIMES= b2.FTIMES	and  b2.FZDLX='2' and  b2.FPX='2'
   LEFT JOIN #TDIAGNOSE b3  on a.FPRN=b3.FPRN and a.FTIMES= b3.FTIMES	and  b3.FZDLX='2' and  b3.FPX='3'
   LEFT JOIN #TDIAGNOSE b4  on a.FPRN=b4.FPRN and a.FTIMES= b4.FTIMES	and  b4.FZDLX='2' and  b4.FPX='4'
   LEFT JOIN #TDIAGNOSE b5  on a.FPRN=b5.FPRN and a.FTIMES= b5.FTIMES	and  b5.FZDLX='2' and  b5.FPX='5'
   LEFT JOIN #TDIAGNOSE b6  on a.FPRN=b6.FPRN and a.FTIMES= b6.FTIMES	and  b6.FZDLX='2' and  b6.FPX='6'
   LEFT JOIN #TDIAGNOSE b7  on a.FPRN=b7.FPRN and a.FTIMES= b7.FTIMES	and  b7.FZDLX='2' and  b7.FPX='7'
   LEFT JOIN #TDIAGNOSE b8  on a.FPRN=b8.FPRN and a.FTIMES= b8.FTIMES	and  b8.FZDLX='2' and  b8.FPX='8'
   LEFT JOIN #TDIAGNOSE b9  on a.FPRN=b9.FPRN and a.FTIMES= b9.FTIMES	and  b9.FZDLX='2' and  b9.FPX='9'
   LEFT JOIN #TDIAGNOSE b10 on a.FPRN=b10.FPRN and a.FTIMES=b10.FTIMES	and  b10.FZDLX='2' and  b10.FPX='10'
   LEFT JOIN #TDIAGNOSE b11 on a.FPRN=b11.FPRN and a.FTIMES=b11.FTIMES	and  b11.FZDLX='2' and  b11.FPX='11'
   LEFT JOIN #TDIAGNOSE b12 on a.FPRN=b12.FPRN and a.FTIMES=b12.FTIMES	and  b12.FZDLX='2' and  b12.FPX='12'
   LEFT JOIN #TDIAGNOSE b13 on a.FPRN=b13.FPRN and a.FTIMES=b13.FTIMES	and  b13.FZDLX='2' and  b13.FPX='13'
   LEFT JOIN #TDIAGNOSE b14 on a.FPRN=b14.FPRN and a.FTIMES=b14.FTIMES	and  b14.FZDLX='2' and  b14.FPX='14'
   LEFT JOIN #TDIAGNOSE b15 on a.FPRN=b15.FPRN and a.FTIMES=b15.FTIMES	and  b15.FZDLX='2' and  b15.FPX='15'
   LEFT JOIN #TDIAGNOSE bs on a.FPRN=bs.FPRN and a.FTIMES=bs.FTIMES	and  bs.FZDLX='s' and  bs.FPX='1'
   LEFT JOIN #TOPERATION c  on a.FPRN=c.FPRN  and a.FTIMES=c.FTIMES	and  c.FIFFSOP='0' and  c.FOPTIMES='1'
   LEFT JOIN #TOPERATION c1   on a.FPRN=c1 .FPRN  and a.FTIMES=c1 .FTIMES	and c1 .FIFFSOP='1' and c1 .FOPTIMES='2'
   LEFT JOIN #TOPERATION c2   on a.FPRN=c2 .FPRN  and a.FTIMES=c2 .FTIMES	and c2 .FIFFSOP='1' and c2 .FOPTIMES='3'
   LEFT JOIN #TOPERATION c3   on a.FPRN=c3 .FPRN  and a.FTIMES=c3 .FTIMES	and c3 .FIFFSOP='1' and c3 .FOPTIMES='4'
   LEFT JOIN #TOPERATION c4   on a.FPRN=c4 .FPRN  and a.FTIMES=c4 .FTIMES	and c4 .FIFFSOP='1' and c4 .FOPTIMES='5'
   LEFT JOIN #TOPERATION c5   on a.FPRN=c5 .FPRN  and a.FTIMES=c5 .FTIMES	and c5 .FIFFSOP='1' and c5 .FOPTIMES='6'
   LEFT JOIN #TOPERATION c6   on a.FPRN=c6 .FPRN  and a.FTIMES=c6 .FTIMES	and c6 .FIFFSOP='1' and c6 .FOPTIMES='7'
   LEFT JOIN #TOPERATION c7   on a.FPRN=c7 .FPRN  and a.FTIMES=c7 .FTIMES	and c7 .FIFFSOP='1' and c7 .FOPTIMES='8'
   LEFT JOIN #TOPERATION c8   on a.FPRN=c8 .FPRN  and a.FTIMES=c8 .FTIMES	and c8 .FIFFSOP='1' and c8 .FOPTIMES='9'
   LEFT JOIN #TOPERATION c9   on a.FPRN=c9 .FPRN  and a.FTIMES=c9 .FTIMES	and c9 .FIFFSOP='1' and c9 .FOPTIMES='10'
   LEFT JOIN #TOPERATION c10  on a.FPRN=c10.FPRN  and a.FTIMES=c10.FTIMES	and c10.FIFFSOP='1' and c10.FOPTIMES='11' 
  
  SELECT 
  结算单据号	,--	关联医保住院结算主单的结算单据号
hospital_no 住院号	,--	患者的住院编号
diagnose_code 出院主诊断编码	,--	出院主诊断的编码
diagnose_name 出院主诊断名称	,--	出院主诊断的名称
diagnose_code1  出院副诊断编码_1	,--	第一出院副诊断的编码
diagnose_name1  出院副诊断名称_1	,--	第一出院副诊断的名称
diagnose_code2  出院副诊断编码_2	,--	第二出院副诊断的编码
diagnose_name2  出院副诊断名称_2	,--	第二出院副诊断的名称
diagnose_code3  出院副诊断编码_3	,--	第三出院副诊断的编码
diagnose_name3  出院副诊断名称_3	,--	"第三出院副诊断的名称"
diagnose_code4  出院副诊断编码_4	,--	第四出院副诊断的编码
diagnose_name4  出院副诊断名称_4	,--	第四出院副诊断的名称
diagnose_code5  出院副诊断编码_5	,--	第五出院副诊断的编码
diagnose_name5  出院副诊断名称_5	,--	第五出院副诊断的名称
diagnose_code6  出院副诊断编码_6	,--	第六出院副诊断的编码
diagnose_name6  出院副诊断名称_6	,--	第六出院副诊断的名称
diagnose_code7  出院副诊断编码_7	,--	第七出院副诊断的编码
diagnose_name7  出院副诊断名称_7	,--	第七出院副诊断的名称
diagnose_code8  出院副诊断编码_8	,--	第八出院副诊断的编码
diagnose_name8  出院副诊断名称_8	,--	第八出院副诊断的名称
diagnose_code9  出院副诊断编码_9	,--	第九出院副诊断的编码
diagnose_name9  出院副诊断名称_9	,--	第九出院副诊断的名称
diagnose_code10 出院副诊断编码_10	,--	第十出院副诊断的编码
diagnose_name10 出院副诊断名称_10	,--	"第十出院副诊断的名称"
diagnose_code10 出院副诊断编码_11	,--	第十一出院副诊断的编码
''出院副诊断名称_11	,--	第十一出院副诊断的名称
''出院副诊断编码_12	,--	第十二出院副诊断的编码
''出院副诊断名称_12	,--	第十二出院副诊断的名称
''出院副诊断编码_13	,--	第十三出院副诊断的编码
''出院副诊断名称_13	,--	第十三出院副诊断的名称
''出院副诊断编码_14	,--	第十四出院副诊断的编码
''出院副诊断名称_14	,--	第十四出院副诊断的名称
''出院副诊断编码_15	,--	第十五出院副诊断的编码
''出院副诊断名称_15	--	第十五出院副诊断的名称

   FROM #temp a
  left join #BA b on a.syxh=b.syxh
  




完成时间: 2026-04-22T12:21:18.0361917+08:00
