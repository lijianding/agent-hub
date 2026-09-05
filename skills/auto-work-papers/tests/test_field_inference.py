"""
auto-work-papers 字段推断规则单元测试。

语义推断是这套 skill 的核心资产，也是最容易在"顺手改个关键词"时被改坏的地方。
这里把业务口径固化成断言，改规则时先看是测试错了还是规则错了。

运行：
    PY="$HOME/.workbuddy/binaries/python/envs/default/bin/python3"
    cd /Users/mac/agent-hub/skills/auto-work-papers
    "$PY" -m unittest discover -s tests -v

测试只依赖标准库，不连网络、不碰云文档。
"""
from __future__ import annotations

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

from field_mapper import (  # noqa: E402
    infer_draft_type,
    infer_impact,
    infer_priority,
    infer_urgency,
    normalize_date,
)


class TestNormalizeDate(unittest.TestCase):
    """日期统一成 YYYY-MM-DD，兼容中文、点、斜杠、紧凑和带时间的写法。"""

    def test_common_formats(self):
        cases = {
            "2026年9月3日": "2026-09-03",
            "2026.08.04": "2026-08-04",
            "2026/8/4": "2026-08-04",
            "2026-8-4": "2026-08-04",
            "20260804": "2026-08-04",
            "2026-09-03": "2026-09-03",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(normalize_date(raw), expected)

    def test_datetime_string_strips_time(self):
        self.assertEqual(normalize_date("2026-09-03 10:30:00"), "2026-09-03")
        self.assertEqual(normalize_date("2026-09-03T10:30:00"), "2026-09-03")

    def test_date_objects(self):
        self.assertEqual(normalize_date(datetime.date(2026, 9, 3)), "2026-09-03")
        self.assertEqual(
            normalize_date(datetime.datetime(2026, 9, 3, 10, 30)), "2026-09-03"
        )

    def test_empty_and_unknown(self):
        self.assertEqual(normalize_date(""), "")
        self.assertEqual(normalize_date(None), "")
        # 识别不了就原样返回，不臆造日期
        self.assertEqual(normalize_date("下周三"), "下周三")


class TestDraftType(unittest.TestCase):
    """底稿类型按 DRAFT_TYPE_KEYWORDS 顺序匹配，先命中者胜出。"""

    def test_bug_signals_win_first(self):
        for text in ("系统报错无法保存", "页面数据不显示", "保存后数据丢失"):
            with self.subTest(text=text):
                self.assertEqual(infer_draft_type(text), "系统BUG类")

    def test_drug_dictionary_is_basic_data_not_config(self):
        """药品字典走基础数据，只有「字典配置/字典维护」才走参数配置类。"""
        self.assertEqual(infer_draft_type("药品字典拆零调拨有问题"), "基础数据")

    def test_report_beats_config(self):
        """报表单据类排在参数配置类之前，「统计报表需要确认」归报表。"""
        self.assertEqual(infer_draft_type("药房药库统计报表需要确认"), "报表单据类")

    def test_auto_behaviour_is_new_requirement(self):
        """「自动更新/自动带出」是需求诉求，不是 BUG。"""
        self.assertEqual(
            infer_draft_type("住院登记后根据医保读卡信息自动更新费别"), "新增需求类"
        )

    def test_explain_and_operation(self):
        self.assertEqual(infer_draft_type("这个字段是什么意思，需要解释一下"), "解释类")
        self.assertEqual(infer_draft_type("操作步骤太麻烦，怎么使用"), "操作错误类")


class TestImpact(unittest.TestCase):
    """影响度：高危信号词判高，优化建议类判低，其余为中。"""

    def test_patient_alone_is_not_high(self):
        """裸「患者」不是高影响信号——医院描述里几乎都带这两个字。"""
        self.assertEqual(infer_impact("三无患者流程设置"), "中")
        self.assertEqual(infer_impact("护理文书模板提示不清"), "中")

    def test_high_signals(self):
        for text in ("系统崩溃无法使用", "医保结算失败", "医嘱无法录入"):
            with self.subTest(text=text):
                self.assertEqual(infer_impact(text), "高")

    def test_low_signals(self):
        self.assertEqual(infer_impact("建议优化界面"), "低")


class TestUrgency(unittest.TestCase):
    """紧急度：可排期事项判一般，但资金/医保链路不能被降级。"""

    def test_schedulable_is_normal(self):
        self.assertEqual(infer_urgency("统计报表需要优化"), "一般")

    def test_money_chain_never_downgraded(self):
        """「减免金额并且报表体现」含报表，但涉及钱，仍判紧急。"""
        self.assertEqual(infer_urgency("减免金额并且报表体现"), "紧急")

    def test_explicit_not_urgent_still_upgraded_for_medical_insurance(self):
        self.assertEqual(infer_urgency("医保结算报错，不急"), "紧急")

    def test_critical_path(self):
        self.assertEqual(infer_urgency("医嘱无法录入"), "紧急")


class TestPriority(unittest.TestCase):
    """优先级矩阵：影响度 + 紧急度推导，系统功能异常额外抬升。"""

    def test_matrix(self):
        cases = [
            (("高", "危急"), "", "A级"),
            (("高", "紧急"), "", "B级"),
            (("中", "危急"), "", "B级"),
            (("低", "一般"), "", "D级"),
            (("中", "一般"), "", "C级"),
        ]
        for (impact, urgency), draft_type, expected in cases:
            with self.subTest(impact=impact, urgency=urgency):
                self.assertEqual(
                    infer_priority(impact, urgency, draft_type=draft_type), expected
                )

    def test_bug_with_urgent_is_promoted(self):
        """系统功能异常 + 紧急 → B级，不能停留在 C级。"""
        self.assertEqual(
            infer_priority("中", "紧急", draft_type="系统BUG类"), "B级"
        )

    def test_non_bug_with_urgent_stays_c(self):
        """同样是紧急，非系统BUG类不享受提级。"""
        self.assertEqual(
            infer_priority("中", "紧急", draft_type="新增需求类"), "C级"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
