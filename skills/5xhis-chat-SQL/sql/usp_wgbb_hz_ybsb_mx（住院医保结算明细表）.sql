Text
---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
CREATE proc usp_wgbb_hz_ybsb_mx
@ksrq ut_rq16,
@jsrq ut_rq16
as

--exec  usp_wgbb_hz_ybsb_mx '20250101','20260130'
----汉中医保数据上报 sjl
select 
ybfy.idm,
		 ybfy.xh as ybxh,
		 ybfy.dyxh as fymxxh,
		 ybfy.ypdm as  ypdm,
		 ybfy.dxmdm ,
		 fy.qqxh ,
        
 convert(varchar(400),js.xh) 结算单据号	,--	关联医保住院结算主单的结算单据号	
sy.blh 住院号	,--	患者的住院编号	
'H61060200375' 医疗机构编码	,--	医疗机构的唯一编码	
'延安市第三人民医院' 医疗机构名称	,--	医疗机构的名称	
convert(varchar(200),cyks.id)出院科室编码	,--	出院科室的编码	
convert(varchar(200),cyks.id) 出院科室名称	,--	出院科室的名称	
 convert(varchar(500), isnull(cyzd.zdmc,jz.dscg_maindiag_name))出院诊断名称	,--	出院诊断的名称	
 convert(varchar(200),insu.label) 费用类别	,--	费用的类别	
convert(varchar(200),kdys.name) 开单医生	,--	开单医生的姓名	
 CONVERT(varchar(200),kd.name) 开单科室	,--	开单科室的名称	
 CONVERT(varchar(200),zx.name)  执行科室	,--	执行科室的名称	
 SUBSTRING(ybfy.zxrq,1,4)+'-'+SUBSTRING(ybfy.zxrq,5,2)+'-'+SUBSTRING(ybfy.zxrq,7,2)+' '+SUBSTRING(ybfy.zxrq,9,8) 记账时间	,--	费用记账时间	
 convert(varchar(200),ybfy.ypdm) 医院项目编码	,--	医院内部项目编码	
 convert(varchar(200),ybfy.ypmc)医院项目名称	,--	医院内部项目名称	
 CONVERT(varchar(200),'') 医保项目编码	,--	医保项目编码	
CONVERT(varchar(200),ybfy.ypmc) 医保项目名称	,--	医保项目名称	
 CONVERT(varchar(200),ybfy.ypgg) 规格	,--	项目规格	
 convert(decimal(16,2),ybfy.ypdj)单价	,--	项目单价	
convert(decimal(16,2),ybfy.ypsl)数量	,--	项目数量	
 convert(decimal(16,2),ybfy.zje) 金额	,--	项目金额	
''医保实际支付金额	,--	医保实际支付的金额	
convert(varchar(200),'')支付类别	,--	支付的类别	
''项目使用日期	,--	项目使用的日期	
	 SUBSTRING(js.jsrq,1,4)+'-'+SUBSTRING(js.jsrq,5,2)+'-'+SUBSTRING(js.jsrq,7,2)+' '+SUBSTRING(js.jsrq,9,8) 结算日期	,--	医保结算日期	
''医保范围内金额	--	医保范围内的金额	
into #hzmx

from  ZY_BRSYK sy(nolock) join  ZY_BRJSK js(nolock) on sy.syxh=js.syxh
                          join  YY_GZXYB_ZYJZJLK jz(nolock) on js.xh=jz.jsxh and jz.syxh=js.syxh
						  join  YY_GZXYB_ZYJSXXJLK ybjs(nolock) on  jz.jsxh=ybjs.jsxh and jz.syxh=ybjs.syxh
						  join  VW_BRFYMXK fy(nolock) on sy.syxh=fy.syxh
						  JOIN  YY_GZXYB_ZYFYMXK ybfy(nolock) on fy.syxh=ybfy.syxh and fy.xh=ybfy.dyxh
						  left join YY_KSBMK zx(nolock) on fy.zxks=zx.id
						  left join YY_KSBMK kd(nolock) on fy.ksdm=kd.id
						   left join YY_ZGBMK kdys(nolock) on fy.ysdm=kdys.id
						   left join YY_KSBMK cyks(nolock) on sy.ksdm=cyks.id
						  left join YY_SFDXMK dx(nolock) on ybfy.dxmdm=dx.id
						    left join VW_BRZDQK cyzd(nolock) on sy.syxh=cyzd.syxh and cyzd.zdlb=2 and cyzd.zdlx=0
						  left join YY_GZXYB_SJZD  insu(nolock) on ybjs.insutype=insu.value and  insu.type='INSUTYPE'
where  js.jlzt=0 and js.ybjszt=2
and js.jsrq between @ksrq and @jsrq+'24'
and js.ybdm<>'201'
order by js.xh

   --医保码
     update  a set  a.医保项目编码=b.dydm_gzxyb  from  #hzmx a,YK_YPCDMLK b(nolock)  where a.idm=b.idm

     update  a set  a.医保项目编码=b.dydm_gzxyb  from  #hzmx a,YY_SFXXMK b(nolock)  where a.医院项目编码=b.id

	 --甲乙类\自付比例
	 update  a  set  
	 a.支付类别=case when b.chrgitm_lv='01' then '甲类'
	                      when b.chrgitm_lv='02' then '乙类'
						  when b.chrgitm_lv='03' then '丙类' end
	 from  #hzmx a,YY_GZXYB_ZYFYMXJGJLK b(nolock) where a.结算单据号=b.jsxh and a.ybxh=b.feedetl_sn










 select 
 结算单据号,住院号,医疗机构编码,医疗机构名称,出院科室编码,出院科室名称,出院诊断名称,费用类别,开单医生,开单科室,执行科室,记账时间,
 医院项目编码,医院项目名称,医保项目编码,医保项目名称,规格,单价,数量,金额,医保实际支付金额,支付类别,项目使用日期,结算日期,医保范围内金额

from #hzmx 




 drop table #hzmx



