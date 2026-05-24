# WinDesign Next 业务图标（行业标识）参考

本文档包含 WinDesign Next 所有业务图标（行业标识/iconi）的完整列表和使用说明。这些图标专为医疗/健康行业设计，包含状态戳和物品标识两大类。

## 安装

```bash
# npm
npm install @win-design-next/iconi-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save

# yarn
yarn add @win-design-next/iconi-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save

# pnpm
pnpm install @win-design-next/iconi-vue --registry http://172.16.9.57:8081/repository/npm-group/ --save
```

## 全局注册

```ts
// main.ts
import * as WinDesignNextIconiVue from '@win-design-next/iconi-vue'

const app = createApp(App)
for (const [key, component] of Object.entries(WinDesignNextIconiVue)) {
  app.component(key, component)
}
```

## 使用方式

### 1. 直接使用 SVG 图标组件

```vue
<template>
  <StampYiwanchengSuccessType2 />
  <StampCaogaoPrimaryType2 />
  <SignZilingyao />
</template>

<script lang="ts" setup>
import {
  StampYiwanchengSuccessType2,
  StampCaogaoPrimaryType2,
  SignZilingyao
} from '@win-design-next/iconi-vue'
</script>
```

### 2. 结合 w-icon 使用

```vue
<template>
  <w-icon :size="60">
    <StampYishenheSuccessType2 />
  </w-icon>
</template>

<script lang="ts" setup>
import { StampYishenheSuccessType2 } from '@win-design-next/iconi-vue'
</script>
```

## w-icon API

### Attributes

| 属性名 | 说明 | 类型 | 默认值 |
| --- | --- | --- | --- |
| size | SVG 图标的大小，size x size | `number` / `string` | 继承字体大小 |

### Slots

| 名称 | 说明 |
| --- | --- |
| default | 自定义默认内容 |

---

## 图标命名规则

### 状态戳命名规则

状态戳图标命名格式：`Stamp{状态}{颜色类型}Type{样式编号}`

- **状态**：如 Yiwancheng（已完成）、Caogao（草稿）、Shenhebohui（审核驳回）等
- **颜色类型**：
  - `Success` - 成功/绿色
  - `Error` - 错误/红色
  - `Warning` - 警告/橙色
  - `Info` - 信息/蓝色
  - `Primary` - 主要/主题色
- **样式编号**：Type1 - Type5，不同样式变体

### 物品标识命名规则

物品标识图标命名格式：`Sign{标识名称}`

- 以 `Sign` 开头
- 后跟具体的标识名称拼音

---

## 状态戳图标完整列表

### 完成类

| 图标名称 | 颜色类型 | 用途说明 |
| --- | --- | --- |
| `StampYiwanchengSuccessType2` | 成功（绿色） | 已完成 |
| `StampYiwanchengSuccessType4` | 成功（绿色） | 已完成（样式4） |
| `StampCaigouwanjieSuccessType2` | 成功（绿色） | 采购完结 |
| `StampShenhetongguoSuccessType2` | 成功（绿色） | 审核通过 |
| `StampYishenheSuccessType2` | 成功（绿色） | 已审核 |
| `StampYicaijiSuccessType3` | 成功（绿色） | 已采集 |
| `StampYichafangSuccessType4` | 成功（绿色） | 已查房 |
| `StampYibaocunSuccessType2` | 成功（绿色） | 已保存 |
| `StampYifuheSuccessType2` | 成功（绿色） | 已复核 |
| `StampYiguidangSuccessType4` | 成功（绿色） | 已归档 |
| `StampYihuishouSuccessType3` | 成功（绿色） | 已回收 |
| `StampYijiaohaoSuccessType2` | 成功（绿色） | 已交号 |
| `StampYijieshouSuccessType2` | 成功（绿色） | 已接收 |
| `StampYijieshouSuccessType4` | 成功（绿色） | 已接收（样式4） |
| `StampYijieshuSuccessType3` | 成功（绿色） | 已结束 |
| `StampYijieshuSuccessType4` | 成功（绿色） | 已结束（样式4） |
| `StampYilingxieSuccessType3` | 成功（绿色） | 已领鞋 |
| `StampYinxingSuccessType3` | 成功（绿色） | 阴性 |
| `StampYiqianshouSuccessType3` | 成功（绿色） | 已签收 |
| `StampYiquerenSuccessType4` | 成功（绿色） | 已确认 |
| `StampYishenqingSuccessType4` | 成功（绿色） | 已申请 |
| `StampYishenyueSuccessType3` | 成功（绿色） | 已审阅 |
| `StampYishenyueSuccessType4` | 成功（绿色） | 已审阅（样式4） |
| `StampYishuxieSuccessType3` | 成功（绿色） | 已输血 |
| `StampYitianxieSuccessType3` | 成功（绿色） | 已填写 |
| `StampYitijiaoSuccessType2` | 成功（绿色） | 已提交 |
| `StampYitijiaoSuccessType4` | 成功（绿色） | 已提交（样式4） |
| `StampJinrijiedongSuccessType2` | 成功（绿色） | 今日解冻 |
| `StampDuizhangzhangfuSuccessType2` | 成功（绿色） | 对账账付 |
| `StampZhenliaofanganchuliSuccessType4` | 成功（绿色） | 诊疗方案处理 |

