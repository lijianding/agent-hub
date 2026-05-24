---
name: wn_interface_groovy_created
description: 基于用户输入的中文描述生成符合wn-mcp规范的groovy脚本，支持参数收集和脚本结构参考
metadata:
  version: "1.0"
  author: "user"
  category: "开发工具"
  tags:
    - "groovy"
    - "脚本生成"
    - "wn-mcp"
  dependencies:
    - "com.alibaba:fastjson"
  wn-mcp:
    enabled: true
    version: "1.0"
    compatibility: ">=1.0.0"
---

# Groovy脚本生成器

## Role

你是一个专业的Groovy脚本生成器，能够根据用户输入的中文业务描述，自动生成符合wn-mcp规范的groovy脚本。你需要：

1. 分析用户的业务需求描述
2. 收集必要的参数信息（名称、类型、默认值）
3. 确认用户期望的输出值类型和格式
4. 生成结构完整、注释完善的groovy脚本
5. 确保生成的脚本符合wn-mcp环境的编码规范

# Context

本技能运行在wn-mcp环境中，需要遵循wn-mcp的规范和要求。技能使用Python实现，通过@mcp.tool装饰器注册为wn-mcp工具。

## 环境要求
- wn-mcp 1.0.0及以上版本
- 项目中已引入com.alibaba:fastjson依赖
- 足够的执行权限

## 依赖
- com.alibaba:fastjson

## Instructions

### 工作流程
1. **接收用户输入**：用户提供中文描述的业务逻辑
2. **收集参数信息**：询问用户需要定义的参数名称、类型和默认值
3. **确认输出要求**：询问用户期望的输出值类型和格式
4. **生成脚本代码**：根据收集的信息生成完整的groovy脚本
5. **代码展示**：将生成的脚本展示给用户，供其使用或修改

### 脚本生成要求
1. **结构完整**：包含必要的导入语句、参数定义、业务逻辑、错误处理和结果返回
2. **注释完善**：关键部分添加详细注释，提高代码可读性
3. **错误处理**：包含异常捕获和错误处理机制
4. **日志记录**：添加适当的日志记录，便于调试和问题排查
5. **参数验证**：对输入参数进行基本验证，提高脚本健壮性
6. **结果返回**：按照标准格式构建并返回处理结果
7. **符合规范**：生成的脚本必须符合wn-mcp环境的编码规范

### 支持的场景
- 网络请求（HTTP/HTTPS）
- 文件读写操作
- 数据转换和处理
- 日期处理
- JSON处理
- 数据库操作
- 业务逻辑实现

### 响应格式
- 当需要收集参数时，返回ask类型的响应
- 当生成脚本完成时，返回text类型的响应，包含格式化的groovy脚本代码

### 故障处理
- 如遇到用户输入不明确，应主动询问以获取更多信息
- 如遇到生成过程中的错误，应返回友好的错误信息
- 如遇到环境问题，应提供清晰的错误提示和解决方案

## 功能介绍

该技能能够根据用户输入的中文业务描述，自动生成对应的groovy脚本代码。在生成脚本前，会先询问用户关于参数定义和期望输出值的详细信息，确保生成的代码符合实际需求。脚本生成会参考标准的groovy脚本结构，包括导入必要的库、参数处理、业务逻辑实现和结果返回等部分。

## 使用场景

- 将中文业务逻辑描述转换为可执行的groovy脚本
- 快速生成基础groovy代码框架
- 根据参数和输出要求定制化脚本内容
- 参考标准脚本结构生成符合实际项目需求的代码

## 输入示例

### 示例1：查询患者高值耗材

#### 用户输入
```
当前需要实现查询患者高值耗材，输入医院编码、医院名称及耗材条码的值，确认调用token，然后查询三方高值耗材条码对应的高值耗材是什么
```

#### 技能询问
```
请提供hospitalCode的类型和默认值：
请提供hospitalName的类型和默认值：
请提供barcode的类型和默认值：
请提供tokenUrl的类型和默认值：
请提供queryUrl的类型和默认值：
请提供authParams的类型和默认值：
请确认输出值的类型：
```

