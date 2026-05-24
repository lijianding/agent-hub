
CREATE  PROC usp_gjxyb_ybxxcx_mz ---------------国家新医保---医保信息查询    
(    
@ksrq ut_rq8,    
@jsrq ut_rq8    
)    
as    
set nocount on    
/*       
exec usp_gjxyb_ybxxcx_mz '20211001','20211030'    
    
  
*/    
    
select a.*,c.sex,0 as xsjsbz into #VW_MZBRJSK   -------------考虑性能，尽量减少正式业务表的读取次数，数据直接插入临时表    
from VW_MZBRJSK a (nolock)   inner join YY_YBFLK b (nolock) on a.ybdm=b.ybdm    
inner join SF_BRXXK c (nolock) on a.patid=c.patid    
where a.ybjszt='2' and a.sfrq between @ksrq and @jsrq+'24'     
and a.jlzt in ('0','1','2')    
and b.ybjkid in ('10') --------------------医院统一接口id是10，也可根据现场实际情况修改    
union all   
select a.*,c.sex,1 as xsjsbz  -------------考虑性能，线上医保收费  
from VW_MZBRJSK a (nolock)   inner join YY_YBFLK b (nolock) on a.ybdm=b.ybdm  
inner join SF_BRXXK c (nolock) on a.patid=c.patid  
where a.ybjszt='2' and a.sfrq between @ksrq and @jsrq+'24'   
and a.jlzt in ('0','1','2')  
and exists (  
select 1 from YY_PAYDETAILK c (nolock)   
where c.zfzt=1 and c.patid=a.patid and c.paytype='15' and c.jlzt in (0,1,2) and a.sjh=c.sjh   
)   
-------------------------------------------给#VW_MZBRJSK创建索引，优化性能    
create index index_01 on #VW_MZBRJSK (patid)     
include (sjh,cardno)    
-------------------------------------------把金额明细库的数据插入到临时表    
select * into  #VW_MZJEMXK     
from VW_MZJEMXK where jssjh in (select sjh from #VW_MZBRJSK)    
-------------------------------------------给金额明细库创建临时表索引    
create index index_02 on #VW_MZJEMXK (jssjh)    
include (lx)     
---------------------------------------------对其他支出进行基金拆项    
create table #jjfx    
(    
patid varchar(40),    
jsxh varchar(40),    
paytype varchar(40), -------------支付类型    
paymoney money     ---------------支付金额    
)     
--------------------结算收费    
insert into #jjfx (patid,jsxh,paytype,paymoney)    
select a.patid,a.sjh,fund_pay_type,fund_payamt from #VW_MZBRJSK a (nolock) inner join YY_GZXYB_MZJSJJFXJLK b (nolock) on  a.sjh=b.sjh    
where a.jlzt in (0,1) and b.fund_pay_type     
in ('640104','620100','99999770')-------------(640104:建国前老党员）(620100:特惠保险支出)(99999770:临沂保)---------根据医保返回实际情况修改    
------------------结算退费    
union all    
select a.patid,a.sjh,fund_pay_type,-fund_payamt from #VW_MZBRJSK a (nolock) inner join YY_GZXYB_MZJSJJFXJLK b (nolock) on  a.tsjh=b.sjh    
where a.jlzt in (2) and b.fund_pay_type     
in ('640104','620100','99999770')-------------(640104:建国前老党员，）(620100:特惠保险支出)(99999770:临沂保)---------根据医保返回实际情况修改----------    
-----------------------    
create index index_04 on #jjfx (patid)    
include (jsxh)     
-------------------------------------------统一口径，所有的数据集全部归纳放到临时表#temp1中    
create table #temp1    
(    
jsczyh varchar(20),   -------------结算操作员    
patid varchar(20),   -------------患者ID    
cardno varchar(30),  --------------患者卡号    
hzxm varchar(40),-----------------患者姓名    
sex varchar(40),-----------------性别    
ksdm varchar(40),-----------------科室代码    
jsrq  varchar(20) null,------------结算日期    
rylb varchar(20) null,    --------------人员类别    
yllb varchar(20) null,   ---------------医疗类别    
jzid varchar(40) null,   ---------------就诊ID    
rybh varchar(100) null, ----------------人员编号    
zjbh varchar(40) null, -----------------证件编号    
tcqh varchar(30) null, -----------------参保地统筹区划    
jzpzlx varchar(30) null, ---------------就诊凭证类型    
xzlx varchar(40) null,  ----------------险种类型    
hiszje money,     ---------------his结算总金额    
srje money,      ---------------his结算舍入金额    
zfje money,      ---------------his结算自费金额    
yhje money,      ---------------优惠金额    
ybjszje money,     --------------医保结算总金额    
xszfzje money,    ---------------线上支付总金额  
xsgzzc money,    ---------------线上个账支出  
xsjjtc money,    ---------------线上基金统筹  
xsxjzc money,    ----------------线上现金支出  
xsxjzffs varchar(20), ---------------线上现金支付方式  
qzfje money,      -------------------全自费金额    
cxjzfje money,      -------------------超限价自费费用    
xxzfje money,      --------------------先行自付金额    
ybtcje money,   ---------------医保统筹金额    
gwyylbz money, ---------------公务员医疗补助    
qybcjj money,  ----------------企业补偿基金    
jmdbbxzjzc money, ------------居民大病保险资金支出    
zgdeylbz money,  -------------职工大额医疗费用补助基金支出    
yljz  money,  -----------------医疗救助基金支出    
qtzc money,   ----------------其他支出    
grzhzc money, -----------------个人账户支出    
grxjzc money, -----------------个人现金支出    
grgjzhzc money, ---------------个人共济共济支付金额    
scryylbzjjzc money, ------------伤残人员医疗保障基金支出    
poszhzc money,   ----------------pos账号支付    
ynecjmje money,   ----------------实际院内二次减免金额    
fhzcfwnje   money,----------------符合政策范围内金额    
yljgjm money ,--------------------医疗机构减免    
jlzt varchar(20), -----------------记录状态，    
bzdm varchar(100), ----------------病种代码    
bzmc varchar(500), ----------------病种名称    
dwmc varchar(200), ----------------单位名称    
thbbcjj money,---------------------特惠保补偿基金    
jgqldybcj money, --------------------建国前老党员补充金     
hpsybxje money  ------------普惠保商业保险基金(临沂保)  
)    
--------------创建临时表索引    
create index index_03 on #temp1 (patid)    
include (yllb,rylb,tcqh)     
    
----------------    
insert into #temp1 (jsczyh,patid,cardno,hzxm,sex,ksdm,jsrq,rylb,yllb,jzid,rybh,zjbh,tcqh ,jzpzlx ,xzlx,hiszje ,srje ,zfje,yhje ,ybjszje, xszfzje,xsgzzc,xsjjtc,xsxjzc,xsxjzffs,   
qzfje,cxjzfje,xxzfje, ybtcje ,gwyylbz ,qybcjj ,jmdbbxzjzc ,zgdeylbz ,yljz ,qtzc ,grzhzc ,grxjzc,grgjzhzc ,scryylbzjjzc ,poszhzc,    
ynecjmje,yljgjm,fhzcfwnje,jlzt,bzdm,bzmc,dwmc,thbbcjj,jgqldybcj ,hpsybxje     
)    
select a.czyh,a.patid,a.cardno,a.hzxm,a.sex,ksdm,sfrq,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='50') as rylb,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='51')  as yllb,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='52')  as jzid,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='53')  as rybh,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='54')  as zjbh,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='55')  as tcqh,    
isnull((select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='56'),'')  as jzpzlx,    
(select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='59')  as xzlx,    
a.zje,a.srje,a.zfje,a.yhje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='01'),0)  as ybjszje,    
isnull((select c.paymoney from YY_PAYDETAILK c (nolock)   
where c.patid=a.patid and a.sjh=c.sjh and c.jlzt in (0,1,2) and c.zfzt=1 and a.zph='S' and c.paytype='35' and c.zflb=1 and a.xsjsbz=1),0) as xsybje,  
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='17' and xsjsbz=1),0)  as xsgzzc,  
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='14' and xsjsbz=1),0)  as xsjctc,  
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='18' and xsjsbz=1),0)  as xsxjjc,  
isnull((select  case when isnull(b.memo,'')='WX' then '微信' when isnull(b.memo,'')='ALI' then '支付宝'  
else '其他' end  
from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='18' and xsjsbz=1),'')  as xsxjzffs,  
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='02' and xsjsbz=0),0)  as qzfje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='03' and xsjsbz=0),0)  as cxjzfje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='04' and xsjsbz=0),0)  as xxzfje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='07' and xsjsbz=0),0)  as ybtcje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='09' and xsjsbz=0),0)  as gwyylbz,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='10' and xsjsbz=0),0)  as qybcjj,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='11' and xsjsbz=0),0) as jmdbbxzjzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='12' and xsjsbz=0),0)  as zgdeylbz,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='13' and xsjsbz=0),0)  as yljz,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='14' and xsjsbz=0),0)  as qtzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='17' and xsjsbz=0),0)  as grzhzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='18' and xsjsbz=0),0)  as grxjzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='21' and xsjsbz=0),0)  as grgjzhzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='23' and xsjsbz=0),0)  as scryylbzjjzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='24' and xsjsbz=0),0)  as poszhzc,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='27' and xsjsbz=0),0)  as ynecjmje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='05' and xsjsbz=0),0)  as fhzcfwnje,    
isnull((select convert(money,b.je) from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='60' and xsjsbz=0),0)  as yljgjm,    
a.jlzt,    
isnull((select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='57'),'') bzdm,    
isnull((select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='58'),'') bzmc,    
isnull((select b.memo from #VW_MZJEMXK b (nolock) where a.sjh=b.jssjh and b.lx='61'),'') dwmc,    
isnull((select b.paymoney from #jjfx b (nolock) where a.patid=b.patid and a.sjh=b.jsxh and b.paytype='620100'),0)  as thbbcjj,    
isnull((select b.paymoney from #jjfx b (nolock) where a.patid=b.patid and a.sjh=b.jsxh and b.paytype='640104'),0)  as jgqldybcj,  
isnull((select b.paymoney from #jjfx b (nolock) where a.patid=b.patid and a.sjh=b.jsxh and b.paytype='99999770'),0)  as hpsybxje    
from     
#VW_MZBRJSK a (nolock)    
-------------------------------------------------------------------------------------------------    
------------------------输出#temp1的结果集，实际输出结果和形式根据现场实际情况进修改(可以重新对#temp1进行分组或者其他操作)    
select jsczyh 结算操作员,b.name 结算操作员姓名,patid 患者ID,cardno 患者卡号,a.hzxm 患者姓名,a.sex 性别,jsrq 结算日期,a.bzdm 病种代码,bzmc 病种名称,rylb 人员类别,sj1.dictmc 类别名,    
a.yllb 医疗类别,sj2.dictmc 医疗类别名称,jzid 就诊ID,rybh 人员编号,    
zjbh 证件编号,tcqh 参保地统筹区划,isnull(dq.name,'其他')  参保地名称,    
case when jzpzlx='01'  then '电子医保凭证'     
when jzpzlx='02'  then '居民身份证'     
when jzpzlx='03'  then '社会保障卡'     
else '其他' end 就诊凭证类型,a.xzlx 险种代码,sj3.dictmc 险种名称,    
hiszje his结算总金额,srje his结算舍入金额,zfje his结算自费金额,    
yhje 优惠金额,ybjszje 医保结算总金额,xszfzje 线上支付总金额,xsgzzc 线上个账支出,xsjjtc 线上基金统筹,  
xsxjzc 线上现金支出,xsxjzffs 线上现金支付方式,qzfje 全自费金额,cxjzfje 超限价自费费用,xxzfje 先行自付金额,ybtcje 医保统筹金额,gwyylbz 公务员医疗补助,qybcjj 企业补偿基金,    
jmdbbxzjzc 居民大病保险资金支出,    
zgdeylbz 职工大额医疗费用补助基金支出,yljz  医疗救助基金支出,qtzc 其他支出,grzhzc 个人账户支出,    
grxjzc 个人现金支出,grgjzhzc 个人共济共济支付金额,    
scryylbzjjzc 伤残人员医疗保障基金支出,poszhzc pos账号支付,ynecjmje 实际院内二次减免金额,yljgjm 医疗机构减免,    
fhzcfwnje 符合政策范围内金额,thbbcjj '特惠保补偿基金(其他支出)',jgqldybcj '建国前老党员补充金(其他支出)',  hpsybxje '普惠保商业保险基金(临沂保)',  
case when a.jlzt in ('0','1') then 1 when a.jlzt in ('2') then -1 else 0 end  as '结算人次',dwmc 单位名称       
from #temp1 a (nolock)     
left join YY_ZGBMK b (nolock) on a.jsczyh=b.id     
left join YY_GZXYB_SJZD sj1 (nolock) on a.rylb=sj1.dictdm and sj1.dictlx='PSN_TYPE'   ------人员类别    
left join YY_GZXYB_SJZD sj2 (nolock) on a.yllb=sj2.dictdm and sj2.dictlx='MED_TYPE'   ------医疗类别    
left join YY_GZXYB_SJZD sj3 (nolock) on a.xzlx=sj3.dictdm and sj3.dictlx='INSUTYPE'   ------险种标志    
left join YY_DQDMK dq  (nolock) on  a.tcqh=dq.id    
    
union all    
select 'zzz合计','','','','','','','','','','','','','','','','','','','','',sum(hiszje),sum(srje),sum(zfje),sum(yhje),sum(ybjszje),sum(xszfzje),sum(xsgzzc),sum(xsjjtc),sum(xsxjzc),'',    
sum(qzfje),sum(cxjzfje),sum(xxzfje),sum(ybtcje),sum(gwyylbz),    
sum(qybcjj),sum(jmdbbxzjzc),sum(zgdeylbz),sum(yljz),sum(qtzc),sum(grzhzc),sum(grxjzc),sum(grgjzhzc),sum(scryylbzjjzc),sum(poszhzc),    
sum(ynecjmje),sum(yljgjm) ,sum(fhzcfwnje) 符合政策范围内金额,sum(thbbcjj),sum(jgqldybcj),  sum(hpsybxje),  
sum(case when a.jlzt in ('0','1') then 1 when a.jlzt in ('2') then -1 else 0 end)  as '结算人次',''      
from  #temp1 a (nolock)     
    
-----------------drop 掉临时表，防止占用系统缓存    
drop table #VW_MZBRJSK    
drop table #VW_MZJEMXK    
drop table #temp1    
drop table #jjfx    
    
    


