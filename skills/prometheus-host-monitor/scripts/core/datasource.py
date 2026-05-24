"""数据源协议定义"""

from typing import Protocol, List, Dict, Any, Optional
from datetime import datetime
from .models import MetricPoint, MetricSeries

class DataSource(Protocol):
    """数据源协议 - 所有数据源必须实现"""

    def query_instant(self, query: str) -> List[MetricPoint]:
        """即时查询，返回数据点列表"""
        ...

    def query_range(
        self,
        query: str,
        start: datetime,
        end: datetime,
        step: str = "1m"
    ) -> List[MetricSeries]:
        """范围查询，返回时间序列列表"""
        ...

    def get_label_values(self, label: str, query: str = "") -> List[str]:
        """获取标签值列表"""
        ...

    def healthy(self) -> bool:
        """健康检查"""
        ...
