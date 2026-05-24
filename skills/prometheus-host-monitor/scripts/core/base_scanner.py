# .claude/skills/prometheus-host-monitor/scripts/core/base_scanner.py
"""扫描器基类"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from .datasource import DataSource
from .models import ScanResult

class BaseScanner(ABC):
    """扫描器基类，定义通用扫描流程"""

    def __init__(self, datasource: DataSource, thresholds: Dict[str, Any]):
        """
        初始化扫描器

        Args:
            datasource: 数据源实例
            thresholds: 阈值配置字典
        """
        self.datasource = datasource
        self.thresholds = thresholds

    @abstractmethod
    def discover_targets(self) -> List[str]:
        """发现扫描目标（主机/服务/中间件）

        Returns:
            目标标识符列表
        """
        pass

    @abstractmethod
    def scan_target(self, target: str) -> ScanResult:
        """扫描单个目标

        Args:
            target: 目标标识符

        Returns:
            扫描结果
        """
        pass

    def scan_all(self) -> Dict[str, Any]:
        """扫描所有目标

        Returns:
            聚合结果字典
        """
        targets = self.discover_targets()
        results = [self.scan_target(t) for t in targets]
        return self._aggregate_results(results)

    def _aggregate_results(self, results: List[ScanResult]) -> Dict[str, Any]:
        """聚合扫描结果（子类可覆盖）

        Args:
            results: 扫描结果列表

        Returns:
            聚合后的结果字典
        """
        return {
            "targets": [r.target for r in results],
            "results": results,
            "summary": self._build_summary(results)
        }

    def _build_summary(self, results: List[ScanResult]) -> Dict[str, int]:
        """构建统计摘要"""
        summary = {"critical": 0, "warning": 0, "normal": 0, "offline": 0}
        for r in results:
            summary[r.status] = summary.get(r.status, 0) + 1
        return summary
