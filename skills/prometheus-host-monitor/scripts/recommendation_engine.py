"""
修复建议引擎

根据检测结果生成具体的修复建议和排查步骤
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """修复建议引擎"""

    def __init__(self, rules: Dict = None):
        """
        初始化建议引擎

        Args:
            rules: 建议规则字典，默认从 recommendation_rules 导入
        """
        if rules is None:
            from recommendation_rules import RECOMMENDATION_RULES, PRIORITY_ORDER
            self.rules = RECOMMENDATION_RULES
            self.priority_order = PRIORITY_ORDER
        else:
            self.rules = rules
            self.priority_order = {
                "critical": 0,
                "high": 1,
                "medium": 2,
                "low": 3
            }

    def generate(self, findings: List[Dict]) -> List[Dict[str, Any]]:
        """
        根据问题列表生成修复建议

        Args:
            findings: 检测到的问题列表

        Returns:
            [
                {
                    "priority": "high|medium|low",
                    "action": "行动描述",
                    "details": "详细步骤\n1.xxx\n2.xxx",
                    "related_findings": ["heap_memory", "fgc_count"]
                }
            ]
        """
        recommendations = []

        for rule_key, rule in self.rules.items():
            # 匹配规则
            matched_findings = self._match_rule(rule, findings)

            if matched_findings:
                # 渲染建议模板
                recommendation = {
                    "priority": rule["priority"],
                    "action": rule["action"],
                    "details": "\n".join(rule.get("steps", [])),
                    "related_findings": [f.get("metric") for f in matched_findings]
                }
                recommendations.append(recommendation)
                logger.info(f"匹配建议规则: {rule_key} -> {rule['action']}")

        # 按优先级排序
        recommendations.sort(key=lambda r: self.priority_order.get(r["priority"], 999))

        return recommendations

    def _match_rule(self, rule: Dict, findings: List[Dict]) -> List[Dict]:
        """
        匹配规则，返回符合条件的问题

        Args:
            rule: 规则定义
            findings: 问题列表

        Returns:
            符合条件的问题列表
        """
        matched = []
        condition = rule.get("condition", {})

        for finding in findings:
            if self._check_condition(finding, condition):
                matched.append(finding)

        return matched

    def _check_condition(self, finding: Dict, condition: Dict) -> bool:
        """
        检查单个问题是否匹配条件

        Args:
            finding: 问题对象
            condition: 条件字典

        Returns:
            是否匹配
        """
        # 必须匹配所有条件
        for key, value in condition.items():
            if key == "severity":
                if finding.get("severity") != value:
                    return False
            elif key == "metric":
                if finding.get("metric") != value:
                    return False
            elif key == "category":
                if finding.get("category") != value:
                    return False
            elif key == "type":
                # 中间件类型
                if finding.get("type") != value:
                    return False
            elif key == "value":
                # 具体值匹配
                if finding.get("value") != value:
                    return False

        return True


def create_recommendation_engine(rules: Dict = None) -> RecommendationEngine:
    """
    创建建议引擎实例

    Args:
        rules: 可选的自定义规则

    Returns:
        RecommendationEngine 实例
    """
    return RecommendationEngine(rules)