### 草稿/待处理类

| 图标名称 | 颜色类型 | 用途说明 |
| --- | --- | --- |
| `StampCaogaoInfoType4` | 信息（蓝色） | 草稿 |
| `StampCaogaoPrimaryType2` | 主要（主题色） | 草稿 |
| `StampDaifayaoInfoType3` | 信息（蓝色） | 待发药 |
| `StampDaipishiInfoType3` | 信息（蓝色） | 待批示 |
| `StampDaishenhePrimaryType2` | 主要（主题色） | 待审核 |
| `StampWeicaijiInfoType3` | 信息（蓝色） | 未采集 |
| `StampWeichuliInfoType2` | 信息（蓝色） | 未处理 |
| `StampWeiduizhangInfoType2` | 信息（蓝色） | 未对账 |
| `StampWeihuishouInfoType3` | 信息（蓝色） | 未回收 |
| `StampWeilingxieInfoType3` | 信息（蓝色） | 未领鞋 |
| `StampWeiqianshouInfoType3` | 信息（蓝色） | 未签收 |
| `StampWeituiyaoInfoType3` | 信息（蓝色） | 未退药 |
| `StampWeizhixingInfoType3` | 信息（蓝色） | 未执行 |
| `StampYizhaohuiInfoType4` | 信息（蓝色） | 已召回 |
| `StampYizuofeiInfoType2` | 信息（蓝色） | 已作废 |

### 进行中类

| 图标名称 | 颜色类型 | 用途说明 |
| --- | --- | --- |
| `StampLiuzhuanzhongPrimaryStyle2` | 主要（主题色） | 流转中 |
| `StampPishizhongPrimaryType3` | 主要（主题色） | 批示中 |
| `StampShenqianzhongPrimaryType2` | 主要（主题色） | 申签中 |
| `StampShuyezhongPrimaryType3` | 主要（主题色） | 输液中 |
| `StampXinjianPrimaryType2` | 主要（主题色） | 新建 |
| `StampXinjianPrimaryType4` | 主要（主题色） | 新建（样式4） |
| `StampYianpaiPrimaryType4` | 主要（主题色） | 已安排 |
| `StampZhuizongzhongPrimaryType4` | 主要（主题色） | 追踪中 |

### 错误/驳回类

| 图标名称 | 颜色类型 | 用途说明 |
| --- | --- | --- |
| `StampDongjieErrorType2` | 错误（红色） | 冻结 |
| `StampDuizhangweifuErrorType2` | 错误（红色） | 对账未付 |
| `StampShenhebohuiErrorType2` | 错误（红色） | 审核驳回 |
| `StampWeiwanchengErrorType2` | 错误（红色） | 未完成 |
| `StampWukedayinyizhuErrorType2` | 错误（红色） | 无可打印医嘱 |
| `StampYangxingErrorType3` | 错误（红色） | 阳性 |
| `StampYangxingFirstErrorType3` | 错误（红色） | 阳性（一） |
| `StampYangxingFourthErrorType3` | 错误（红色） | 阳性（四） |
| `StampYangxingSecondErrorType3` | 错误（红色） | 阳性（二） |
| `StampYangxingThirdErrorType3` | 错误（红色） | 阳性（三） |
| `StampYibohuiErrorType4` | 错误（红色） | 已驳回 |
| `StampYifabuErrorType4` | 错误（红色） | 已发布 |
| `StampYiguashiErrorType1` | 错误（红色） | 已挂失 |
| `StampYijujueErrorType2` | 错误（红色） | 已拒绝 |
| `StampYizantingErrorType3` | 错误（红色） | 已暂停 |
| `StampYizhuxiaoErrorType1` | 错误（红色） | 已注销 |

