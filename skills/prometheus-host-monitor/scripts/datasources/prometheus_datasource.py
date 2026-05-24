# .claude/skills/prometheus-host-monitor/scripts/datasources/prometheus_datasource.py
"""Prometheus 数据源适配器"""

from typing import List, Optional
from datetime import datetime
import logging
import sys
from pathlib import Path

# 添加父目录到路径以导入现有的客户端
sys.path.insert(0, str(Path(__file__).parent.parent))

from prometheus_client import PrometheusClient

# 导入核心模型 - 使用绝对导入
import core.models as models_module
MetricPoint = models_module.MetricPoint
MetricSeries = models_module.MetricSeries

logger = logging.getLogger(__name__)

def _extract_metric_name(metric: dict) -> str:
    """从 metric 字典中提取指标名称"""
    # 尝试从 __name__ 标签获取
    if "__name__" in metric:
        return metric["__name__"]
    # 否则从其他标签推断
    return metric.get("name", "unknown")

class PrometheusDataSource:
    """Prometheus API 适配器，实现 DataSource 协议"""

    def __init__(self, base_url: str, proxy_url: Optional[str] = None, timeout: int = 30):
        """
        初始化 Prometheus 数据源

        Args:
            base_url: Prometheus 地址
            proxy_url: 可选代理地址
            timeout: 请求超时时间
        """
        self.client = PrometheusClient(base_url, proxy_url, timeout)
        self.base_url = base_url
        logger.info(f"PrometheusDataSource 初始化: {base_url}")

    def query_instant(self, query: str) -> List[MetricPoint]:
        """即时查询"""
        result = self.client.query(query)
        return self._parse_instant_result(result)

    def query_range(
        self,
        query: str,
        start: datetime,
        end: datetime,
        step: str = "1m"
    ) -> List[MetricSeries]:
        """范围查询"""
        result = self.client.query_range(
            query,
            start.isoformat(),
            end.isoformat(),
            step
        )
        return self._parse_range_result(result)

    def get_label_values(self, label: str, query: str = "") -> List[str]:
        """获取标签值列表"""
        # 使用 Prometheus 的 label_values API 或 series API
        # 这里简化处理，实际需要调用相应的 API
        url = f"{self.base_url}/api/v1/label/{label}/values"
        response = self.client.session.get(url, timeout=self.client.timeout)
        response.raise_for_status()
        data = response.json()
        if data.get("status") == "success":
            return data.get("data", [])
        return []

    def healthy(self) -> bool:
        """健康检查"""
        try:
            result = self.client.query("up")
            return result.get("status") == "success"
        except Exception as e:
            logger.error(f"Prometheus 健康检查失败: {e}")
            return False

    def _parse_instant_result(self, result: dict) -> List[MetricPoint]:
        """解析 Prometheus 即时查询结果"""
        points = []
        if result.get("status") != "success":
            return points

        for item in result.get("data", {}).get("result", []):
            try:
                metric = item.get("metric", {})
                value = item.get("value", [])
                if len(value) >= 2:
                    points.append(MetricPoint(
                        name=_extract_metric_name(metric),
                        labels=metric,
                        value=float(value[1]),
                        timestamp=datetime.fromtimestamp(float(value[0]))
                    ))
            except (ValueError, IndexError) as e:
                logger.warning(f"解析数据点失败: {e}")
        return points

    def _parse_range_result(self, result: dict) -> List[MetricSeries]:
        """解析 Prometheus 范围查询结果"""
        series_list = []
        if result.get("status") != "success":
            return series_list

        for item in result.get("data", {}).get("result", []):
            try:
                metric = item.get("metric", {})
                values = item.get("values", [])

                points = []
                for v in values:
                    if len(v) >= 2:
                        points.append(MetricPoint(
                            name=_extract_metric_name(metric),
                            labels=metric,
                            value=float(v[1]),
                            timestamp=datetime.fromtimestamp(float(v[0]))
                        ))

                if points:
                    series_list.append(MetricSeries(
                        name=_extract_metric_name(metric),
                        labels=metric,
                        points=points
                    ))
            except (ValueError, IndexError) as e:
                logger.warning(f"解析时间序列失败: {e}")
        return series_list
