#!/usr/bin/env python3
"""
医疗业务专项扫描器

检查项:
- HC-02: 消息队列积压（确定可用）
"""

import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class HealthcareScanner:
    """医疗业务专项扫描器"""

    def __init__(self, prometheus_client, influxdb_client: Optional[Any] = None):
        self.prometheus = prometheus_client
        self.influxdb = influxdb_client
        logger.info("HealthcareScanner 初始化完成")

    def scan_healthcare_services(self) -> List[Dict]:
        """扫描医疗业务服务"""
        findings = []

        # HC-02: 消息队列积压
        findings.extend(self._check_message_queue())

        return findings

    def _check_message_queue(self) -> List[Dict]:
        """检查消息队列积压（HC-02）

        表: mq.stackedmessages
        """
        findings = []

        if not self.influxdb:
            logger.warning("InfluxDB 客户端不可用，跳过消息队列检查")
            return findings

        query = '''
            SELECT queue_name, stacked_count
            FROM "mq.stackedmessages"
            WHERE time > now() - 5m
            ORDER BY stacked_count DESC
        '''
        result = self.influxdb.query(query)

        if result:
            for queue in result:
                stacked_count = queue.get('stacked_count', 0)
                queue_name = queue.get('queue_name', 'unknown')

                if stacked_count > 5000:
                    findings.append({
                        "severity": "critical",
                        "metric": "message_queue_stacked",
                        "queue": queue_name,
                        "value": stacked_count,
                        "message": f"队列 {queue_name} 积压 {stacked_count} 条消息"
                    })
                elif stacked_count > 1000:
                    findings.append({
                        "severity": "warning",
                        "metric": "message_queue_stacked",
                        "queue": queue_name,
                        "value": stacked_count,
                        "message": f"队列 {queue_name} 积压 {stacked_count} 条消息"
                    })
        else:
            logger.info("未查询到消息队列积压数据")

        return findings

    def get_his_table_analysis(self) -> Dict[str, Any]:
        """获取 HIS 表分析报告（用于验证）

        表: his.biz.statistic
        """
        analysis = {
            "table_exists": False,
            "fields": [],
            "sample_count": 0
        }

        if not self.influxdb:
            analysis["error"] = "InfluxDB 客户端不可用"
            return analysis

        # 检查表是否存在
        try:
            schema_query = 'SHOW FIELD KEYS FROM "his.biz.statistic"'
            schema_result = self.influxdb.query(schema_query)
            if schema_result:
                analysis["table_exists"] = True
                analysis["fields"] = [field.get('fieldKey') for field in schema_result]
                logger.info(f"HIS 表存在，字段: {analysis['fields']}")
        except Exception as e:
            logger.warning(f"HIS 表结构查询失败: {e}")
            analysis["schema_error"] = str(e)

        # 获取样本数据
        try:
            sample_query = '''
                SELECT * FROM "his.biz.statistic"
                WHERE time > now() - 24h
                LIMIT 100
            '''
            sample_result = self.influxdb.query(sample_query)
            if sample_result:
                analysis["sample_count"] = len(sample_result)
                analysis["sample_data"] = sample_result[:5]  # 前5条样本
                logger.info(f"HIS 表样本数据: {analysis['sample_count']} 条")
        except Exception as e:
            logger.warning(f"HIS 样本数据查询失败: {e}")
            analysis["sample_error"] = str(e)

        return analysis


def create_healthcare_scanner(prometheus_client, influxdb_client=None) -> HealthcareScanner:
    """创建医疗业务扫描器

    Args:
        prometheus_client: Prometheus 客户端实例
        influxdb_client: InfluxDB 客户端实例（可选）

    Returns:
        HealthcareScanner 实例
    """
    return HealthcareScanner(prometheus_client, influxdb_client)
