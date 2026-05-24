CREATE proc [dbo].[usp_report_ybjsxxcx]  ---------------国家新医保---医保信息查询--住院--                  
(                  
@ksrq varchar(10),                  
@jsrq varchar(10),  
@sfzh varchar(20) ='',  
@hzxm varchar(20)='' ,  
@blh varchar(20) ='',  
@lb varchar(2) ='-1', --1本地 2异地   
@xzlx varchar(10)='-1'  
)                  
as                  
set nocount on                  
/*  
医保结算信息查询  
exec usp_report_ybjsxxcx '2026-01-01','2026-01-31','','','','2',''  
  
*/  
  
select @ksrq =REPLACE(REPLACE(@ksrq,'-',''),' ','')  
select @jsrq =REPLACE(REPLACE(@jsrq,'-',''),' ','')  
  
  
select a.*,c.ryrq,c.cqrq as cyrq,c.sex,c.lxrdh into #ZY_BRJSK   -------------考虑性能，尽量减少正式业务表的读取次数，数据直接插入临时表                  
from ZY_BRJSK a (nolock)                     
inner join YY_YBFLK b (nolock) on a.ybdm=b.ybdm                  
inner join ZY_BRSYK c (nolock) on a.syxh=c.syxh                   
where a.ybjszt='2' and a.jsrq between @ksrq and @jsrq+'24'                   
and a.jlzt in (0)                  
and b.ybjkid in (10) --------------------医院统一接口id是10，也可根据现场实际情况修改      
  
