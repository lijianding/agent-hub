# .claude/skills/prometheus-host-monitor/scripts/scanners/host_scanner.py
"""主机扫描器 - 使用新架构"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from core.base_scanner import BaseScanner
from core.datasource import DataSource
from core.models import ScanResult, Finding
from queries import PrometheusQueryBuilder, InfluxDBQueryBuilder

logger = logging.getLogger(__name__)

# 默认阈值
DEFAULT_THRESHOLDS = {
    "cpu": {
        "steal": {"warning": 5, "critical": 10},
        "load": {"warning": 2.0, "critical": 4.0},
        "single_core": {"warning": 80, "critical": 90}
    },
    "memory": {
        "usage": {"warning": 80, "critical": 90},
        "swap": {"warning": 50, "critical": 80}
    },
    "disk": {
        "usage": {"warning": 80, "critical": 90},
        "io": {"warning": 70, "critical": 90}
    },
    "network": {
        "error_rate": {"warning": 0.01, "critical": 0.05}
    }
}


class HostScanner(BaseScanner):
    """主机扫描器 - 实现新架构"""

    def __init__(self, datasource: DataSource, thresholds: Optional[Dict[str, Any]] = None):
        """
        初始化主机扫描器

        Args:
            datasource: 数据源实例
            thresholds: 可选的阈值配置
        """
        super().__init__(datasource, thresholds or DEFAULT_THRESHOLDS)

        # 根据数据源类型创建查询构建器
        ds_type = type(datasource).__name__.lower()
        if "prometheus" in ds_type:
            self.query_builder = PrometheusQueryBuilder()
        elif "influxdb" in ds_type:
            self.query_builder = InfluxDBQueryBuilder()
        else:
            # 默认使用 Prometheus 查询构建器
            self.query_builder = PrometheusQueryBuilder()
            logger.warning(f"未知数据源类型 {ds_type}，使用 Prometheus 查询构建器")

    def discover_targets(self) -> List[str]:
        """发现所有主机目标（Linux + Windows）

        Returns:
            主机实例地址列表 (如: ["10.8.16.24:9100", "10.8.16.25:9182"])
        """
        targets = []

        # 查询 Linux 主机
        query = 'up{job="wxp_linux"}'
        points = self.datasource.query_instant(query)
        for point in points:
            instance = point.labels.get("instance", "")
            if instance:
                targets.append(instance)

        # 查询 Windows 主机
        query = 'up{job="wxp_windows"}'
        points = self.datasource.query_instant(query)
        for point in points:
            instance = point.labels.get("instance", "")
            if instance:
                targets.append(instance)

        logger.info(f"发现 {len(targets)} 台主机")
        return targets

    def scan_target(self, target: str) -> ScanResult:
        """扫描单个主机

        Args:
            target: 主机实例地址 (如: 10.8.16.24:9100)

        Returns:
            ScanResult 实例
        """
        logger.info(f"扫描主机: {target}")

        # 判断是否在线
        is_up = self._check_if_online(target)
        if not is_up:
            return ScanResult(
                target=target,
                target_type="host",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="主机离线",
                    value=0,
                    threshold=1,
                    recommendation="检查主机网络和 exporter 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 执行各项检查
        findings = []

        # CPU 检查
        findings.extend(self._check_cpu_steal(target))
        findings.extend(self._check_cpu_load(target))

        # 内存检查
        findings.extend(self._check_memory_usage(target))

        # 磁盘检查
        findings.extend(self._check_disk_usage(target))

        # 确定整体状态
        status = self._determine_status(findings)

        # 收集原始指标
        metrics = self._collect_metrics(target)

        return ScanResult(
            target=target,
            target_type="host",
            status=status,
            metrics=metrics,
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_if_online(self, target: str) -> bool:
        """检查主机是否在线"""
        query = f'up{{instance="{target}"}}'
        points = self.datasource.query_instant(query)
        return len(points) > 0 and points[0].value == 1

    def _check_cpu_steal(self, target: str) -> List[Finding]:
        """检查 CPU Steal"""
        query = self.query_builder.cpu_steal(target)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            thresholds = self.thresholds["cpu"]["steal"]
            severity = self._get_severity(value, thresholds)

            if severity != "normal":
                findings.append(Finding(
                    category="cpu",
                    severity=severity,
                    message=f"CPU Steal 达 {value:.1f}%，宿主机资源争用",
                    value=round(value, 2),
                    threshold=thresholds["critical"],
                    recommendation="检查宿主机资源分配，考虑迁移到其他宿主机"
                ))

        return findings

    def _check_cpu_load(self, target: str) -> List[Finding]:
        """检查系统负载"""
        query = self.query_builder.load_average(target)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            # 假设默认 CPU 核心数为 4
            cpu_count = 4
            normalized_load = value / cpu_count
            thresholds = self.thresholds["cpu"]["load"]
            severity = self._get_severity(normalized_load, thresholds)

            if severity != "normal":
                findings.append(Finding(
                    category="cpu",
                    severity=severity,
                    message=f"系统负载 {value:.2f} (CPU核心数: {cpu_count})",
                    value=round(value, 2),
                    threshold=thresholds["critical"] * cpu_count,
                    recommendation="检查高 CPU 占用进程，考虑扩容或优化"
                ))

        return findings

    def _check_memory_usage(self, target: str) -> List[Finding]:
        """检查内存使用率"""
        query = self.query_builder.memory_usage(target)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            thresholds = self.thresholds["memory"]["usage"]
            severity = self._get_severity(value, thresholds)

            if severity != "normal":
                findings.append(Finding(
                    category="memory",
                    severity=severity,
                    message=f"内存使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=thresholds["critical"],
                    recommendation="检查内存占用高的进程，考虑扩容或优化内存使用"
                ))

        return findings

    def _check_disk_usage(self, target: str) -> List[Finding]:
        """检查磁盘使用率"""
        query = self.query_builder.disk_usage(target)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            mountpoint = point.labels.get("mountpoint", "/")
            value = point.value
            thresholds = self.thresholds["disk"]["usage"]
            severity = self._get_severity(value, thresholds)

            if severity != "normal":
                findings.append(Finding(
                    category="disk",
                    severity=severity,
                    message=f"磁盘 {mountpoint} 使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=thresholds["critical"],
                    recommendation="清理磁盘空间或扩容磁盘"
                ))

        return findings

    def _collect_metrics(self, target: str) -> Dict[str, Any]:
        """收集原始指标数据"""
        metrics = {}

        # CPU 核心数
        query = f'count(node_cpu_seconds_total{{instance="{target}",mode="idle"}})'
        points = self.datasource.query_instant(query)
        if points:
            metrics["cpu_cores"] = int(points[0].value)

        # 内存总量
        query = f'node_memory_MemTotal_bytes{{instance="{target}"}} / 1024 / 1024 / 1024'
        points = self.datasource.query_instant(query)
        if points:
            metrics["memory_total_gb"] = round(points[0].value, 1)

        # 磁盘总量
        query = f'max(node_filesystem_size_bytes{{instance="{target}",fstype!~"tmpfs|squashfs"}}) / 1024 / 1024 / 1024'
        points = self.datasource.query_instant(query)
        if points:
            metrics["disk_max_gb"] = round(points[0].value, 1)

        return metrics

    def _get_severity(self, value: float, thresholds: Dict[str, float]) -> str:
        """根据阈值获取严重程度"""
        if value >= thresholds.get("critical", 999):
            return "critical"
        elif value >= thresholds.get("warning", 999):
            return "warning"
        return "normal"

    def _determine_status(self, findings: List[Finding]) -> str:
        """确定整体状态"""
        if any(f.severity == "critical" for f in findings):
            return "critical"
        elif any(f.severity == "warning" for f in findings):
            return "warning"
        return "normal"