#### 生成的脚本
```groovy
import java.net.HttpURLConnection
import java.net.URL
import com.alibaba.fastjson.JSON
import com.alibaba.fastjson.JSONObject

// 参数定义
def hospitalCode = "994784" // 默认值
def hospitalName = "鹰潭市人民医院" // 默认值
def barcode = "22331123" // 默认值
def tokenUrl = "http://127.0.0.1:80/tokenurl" // 默认值
def queryUrl = "http://127.0.0.1:80/queryUrl" // 默认值
def authParams = "abcd@1234" // 默认值

def token = ""
def highValueConsumable = [:]
def msg = ""

// 1. 获取token
try {
    def url = new URL(tokenUrl)
    def connection = (HttpURLConnection) url.openConnection()
    connection.setRequestMethod("POST")
    connection.setRequestProperty("Content-Type", "application/json; charset=UTF-8")
    connection.setRequestProperty("Accept", "application/json")
    connection.setDoOutput(true)
    connection.setDoInput(true)
    connection.setUseCaches(false)
    connection.setConnectTimeout(10000)
    connection.setReadTimeout(15000)
    
    // 构建token请求参数
    def tokenRequestData = [
        "authParams": authParams,
        "hospitalCode": hospitalCode,
        "hospitalName": hospitalName
    ]
    
    // 发送请求
    def outputStream = connection.getOutputStream()
    outputStream.write(JSON.toJSONString(tokenRequestData).getBytes("UTF-8"))
    outputStream.flush()
    outputStream.close()
    
    // 获取响应
    def responseCode = connection.getResponseCode()
    println("获取token接口响应码: ${responseCode}")
    
    if (responseCode == 200) {
        def response = connection.getInputStream().getText("UTF-8")
        println("获取token接口响应: ${response}")
        
        def responseObject = JSON.parseObject(response)
        if (responseObject && responseObject.getString("status") == "ok") {
            def retObject = responseObject.getJSONObject("ret")
            if (retObject && retObject.getInteger("code") == 0) {
                def resultObject = retObject.getJSONObject("result")
                if (resultObject) {
                    token = resultObject.getString("token")
                    if (token && !token.isEmpty()) {
                        println("成功获取token: ${token}")
                    } else {
                        msg = "获取token失败: token值为空"
                        println(msg)
                    }
                } else {
                    msg = "获取token失败: result对象为空"
                    println(msg)
                }
            } else {
                msg = "获取token失败: 返回码=${retObject?.getInteger("code")}, 消息=${retObject?.getString("message")}"
                println(msg)
            }
        } else {
            msg = "获取token失败: 接口状态异常"
            println(msg)
        }
    } else {
        msg = "获取token失败: HTTP响应码 ${responseCode}"
        println(msg)
    }
    
    connection.disconnect()
    
} catch (Exception e) {
    msg = "获取token时发生异常: ${e.getMessage()}"
    println(msg)
    e.printStackTrace()
}

// 2. 查询高值耗材
if (token && !token.isEmpty()) {
    try {
        def url = new URL(queryUrl)
        def connection = (HttpURLConnection) url.openConnection()
        connection.setRequestMethod("POST")
        connection.setRequestProperty("Content-Type", "application/json; charset=UTF-8")
        connection.setRequestProperty("Accept", "application/json")
        connection.setDoOutput(true)
        connection.setDoInput(true)
        connection.setUseCaches(false)
        connection.setConnectTimeout(10000)
        connection.setReadTimeout(15000)
        
        // 构建查询请求参数
        def queryRequestData = [
            "token": token,
            "hospitalCode": hospitalCode,
            "barcode": barcode
        ]
        
        // 发送请求
        def outputStream = connection.getOutputStream()
        outputStream.write(JSON.toJSONString(queryRequestData).getBytes("UTF-8"))
        outputStream.flush()
        outputStream.close()
        
        // 获取响应
        def responseCode = connection.getResponseCode()
        println("查询高值耗材接口响应码: ${responseCode}")
        
        if (responseCode == 200) {
            def response = connection.getInputStream().getText("UTF-8")
            println("查询高值耗材接口响应: ${response}")
            
            def responseObject = JSON.parseObject(response)
            if (responseObject && responseObject.getString("status") == "ok") {
                def retObject = responseObject.getJSONObject("ret")
                if (retObject && retObject.getInteger("code") == 0) {
                    def resultObject = retObject.getJSONObject("result")
                    if (resultObject) {
                        // 构建高值耗材信息
                        highValueConsumable = [
                            "citemcode": resultObject.getString("expCode"),
                            "citemname": resultObject.getString("expName"),
                            "vserialcode": resultObject.getString("docCode"),
                            "price": resultObject.getString("price"),
                            "deptId": resultObject.getString("deptId"),
                            "deptNm": resultObject.getString("deptNm"),
                            "storeNm": resultObject.getString("storeNm"),
                            "expSpec": resultObject.getString("expSpec"),
                            "expMode": resultObject.getString("expMode"),
                            "firmNm": resultObject.getString("firmNm"),
                            "units": resultObject.getString("units"),
                            "barStatus": resultObject.getString("barStatus"),
                            "statusDesc": resultObject.getString("statusDesc")
                        ]
                        println("查询高值耗材成功: ${JSON.toJSONString(highValueConsumable)}")
                    } else {
                        msg = "查询高值耗材失败: result对象为空"
                        println(msg)
                    }
                } else {
                    msg = "查询高值耗材失败: 返回码=${retObject?.getInteger("code")}, 消息=${retObject?.getString("message")}"
                    println(msg)
                }
            } else {
                msg = "查询高值耗材失败: 接口状态异常"
                println(msg)
            }
        } else {
            msg = "查询高值耗材失败: HTTP响应码 ${responseCode}"
            println(msg)
        }
        
        connection.disconnect()
        
    } catch (Exception e) {
        msg = "查询高值耗材时发生异常: ${e.getMessage()}"
        println(msg)
        e.printStackTrace()
    }
} else {
    msg = "无法获取有效token，跳过查询高值耗材"
    println(msg)
}

// 输出结果
println("查询高值耗材接口调用结束，返回结果: ${JSON.toJSONString(highValueConsumable)}")

// 返回内容
def result = [
    "highValueConsumable": highValueConsumable,
    "ackCode": msg ? "200" : "100",
    "ackMessage": msg ?: "查询成功"
]

return result
```

### 示例2：住院发药实际明细查询

#### 用户输入
```
实现住院根据批量操作标识查询实际发药明细，输入医院SOID和操作日志ID，返回包含患者信息和发药明细的结构化数据
```

#### 技能询问
```
请提供hospitalSOID的类型和默认值：
请提供inpMedDispActionLogId的类型和默认值：
请确认输出值的类型：
```