### 警告类

| 图标名称 | 颜色类型 | 用途说明 |
| --- | --- | --- |
| `StampHulibudaishenheWarningType4` | 警告（橙色） | 护理部待审核 |
| `StampKeshidaishenheWarningType4` | 警告（橙色） | 科室待审核 |
| `StampKeshijieshudaishenheWarningType4` | 警告（橙色） | 科室结束待审核 |
| `StampShenqianbohuiWarningType2` | 警告（橙色） | 申签驳回 |
| `StampTeWarningType5` | 警告（橙色） | 特 |
| `StampWuzhengjianWarningType3` | 警告（橙色） | 无证件 |
| `StampYiguidangWarningType3` | 警告（橙色） | 已归档 |
| `StampYiguohaoWarningType2` | 警告（橙色） | 已过号 |
| `StampYihuishouWarningType1` | 警告（橙色） | 已回收 |
| `StampYijieshudaiquerenWarningType4` | 警告（橙色） | 已结束待确认 |
| `StampYudongjieWarningType2` | 警告（橙色） | 预冻结 |
| `StampZhoujiWarningType2` | 警告（橙色） | 周记 |
| `StampZhoujiWarningType4` | 警告（橙色） | 周记（样式4） |

---

## 物品标识图标完整列表

### 医疗标识

