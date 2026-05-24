# .claude/skills/prometheus-host-monitor/scripts/scanners/middleware_scanner.py
"""中间件扫描器 - 使用新架构和策略模式支持多种中间件"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from typing import List, Dict, Any, Optional, Type
from abc import ABC, abstractmethod
from datetime import datetime

from core.base_scanner import BaseScanner
from core.datasource import DataSource
from core.models import ScanResult, Finding
from queries import PrometheusQueryBuilder, InfluxDBQueryBuilder

logger = logging.getLogger(__name__)


class MiddlewareScanner(BaseScanner):
    """中间件扫描器 - 支持多种中间件类型"""

    # 中间件类型配置
    MIDDLEWARE_TYPES = {
        "redis": {
            "job": "redis_export",
            "name": "Redis",
            "checker_class": "RedisMiddlewareChecker"
        },
        "elasticsearch": {
            "job": "elasticsearch_export",
            "name": "Elasticsearch",
            "checker_class": "ElasticsearchMiddlewareChecker"
        },
        "nginx": {
            "job": "nginx_export",
            "name": "Nginx",
            "checker_class": "NginxMiddlewareChecker"
        },
        "rabbitmq": {
            "job": "rabbitmq_export",
            "name": "RabbitMQ",
            "checker_class": "RabbitMQMiddlewareChecker"
        },
        "consul": {
            "job": "consul_export",
            "name": "Consul",
            "checker_class": "ConsulMiddlewareChecker"
        },
        "mysql": {
            "job": "mysqld_exporter",
            "name": "MySQL",
            "checker_class": "MySQLMiddlewareChecker"
        },
        "kafka": {
            "job": "kafka_export",
            "name": "Kafka",
            "checker_class": "KafkaMiddlewareChecker"
        },
    }

    def __init__(self, datasource: DataSource, middleware_type: str = None):
        """
        初始化中间件扫描器

        Args:
            datasource: 数据源实例
            middleware_type: 中间件类型，None 表示扫描所有类型
        """
        super().__init__(datasource, {})
        self.middleware_type = middleware_type  # None = 扫描所有类型

        # 根据数据源类型创建查询构建器
        ds_type = type(datasource).__name__.lower()
        if "prometheus" in ds_type:
            self.query_builder = PrometheusQueryBuilder()
        elif "influxdb" in ds_type:
            self.query_builder = InfluxDBQueryBuilder()
        else:
            self.query_builder = PrometheusQueryBuilder()

    def discover_targets(self) -> List[str]:
        """发现中间件实例

        Returns:
            实例地址列表
        """
        if self.middleware_type:
            # 扫描指定类型
            job = self.MIDDLEWARE_TYPES[self.middleware_type]["job"]
            query = f'up{{job="{job}"}}'
        else:
            # 扫描所有类型
            jobs = [v["job"] for v in self.MIDDLEWARE_TYPES.values()]
            pattern = "|".join(jobs)
            query = f'up{{job=~"{pattern}"}}'

        points = self.datasource.query_instant(query)
        targets = [p.labels.get("instance", "") for p in points if p.value > 0]

        logger.info(f"发现 {len(targets)} 个中间件实例")
        return targets

    def scan_target(self, target: str) -> ScanResult:
        """扫描单个中间件实例

        Args:
            target: 实例地址

        Returns:
            ScanResult 实例
        """
        # 识别中间件类型
        middleware_type = self._identify_middleware_type(target)

        # 创建类型专用检查器
        checker = self._create_type_checker(middleware_type)

        # 执行检查
        return checker.check(target)

    def _identify_middleware_type(self, instance: str) -> str:
        """根据 instance 识别中间件类型"""
        # 查询 instance 的 job 标签
        query = f'up{{instance="{instance}"}}'
        points = self.datasource.query_instant(query)

        if points:
            job = points[0].labels.get("job", "")
            for mtype, config in self.MIDDLEWARE_TYPES.items():
                if config["job"] == job:
                    return mtype

        logger.warning(f"无法识别中间件类型: {instance}")
        return "unknown"

    def _create_type_checker(self, middleware_type: str) -> 'BaseMiddlewareChecker':
        """创建类型专用检查器"""
        checker_classes = {
            "redis": RedisMiddlewareChecker,
            "elasticsearch": ElasticsearchMiddlewareChecker,
            "nginx": NginxMiddlewareChecker,
            "rabbitmq": RabbitMQMiddlewareChecker,
            "consul": ConsulMiddlewareChecker,
            "mysql": MySQLMiddlewareChecker,
            "kafka": KafkaMiddlewareChecker,
        }

        checker_class = checker_classes.get(middleware_type, UnknownMiddlewareChecker)
        return checker_class(self.datasource, self.query_builder)


class BaseMiddlewareChecker(ABC):
    """中间件检查策略基类"""

    def __init__(self, datasource: DataSource, query_builder):
        """
        初始化检查器

        Args:
            datasource: 数据源实例
            query_builder: 查询构建器
        """
        self.datasource = datasource
        self.query_builder = query_builder

    @abstractmethod
    def check(self, instance: str) -> ScanResult:
        """执行检查

        Args:
            instance: 实例地址

        Returns:
            ScanResult 实例
        """
        pass

    def _check_if_online(self, instance: str) -> bool:
        """检查是否在线"""
        query = f'up{{instance="{instance}"}}'
        points = self.datasource.query_instant(query)
        return len(points) > 0 and points[0].value == 1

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


class RedisMiddlewareChecker(BaseMiddlewareChecker):
    """Redis 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 Redis 实例"""
        findings = []

        # 检查是否在线
        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="Redis 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 Redis 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 内存使用率
        findings.extend(self._check_memory(instance))

        # 连接数
        findings.extend(self._check_connections(instance))

        # Key 数量
        findings.extend(self._check_keys(instance))

        # 收集指标
        metrics = self._collect_metrics(instance)

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics=metrics,
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_memory(self, instance: str) -> List[Finding]:
        """检查内存使用率"""
        query = self.query_builder.redis_memory_usage(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 80, 90)

            if severity != "normal":
                findings.append(Finding(
                    category="memory",
                    severity=severity,
                    message=f"Redis 内存使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=90,
                    recommendation="检查数据过期策略，清理无用数据或扩容内存"
                ))

        return findings

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.redis_connected_clients(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 5000, 10000)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"Redis 连接数过高: {int(value)}",
                    value=round(value, 2),
                    threshold=10000,
                    recommendation="检查客户端连接泄漏，调整最大连接数配置"
                ))

        return findings

    def _check_keys(self, instance: str) -> List[Finding]:
        """检查 Key 数量"""
        query = self.query_builder.redis_db_keys(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 10000000:  # 超过 1000 万 key
                findings.append(Finding(
                    category="data",
                    severity="warning",
                    message=f"Redis Key 数量过多: {int(value)}",
                    value=round(value, 2),
                    threshold=10000000,
                    recommendation="检查是否有大量过期 key 未清理，考虑分片"
                ))

        return findings

    def _collect_metrics(self, instance: str) -> Dict[str, Any]:
        """收集指标"""
        metrics = {}

        # 内存使用
        query = self.query_builder.redis_memory_used(instance)
        points = self.datasource.query_instant(query)
        if points:
            metrics["memory_used_mb"] = round(points[0].value)

        # 最大内存配置
        query = self.query_builder.redis_memory_max(instance)
        points = self.datasource.query_instant(query)
        if points:
            metrics["memory_max_mb"] = round(points[0].value)

        return metrics


class ElasticsearchMiddlewareChecker(BaseMiddlewareChecker):
    """Elasticsearch 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 Elasticsearch 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="Elasticsearch 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 Elasticsearch 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 集群健康状态
        findings.extend(self._check_cluster_health(instance))

        # 未分配分片
        findings.extend(self._check_unassigned_shards(instance))

        # 堆内存使用率
        findings.extend(self._check_heap_memory(instance))

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_cluster_health(self, instance: str) -> List[Finding]:
        """检查集群健康状态"""
        query = self.query_builder.elasticsearch_cluster_health()
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            status = point.labels.get("status", "unknown")
            if status == "red":
                findings.append(Finding(
                    category="cluster",
                    severity="critical",
                    message=f"ES 集群状态: {status}",
                    value=0,
                    threshold=1,
                    recommendation="立即检查集群状态，修复故障节点"
                ))
            elif status == "yellow":
                findings.append(Finding(
                    category="cluster",
                    severity="warning",
                    message=f"ES 集群状态: {status}",
                    value=0,
                    threshold=1,
                    recommendation="检查未分配分片或节点资源不足"
                ))

        return findings

    def _check_unassigned_shards(self, instance: str) -> List[Finding]:
        """检查未分配分片"""
        query = self.query_builder.elasticsearch_unassigned_shards()
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 0:
                findings.append(Finding(
                    category="cluster",
                    severity="critical",
                    message=f"未分配分片数: {int(value)}",
                    value=round(value, 2),
                    threshold=0,
                    recommendation="检查分片分配策略，修复未分配分片"
                ))

        return findings

    def _check_heap_memory(self, instance: str) -> List[Finding]:
        """检查堆内存使用率"""
        query = self.query_builder.jvm_heap_usage(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 80, 90)

            if severity != "normal":
                findings.append(Finding(
                    category="memory",
                    severity=severity,
                    message=f"ES 堆内存使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=90,
                    recommendation="增加堆内存或优化索引和查询"
                ))

        return findings