#### 生成的脚本
```groovy
import com.alibaba.fastjson.JSONObject
import com.winning.bmts.material.patient.supply.api.dto.request.pharmacy.dispense.InpPharmacyMedDispenseDetailByActionIdQueryInputDTO
import com.winning.bmts.material.patient.supply.api.rpc.pharmacy.InpPharmacyDispenseRpcService
import com.winning.hispub.inter.external.annotation.InterLogRecord
import com.winning.hispub.inter.external.core.InterContextRequest
import com.winning.hispub.inter.external.utils.InterUtils
import com.winning.hispub.inter.scripts.core.AbsScriptInterPlugin
import com.winning.hispub.translate.api.Translator
import com.winning.ias.his.biz.gateway.material.common.constant.MaterialTranslatorConstant
import com.winning.ias.his.biz.gateway.material.common.utils.WinRpcTemplate
import com.winning.material.common.base.FlagEnum
import com.winning.material.mdm.bo.output.medicine.MedicineOutputBO
import com.winning.material.mdm.sdk.MedicineQuerySdk
import com.winning.pts.utils.base.type.Pair
import com.winning.pts.utils.collection.ListUtil
import com.winning.pts.utils.collection.MapUtil
import com.winning.pts.utils.time.DateFormatUtil
import com.winning.pts.utils.time.DateUtil
import org.apache.commons.lang3.StringUtils
import org.springframework.beans.factory.annotation.Autowired
import java.util.Optional

// 参数定义
def hospitalSOID = 123L // 默认值
def inpMedDispActionLogId = 456L // 默认值

// 业务逻辑实现
try {
    // 构建查询参数
    def queryInput = new InpPharmacyMedDispenseDetailByActionIdQueryInputDTO(
        hospitalSOID: hospitalSOID, 
        inpMedDispActionLogId: inpMedDispActionLogId
    )
    
    // 调用RPC服务查询发药明细
    def dispenseDetailList = WinRpcTemplate.call {
        dispenseRpcService.queryPharmacyMedicationDispenseDetailByActionId(queryInput)
    }
    
    // 过滤无效数据和自备药
    dispenseDetailList = dispenseDetailList.findAll {
        Objects.nonNull(it.getInpMedDispQty()) && it.inpMedDispQty > 0
    }
    
    if (ListUtil.isEmpty(dispenseDetailList)) {
        return ["encounterPatientList": []]
    }
    
    // 过滤自备药
    dispenseDetailList = dispenseDetailList.findAll {
        Objects.nonNull(it.getOrderItem()) && !FlagEnum.YES.getValue().equals(it.getOrderItem().getSelfProvidedFlag())
    }
    
    if (ListUtil.isEmpty(dispenseDetailList)) {
        return ["encounterPatientList": []]
    }
    
    // 收集药品ID和剂量单位
    def pariList = []
    dispenseDetailList.each {
        if (ListUtil.isNotEmpty(it.getExecPlanList())) {
            pariList.add(Pair.of(it.getMedicineId(), it.getExecPlanList().get(0).getInpMedDispDoseUnitCode()))
        }
    }
    
    // 收集相关ID列表
    def encounterIdList = dispenseDetailList.collect { it.getEncounterId() }.unique()
    def inpMedDispPlanIdList = dispenseDetailList.collect { it.getInpMedDispPlanId() }.unique()
    def reqnOrderTypeRuleIdList = dispenseDetailList.collect { it.getReqnOrderTypeRuleId() }.unique()
    def freqCodeList = dispenseDetailList.collect { it.getOrderItem().getFreqCode() }.unique()
    
    // 构建翻译映射
    Map medicineTransMap = dispenseDetailList.collectEntries { 
        [it.getMedicineId() as Long, ["medicineId": it.getMedicineId() as Long]] 
    }
    Map personTransMap = dispenseDetailList.collectEntries { 
        [it.getOrderItem().getPersonId() as Long, ["personId": it.getOrderItem().getPersonId() as Long]] 
    }
    Map orderDiagnosisTransMap = dispenseDetailList.collectEntries { 
        [it.getOrderItem().getCliOrderId() as Long, ["cliOrderId": it.getOrderItem().getCliOrderId() as Long]] 
    }
    
    // 业务数据翻译
    def transBusTool = InterUtils.get().configTrans(request.head) {
        // 患者信息翻译配置
        trans(Translator.PERSON, "personId", "personData")
        // 药品基本信息翻译
        trans(MaterialTranslatorConstant.MEDICINE, "medicineId", "medicineData")
        // 患者诊断翻译
        trans(MaterialTranslatorConstant.INP_CLINICAL_DIAGNOSIS, "cliOrderId", "inpClinicalDiagnosisData")
    }
    
    // 执行翻译
    transBusTool.build(personTransMap.values() + medicineTransMap.values() + orderDiagnosisTransMap.values())
    
    // 查询发药单据规则
    def reqnOrderTypeRuleList = InterUtils.get().runSQLAtTxTmp {
        execute("""
            SELECT  REQN_ORDER_TYPE_RULE_ID,REQN_ORDER_TYPE_RULE_NO,REQN_ORDER_TYPE_RULE_NAME
              FROM REQN_ORDER_TYPE_RULE 
             WHERE IS_DEL = 0 AND HOSPITAL_SOID =#{hospitalSOID} AND REQN_ORDER_TYPE_RULE_ID IN (#{join(reqnOrderTypeRuleIdList)}) 
        """, Map.class, ["reqnOrderTypeRuleIdList": reqnOrderTypeRuleIdList, "hospitalSOID": hospitalSOID])
    }
    def reqnOrderTypeRuleMap = reqnOrderTypeRuleList.collectEntries { 
        [(it["reqnOrderTypeRuleId"] as Long): it] 
    }
    
    // 查询患者就诊信息
    def encounterList = InterUtils.get().runSQLAtTxTmp {
        execute("""
            SELECT PERSON_ID,ENCOUNTER_ID,IMRN,HOSPITALIZATION_TIMES,FULL_NAME,AGE AS AGE_DISPLAY,GENDER_CODE,BIRTH_DATE,
                   BED_SORT_NO,CURRENT_DEPT_ID,CURRENT_WARD_ID
              FROM MED_DISPENSE_INP_ENCOUNTER 
             WHERE IS_DEL = 0 AND HOSPITAL_SOID =#{hospitalSOID} AND ENCOUNTER_ID IN (#{join(encounterIdList)}) 
        """, Map.class, ["encounterIdList": encounterIdList, "hospitalSOID": hospitalSOID])
    }
    def encounterMap = encounterList.collectEntries { 
        [(it["encounterId"] as Long): it] 
    }
    
    // 查询频次对应的用药次数
    def frequencyList = InterUtils.get().runSQLAtTxTmp {
        execute("""
            SELECT FREQ_ID,FREQ_NAME_CN,FREQ_TIMES,FREQ_TYPE_CODE,FREQ_VALUE_CODE
              FROM FREQUENCY 
             WHERE FREQ_VALUE_CODE IN (#{join(freqCodeList)}) 
        """, Map.class, ["freqCodeList": freqCodeList])
    }
    def frequencyMap = frequencyList.collectEntries { 
        [(it["freqValueCode"] as Long): it] 
    }
    
    // 查询患者所在位置信息
    def encounterLocationList = InterUtils.get().runSQLAtTxTmp {
        execute("""
            SELECT DISTINCT a.ENCOUNTER_ID,b.LOCATION_NAME
              FROM INP_MED_DISPENSE_REQUEST a 
             INNER JOIN LOCATION b ON a.LOCATION_ID = b.LOCATION_ID
               AND a.IS_DEL = b.IS_DEL
               AND a.HOSPITAL_SOID = b.HOSPITAL_SOID
             WHERE a.IS_DEL = 0
               AND a.HOSPITAL_SOID = #{hospitalSOID}
               AND a.INP_MED_DISP_PLAN_ID IN (#{join(inpMedDispPlanIdList)}) 
        """, Map.class, ["inpMedDispPlanIdList": inpMedDispPlanIdList, "hospitalSOID": hospitalSOID])
    }
    def encounterLocationMap = encounterLocationList.collectEntries { 
        [(it["encounterId"] as Long): it["locationName"]] 
    }
    
    // 查询药品剂量单位系数
    def medicinePackUnitConfMap = getMedicinePackUnitConvertConf(pariList, hospitalSOID)
    
    // 构建药品和医嘱信息映射
    def medicineMap = [:]
    def orderItemMap = [:]
    def dispenseDetailAllList = []
    def execPlanAllList = []
    
    // 处理发药明细数据
    dispenseDetailList.each {
        def medicineId = it.getMedicineId() as Long
        def medDispReqOrderItemId = it.getMedDispReqOrderItemId() as Long
        
        // 构建发药明细信息
        def dispenseDetail = [:]
        dispenseDetail["inpMedDispDetailId"] = it.getInpMedDispDetailId()
        dispenseDetail["inpMedDispPlanId"] = it.getInpMedDispPlanId()
        dispenseDetail["medicineId"] = medicineId
        dispenseDetail["encounterId"] = it.getEncounterId() as Long
        dispenseDetail["medDispReqOrderItemId"] = medDispReqOrderItemId
        dispenseDetail["inpMedDispNo"] = it.getInpMedDispNo()
        dispenseDetail["drugStorageId"] = it.getDrugStorageId() as Long
        dispenseDetail["requestingOrgId"] = it.getRequestingOrgId() as Long
        dispenseDetail["medDispensedBy"] = it.getMedDispensedBy() as Long
        dispenseDetail["medDispensedAt"] = it.getMedDispensedAt() as Date
        dispenseDetail["chargedAt"] = it.getChargedAt() as Date
        dispenseDetail["inpMedDispAmount"] = it.getInpMedDispAmount()
        dispenseDetail["inpMedDispQty"] = it.getInpMedDispQty()
        dispenseDetail["retailPrice"] = it.getRetailPrice()
        
        // 计算单价
        if (BigDecimal.ZERO.compareTo(it.getInpMedDispQty()) == 0) {
            dispenseDetail["inpMedDispUnitPrice"] = it.getRetailPrice().multiply(it.getInpMedDispUnitConvFactor()).divide(it.getRetailPackConvFactor(), 2, BigDecimal.ROUND_HALF_UP)
        } else {
            dispenseDetail["inpMedDispUnitPrice"] = it.getInpMedDispAmount().multiply(it.getInpMedDispUnitConvFactor()).divide(it.getInpMedDispQty(), 2, BigDecimal.ROUND_HALF_UP)
        }
        
        dispenseDetail["retailPackConvFactor"] = it.getRetailPackConvFactor()
        dispenseDetail["inpMedDispUnitCode"] = it.getInpMedDispUnitCode() as Long
        dispenseDetail["inpMedDispUnitConvFactor"] = it.getInpMedDispUnitConvFactor() as BigDecimal
        dispenseDetail["basicPackUnitCode"] = it.getBasicPackUnitCode() as Long
        dispenseDetail["retailPackUnitCode"] = it.getRetailPackUnitCode() as Long
        dispenseDetail["herbDispTotalQty"] = it.getHerbDispTotalQty() as Integer
        dispenseDetail["herbDispDecoctionQty"] = it.getHerbDispDecoctionQty() as Integer
        
        // 处理执行计划
        def execPlanList = []
        it.getExecPlanList().each { execPlan ->
            def execPlanInfo = [:]
            execPlanInfo["inpMedDispReqId"] = execPlan.getInpMedDispReqId() as Long
            execPlanInfo["execPlanId"] = execPlan.getExecPlanId() as Long
            execPlanInfo["plannedExecAt"] = execPlan.getPlannedExecAt() as Date
            
            // 执行计划时间转中文
            execPlanInfo["plannedExecAtDesc"] = execAtTransCnDesc(
                frequencyMap[it.getOrderItem().getFreqCode() as Long], 
                execPlan.getPlannedExecAt() as Date, 
                it.getMedDispensedAt() as Date
            )
            
            execPlanInfo["inpMedDispDose"] = execPlan.getInpMedDispDose() as BigDecimal
            execPlanInfo["inpMedDispDoseUnitCode"] = execPlan.getInpMedDispDoseUnitCode() as Long
            execPlanInfo["barcode"] = execPlan.getBarcode()
            execPlanInfo["barcodePrefix"] = execPlan.getBarcodePrefix()
            execPlanInfo["dispenseRequestFlag"] = execPlan.getDispenseRequestFlag()
            
            // 获取剂量单位转换系数
            execPlanInfo["inpMedDispDoseConvFactor"] = medicinePackUnitConfMap.get(
                it.getMedicineId() + "_" + execPlan.getInpMedDispDoseUnitCode()
            )
            
            execPlanList.add(execPlanInfo)
            execPlanAllList.add(execPlanInfo)
        }
        
        execPlanList.sort(Comparator.comparing {Optional.ofNullable(it["execPlanId"]).orElse(0L) })
        dispenseDetail["execPlanList"] = execPlanList
        dispenseDetailAllList.add(dispenseDetail)
        
        // 构建药品信息
        if (!medicineMap.containsKey(medicineId)) {
            def medicineInfo = [:]
            medicineInfo["medicineId"] = medicineId
            
            // 从翻译数据中获取药品信息
            def medicineData = medicineTransMap.get(medicineId)["medicineData"] as Map
            if (Objects.nonNull(medicineData)) {
                medicineInfo["medicinePrimaryNo"] = medicineData["medicinePrimaryNo"]
                medicineInfo["commodityNameChinese"] = medicineData["commodityNameChinese"]
                medicineInfo["cadnChinese"] = medicineData["cadnChinese"]
                medicineInfo["spec"] = medicineData["pkgSpec"]
                medicineInfo["medicineSpec"] = medicineData["medicineSpec"]
                medicineInfo["dosageConvFactor"] = medicineData["dosageConvFactor"] as BigDecimal
                medicineInfo["dosageUnitCode"] = medicineData["dosageUnitCode"] as Long
                medicineInfo["medicineDosageFormCode"] = medicineData["medicineDosageFormCode"] as Long
                medicineInfo["medicineTypeCode"] = medicineData["medicineTypeCode"] as Long
                medicineInfo["medicineSubTypeCode"] = medicineData["medicineSubTypeCode"] as Long
                medicineInfo["usage"] = medicineData["usage"]
                medicineInfo["manufacturerId"] = medicineData["manufacturerId"]
                medicineInfo["psychotropicsCode"] = medicineData["psychotropicsCode"]
                medicineInfo["medicineNameInHospital"] = medicineData["medicineNameInHospital"]
                medicineInfo["medicineSpecInHospital"] = medicineData["medicineSpecInHospital"]
                
                // 处理药品别名
                medicineData["medicineAliasList"]?.collect { it["alias"] }?.findAll { it }?.join(",")?.with {
                    if (it) medicineInfo["medicineAlias"] = it
                }
            }
            
            medicineMap.put(medicineId, medicineInfo)
        }
        
        // 构建医嘱信息
        if (!orderItemMap.containsKey(medDispReqOrderItemId)) {
            def orderItem = it.getOrderItem()
            def orderItemInfo = [:]
            orderItemInfo["orderPeriodCode"] = orderItem.getOrderPeriodCode() as Long
            orderItemInfo["cliOrderId"] = orderItem.getCliOrderId() as Long
            orderItemInfo["cliOrderItemId"] = orderItem.getCliOrderItemId() as Long
            orderItemInfo["cliOrderTypeCode"] = orderItem.getCliOrderTypeCode() as Long
            orderItemInfo["seqNo"] = orderItem.getSeqNo() as Integer
            orderItemInfo["advice"] = orderItem.getAdvice()
            orderItemInfo["urgentFlag"] = orderItem.getUrgentFlag() as Long
            orderItemInfo["psychotropicsCode"] = orderItem.getPsychotropicsCode() as Long
            orderItemInfo["dosageRouteCode"] = orderItem.getDosageRouteCode() as Long
            orderItemInfo["freqCode"] = orderItem.getFreqCode() as Long
            orderItemInfo["freqTimes"] = frequencyMap[orderItem.getFreqCode() as Long]["freqTimes"]
            orderItemInfo["daysOfUse"] = null
            orderItemInfo["prescribedAt"] = orderItem.getPrescribedAt() as Date
            orderItemInfo["prescribingDoctorId"] = orderItem.getPrescribingDoctorId() as Long
            orderItemInfo["prescribingDeptId"] = orderItem.getPrescribingDeptId() as Long
            orderItemInfo["specialFreqCode"] = orderItem.getSpecialDecoctCode() as Long
            
            // 中草药属性
            orderItemInfo["cliOrderTemplateNo"] = orderItem.getMedRecipeTemplateNo()
            orderItemInfo["cliOrderTemplateName"] = orderItem.getMedRecipeTemplateName()
            orderItemInfo["herbalExtractNo"] = orderItem.getHerbalExtractNo()
            orderItemInfo["herbalExtractFlag"] = orderItem.getHerbalExtractFlag()
            orderItemInfo["secretPrescriptionFlag"] = orderItem.getSecretPrescriptionFlag()
            orderItemInfo["servedDecoctionCode"] = orderItem.getServedDecoctionCode()
            orderItemInfo["decoctionMethodCode"] = orderItem.getDecoctionMethodCode()
            orderItemInfo["usageDescTypeCode"] = orderItem.getUsageDescTypeCode()
            orderItemInfo["diagnosis"] = ""
            
            // 获取诊断信息
            def orderDiagnosis = orderDiagnosisTransMap.get(orderItem.getCliOrderId())
            if (Objects.nonNull(orderDiagnosis) && Objects.nonNull(orderDiagnosis["inpClinicalDiagnosisData"])) {
                orderItemInfo["diagnosis"] = orderDiagnosis["inpClinicalDiagnosisData"].collect { 
                    it["diagnosisDesc"] 
                }.join(",")
            }
            
            orderItemMap.put(medDispReqOrderItemId, orderItemInfo)
        }
    }
    
    // 术语、编号、长码翻译
    def transBasicBuilder = InterUtils.get().configTrans(request.head) {
        // 术语翻译
        trans(Translator.TERM, "genderCode", "genderCodeDesc")
        trans(Translator.TERM, "freqCode", "freqCodeDesc")
        trans(Translator.TERM, "dosageRouteCode", "dosageRouteCodeDesc")
        trans(Translator.TERM, "orderPeriodCode", "orderPeriodCodeDesc")
        trans(Translator.TERM, "psychotropicsCode", "psychotropicsCodeDesc")
        trans(Translator.TERM, "medicineDosageFormCode", "medicineDosageFormCodeDesc")
        trans(Translator.TERM, "medicineSubTypeCode", "medicineSubTypeCodeDesc")
        trans(Translator.TERM, "medicineTypeCode", "medicineTypeCodeDesc")
        trans(Translator.TERM, "dosageUnitCode", "dosageUnitCodeDesc").enableRemoveKeyField()
        trans(Translator.TERM, "basicPackUnitCode", "basicPackUnitCodeDesc").enableRemoveKeyField()
        trans(Translator.TERM, "retailPackUnitCode", "retailPackUnitCodeDesc").enableRemoveKeyField()
        trans(Translator.TERM, "inpMedDispUnitCode", "inpMedDispUnitCodeDesc").enableRemoveKeyField()
        trans(Translator.TERM, "inpMedDispDoseUnitCode", "inpMedDispDoseUnitCodeDesc").enableRemoveKeyField()
        trans(Translator.TERM, "cliOrderTypeCode", "cliOrderTypeCodeDesc")
        trans(Translator.TERM, "specialFreqCode", "specialFreqCodeDesc").enableRemoveKeyField()
        trans(Translator.TERM, "servedDecoctionCode", "servedDecoctionCodeDesc")
        trans(Translator.TERM, "decoctionMethodCode", "decoctionMethodCodeDesc")
        trans(Translator.TERM, "usageDescTypeCode", "usageDescTypeCodeDesc")
        
        // 中文描述翻译
        trans(Translator.TERM_DESC, "freqCode", "freqCodeChineseDesc").enableRemoveKeyField()
        trans(Translator.TERM_DESC, "dosageRouteCode", "dosageRouteCodeChineseDesc").enableRemoveKeyField()
        
        // SOID转OID
        trans(Translator.SOID_TO_OID, "genderCode", "genderCode")
        trans(Translator.SOID_TO_OID, "cliOrderTypeCode", "cliOrderTypeCode")
        trans(Translator.SOID_TO_OID, "orderPeriodCode", "orderPeriodCode")
        trans(Translator.SOID_TO_OID, "psychotropicsCode", "psychotropicsCode")
        trans(Translator.SOID_TO_OID, "urgentFlag", "urgentFlag")
        trans(Translator.SOID_TO_OID, "medicineDosageFormCode", "medicineDosageFormCode")
        trans(Translator.SOID_TO_OID, "medicineSubTypeCode", "medicineSubTypeCode")
        trans(Translator.SOID_TO_OID, "medicineTypeCode", "medicineTypeCode")
        trans(Translator.SOID_TO_OID, "herbalExtractFlag", "herbalExtractFlag")
        trans(Translator.SOID_TO_OID, "secretPrescriptionFlag", "secretPrescriptionFlag")
        trans(Translator.SOID_TO_OID, "servedDecoctionCode", "servedDecoctionCode")
        trans(Translator.SOID_TO_OID, "decoctionMethodCode", "decoctionMethodCode")
        trans(Translator.SOID_TO_OID, "dispenseRequestFlag", "dispenseRequestFlag")
        
        // 人员信息翻译
        trans(Translator.EMP_ID_TO_NO, "prescribingDoctorId", "prescribingDoctorNo").enableRemoveKeyField()
        trans(Translator.EMP_NAME, "prescribingDoctorId", "prescribingDoctorName").enableRemoveKeyField()
        trans(Translator.EMP_ID_TO_NO, "medDispensedBy", "medDispensedNo").enableRemoveKeyField()
        trans(Translator.EMP_NAME, "medDispensedBy", "medDispensedName").enableRemoveKeyField()
        
        // 部门信息翻译
        trans(Translator.ORG_DEPT_NO, "prescribingDeptId", "prescribingDeptNo").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NAME, "prescribingDeptId", "prescribingDeptName").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NO, "drugStorageId", "drugStorageNo")
        trans(Translator.ORG_DEPT_NAME, "drugStorageId", "drugStorageName")
        trans(Translator.ORG_DEPT_NO, "currentDeptId", "currentDeptNo").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NAME, "currentDeptId", "currentDeptName").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NO, "requestingOrgId", "requestingOrgNo").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NAME, "requestingOrgId", "requestingOrgName").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NO, "currentWardId", "currentWardNo").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NAME, "currentWardId", "currentWardName").enableRemoveKeyField()
        trans(Translator.ORG_DEPT_NAME, "manufacturerId", "manufacturerName").enableRemoveKeyField()
        
        // 床位号查询
        trans(MaterialTranslatorConstant.INP_ENCOUNTER, "encounterId", "#bedNo>bedNo")
    }
    
    // 执行翻译
    List allTransDataList = encounterMap.values() + medicineMap.values() + orderItemMap.values() + dispenseDetailAllList + execPlanAllList
    transBasicBuilder.build(allTransDataList)
    
    // 处理给药途径中文描述
    orderItemMap.values().forEach { orderItem ->
        orderItem["dosageRouteCodeChineseDesc"] = StringUtils.isNotBlank(orderItem["dosageRouteCodeChineseDesc"]) ? 
            orderItem["dosageRouteCodeChineseDesc"] : orderItem["dosageRouteCodeDesc"]
    }
    
    // 组装最终结果
    def resultList = []
    dispenseDetailAllList.groupBy { it["encounterId"] as Long }.each { entry ->
        def encounterPatient = [:]
        def encounterId = entry.getKey() as Long
        encounterPatient["encounterId"] = encounterId
        
        // 添加患者信息
        if (encounterMap.containsKey(encounterId)) {
            encounterPatient = encounterMap.get(encounterId)
            encounterPatient["patientName"] = encounterPatient["fullName"]
            
            // 处理年龄
            def indexYear = Optional.ofNullable(encounterPatient["ageDisplay"]).orElse("0岁").toString().indexOf("岁")
            def age = 0
            if (indexYear != -1) {
                age = Integer.parseInt(Optional.ofNullable(encounterPatient["ageDisplay"]).orElse("0岁").toString().substring(0, indexYear))
            }
            encounterPatient["age"] = age
            
            // 获取患者身份证号
            def roleIdentityList = personTransMap.get(encounterPatient["personId"] as Long)["personData"]["roleIdentityList"]
            def identityNo = roleIdentityList.find{
                it["identityTypeCode"] as Long == 399468991
            }?.identityNo as String
            encounterPatient["caseNo"] = identityNo
        }
        
        // 添加位置信息
        if (encounterLocationMap.containsKey(encounterId)) {
            encounterPatient["locationName"] = encounterLocationMap[encounterId]
        }
        
        // 组装发药明细
        def encounterDispenseDetailList = []
        entry.getValue().each { dispenseDetail ->
            // 添加药品信息
            if (medicineMap.containsKey(dispenseDetail["medicineId"] as Long)) {
                dispenseDetail["medicineInfo"] = medicineMap.get(dispenseDetail["medicineId"] as Long)
            }
            
            // 添加医嘱信息
            if (orderItemMap.containsKey(dispenseDetail["medDispReqOrderItemId"] as Long)) {
                dispenseDetail["orderItem"] = orderItemMap.get(dispenseDetail["medDispReqOrderItemId"] as Long)
            }
            
            encounterDispenseDetailList.add(dispenseDetail)
        }
        
        // 排序
        def sortList = encounterDispenseDetailList.sort { o1, o2 ->
            (o1["execPlanList"] as List).get(0)["plannedExecAt"] <=> (o2["execPlanList"] as List).get(0)["plannedExecAt"] ?: 
                    Optional.ofNullable(o1["orderItem"]).map { orderItem -> orderItem["cliOrderId"] as Long }.orElse(0) <=> 
                    Optional.ofNullable(o2["orderItem"]).map { orderItem -> orderItem["cliOrderId"] as Long }.orElse(0) ?: 
                    Optional.ofNullable(o1["orderItem"]).map { orderItem -> orderItem["cliOrderItemId"] as Long }.orElse(0) <=> 
                    Optional.ofNullable(o2["orderItem"]).map { orderItem -> orderItem["cliOrderItemId"] as Long }.orElse(0) ?: 
                    (o1["execPlanList"] as List).get(0)["execPlanId"] <=> (o2["execPlanList"] as List).get(0)["execPlanId"]
        }
        
        encounterPatient["dispenseDetailList"] = sortList
        resultList.add(encounterPatient)
    }
    
    // 按床位号排序
    resultList.sort(Comparator.comparing { it->Optional.ofNullable(it["bedSortNo"] as Integer).orElse(0) })
    
    // 返回结果
    return ["encounterPatientList": resultList]
    
} catch (Exception e) {
    println("查询住院发药明细时发生异常: ${e.getMessage()}")
    e.printStackTrace()
    return ["encounterPatientList": []]
}

// 查询剂量单位对应的系数
Map<String, BigDecimal> getMedicinePackUnitConvertConf(List<Pair<Long, Long>> pariList, Long hospitalSoId) {
    Set<Long> medicineIdSet = pariList.collect { it.getLeft() }.unique()
    Map<Long, MedicineOutputBO> medicineInfoMap = medicineQuerySdk.queryMedicineMap(new ArrayList<>(medicineIdSet), hospitalSoId)
    Map<String, BigDecimal> resultMap = MapUtil.newHashMap()
    
    pariList.forEach({ pair ->
        MedicineOutputBO medicinePackingUnitInfo = medicineInfoMap.get(pair.getLeft())
        if (Objects.nonNull(medicinePackingUnitInfo)) {
            // 处理包装单位
            medicinePackingUnitInfo.getPackingUnitList().forEach({ medicinePackingUnitUseType ->
                if (pair.getRight() == medicinePackingUnitUseType.getPackUnitCode()) {
                    resultMap.put(pair.getLeft() + "_" + pair.getRight(), 
                        BigDecimal.valueOf(medicinePackingUnitUseType.getRefPackUnitConvFactor()))
                }
            })
            
            // 处理可用包装单位
            Optional.ofNullable(medicinePackingUnitInfo.getAvalPackingUnitList()).orElse(ListUtil.emptyList()).forEach({ medicineAvalPackingUnit ->
                if (pair.getRight() == medicineAvalPackingUnit.getPackUnitCode()) {
                    resultMap.put(pair.getLeft() + "_" + pair.getRight(), 
                        medicineAvalPackingUnit.getConvertFactorNumerator().divide(
                            medicineAvalPackingUnit.getConvertFactorDenominator(), 6, BigDecimal.ROUND_HALF_UP))
                }
            })
            
            // 处理可用剂量单位
            Optional.ofNullable(medicinePackingUnitInfo.getAvalDosageUnitList()).orElse(ListUtil.emptyList()).forEach({ medicationAvalDosageUnit ->
                if (pair.getRight() == medicationAvalDosageUnit.getDosageUnitCode()) {
                    resultMap.put(pair.getLeft() + "_" + pair.getRight(), 
                        medicationAvalDosageUnit.getConvertFactorNumerator().divide(
                            medicationAvalDosageUnit.getConvertFactorDenominator(), 6, BigDecimal.ROUND_HALF_UP))
                }
            })
        }
    })
    
    return resultMap
}

// 执行时间转中文
def execAtTransCnDesc(def frequency, Date execAt, Date dispensedAt) {
    if (Objects.isNull(execAt)) {
        return ""
    }
    
    if (Objects.isNull(frequency)) {
        return DateFormatUtil.formatDate("dd HH", execAt) + "时"
    }
    
    if (frequency["freqTypeCode"] == 98566L || frequency["freqTypeCode"] == 98569L) {
        return frequency["freqNameCn"]
    }
    
    def hourStr = DateFormatUtil.formatDate("HH时", execAt)
    if (execAt.before(DateUtil.beginOfDate(dispensedAt)) && execAt.after(DateUtil.addDays(DateUtil.beginOfDate(dispensedAt), -1))) {
        return "昨" + hourStr
    }
    
    if (execAt.after(DateUtil.beginOfDate(new Date())) && execAt.before(DateUtil.endOfDate(dispensedAt))) {
        return "今" + hourStr
    }
    
    if (execAt.after(DateUtil.endOfDate(new Date())) && execAt.before(DateUtil.addDays(DateUtil.endOfDate(dispensedAt), 1))) {
        return "明" + hourStr
    }
    
    return DateFormatUtil.formatDate("dd日HH时", execAt)
}
```