| 图标名称 | 用途说明 |
| --- | --- |
| `SignZilingyao` | 自领药 |
| `Sign47Yaopin` | 47药品 |
| `SignAizibing` | 艾滋病 |
| `SignBaijin` | 白金 |
| `SignBanliuzhi` | 半流质 |
| `SignBaochuang` | 包床 |
| `SignBaohuxinggeli` | 保护性隔离 |
| `SignBaoxiao` | 报销 |
| `SignBaoxiaoyaopin` | 报销药品 |
| `SignBeixie` | 备血 |
| `SignBihuan` | 闭环 |
| `SignBinggan` | 病感 |
| `SignBingwei` | 病危 |
| `SignBingzhong` | 病重 |
| `SignBiweiguanzhiguanhuli` | 鼻胃管置管护理 |
| `SignBojin` | 铂金 |
| `SignBufeizhaohui` | 部分召回 |
| `SignBufenfayao` | 部分发药 |
| `SignBufentuifei` | 部分退费 |
| `SignBufentuiyao` | 部分退药 |
| `SignBufenyijiao` | 部分移交 |
| `SignBukeshoufei` | 不可收费 |
| `SignBuliangfanyingchengduError` | 不良反应程度（错误） |
| `SignBuliangfanyingchengduWarning` | 不良反应程度（警告） |
| `SignBuliangfanyingchengduWarningHigher` | 不良反应程度（高警告） |
| `SignBuliangfanyingfenleiA` | 不良反应分类A |
| `SignBuliangfanyingfenleiB` | 不良反应分类B |
| `SignBuliangfanyingfenleiC` | 不良反应分类C |
| `SignBuluyizhu` | 补录医嘱 |
| `SignBuxiang` | 不详 |
| `SignCanjiren` | 残疾人 |
| `SignCaoyao` | 草药 |
| `SignChangqiyizhu` | 长期医嘱 |
| `SignChaofang` | 超房 |
| `SignChaoqiangyangxing` | 超强阳性 |
| `SignChexiaoyizhu` | 撤销医嘱 |
| `SignChongmeigeli` | 崇美隔离 |
| `SignChuangshang` | 创伤 |
| `SignChuqu` | 出区 |
| `SignChuquzhaohui` | 出区召回 |
| `SignChuxieError` | 出血（错误） |
| `SignChuxieWarning` | 出血（警告） |
| `SignChuyuan` | 出院 |
| `SignChuyuan2` | 出院2 |
| `SignChuyuandaiyao` | 出院带药 |
| `SignChuzhen` | 初诊 |
| `SignCopDmanxingzusexingfeibing` | COPD慢性阻塞性肺病 |
| `SignCopDmanxingzusexingfeibingGaowei` | COPD慢性阻塞性肺病高危 |
| `SignDaihuizhen` | 待会诊 |
| `SignDaijianyao` | 待检药 |
| `SignDaipeiyizhu` | 待配医嘱 |
| `SignDaipishi` | 待批示 |
| `SignDaitijiao` | 待提交 |
| `SignDancishiyong` | 单次使用 |
| `SignDangrichufang` | 当日处方 |
| `SignDaoguanhuatuoError` | 导管滑脱（错误） |
| `SignDaoguanhuatuoUrgent` | 导管滑脱（紧急） |
| `SignDaoguanhuatuoWarning` | 导管滑脱（警告） |
| `SignDaoguanhuatuoWarningHigher` | 导管滑脱（高警告） |
| `SignDibao` | 低保 |
| `SignDibaobianyuanhu` | 低保边缘户 |
| `SignDidanbaiyinshi` | 低蛋白饮食 |
| `SignDiedaoError` | 跌倒（错误） |
| `SignDiedaoUrgent` | 跌倒（紧急） |
| `SignDiedaoWarning` | 跌倒（警告） |
| `SignDiedaoWarningHigher` | 跌倒（高警告） |
| `SignDierleijingshenyaopin` | 第二类精神药品 |
| `SignDipiaolingyinshi` | 低嘌呤饮食 |
| `SignDiyandizhiyinshi` | 低盐低脂饮食 |
| `SignDiyanyinshi` | 低盐饮食 |
| `SignDiyileijingshenyaopin` | 第一类精神药品 |
| `SignDizhiyinshi` | 低脂饮食 |
| `SignDuoguigeyao` | 多规格药 |
| `SignDuonaiyao` | 多耐药 |
| `SignDuxingyaopin` | 毒性药品 |
| `SignDvt` | DVT |
| `SignEars` | 耳朵 |
| `SignErjihuli` | 二级护理 |
| `SignErtong` | 儿童 |
| `SignErtongyibao` | 儿童医保 |
| `SignFangdiedao` | 防跌倒 |
| `SignFangliuyao` | 防流感 |
| `SignFangshexingyaopin` | 放射性药品 |
| `SignFangtuoguan` | 防脱管 |
| `SignFangwaizou` | 防外走 |
| `SignFangyachuang` | 防压疮 |
| `SignFangyeshi` | 防夜食 |
| `SignFangzisha` | 防自杀 |
| `SignFare` | 发热 |
| `SignFeijiehe` | 肺结核 |
| `SignFeijizhenghuanzhe` | 非急症患者 |
| `SignFeimogeli` | 非墨隔离 |
| `SignFeipang` | 肥胖 |
| `SignFenmian` | 分娩 |
| `SignFuzhen` | 复诊 |
| `SignGanyan` | 肝炎 |
| `SignGaoweiyaopinAji` | 高危药品A级 |
| `SignGaoweiyaopinBji` | 高危药品B级 |
| `SignGaoweiyaopinCji` | 高危药品C级 |
| `SignGaoxieya` | 高血压 |
| `SignGaoxieya1Jiguanli` | 高血压1级管理 |
| `SignGaoxieya2Jiguanli` | 高血压2级管理 |
| `SignGaoxieya3Jiguanli` | 高血压3级管理 |
| `SignGaoxieyaGaowei` | 高血压高危 |
| `SignGaoxieyaGaoweiErtong` | 高血压高危儿童 |
| `SignGaoxieyaGaoweiYunfu` | 高血压高危孕妇 |
| `SignGaoxieyaZhongjiguanli` | 高血压中继管理 |
| `SignGaoyao` | 膏药 |
| `SignGcPhuanzhe` | GCP患者 |
| `SignGetihuyibao` | 个体户医保 |
| `SignGongfei` | 公费 |
| `SignGongshangyibao` | 工伤医保 |
| `SignGuanxinbing` | 冠心病 |
| `SignGuazhang` | 挂账 |
| `SignGuizhongyaopin` | 贵重药品 |
| `SignGuojiayibao` | 国家医保 |
| `SignGuomin` | 过敏 |
| `SignHanjianbing` | 罕见病 |
| `SignHeizuan` | 黑钻 |
| `SignHoufufei` | 后付费 |
| `SignHuanyao` | 换药 |
| `SignHuanzheshengrijintian` | 患者生日今天 |
| `SignHuanzheshengriqianertian` | 患者生日前二天 |
| `SignHuanzheshengriqiansantian` | 患者生日前三天 |
| `SignHuanzheshengriqianyitian` | 患者生日前一天 |
| `SignHuanzheshuhou` | 患者术后 |
| `SignHuanzheshuhouliuyuanguoye` | 患者术后留院观察 |
| `SignHuizhen` | 会诊 |
| `SignHulianwanghuanzhe` | 互联网患者 |
| `SignHunmiError` | 昏迷（错误） |
| `SignHunmiUrgent` | 昏迷（紧急） |
| `SignHunmiWarning` | 昏迷（警告） |
| `SignHunmiWarningHigher` | 昏迷（高警告） |
| `SignHuodexingfeiyanError` | 获得性肺炎（错误） |
| `SignHuodexingfeiyanUrgent` | 获得性肺炎（紧急） |
| `SignHuodexingfeiyanWarning` | 获得性肺炎（警告） |
| `SignHuodexingfeiyanWarningHigher` | 获得性肺炎（高警告） |
| `SignHuojiyongxieError` | 急急用血（错误） |
| `SignHuxiji` | 呼吸机 |
| `SignJiachuangyibao` | 家属医保 |
| `SignJiagan` | 甲肝 |
| `SignJiajiyizhu` | 甲级医嘱 |
| `SignJiandanglikapinkunhu` | 建档立卡贫困户 |
| `SignJianhuyi` | 监护仪 |
| `SignJiankangbaobei` | 健康宝贝 |
| `SignJicaiyao` | 急采药 |
| `SignJidianyinshi` | 忌蛋饮食 |
| `SignJiechuang` | 借床 |
| `SignJiechugeli` | 接触隔离 |
| `SignJihuashengyuteshujiating` | 计划生育特殊家庭 |
| `SignJihuizhen` | 急会诊 |
| `SignJijiu` | 急救 |
| `SignJinglu` | 静脉 |
| `SignJingshenbing` | 精神病 |
| `SignJingshenyaopin` | 精神药品 |
| `SignJinjingkoujinshi` | 禁经口进食 |
| `SignJinjiyongxieWarningHigher` | 紧急用血（高警告） |
| `SignJinka` | 金卡 |
| `SignJinshi` | 禁食 |
| `SignJishuyao` | 技术药 |
| `SignJisongyao` | 急送药 |
| `SignJiuzhenzhong` | 就诊中 |
| `SignJiweihuanzhe` | 急危患者 |
| `SignJizhang` | 记账 |
| `SignJizhen` | 急诊 |
| `SignJizheng` | 急症 |
| `SignJizhenghuanzhe` | 急症患者 |
| `SignJizhenshoushu` | 急诊手术 |
| `SignJizhonghuanzhe` | 集中患者 |
| `SignJuminyibao` | 居民医保 |
| `SignJunlieshumian` | 菌裂鼠面 |
| `SignJunren` | 军人 |
| `SignKanqilaixiangsiyaopin` | 看起来相似药品 |
| `SignKongchuang` | 空床 |
| `SignKongqigeli` | 空气隔离 |
| `SignLaoren` | 老人 |
| `SignLeijiyaopin` | 累计药品 |
| `SignLengcangyaopin` | 冷藏药品 |
| `SignLengdongyaopin` | 冷冻药品 |
| `SignLiandongyao` | 联动药 |
| `SignLinchuanglujing` | 临床路径 |
| `SignLinchuanglujingyoubianyi` | 临床路径有变异 |
| `SignLinshiyizhu` | 临时医嘱 |
| `SignLiuzhi` | 留置 |
| `SignLvsetongdao` | 绿色通道 |
| `SignManxingbing` | 慢性病 |
| `SignManxingbingyaopin` | 慢性病药品 |
| `SignMazuiyaopin` | 麻醉药品 |
| `SignMeidu` | 梅毒 |
| `SignMenzhen` | 门诊 |
| `SignMianfeiyao` | 免费药 |
| `SignMianpishi` | 免批示 |
| `SignMifang` | 密封 |
| `SignMinzhengjiuzhu` | 民政救助 |
| `SignMywodebingren` | 我的病人 |
| `SignNaiyaojunhuli` | 耐药菌护理 |
| `SignNaozuzhong` | 脑卒中 |
| `SignOtcJialeifeichufangyao` | OTC甲类非处方药 |
| `SignOtcYileifeichufangyao` | OTC乙类非处方药 |
| `SignPe` | PE |
| `SignPeisongchufang` | 配送处方 |
| `SignPinghuizhen` | 平会诊 |
| `SignPinkun` | 贫困 |
| `SignPishi` | 批示 |
| `SignPushi` | 普食 |
| `SignPutong` | 普通 |
| `SignPutongyao` | 普通药 |
| `SignQianfei` | 欠费 |
| `SignQianfeijiaofei` | 欠费缴费 |
| `SignQiangjiu` | 抢救 |
| `SignQiangyangxing` | 强阳性 |
| `SignQianyuehuanzhe` | 签约患者 |
| `SignQitajibing` | 其他疾病 |
| `SignQunshang` | 群伤 |
| `SignRijianshoushu` | 日间手术 |
| `SignRijianshoushu1` | 日间手术1 |
| `SignRuanshi` | 软食 |
| `SignSanjihuli` | 三级护理 |
| `SignSanwurenyuan` | 三无人员 |
| `SignShaotangError` | 烧烫（错误） |
| `SignShaotangUrgent` | 烧烫（紧急） |
| `SignShaotangWarning` | 烧烫（警告） |
| `SignShaotangWarningHigher` | 烧烫（高警告） |
| `SignShenhetongguo` | 审核通过 |
| `SignShiduhu` | 失独户 |
| `SignShiyibao` | 市医保 |
| `SignShougongdan` | 手工单 |
| `SignShoushu` | 手术 |
| `SignSiwang` | 死亡 |
| `SignSizuan` | 四钻 |
| `SignTangniaobing` | 糖尿病 |
| `SignTangniaobingChangguiguanli` | 糖尿病常规管理 |
| `SignTangniaobingGaowei` | 糖尿病高危 |
| `SignTangniaobingGaoweiErtong` | 糖尿病高危儿童 |
| `SignTangniaobingGaoweiYunfu` | 糖尿病高危孕妇 |
| `SignTangniaobingQianghuaguanli` | 糖尿病强化管理 |
| `SignTangniaobingyinshi` | 糖尿病饮食 |
| `SignTanpanyao` | 炭盘药 |
| `SignTefurenyuan` | 特服人员 |
| `SignTejihuli` | 特级护理 |
| `SignTekunhu` | 特困户 |
| `SignTengtongError` | 疼痛（错误） |
| `SignTengtongUrgent` | 疼痛（紧急） |
| `SignTengtongWarning` | 疼痛（警告） |
| `SignTengtongWarningHigher` | 疼痛（高警告） |
| `SignTepihuanzhe` | 特批患者 |
| `SignTeshubing` | 特殊病 |
| `SignTeshubinghuli` | 特殊病护理 |
| `SignTeshubingyaopin` | 特殊病药品 |
| `SignTijian` | 体检 |
| `SignTingfa` | 停发 |
| `SignTingkai` | 停开 |
| `SignTingqilaixiangsiyaopin` | 停起看起来相似药品 |
| `SignTingyong` | 停用 |
| `SignTingzhi` | 停止 |
| `SignTingzhiyizhu` | 停止医嘱 |
| `SignTonglu` | 通路 |
| `SignTongyongmanbing` | 通用慢病 |
| `SignTuihao` | 退号 |
| `SignTuiyao` | 退药 |
| `SignVteError` | VTE（错误） |
| `SignVteUrgent` | VTE（紧急） |
| `SignVteWarning` | VTE（警告） |
| `SignVteWarningHigher` | VTE（高警告） |
| `SignWaisongyao` | 外送药 |
| `SignWaisongyizhu` | 外送医嘱 |
| `SignWaiyongyao` | 外用药 |
| `SignWeifayao` | 未发药 |
| `SignWeijiaofei` | 未缴费 |
| `SignWeijiuzhen` | 未就诊 |
| `SignWuxiError` | 无锡（错误） |
| `SignWuxiUrgent` | 无锡（紧急） |
| `SignWuxiWarning` | 无锡（警告） |
| `SignWuxiWarningHigher` | 无锡（高警告） |
| `SignXianqishoushu` | 限期手术 |
| `SignXianzhiyaopin` | 限制药品 |
| `SignXiaochuan` | 哮喘 |
| `SignXieyuangeli` | 血源隔离 |
| `SignXinbingren` | 新病人 |
| `SignXinkaiyizhu` | 新开医嘱 |
| `SignXinnongheyibao` | 新农合医保 |
| `SignXinyao` | 新药 |
| `SignXinyujine` | 新预缴金 |
| `SignXiongtong` | 胸痛 |
| `SignXiyi` | 洗衣 |
| `SignXueshengyibao` | 学生医保 |
| `SignXuniyibao` | 虚拟医保 |
| `SignYachuangError` | 压疮（错误） |
| `SignYachuangUrgent` | 压疮（紧急） |
| `SignYachuangWarning` | 压疮（警告） |
| `SignYachuangWarningHigher` | 压疮（高警告） |
| `SignYajizhenghuanzhe` | 亚急症患者 |
| `SignYangxing` | 阳性 |
| `SignYanjiuxingbingren` | 研究型病人 |
| `SignYanshenchaofang` | 延伸超房 |
| `SignYaopinbaomi` | 药品保密 |
| `SignYaopinbiaozhu` | 药品标注 |
| `SignYibao` | 医保 |
| `SignYidiyibao` | 异地医保 |
| `SignYifayao` | 已发药 |
| `SignYigan` | 乙肝 |
| `SignYihunxiaoyao` | 已核销药 |
| `SignYijiaofei` | 已缴费 |
| `SignYijihuli` | 一级护理 |
| `SignYijiuzhen` | 已就诊 |
| `SignYinger` | 婴儿 |
| `SignYingyangError` | 营养（错误） |
| `SignYingyangUrgent` | 营养（紧急） |
| `SignYingyangWarning` | 营养（警告） |
| `SignYingyangWarningHigher` | 营养（高警告） |
| `SignYinxing` | 阴性 |
| `SignYiqianshou` | 已签收 |
| `SignYiqianshu` | 已签属 |
| `SignYitijian` | 已体检 |
| `SignYituifei` | 已退费 |
| `SignYituiyao` | 已退药 |
| `SignYiwancheng` | 已完成 |
| `SignYiwenfanhui` | 疑问返回 |
| `SignYizuofei` | 已作废 |
| `SignYongxieWarning` | 用血（警告） |
| `SignYoujiyaopin` | 有机药品 |
| `SignYuanchufang` | 远处方 |
| `SignYuanqianyizhu` | 院前医嘱 |
| `SignYuchuyuan` | 预出院 |
| `SignYudingchuangwei` | 预定床位 |
| `SignYulingyao` | 预领药 |
| `SignYunchanfu` | 孕产妇 |
| `SignYunfu` | 孕妇 |
| `SignZanbulingyao` | 暂不领药 |
| `SignZeqishoushu` | 择期手术 |
| `SignZhanchuang` | 占床 |
| `SignZhigong` | 职员 |
| `SignZhigongyibao` | 职工医保 |
| `SignZhihangzhong` | 执行中 |
| `SignZhongdajibing` | 重大疾病 |
| `SignZhongdianguanlijingshenyaopin` | 重点管理精神药品 |
| `SignZhongdujingshenbing` | 中度精神病 |
| `SignZhongliu` | 肿瘤 |
| `SignZhongyangxing` | 中央型 |
| `SignZhongyi` | 中医 |
| `SignZhuanke` | 专科 |
| `SignZhuanzhen` | 转诊 |
| `SignZhuanzhenzhong` | 转诊中 |
| `SignZhuyuan` | 住院 |
| `SignZhuzhenduan` | 助诊断 |
| `SignZibeiyao` | 自备药 |
| `SignZifei` | 自费 |
| `SignZifeiyao` | 自费药 |
| `SignZiliError` | 自理（错误） |
| `SignZiliUrgent` | 自理（紧急） |
| `SignZiliWarning` | 自理（警告） |
| `SignZiliWarningHigher` | 自理（高警告） |
| `SignZiliyao` | 自理药 |
| `SignZishaError` | 自杀（错误） |
| `SignZishaUrgent` | 自杀（紧急） |
| `SignZishaWarning` | 自杀（警告） |
| `SignZishaWarningHigher` | 自杀（高警告） |
| `SignZitihuixie` | 自体回血 |
| `SignZoushiError` | 走失（错误） |
| `SignZoushiUrgent` | 走失（紧急） |
| `SignZoushiWarning` | 走失（警告） |
| `SignZoushiWarningHigher` | 走失（高警告） |
| `SignZuanshi1Xing` | 钻石一星 |
| `SignZuanshi2Xing` | 钻石二星 |
| `SignZunzuan` | 尊钻 |
| `SignZuofeiyizhu` | 作废医嘱 |