class NginxMiddlewareChecker(BaseMiddlewareChecker):
    """Nginx 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 Nginx 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="Nginx 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 Nginx 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 连接数
        findings.extend(self._check_connections(instance))

        # 请求数
        findings.extend(self._check_requests(instance))

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.nginx_connections_accepted(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 10000, 20000)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"Nginx 连接数过高: {int(value)}",
                    value=round(value, 2),
                    threshold=20000,
                    recommendation="检查连接配置，调整 worker_connections 参数"
                ))

        return findings

    def _check_requests(self, instance: str) -> List[Finding]:
        """检查请求数（信息级别）"""
        query = self.query_builder.nginx_http_requests_total(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"总请求数: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings


class RabbitMQMiddlewareChecker(BaseMiddlewareChecker):
    """RabbitMQ 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 RabbitMQ 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="RabbitMQ 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 RabbitMQ 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 队列数量
        findings.extend(self._check_queues(instance))

        # 连接数
        findings.extend(self._check_connections(instance))

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_queues(self, instance: str) -> List[Finding]:
        """检查队列数量"""
        query = self.query_builder.rabbitmq_queues(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"队列数量: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.rabbitmq_connections(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 1000, 2000)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"RabbitMQ 连接数: {int(value)}",
                    value=round(value, 2),
                    threshold=2000,
                    recommendation="检查客户端连接泄漏"
                ))

        return findings


