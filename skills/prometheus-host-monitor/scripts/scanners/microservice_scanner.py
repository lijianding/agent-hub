# .claude/skills/prometheus-host-monitor/scripts/scanners/microservice_scanner.py
"""微服务扫描器 - 使用新架构检查 JVM 应用健康状态"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from core.base_scanner import BaseScanner
from core.datasource import DataSource
from core.models import ScanResult, Finding
from queries import PrometheusQueryBuilder, InfluxDBQueryBuilder

logger = logging.getLogger(__name__)

# 默认阈值
DEFAULT_THRESHOLDS = {
    # 堆内存
    "heap_usage_warning": 80,
    "heap_usage_critical": 90,
    # Metaspace
    "metaspace_usage_warning": 90,
    "metaspace_usage_critical": 95,
    # 线程
    "thread_count_warning": 3500,
    "thread_count_critical": 4500,
    # YGC
    "ygc_rate_warning": 0.2,
    "ygc_rate_critical": 0.5,
    "ygc_duration_p99_warning": 200,
    "ygc_duration_p99_critical": 500,
    # FGC
    "fgc_count_30m_warning": 15,
    "fgc_count_30m_critical": 50,
    "fgc_count_24h_critical": 50,
    "fgc_duration_p99_warning": 3,
    "fgc_duration_p99_critical": 5,
}


class MicroserviceScanner(BaseScanner):
    """微服务扫描器 - 检查 JVM 应用健康状态"""

    def __init__(self, datasource: DataSource, thresholds: Optional[Dict[str, Any]] = None):
        """
        初始化微服务扫描器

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
            self.query_builder = PrometheusQueryBuilder()
            logger.warning(f"未知数据源类型 {ds_type}，使用 Prometheus 查询构建器")

    def discover_targets(self) -> List[str]:
        """发现所有 JVM 实例

        Returns:
            实例地址列表 (如: ["10.8.16.24:8080", "10.8.16.25:8080"])
        """
        query = 'count by (job,instance) (jvm_info)'
        points = self.datasource.query_instant(query)

        targets = [p.labels.get("instance", "") for p in points if p.value > 0]
        logger.info(f"发现 {len(targets)} 个 JVM 实例")
        return targets

    def scan_target(self, target: str) -> ScanResult:
        """扫描单个 JVM 实例

        Args:
            target: 实例地址 (如: 10.8.16.24:8080)

        Returns:
            ScanResult 实例
        """
        logger.info(f"扫描微服务实例: {target}")

        # 判断是否在线
        if not self._check_up(target):
            return ScanResult(
                target=target,
                target_type="microservice",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="实例离线",
                    value=0,
                    threshold=1,
                    recommendation="检查微服务运行状态"
                )],
                timestamp=datetime.now()
            )

        # 执行各项检查
        findings = []

        # 堆内存检查
        findings.extend(self._check_heap_memory(target))

        # YGC 检查
        findings.extend(self._check_ygc(target))

        # FGC 检查
        findings.extend(self._check_fgc(target))

        # 线程检查
        findings.extend(self._check_threads(target))

        # Metaspace 检查
        findings.extend(self._check_metaspace(target))

        # 类加载检查
        findings.extend(self._check_class_loading(target))

        # 堆外内存检查
        findings.extend(self._check_offheap_memory(target))

        # 确定整体状态
        status = self._determine_status(findings)

        # 收集原始指标
        metrics = self._collect_metrics(target)

        return ScanResult(
            target=target,
            target_type="microservice",
            status=status,
            metrics=metrics,
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_up(self, target: str) -> bool:
        """检查实例是否在线"""
        query = f'up{{instance="{target}"}}'
        points = self.datasource.query_instant(query)
        return len(points) > 0 and points[0].value == 1

    def _check_heap_memory(self, target: str) -> List[Finding]:
        """检查堆内存使用率"""
        query = self.query_builder.jvm_heap_usage(target)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["heap_usage_warning"],
                self.thresholds["heap_usage_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="memory",
                    severity=severity,
                    message=f"堆内存使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=self.thresholds["heap_usage_critical"],
                    recommendation="分析堆内存分布，考虑增加堆内存或优化内存使用"
                ))

        return findings

    def _check_ygc(self, target: str) -> List[Finding]:
        """检查 Young GC 状态"""
        findings = []

        # YGC 频率
        query = self.query_builder.jvm_ygc_rate(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["ygc_rate_warning"],
                self.thresholds["ygc_rate_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="gc",
                    severity=severity,
                    message=f"YGC 频率过高: {value:.2f} 次/秒",
                    value=round(value, 2),
                    threshold=self.thresholds["ygc_rate_critical"],
                    recommendation="分析对象分配速率，考虑优化对象创建或增加 Eden 区大小"
                ))

        # YGC 耗时 P99
        query = self.query_builder.jvm_ygc_duration_p99(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["ygc_duration_p99_warning"],
                self.thresholds["ygc_duration_p99_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="gc",
                    severity=severity,
                    message=f"YGC 耗时 P99: {value:.0f} ms",
                    value=round(value, 2),
                    threshold=self.thresholds["ygc_duration_p99_critical"],
                    recommendation="检查存活对象过多问题，优化对象生命周期"
                ))

        return findings

    def _check_fgc(self, target: str) -> List[Finding]:
        """检查 Full GC 状态"""
        findings = []

        # FGC 30 分钟次数
        query = self.query_builder.jvm_fgc_count_30m(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["fgc_count_30m_warning"],
                self.thresholds["fgc_count_30m_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="gc",
                    severity=severity,
                    message=f"FGC(30分): {int(value)} 次",
                    value=round(value, 2),
                    threshold=self.thresholds["fgc_count_30m_critical"],
                    recommendation="分析老年代使用情况，检查内存泄漏或对象晋升问题"
                ))

        # FGC 24 小时次数
        query = self.query_builder.jvm_fgc_count_24h(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            if value > self.thresholds["fgc_count_24h_critical"]:
                findings.append(Finding(
                    category="gc",
                    severity="critical",
                    message=f"FGC(24h): {int(value)} 次",
                    value=round(value, 2),
                    threshold=self.thresholds["fgc_count_24h_critical"],
                    recommendation="检查是否存在长期内存泄漏问题"
                ))

        # FGC 耗时 P99
        query = self.query_builder.jvm_fgc_duration_p99(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["fgc_duration_p99_warning"],
                self.thresholds["fgc_duration_p99_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="gc",
                    severity=severity,
                    message=f"FGC 耗时 P99: {value:.1f} 秒",
                    value=round(value, 2),
                    threshold=self.thresholds["fgc_duration_p99_critical"],
                    recommendation="检查老年代对象过多问题，优化垃圾回收策略"
                ))

        return findings

    def _check_threads(self, target: str) -> List[Finding]:
        """检查线程数"""
        findings = []

        # 当前线程数
        query = self.query_builder.jvm_threads_current(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["thread_count_warning"],
                self.thresholds["thread_count_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="thread",
                    severity=severity,
                    message=f"线程数过高: {int(value)}",
                    value=round(value, 2),
                    threshold=self.thresholds["thread_count_critical"],
                    recommendation="检查是否存在线程泄漏或线程阻塞问题"
                ))

        # 死锁线程
        query = self.query_builder.jvm_threads_deadlocked(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            if value > 0:
                findings.append(Finding(
                    category="thread",
                    severity="critical",
                    message=f"发现死锁线程: {int(value)} 个",
                    value=round(value, 2),
                    threshold=0,
                    recommendation="立即排查死锁原因，获取线程堆栈分析"
                ))

        return findings

    def _check_metaspace(self, target: str) -> List[Finding]:
        """检查 Metaspace 使用率"""
        findings = []

        query = self.query_builder.jvm_metaspace_usage(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            severity = self._get_severity(
                value,
                self.thresholds["metaspace_usage_warning"],
                self.thresholds["metaspace_usage_critical"]
            )

            if severity != "normal":
                findings.append(Finding(
                    category="memory",
                    severity=severity,
                    message=f"Metaspace 使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=self.thresholds["metaspace_usage_critical"],
                    recommendation="检查类加载情况，可能存在类泄漏或动态代理过多"
                ))

        return findings

    def _check_class_loading(self, target: str) -> List[Finding]:
        """检查类加载情况"""
        findings = []

        # 当前加载的类数量
        query = self.query_builder.jvm_classes_loaded(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            findings.append(Finding(
                category="class",
                severity="info",
                message=f"当前加载类数: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings

    def _check_offheap_memory(self, target: str) -> List[Finding]:
        """检查堆外内存使用情况"""
        findings = []

        query = self.query_builder.jvm_offheap_memory(target)
        points = self.datasource.query_instant(query)

        for point in points:
            value = point.value
            findings.append(Finding(
                category="memory",
                severity="info",
                message=f"堆外内存使用: {round(value)} M",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings

    def _collect_metrics(self, target: str) -> Dict[str, Any]:
        """收集原始指标数据"""
        metrics = {}

        # Xmx (堆内存最大值)
        query = self.query_builder.jvm_memory_max_heap(target)
        points = self.datasource.query_instant(query)
        if points:
            metrics["heap_max_gb"] = round(points[0].value, 1)

        # MaxMetaspaceSize
        query = self.query_builder.jvm_memory_max_metaspace(target)
        points = self.datasource.query_instant(query)
        if points:
            metrics["metaspace_max_mb"] = round(points[0].value)

        # 24h 堆内存趋势
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=24)

        query = self.query_builder.jvm_heap_usage(target)
        series = self.datasource.query_range(query, start_time, end_time, "1m")

        if series:
            all_values = []
            for s in series:
                all_values.extend([p.value for p in s.points])

            if all_values:
                all_values.sort()
                count = len(all_values)
                metrics["heap_24h_p90"] = round(all_values[int(count * 0.90)], 1) if count > 0 else 0
                metrics["heap_24h_p99"] = round(all_values[int(count * 0.99)], 1) if count > 0 else 0
                metrics["heap_24h_max"] = round(all_values[-1], 1) if count > 0 else 0

        # 24h 线程数趋势
        query = self.query_builder.jvm_threads_current(target)
        series = self.datasource.query_range(query, start_time, end_time, "1m")

        if series:
            all_values = []
            for s in series:
                all_values.extend([p.value for p in s.points])

            if all_values:
                all_values.sort()
                count = len(all_values)
                metrics["threads_24h_p90"] = round(all_values[int(count * 0.90)]) if count > 0 else 0
                metrics["threads_24h_p99"] = round(all_values[int(count * 0.99)]) if count > 0 else 0
                metrics["threads_24h_max"] = round(all_values[-1]) if count > 0 else 0

        return metrics

    def _get_severity(self, value: float, warning: float, critical: float) -> str:
        """根据阈值获取严重程度"""
        if value >= critical:
            return "critical"
        elif value >= warning:
            return "warning"
        return "normal"

    def _determine_status(self, findings: List[Finding]) -> str:
        """确定整体状态"""
        if any(f.severity == "critical" for f in findings):
            return "critical"
        elif any(f.severity == "warning" for f in findings):
            return "warning"
        return "normal"