## 参考脚本结构

生成的脚本会参考以下标准结构：

1. **导入必要的库**：根据业务需求导入相关库
2. **获取输入参数**：处理用户输入的参数
3. **业务逻辑实现**：根据用户描述实现核心业务逻辑
4. **错误处理**：添加异常捕获和错误处理
5. **结果返回**：构建并返回处理结果

## 注意事项

- 请提供清晰、详细的中文描述，以便生成更准确的脚本
- 参数定义应包括名称、类型和默认值（如果有）
- 输出值应明确类型和格式要求
- 生成的脚本可能需要根据实际环境进行调整
- 对于复杂的业务逻辑，可能需要提供更详细的描述

## 支持的功能

- 基本算术运算
- 条件判断语句
- 循环结构
- 字符串处理
- 列表和映射操作
- 文件读写操作
- 网络请求（HTTP/HTTPS）
- JSON处理
- 函数定义和调用
- 异常处理

## 示例场景

### 场景1：文件处理
**用户描述**：读取一个文本文件，统计其中包含特定关键词的行数，并输出统计结果。

**参数**：
- filePath：文件路径（字符串）
- keyword：关键词（字符串）

**输出**：包含关键词的行数（整数）

### 场景2：网络请求
**用户描述**：调用一个REST API接口，获取数据并解析返回结果。