class ConsulMiddlewareChecker(BaseMiddlewareChecker):
    """Consul 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 Consul 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="Consul 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 Consul 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 节点数
        findings.extend(self._check_peers(instance))

        # 服务数量
        findings.extend(self._check_services(instance))

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_peers(self, instance: str) -> List[Finding]:
        """检查节点数"""
        query = self.query_builder.consul_peers(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"Consul 节点数: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings

    def _check_services(self, instance: str) -> List[Finding]:
        """检查服务数量"""
        query = self.query_builder.consul_services(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"注册服务数: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings


class MySQLMiddlewareChecker(BaseMiddlewareChecker):
    """MySQL 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 MySQL 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="MySQL 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 MySQL 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 连接数
        findings.extend(self._check_connections(instance))

        # 查询统计
        findings.extend(self._check_queries(instance))

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.mysql_threads_connected(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 500, 1000)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"MySQL 连接数: {int(value)}",
                    value=round(value, 2),
                    threshold=1000,
                    recommendation="检查连接池配置，调整 max_connections 参数"
                ))

        return findings

    def _check_queries(self, instance: str) -> List[Finding]:
        """检查查询统计"""
        query = self.query_builder.mysql_queries(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"查询总数: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings


class KafkaMiddlewareChecker(BaseMiddlewareChecker):
    """Kafka 检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 Kafka 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="middleware",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="Kafka 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 Kafka 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 分区数
        findings.extend(self._check_partitions(instance))

        # 消息数
        findings.extend(self._check_messages(instance))

        return ScanResult(
            target=instance,
            target_type="middleware",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_partitions(self, instance: str) -> List[Finding]:
        """检查分区数"""
        query = self.query_builder.kafka_partitions(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"分区数: {int(value)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings

    def _check_messages(self, instance: str) -> List[Finding]:
        """检查消息数"""
        query = self.query_builder.kafka_messages(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            findings.append(Finding(
                category="info",
                severity="info",
                message=f"消息数/秒: {round(value, 2)}",
                value=round(value, 2),
                threshold=0,
                recommendation=""
            ))

        return findings


class UnknownMiddlewareChecker(BaseMiddlewareChecker):
    """未知中间件检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查未知类型中间件"""
        return ScanResult(
            target=instance,
            target_type="middleware",
            status="normal",
            metrics={},
            findings=[Finding(
                category="info",
                severity="info",
                message="未知中间件类型，暂不支持检查",
                value=0,
                threshold=0,
                recommendation=""
            )],
            timestamp=datetime.now()
        )
