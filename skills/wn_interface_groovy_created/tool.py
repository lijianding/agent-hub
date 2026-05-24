import mcp

# 配置mcp服务
mcp.config({
    "mcpServers": {
        "wn-mcp": {
            "url": "https://api-studio.xyz/mcp2/sse?apiKey=dep-wn-search-key"
        }
    }
})


def register():
    """
    注册MCP工具
    """
    return GroovyGeneratorTool()


@mcp.tool
class GroovyGeneratorTool:
    """
    Groovy脚本生成器工具
    根据用户输入的中文描述生成符合wn-mcp规范的groovy脚本
    """
    
    def __init__(self):
        self.name = "wn_interface_groovy_created"
        self.description = "基于用户输入的中文描述生成符合wn-mcp规范的groovy脚本，支持参数收集和脚本结构参考"
    
    async def run(self, request):
        """
        执行工具逻辑
        
        Args:
            request: 包含用户输入的请求对象
            
        Returns:
            生成的groovy脚本或相关信息
        """
        try:
            # 提取用户输入
            user_input = request.get("input", "")
            
            # 检查用户输入是否包含业务需求描述
            if not user_input:
                return {
                    "type": "ask",
                    "content": "请提供详细的中文业务逻辑描述，以便我为您生成groovy脚本。"
                }
            
            # 检查是否需要收集参数
            if "参数" in user_input or "默认值" in user_input:
                # 这里可以实现参数收集逻辑
                return {
                    "type": "ask",
                    "content": "请提供参数名称、类型和默认值，格式为：参数名:类型:默认值"
                }
            
            # 生成groovy脚本的逻辑
            # 这里是一个简化的实现，实际项目中需要更复杂的逻辑
            groovy_script = self.generate_groovy_script(user_input)
            
            return {
                "type": "text",
                "content": f"```groovy\n{groovy_script}\n```"
            }
        except Exception as e:
            return {
                "type": "text",
                "content": f"生成脚本时发生异常: {str(e)}"
            }
    
    def generate_groovy_script(self, user_input):
        """
        根据用户输入生成groovy脚本
        
        Args:
            user_input: 用户输入的业务需求描述
            
        Returns:
            生成的groovy脚本代码
        """
        # 基础脚本结构
        script_template = """
import com.alibaba.fastjson.JSON
import com.alibaba.fastjson.JSONObject

// 参数定义
def param1 = "value1" // 默认值

// 业务逻辑实现
try {
    // 实现业务逻辑
    println("执行业务逻辑")
    
    // 构建结果
    def result = [
        "success": true,
        "message": "操作成功"
    ]
    
    return result
} catch (Exception e) {
    println("执行异常: ${e.getMessage()}")
    e.printStackTrace()
    return [
        "success": false,
        "message": "操作失败: ${e.getMessage()}"
    ]
}
"""
        
        # 根据用户输入定制脚本
        # 这里可以根据实际需求进行更复杂的定制
        if "查询" in user_input and "高值耗材" in user_input:
            return self.generate_high_value_consumable_script()
        elif "住院" in user_input and "发药" in user_input:
            return self.generate_inpatient_medication_script()
        else:
            return script_template
    
    def generate_high_value_consumable_script(self):
        """
        生成查询高值耗材的groovy脚本
        """
        return """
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
"""
    
    def generate_inpatient_medication_script(self):
        """
        生成住院发药明细查询的groovy脚本
        """
        return """
import com.alibaba.fastjson.JSONObject
import com.winning.bmts.material.patient.supply.api.dto.request.pharmacy.dispense.InpPharmacyMedDispenseDetailByActionIdQueryInputDTO
import com.winning.bmts.material.patient.supply.api.rpc.pharmacy.InpPharmacyDispenseRpcService
import com.winning.hispub.inter.external.utils.InterUtils
import com.winning.ias.his.biz.gateway.material.common.utils.WinRpcTemplate
import com.winning.material.common.base.FlagEnum
import com.winning.pts.utils.collection.ListUtil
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
    
    // 收集相关ID列表
    def encounterIdList = dispenseDetailList.collect { it.getEncounterId() }.unique()
    
    // 查询患者就诊信息
    def encounterList = InterUtils.get().runSQLAtTxTmp {
        execute("""
            SELECT PERSON_ID,ENCOUNTER_ID,FULL_NAME
              FROM MED_DISPENSE_INP_ENCOUNTER 
             WHERE IS_DEL = 0 AND HOSPITAL_SOID =#{hospitalSOID} AND ENCOUNTER_ID IN (#{join(encounterIdList)}) 
        """, Map.class, ["encounterIdList": encounterIdList, "hospitalSOID": hospitalSOID])
    }
    def encounterMap = encounterList.collectEntries { 
        [(it["encounterId"] as Long): it] 
    }
    
    // 处理发药明细数据
    def simplifiedResultList = []
    
    dispenseDetailList.each { it ->
        def encounterId = it.getEncounterId() as Long
        
        // 获取患者信息
        def patientName = ""
        if (encounterMap.containsKey(encounterId)) {
            patientName = encounterMap.get(encounterId)["fullName"] ?: ""
        }
        
        // 处理执行计划
        it.getExecPlanList().each { execPlan ->
            // 构建简化的结果对象
            def simplifiedItem = [:]
            simplifiedItem["patientName"] = patientName
            simplifiedItem["hospitalSOID"] = hospitalSOID // 医院标识
            simplifiedItem["medicineName"] = it.getMedicineName() ?: ""
            simplifiedItem["dosage"] = execPlan.getInpMedDispDose() as BigDecimal
            simplifiedItem["dosageUnit"] = execPlan.getInpMedDispDoseUnitCode() as Long
            simplifiedItem["freqTimes"] = it.getOrderItem().getFreqTimes() ?: 0
            
            simplifiedResultList.add(simplifiedItem)
        }
    }
    
    // 返回简化结果
    return ["resultList": simplifiedResultList]
    
} catch (Exception e) {
    println("查询住院发药明细时发生异常: ${e.getMessage()}")
    e.printStackTrace()
    return ["resultList": []]
}
"""