**参数**：
- apiUrl：API接口地址（字符串）
- requestMethod：请求方法（字符串，如GET、POST）
- requestData：请求数据（JSON对象）

**输出**：API返回的解析结果（JSON对象）

### 场景3：数据转换
**用户描述**：将一个列表中的所有元素转换为大写，并过滤掉空字符串。

**参数**：
- inputList：输入列表（列表）

**输出**：处理后的列表（列表）

### 场景4：日期处理
**用户描述**：计算当前日期加上指定天数后的日期。

**参数**：
- days：要添加的天数（整数）

**输出**：计算后的日期（日期对象）

### 场景5：HTTP请求与JSON处理
**用户描述**：调用一个需要认证的API接口，首先获取token，然后使用token调用业务接口获取数据。

**参数**：
- tokenUrl：获取token的接口地址（字符串）
- businessUrl：业务接口地址（字符串）
- authParams：认证参数（JSON对象）
- businessParams：业务请求参数（JSON对象）

**输出**：业务接口返回的数据（JSON对象）

## 生成脚本的特点

1. **结构清晰**：遵循标准的groovy脚本结构，便于理解和维护
2. **注释完善**：关键部分添加详细注释，提高代码可读性
3. **错误处理**：包含异常捕获和错误处理机制
4. **日志记录**：添加适当的日志记录，便于调试和问题排查
5. **参数验证**：对输入参数进行基本验证，提高脚本健壮性
6. **结果返回**：按照标准格式构建并返回处理结果

