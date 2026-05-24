"""
趋势分析器 - 利用 InfluxDB 时间序列能力

功能:
- PM-03: 历史趋势对比
- PM-06: 容量规划
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class TrendAnalyzer:
    """趋势分析器 - 利用 InfluxDB 时间序列能力"""

    def __init__(self, influxdb_client):
        self.influxdb = influxdb_client
        logger.info("TrendAnalyzer 初始化完成")

    def compare_with_baseline(self, measurement: str, instance: str,
                              field: str = "value", baseline_days: int = 7) -> Dict:
        """与基线对比（PM-03）

        对比当前指标与基线期的差异，识别显著变化

        Args:
            measurement: InfluxDB 表名
            instance: 实例标识
            field: 字段名
            baseline_days: 基线期天数（默认7天前）

        Returns:
            对比结果字典
        """
        if not self.influxdb:
            return {"error": "InfluxDB 客户端不可用"}

        # 1. 获取基线期数据（7-14天前）
        baseline_query = f'''
            SELECT mean("{field}") AS avg_value
            FROM "{measurement}"
            WHERE instance = "{instance}"
            AND time > now() - {baseline_days + 7}d
            AND time < now() - 7d
            GROUP BY time(1d)
        '''
        baseline_result = self.influxdb.query(baseline_query)

        # 2. 获取当前数据（最近7天）
        current_query = f'''
            SELECT mean("{field}") AS avg_value
            FROM "{measurement}"
            WHERE instance = "{instance}"
            AND time > now() - 7d
            GROUP BY time(1d)
        '''
        current_result = self.influxdb.query(current_query)

        if not baseline_result or not current_result:
            return {"error": "无法获取对比数据"}

        # 3. 计算对比结果
        baseline_avg = sum(r.get('avg_value', 0) for r in baseline_result) / len(baseline_result)
        current_avg = sum(r.get('avg_value', 0) for r in current_result) / len(current_result)

        if baseline_avg == 0:
            change_rate = 0
        else:
            change_rate = (current_avg - baseline_avg) / baseline_avg * 100

        return {
            "measurement": measurement,
            "instance": instance,
            "field": field,
            "baseline_avg": round(baseline_avg, 2),
            "current_avg": round(current_avg, 2),
            "change_rate": round(change_rate, 2),
            "trend": "increasing" if change_rate > 10 else "decreasing" if change_rate < -10 else "stable",
            "severity": "warning" if abs(change_rate) > 20 else "info"
        }

    def predict_capacity(self, measurement: str, instance: str,
                        field: str = "value", forecast_days: int = 30) -> Dict:
        """容量预测（PM-06）

        基于历史数据使用线性回归预测未来容量需求

        Args:
            measurement: InfluxDB 表名
            instance: 实例标识
            field: 字段名
            forecast_days: 预测天数（默认30天）

        Returns:
            预测结果字典
        """
        if not self.influxdb:
            return {"error": "InfluxDB 客户端不可用"}

        # 获取历史数据（90天）
        query = f'''
            SELECT max("{field}") AS peak_value
            FROM "{measurement}"
            WHERE instance = "{instance}"
            AND time > now() - 90d
            GROUP BY time(1d)
            ORDER BY time ASC
        '''
        result = self.influxdb.query(query)

        if not result or len(result) < 30:
            return {"error": "历史数据不足，需要至少30天数据"}

        # 简单线性回归计算
        values = [r.get('peak_value', 0) for r in result]
        n = len(values)

        # 计算斜率和截距
        sum_x = sum(range(n))
        sum_y = sum(values)
        sum_xy = sum(i * values[i] for i in range(n))
        sum_x2 = sum(i * i for i in range(n))

        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        intercept = (sum_y - slope * sum_x) / n

        # 预测未来值
        current_value = values[-1]
        predicted_value = current_value + slope * forecast_days

        if current_value == 0:
            growth_rate = 0
        else:
            growth_rate = (predicted_value - current_value) / current_value * 100

        # 判断是否需要扩容（假设80%为阈值）
        alert_threshold = current_value * 0.8
        will_exceed = predicted_value > alert_threshold if alert_threshold > 0 else False

        return {
            "measurement": measurement,
            "instance": instance,
            "field": field,
            "current_value": round(current_value, 2),
            "predicted_peak": round(predicted_value, 2),
            "growth_rate": round(growth_rate, 2),
            "forecast_days": forecast_days,
            "will_exceed_threshold": will_exceed,
            "recommended_action": "考虑扩容" if will_exceed else "容量充足",
            "severity": "warning" if will_exceed else "info",
            "trend": "slope: " + str(round(slope, 4))
        }

    def detect_anomalies(self, measurement: str, instance: str,
                        field: str = "value") -> List[Dict]:
        """异常检测（辅助功能）

        检测突增/突降异常
        """
        findings = []

        if not self.influxdb:
            return findings

        query = f'''
            SELECT mean("{field}") AS value
            FROM "{measurement}"
            WHERE instance = "{instance}"
            AND time > now() - 24h
            GROUP BY time(1h)
        '''
        result = self.influxdb.query(query)

        if not result or len(result) < 12:
            return findings

        values = [r.get('value', 0) for r in result]

        # 计算统计量（前23小时）
        mean = sum(values[:-1]) / (len(values) - 1)
        variance = sum((v - mean) ** 2 for v in values[:-1]) / (len(values) - 1)
        std = variance ** 0.5

        current = values[-1]

        if std > 0:
            z_score = (current - mean) / std

            if z_score > 3:
                findings.append({
                    "severity": "warning",
                    "metric": "sudden_increase",
                    "value": current,
                    "z_score": round(z_score, 2),
                    "message": f"{measurement} 突增异常（Z-score: {z_score:.2f}）"
                })
            elif z_score < -3:
                findings.append({
                    "severity": "warning",
                    "metric": "sudden_decrease",
                    "value": current,
                    "z_score": round(z_score, 2),
                    "message": f"{measurement} 突降异常（Z-score: {z_score:.2f}）"
                })

        return findings