-------------------------------------------给#ZY_BRJSK创建索引，优化性能                  
create index index_01 on #ZY_BRJSK (syxh)                   
include (blh,sfzh,xh)                  
-------------------------------------------把金额明细库的数据插入到临时表                  
select * into  #ZY_BRJSJEK                   
from ZY_BRJSJEK where jsxh in (select xh from #ZY_BRJSK)                  
-------------------------------------------给金额明细库创建临时表索引                  
create index index_02 on #ZY_BRJSJEK (jsxh)                  
include (lx)                   
-------------------------------------------统一口径，所有的数据集全部归纳放到临时表#temp1中                  
create table #jjfx                  
(                  
syxh varchar(40),                  
jsxh varchar(40),                  
paytype varchar(40), -------------支付类型                  
paymoney money     ---------------支付金额                  
)                   
  
--------------------结算收费                  
insert into #jjfx (syxh,jsxh,paytype,paymoney)                  
select a.syxh,b.jsxh,fund_pay_type,fund_payamt from #ZY_BRJSK a (nolock) inner join YY_GZXYB_ZYJSJJFXJLK b (nolock) on a.syxh=b.syxh and a.xh=b.jsxh                   
where a.jlzt in (0,2) and b.fund_pay_type                   
in ('640104','620100','340100','99999770','610103','350100','9999981')-------------(640104:建国前老党员）(620100:特惠保险支出)(99999770:临沂保)    
---------根据医保返回实际情况修改     610103医疗救助基金(再救助)              
------------------结算退费                  
union all                  
select a.syxh,a.xh,fund_pay_type,-fund_payamt from #ZY_BRJSK a (nolock) inner join YY_GZXYB_ZYJSJJFXJLK b (nolock) on a.syxh=b.syxh and a.hcxh=b.jsxh                   
where a.jlzt in ('1') and b.fund_pay_type                   
in ('640104','620100','340100','99999770','610103','350100','9999981')-------------(640104:建国前老党员）(620100:特惠保险支出)(99999770:临沂保)    
---------根据医保返回实际情况修改     610103医疗救助基金(再救助)              
-----------------------                  
create index index_04 on #jjfx (syxh)                  
include (jsxh)                   
                
create table #temp1                  
(                  
jsxh ut_xh12,                  
jsczyh varchar(20),   -------------结算操作员                  
patid varchar(20),   -------------患者ID              
syxh varchar(30),  --------------首页序号                  
blh varchar (20),  --------------住院号                  
hzxm varchar(40), ---------------患者姓名                  
sex varchar(40),----------------性别                  
ksdm varchar (40),-------------科室代码                  
jsrq varchar(20) null,-----------结算日期                  
ryrq varchar(20) null,-----------入院日期                  
cyrq varchar(20) null,------------出院日期                  
zyts varchar(20) null,-------------住院天数                  
rylb varchar(20) null,    --------------人员类别                  
yllb varchar(20) null,   ---------------医疗类别                  
jzid varchar(40) null,   ---------------就诊ID                  
rybh varchar(100) null, ----------------人员编号                  
zjbh varchar(40) null, -----------------证件编号                  
tcqh varchar(30) null, -----------------参保地统筹区划                  
jzpzlx varchar(30) null, ---------------就诊凭证类型                  
xzlx varchar(30) null, ---------------险种类型                  
hiszje money,     ---------------his结算总金额                  
srje money,      ---------------his结算舍入金额                  
zfje money,   ---------------his结算自费金额                  
yhje money,      ---------------优惠金额                  
ybjszje money,     --------------医保结算总金额                  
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
fhzcfwnje money,  ----------------符合政策范围内金额                  
yljgjm money,---------------------医疗机构减免                  
lybje money,----------------------临沂保                
jlzt varchar(20), -----------------记录状态                  
bzdm varchar(100), ----------------病种代码                  
bzmc varchar(500), ----------------病种名称                  
dwmc varchar(200), ----------------单位名称                  
lxdh varchar(20)    ,              
thbbcjj money,---------------------特惠保补偿基金                
jgqldybcj money ,--------------------建国前老党员补充金                 
lxryylbzjj money, ------------------离休人员医疗保障基金                
hpbsybxje money, ------------------普惠保商业保险基金(临沂保)               
yljzzjl money ------------------医疗救助再救助          
,qzfje money--全自费金额      
,cxjzfje money--超限价自费费用      
,xxzfje money--先行自付金额      
,jjzfze money--基金支付总额      
,grfdzje money--个人负担总金额      
,cjjrylbz  money--一至六级残疾军人医疗保障基金    
,ybqb money  
)                  
------------------给临时表创建索引                  
create index index_03 on #temp1 (syxh)                  
include (rylb,yllb,tcqh,jsczyh,ksdm)                   
  
-----------------------                  
insert into #temp1 (  jsxh,jsczyh,patid,syxh,blh,hzxm,sex,ksdm,jsrq,ryrq,cyrq,zyts,rylb,yllb,jzid,rybh,zjbh,tcqh ,jzpzlx ,xzlx,hiszje ,srje ,zfje,yhje ,ybjszje,                   
ybtcje ,gwyylbz ,qybcjj ,jmdbbxzjzc ,zgdeylbz ,yljz ,qtzc ,grzhzc ,grxjzc,grgjzhzc ,scryylbzjjzc ,poszhzc,ynecjmje,fhzcfwnje,yljgjm,lybje,jlzt,bzdm,bzmc,dwmc,lxdh   ,thbbcjj ,jgqldybcj ,lxryylbzjj,hpbsybxje,yljzzjl              
,qzfje,cxjzfje,xxzfje ,jjzfze,grfdzje,cjjrylbz,ybqb)                  
select  a.xh, a.jsczyh,a.patid,a.syxh,a.blh,a.hzxm,a.sex,a.ksdm,jsrq,ryrq,cyrq,zyts,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='50') as rylb,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='51')  as yllb,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='52')  as jzid,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='53')  as rybh,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='54')  as zjbh,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='55') as tcqh,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='56')  as jzpzlx,                  
(select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='59')  as xzlx,                  
a.zje,a.srje,a.zfje,a.yhje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='01'),0)  as ybjszje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='07'),0)  as ybtcje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='09'),0)  as gwyylbz,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='10'),0)  as qybcjj,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='11'),0) as jmdbbxzjzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='12'),0)  as zgdeylbz,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='13'),0)  as yljz,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='14'),0)  as qtzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='17'),0)  as grzhzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='18'),0)  as grxjzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='21'),0)  as grgjzhzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='23'),0)  as scryylbzjjzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='24'),0)  as poszhzc,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='27'),0)  as ynecjmje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='05'),0)  as fhzcfwnje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='60'),0)  as yljgjm,                 
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='99999770'),0)  as lybje  ,                
a.jlzt,                   
isnull((select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='57'),'')  as bzdm,                  
isnull((select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='58'),'')  as bzmc,                  
isnull((select b.memo from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='61'),'')  as dwmc,                  
lxrdh  ,              
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='620100'),0)  as thbbcjj,                
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='640104'),0)  as jgqldybcj,                
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='340100'),0)  as lxryylbzjj,                
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='99999770'),0)  as hpbsybxje ,              
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='610103'),0)  as yljzzjl        ,      
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='02'),0)  as qzfje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='03'),0)  as cxjzfje,                  
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='04'),0)  as xxzfje,        
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='15'),0)  as jjzfze,      
isnull((select convert(money,b.je) from #ZY_BRJSJEK b (nolock) where a.xh=b.jsxh and b.lx='16'),0) grfdzje  ,    
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='350100'),0)  as cjjrylbz    ,     
isnull((select b.paymoney from #jjfx b (nolock) where a.xh=b.jsxh and b.paytype='9999981'),0)  as ybqb          
from                   
#ZY_BRJSK a (nolock)                  
-------------------------------------------------------------------------------------------------                  
------------------------输出#temp1的结果集，实际输出结果和形式根据现场实际情况进修改(可以重新对#temp1进行分组或者其他操作)                  
select   tcqh 参保地统筹区划,dq.name 参保地名称, sj3.dictmc 人员类别,sj2.dictmc 医疗类别,sj4.dictmc 险种类型,a.hzxm 姓名,ks.name 科室, a.zjbh 证件号,                        
hiszje 总费用,        
qzfje 全额自费,        
xxzfje 超限价自费,        
cxjzfje 先行自费金额,        
jjzfze 全额统筹,        
ybtcje 基本统筹金额,        
gwyylbz 公务员金额,        
qybcjj 企业补偿金额,        
jmdbbxzjzc 居民大病金额,          
zgdeylbz 职工大额医疗,        
yljz  医疗救助基金支出,     
qtzc 其他支出金额,        
jjzfze  基金支付金额,        
grfdzje 个人负担金额,        
grzhzc 个人账户金额,        
grxjzc 个人现金支出金额,        
yljgjm 居民医疗减免,        
thbbcjj 特惠保补偿金额 ,        
grgjzhzc 共济账户,        
yljzzjl 医疗救助基金再救助 ,             
jgqldybcj 建国前老党员补充金,         
cjjrylbz   残疾军人医疗救助基金   ,  
ybqb   医保钱包  
,hpbsybxje 临沂保  
,zfje his结算自费金额,                  
yhje 优惠金额,ybjszje 医保结算总金额,ybtcje 医保统筹金额,gwyylbz 公务员医疗补助,qybcjj 企业补偿基金,                  
jmdbbxzjzc 居民大病保险资金支出,                  
zgdeylbz 职工大额医疗费用补助基金支出,yljz  医疗救助基金支出,qtzc 其他支出,grzhzc 个人账户支出,                  
grxjzc 个人现金支出,grgjzhzc 个人共济账户支付金额,scryylbzjjzc 伤残人员医疗保障基金支出,poszhzc pos账号支付,ynecjmje 实际院内二次减免金额,yljgjm 医疗机构减免,   lybje 临沂保,                
fhzcfwnje 符合政策范围内金额, (qtzc+yljz) 实际报销额,    thbbcjj 特惠保补偿基金 ,jgqldybcj 建国前老党员补充金 ,lxryylbzjj  as 离休人员医疗保障基金 ,hpbsybxje  as 普惠保商业保险基金临沂保,yljzzjl 医疗救助基金再救助 ,              
case when a.jlzt in ('0','2') then 1 when a.jlzt in ('1') then -1 else 0 end  as '结算人次',                  
case when isnull(xx.lxdh,'')<>''  then xx.lxdh                   
when isnull(xx.lxdh,'')='' and isnull(xx.dwdh,'')<>''                   
then xx.dwdh when isnull(xx.lxdh,'')='' and isnull(xx.dwdh,'')='' then a.lxdh end '联系电话',xx.lxdz '联系地址'                   
from #temp1 a (nolock)                   
left join YY_ZGBMK b (nolock) on a.jsczyh=b.id                   
left join YY_GZXYB_SJZD sj1 (nolock) on a.rylb=sj1.dictdm and sj1.dictlx='PSN_TYPE'   ------人员类别                  
left join YY_GZXYB_SJZD sj2 (nolock) on a.yllb=sj2.dictdm and sj2.dictlx='MED_TYPE'   ------医疗类别                  
left join YY_DQDMK dq (nolock) on dq.id=a.tcqh                  
left join YY_KSBMK ks (nolock) on ks.id=a.ksdm                  
left join ZY_BRZDQK zdk (nolock) on zdk.syxh=a.syxh and zdlb=2 and zdlx=0 and yexh='0'                  
inner join YY_GZXYB_ZYJZJLK jlk (nolock) on a.jsxh=jlk.jsxh               
left join YY_GZXYB_SJZD sj3 (nolock) on jlk.insutype=sj3.dictdm and sj3.dictlx='INSUTYPE'   ------医疗类别          
left join  YY_GZXYB_ZYJSXXJLK jsk (nolock)  on  a.jsxh = jsk.jsxh            
left join ZY_BRXXK xx(nolock) on a.patid=xx.patid              
left join YY_GZXYB_SJZD sj4 (nolock) on a.xzlx=sj4.dictdm and sj4.dictlx='INSUTYPE'  
where (a.hzxm =@hzxm or @hzxm ='') and (a.zjbh=@sfzh or @sfzh='') and (a.blh =@blh or @blh ='')  
and (@lb='-1' or (case when  left(tcqh,4) ='3713' then '1' else '2' end =@lb)) and (@xzlx ='-1' or a.xzlx = @xzlx)  
drop table #ZY_BRJSK                  
drop table #ZY_BRJSJEK                  
drop table #temp1   
  