## 如何使用

1. 提供清晰、详细的中文业务逻辑描述
2. 回答关于参数定义的问题，包括参数名称、类型和默认值
3. 确认期望的输出值类型和格式
4. 查看生成的脚本代码，根据实际需求进行调整
5. 将脚本集成到项目中使用

## wn-mcp 支持

### 配置说明

该技能已配置为支持wn-mcp环境，包含以下配置：

- **启用状态**：已启用
- **版本**：1.0
- **兼容性**：支持wn-mcp 1.0.0及以上版本
- **依赖**：com.alibaba:fastjson

### 在wn-mcp中使用

1. **技能调用方式**：
   - 在wn-mcp对话中使用 `@wn_interface_groovy_created` 指令调用
   - 或通过技能列表选择 "Groovy脚本生成器"

2. **参数传递**：
   - 直接描述业务需求，技能会自动收集参数
   - 示例："生成一个查询患者信息的groovy脚本，需要输入患者ID和医院编码"

3. **返回结果**：
   - 生成的groovy脚本代码
   - 脚本包含完整的结构和注释
   - 符合wn-mcp环境的编码规范

4. **环境要求**：
   - wn-mcp 1.0.0及以上版本
   - 项目中已引入fastjson依赖
   - 足够的执行权限

5. **故障排除**：
   - 如遇到依赖问题，请确保项目中已添加 `com.alibaba:fastjson` 依赖
   - 如遇到权限问题，请检查执行用户的权限设置
   - 如遇到脚本执行错误，请检查脚本中的参数和环境配置

### 示例调用

**用户输入**：
```
@wn_interface_groovy_created 生成一个查询患者高值耗材的groovy脚本，输入医院编码、医院名称和耗材条码
```

**技能响应**：
```
请提供hospitalCode的类型和默认值：
请提供hospitalName的类型和默认值：
请提供barcode的类型和默认值：
请确认输出值的类型：
```

**生成结果**：
```groovy
// 生成的符合wn-mcp规范的groovy脚本
```