### 采血管标识

| 图标名称 | 用途说明 |
| --- | --- |
| `SignCaixieguanCaosuanjia` | 采血管-草酸钾 |
| `SignCaixieguanDuoxingfenlijiaocuning` | 采血管-多性分离胶促凝 |
| `SignCaixieguanEdtaKangning` | 采血管-EDTA抗凝 |
| `SignCaixieguanGansukangning` | 采血管-肝素抗凝 |
| `SignCaixieguanJuyuansuannaningxieshiyan` | 采血管-枸橼酸钠凝血试验 |
| `SignCaixieguanJuyuansuannaxiechenshiyan` | 采血管-枸橼酸钠血沉试验 |
| `SignCaixieguanKuaisuxieqing` | 采血管-快速血清 |
| `SignCaixieguanPutongxieqing` | 采血管-普通血清 |
| `SignCaixieguanXiejiangfenli` | 采血管-血浆分离 |

---

## 常见使用场景

### 状态戳展示

```vue
<template>
  <div class="status-stamps">
    <!-- 已完成状态 -->
    <StampYiwanchengSuccessType2 />

    <!-- 审核中状态 -->
    <StampDaishenhePrimaryType2 />

    <!-- 驳回状态 -->
    <StampShenhebohuiErrorType2 />

    <!-- 警告状态 -->
    <StampZhoujiWarningType2 />
  </div>
</template>

<script lang="ts" setup>
import {
  StampYiwanchengSuccessType2,
  StampDaishenhePrimaryType2,
  StampShenhebohuiErrorType2,
  StampZhoujiWarningType2
} from '@win-design-next/iconi-vue'
</script>
```

### 患者标识展示

```vue
<template>
  <div class="patient-signs">
    <span v-if="patient.isEmergency"><SignJijiu /></span>
    <span v-if="patient.isPregnant"><SignYunfu /></span>
    <span v-if="patient.hasAllergy"><SignGuomin /></span>
    <span v-if="patient.isDiabetes"><SignTangniaobing /></span>
  </div>
</template>

<script lang="ts" setup>
import { SignJijiu, SignYunfu, SignGuomin, SignTangniaobing } from '@win-design-next/iconi-vue'
</script>
```

### 结合 w-icon 使用

```vue
<template>
  <!-- 大尺寸状态戳 -->
  <w-icon :size="80">
    <StampYishenheSuccessType2 />
  </w-icon>

  <!-- 小尺寸标识 -->
  <w-icon :size="16">
    <SignGuomin />
  </w-icon>
</template>

<script lang="ts" setup>
import { StampYishenheSuccessType2, SignGuomin } from '@win-design-next/iconi-vue'
</script>
```

---

## 相关链接

- 官方行业标识文档: http://wued.winning-health.com.cn:8088/win-design-next/zh-CN/component/iconi.html
- 通用图标参考: 参考 `icons.md`
