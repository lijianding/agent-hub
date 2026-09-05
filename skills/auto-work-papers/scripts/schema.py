"""
Core field definitions for auto-work-papers.

The workbook at output/实施底稿.xlsx is the source of truth for layout,
validation lists, hidden columns, number formats, and copied styles. This file
only keeps canonical field names, fallback options, and deterministic inference
keywords used when the workbook cannot provide a value.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


SHEET_NAME = "工作底稿"
HEADER_ROW = 1
DEFAULT_TEMPLATE_ROW = 2
MAX_GAP = 50
# 全技能统一的日期格式：yyyy-mm-dd，短横线分隔。
# 历史值曾误用 "%Y\%m\%d"（反斜杠分隔），已统一为短横线，不要改回。
DATE_INPUT_FORMAT = "%Y-%m-%d"


CANONICAL_COLUMNS = [
    "序号",
    "tfs需求号",
    "系统/模块",
    "问题描述",
    "AI建议",
    "影响度",
    "紧急度",
    "优先级别",
    "底稿类型",
    "底稿状态",
    "解决办法",
    "处理责任人",
    "提出科室",
    "提出人",
    "提出日期",
    "计划解决日期",
    "变更计划日期(变更后日期)",
    "实际解决日期",
    "错误截图",
]

# Backward-compatible aliases used by the old implementation.
COLUMNS_18 = CANONICAL_COLUMNS
REQUIRED_FIELDS = ["问题描述", "系统/模块", "底稿类型", "底稿状态"]

FALLBACK_DROP_DOWN_VALUES = {
    "系统/模块": [
        "HIS基础", "HIS财务医保", "HIS药房药库", "院长查询",
        "门诊输液室", "门诊护士站", "接口", "医技", "手术管理系统",
        "病区护士站", "住院医生站", "门诊医生站", "物资", "嘉和病历",
        "CIS住院", "医技收费子系统", "CIS门诊", "CIS门诊病历",
        "NIS护士站", "体检系统", "重症系统", "手麻系统", "PDA", "系统/模块",
    ],
    "影响度": ["高", "中", "低"],
    "紧急度": ["危急", "紧急", "一般"],
    "优先级别": ["A级", "B级", "C级", "D级"],
    "底稿类型": [
        "解释类", "操作错误类", "系统BUG类", "新增需求类",
        "参数配置类", "报表单据类", "基础数据", "其他",
    ],
    "底稿状态": [
        "1.新收集", "2.待院方确认", "3.待内部确认", "4.产品处理中",
        "5.开发处理中", "6.测试处理中", "7.实施处理中", "8.待变更升级",
        "9.已处理", "10.已关闭",
    ],
}

DROP_DOWN_VALUES = FALLBACK_DROP_DOWN_VALUES


FIELD_ALIASES = {
    "底稿编号": "序号",
    "编号": "序号",
    "TFS需求号": "tfs需求号",
    "tfsid": "tfs需求号",
    "tfs编号": "tfs需求号",
    "需求号": "tfs需求号",
    "系统": "系统/模块",
    "模块": "系统/模块",
    "系统模块": "系统/模块",
    "问题": "问题描述",
    "描述": "问题描述",
    "问题现象": "问题描述",
    "问题描述": "问题描述",
    "AI建议": "AI建议",
    "ai建议": "AI建议",
    "优先级": "优先级别",
    "系统BUG类": "优先级别",
    "系统bug类": "优先级别",
    "BUG级别": "优先级别",
    "bug级别": "优先级别",
    "已完成": "底稿类型",
    "问题分类": "底稿类型",
    "分类": "底稿类型",
    "责任人": "处理责任人",
    "变更计划日期变更后日期": "变更计划日期(变更后日期)",
    "变更计划日期(变更后日期)": "变更计划日期(变更后日期)",
    "计划变更日期": "变更计划日期(变更后日期)",
    "截图": "错误截图",
    "图片": "错误截图",
}


DATE_FIELDS = {
    "提出日期",
    "计划解决日期",
    "变更计划日期(变更后日期)",
    "实际解决日期",
}


@dataclass
class WorkbookSpec:
    """Runtime schema extracted from the real implementation workbook."""

    path: str
    sheet_name: str
    headers: Dict[str, int]
    original_headers: Dict[str, str]
    dropdowns: Dict[str, List[str]] = field(default_factory=dict)
    required_fields: List[str] = field(default_factory=lambda: list(REQUIRED_FIELDS))
    date_fields: List[str] = field(default_factory=list)
    template_row: int = DEFAULT_TEMPLATE_ROW
    max_column: int = 0
    autofilter_ref: Optional[str] = None

    def ordered_fields(self) -> List[str]:
        return [name for name, _ in sorted(self.headers.items(), key=lambda kv: kv[1])]

    def valid_values(self, field_name: str) -> List[str]:
        canonical = normalize_field_name(field_name)
        return self.dropdowns.get(canonical) or FALLBACK_DROP_DOWN_VALUES.get(canonical, [])


def normalize_field_name(value: Any) -> str:
    """Canonicalize Excel headers and JSON keys without losing domain meaning."""
    if value is None:
        return ""
    text = str(value).strip()
    text = text.replace("（", "(").replace("）", ")")
    text = re.sub(r"[\s\u3000]+", "", text)
    return FIELD_ALIASES.get(text, text)


def normalize_record_keys(record: Dict[str, Any]) -> Dict[str, Any]:
    normalized: Dict[str, Any] = {}
    for key, value in record.items():
        field = normalize_field_name(key)
        if field:
            normalized[field] = value
    return normalized


def first_valid(field_name: str, values: Dict[str, List[str]] | None = None) -> str:
    options = (values or FALLBACK_DROP_DOWN_VALUES).get(field_name, [])
    return options[0] if options else ""


MODULE_KEYWORDS = {
    "手麻系统": [
        "手麻", "麻醉", "麻醉记录", "麻醉方式", "手术间", "手术物品",
        "主刀医师", "二助", "三助", "血气分析仪联机", "手术系统", "局部麻醉",
    ],
    "PDA": ["PDA", "移动护理", "扫码执行", "外部查询服务"],
    "手术管理系统": ["手术申请", "手术预约", "手术排班", "手术管理", "手术登记"],
    "重症系统": ["重症", "ICU", "监护仪", "无创血压", "泵入", "重症监护"],
    "HIS药房药库": ["药房", "药库", "药品", "耗材", "发药", "退药", "库存"],
    "接口": ["接口", "联机", "对接", "集成", "同步", "上传", "下载"],
    "医技": ["检验", "检查", "PACS", "LIS", "影像", "CT", "B超", "血气"],
    "病区护士站": ["病区", "护士站", "护理文书", "护理"],
    "NIS护士站": ["NIS", "护理信息"],
    "CIS住院": ["CIS", "住院临床", "住院病历", "重症", "ICU", "气囊压力"],
    "住院医生站": ["住院医生", "住院医嘱", "医嘱"],
    "门诊医生站": ["门诊医生", "诊间"],
    "HIS财务医保": ["医保", "结算", "收费", "发票"],
    "HIS基础": ["HIS基础", "基础数据", "字典"],
    "嘉和病历": ["嘉和", "电子病历"],
    "体检系统": ["体检", "随访"],
}


# 顺序即优先级：先命中的规则胜出。
# 说明：参数配置类刻意保留「模式/需确认」而不再用裸「字典」，避免药品字典类
# 基础数据问题被误判成配置问题；「药品字典/拆零/调拨」归入基础数据。
DRAFT_TYPE_KEYWORDS = [
    (
        ["报错", "异常", "闪退", "崩溃", "错误", "bug", "BUG", "不能", "无法",
         "失败", "不对", "不准", "不准确", "不显示", "不生效", "丢失",
         "覆盖", "显示异常", "同步不及时"],
        "系统BUG类",
    ),
    (
        ["新增", "增加", "添加", "需要支持", "希望", "实现", "能否", "是否支持",
         "补录", "对接", "联机", "开检验申请单", "上传", "垫付",
         "需要设置", "需要体现", "需体现",
         # 「住院登记后根据医保读卡信息自动更新费别」这类诉求是典型需求，
         # 但没有「需要/希望」等显式词，靠自动化动词识别。
         "自动更新", "自动带出", "自动获取", "自动填充", "自动计算"],
        "新增需求类",
    ),
    (
        ["打印", "单据", "票据", "凭条", "清单", "分界线"],
        "报表单据类",
    ),
    (
        ["报表", "统计", "汇总", "质控统计", "按评分统计"],
        "报表单据类",
    ),
    (
        ["参数", "配置", "开关", "设置", "模式", "需确认", "需要确认",
         "预警", "字典配置", "字典维护"],
        "参数配置类",
    ),
    (
        ["基础数据", "物价", "药品目录", "收费项目", "数据维护",
         "药品字典", "拆零", "调拨", "历史数据", "历史入库", "信息维护"],
        "基础数据",
    ),
    (
        ["解释", "说明", "培训", "指导", "文档", "含义", "是什么"],
        "解释类",
    ),
    (
        ["操作", "步骤", "流程", "方法", "如何使用", "怎么用"],
        "操作错误类",
    ),
]


# 影响度：命中「高」关键词即为高，命中「低」即为低，其余按中处理（见 field_mapper.infer_impact 兜底）。
# 这里只列有把握的业务关键性信号，避免过泛的词（如「药品」「发药」）把配置类问题也拉成高。
IMPACT_KEYWORDS = {
    "高": [
        # 注意：刻意不收裸「患者」——医院场景描述里几乎都带患者二字，会成噪声。
        # 真正涉及患者安全的高影响项由「医嘱/监护/生命体征/计费」等词覆盖。
        "崩溃", "无法使用", "计费", "核心", "阻塞", "瘫痪", "数据错",
        "死机", "医嘱", "监护", "生命体征", "血气", "无法录入", "不显示",
        "患者安全", "患者信息错误",
        # 资金/医保链路：出错直接造成结算或收费错误
        "医保", "结算", "退费", "发票", "垫付", "报销", "费用", "收费",
        # 药品追溯码受监管要求，错了有合规风险
        "追溯码",
        # 挂号是门诊入口流程，报错即阻塞
        "挂号",
    ],
    "低": ["优化", "建议", "美观", "调整", "改进", "缩小", "更好", "方便"],
}


# 命中这些词时，紧急度不降为「一般」——资金/医保/合规链路即使措辞温和
# （例如"…需要收费体现出来，并且报表体现"）也不能当成可排期的报表需求。
URGENCY_OVERRIDE_KEYWORDS = [
    "医保", "结算", "退费", "发票", "垫付", "报销", "费用", "收费",
    "追溯码", "挂号", "医嘱", "计费",
    # 资金链路补漏：「减免金额并且报表体现」这类措辞里没有上面任何一个词，
    # 但涉及钱就不能被「报表/统计/建议」降级。
    "金额", "减免", "退款", "欠费", "押金", "预交金", "对账", "缴款", "到账",
]


URGENCY_KEYWORDS = {
    "危急": ["紧急", "立即", "马上", "严重", "核心", "崩溃", "危急", "无法使用"],
    # 非实时/可排期处理的事项：统计报表、盘点、历史数据、维护确认类
    "一般": ["不急", "后续", "有空", "优化", "改进", "缩小", "美观",
             "统计", "报表", "盘点", "历史", "维护", "查询", "建议"],
}
