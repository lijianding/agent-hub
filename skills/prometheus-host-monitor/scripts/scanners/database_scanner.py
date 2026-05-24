# .claude/skills/prometheus-host-monitor/scripts/scanners/database_scanner.py
"""数据库扫描器 - 使用新架构支持多种数据库类型"""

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


class DatabaseScanner(BaseScanner):
    """数据库扫描器 - 支持多种数据库类型"""

    # 数据库类型配置
    DATABASE_TYPES = {
        "oracle": {
            "job": "oracledb-exporter",
            "name": "Oracle DB",
            "checker_class": "OracleDatabaseChecker"
        },
        "postgresql": {
            "job": "postgres_exporter",
            "name": "PostgreSQL",
            "checker_class": "PostgreSQLDatabaseChecker"
        },
        "sqlserver": {
            "job": "sqlserver_exporter",
            "name": "SQL Server",
            "checker_class": "SQLServerDatabaseChecker"
        },
        "mysql": {
            "job": "mysql_exporter",
            "name": "MySQL",
            "checker_class": "MySQLDatabaseChecker"
        },
        "dm": {
            "job": "dm_exporter",
            "name": "DM (达梦)",
            "checker_class": "DMDatabaseChecker"
        },
    }

    def __init__(self, datasource: DataSource, db_type: str = None):
        """
        初始化数据库扫描器

        Args:
            datasource: 数据源实例
            db_type: 数据库类型，None 表示扫描所有类型
        """
        super().__init__(datasource, {})
        self.db_type = db_type  # None = 扫描所有类型

        # 根据数据源类型创建查询构建器
        ds_type = type(datasource).__name__.lower()
        if "prometheus" in ds_type:
            self.query_builder = PrometheusQueryBuilder()
        elif "influxdb" in ds_type:
            self.query_builder = InfluxDBQueryBuilder()
        else:
            self.query_builder = PrometheusQueryBuilder()

    def discover_targets(self) -> List[str]:
        """发现数据库实例

        Returns:
            实例地址列表
        """
        if self.db_type:
            # 扫描指定类型
            job = self.DATABASE_TYPES[self.db_type]["job"]
            query = f'up{{job="{job}"}}'
        else:
            # 扫描所有类型
            jobs = [v["job"] for v in self.DATABASE_TYPES.values()]
            pattern = "|".join(jobs)
            query = f'up{{job=~"{pattern}"}}'

        points = self.datasource.query_instant(query)
        targets = [p.labels.get("instance", "") for p in points if p.value > 0]

        logger.info(f"发现 {len(targets)} 个数据库实例")
        return targets

    def scan_target(self, target: str) -> ScanResult:
        """扫描单个数据库实例

        Args:
            target: 实例地址

        Returns:
            ScanResult 实例
        """
        # 识别数据库类型
        db_type = self._identify_database_type(target)

        # 创建类型专用检查器
        checker = self._create_type_checker(db_type)

        # 执行检查
        return checker.check(target)

    def _identify_database_type(self, instance: str) -> str:
        """根据 instance 识别数据库类型"""
        # 查询 instance 的 job 标签
        query = f'up{{instance="{instance}"}}'
        points = self.datasource.query_instant(query)

        if points:
            job = points[0].labels.get("job", "")
            for dtype, config in self.DATABASE_TYPES.items():
                if config["job"] == job:
                    return dtype

        logger.warning(f"无法识别数据库类型: {instance}")
        return "unknown"

    def _create_type_checker(self, db_type: str) -> 'BaseDatabaseChecker':
        """创建类型专用检查器"""
        checker_classes = {
            "oracle": OracleDatabaseChecker,
            "postgresql": PostgreSQLDatabaseChecker,
            "sqlserver": SQLServerDatabaseChecker,
            "mysql": MySQLDatabaseChecker,
            "dm": DMDatabaseChecker,
        }

        checker_class = checker_classes.get(db_type, UnknownDatabaseChecker)
        return checker_class(self.datasource, self.query_builder)


class BaseDatabaseChecker:
    """数据库检查策略基类"""

    def __init__(self, datasource: DataSource, query_builder):
        """
        初始化检查器

        Args:
            datasource: 数据源实例
            query_builder: 查询构建器
        """
        self.datasource = datasource
        self.query_builder = query_builder

    def check(self, instance: str) -> ScanResult:
        """执行检查（子类实现）"""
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


class OracleDatabaseChecker(BaseDatabaseChecker):
    """Oracle 数据库检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 Oracle 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="database",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="Oracle 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 Oracle 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 会话数检查
        findings.extend(self._check_sessions(instance))

        # 活跃会话检查
        findings.extend(self._check_active_sessions(instance))

        # 表空间检查
        findings.extend(self._check_tablespaces(instance))

        return ScanResult(
            target=instance,
            target_type="database",
            status=self._determine_status(findings),
            metrics=self._collect_metrics(instance),
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_sessions(self, instance: str) -> List[Finding]:
        """检查会话数"""
        query = self.query_builder.oracledb_sessions(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 200, 300)

            if severity != "normal":
                findings.append(Finding(
                    category="session",
                    severity=severity,
                    message=f"Oracle 会话数: {int(value)}",
                    value=round(value, 2),
                    threshold=300,
                    recommendation="检查连接池配置，清理空闲会话"
                ))

        return findings

    def _check_active_sessions(self, instance: str) -> List[Finding]:
        """检查活跃会话数"""
        query = self.query_builder.oracledb_active_sessions(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 100:
                findings.append(Finding(
                    category="session",
                    severity="warning",
                    message=f"Oracle 活跃会话数: {int(value)}",
                    value=round(value, 2),
                    threshold=100,
                    recommendation="检查是否有长时间运行的查询"
                ))

        return findings

    def _check_tablespaces(self, instance: str) -> List[Finding]:
        """检查表空间使用率"""
        query = self.query_builder.oracledb_tablespace_usage(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 80, 90)

            if severity != "normal":
                tablespace = point.labels.get("tablespace_name", "unknown")
                findings.append(Finding(
                    category="storage",
                    severity=severity,
                    message=f"表空间 {tablespace} 使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=90,
                    recommendation="清理无用数据或扩容表空间"
                ))

        return findings

    def _collect_metrics(self, instance: str) -> Dict[str, Any]:
        """收集指标"""
        metrics = {}
        return metrics


class PostgreSQLDatabaseChecker(BaseDatabaseChecker):
    """PostgreSQL 数据库检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 PostgreSQL 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="database",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="PostgreSQL 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 PostgreSQL 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 连接数检查
        findings.extend(self._check_connections(instance))

        # 事务检查
        findings.extend(self._check_transactions(instance))

        # 锁检查
        findings.extend(self._check_locks(instance))

        return ScanResult(
            target=instance,
            target_type="database",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.postgresql_connections(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 100, 200)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"PostgreSQL 连接数: {int(value)}",
                    value=round(value, 2),
                    threshold=200,
                    recommendation="调整 max_connections 参数或使用连接池"
                ))

        return findings

    def _check_transactions(self, instance: str) -> List[Finding]:
        """检查长事务"""
        query = self.query_builder.postgresql_long_transactions(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 0:
                findings.append(Finding(
                    category="transaction",
                    severity="warning",
                    message=f"发现长事务: {int(value)} 个",
                    value=round(value, 2),
                    threshold=0,
                    recommendation="检查是否有未提交的事务"
                ))

        return findings

    def _check_locks(self, instance: str) -> List[Finding]:
        """检查锁等待"""
        query = self.query_builder.postgresql_locks(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 10:
                findings.append(Finding(
                    category="lock",
                    severity="warning",
                    message=f"锁等待: {int(value)} 个",
                    value=round(value, 2),
                    threshold=10,
                    recommendation="检查是否有锁竞争问题"
                ))

        return findings


class SQLServerDatabaseChecker(BaseDatabaseChecker):
    """SQL Server 数据库检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 SQL Server 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="database",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="SQL Server 离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 SQL Server 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 连接数检查
        findings.extend(self._check_connections(instance))

        # 性能计数器检查
        findings.extend(self._check_performance(instance))

        return ScanResult(
            target=instance,
            target_type="database",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.sqlserver_connections(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 200, 300)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"SQL Server 连接数: {int(value)}",
                    value=round(value, 2),
                    threshold=300,
                    recommendation="检查连接池配置"
                ))

        return findings

    def _check_performance(self, instance: str) -> List[Finding]:
        """检查性能计数器"""
        query = self.query_builder.sqlserver_page_life_expectancy(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value < 300:  # 页面生命周期低于 300 秒
                findings.append(Finding(
                    category="performance",
                    severity="warning",
                    message=f"页面生命周期: {int(value)} 秒",
                    value=round(value, 2),
                    threshold=300,
                    recommendation="检查内存压力，可能需要增加内存"
                ))

        return findings


class MySQLDatabaseChecker(BaseDatabaseChecker):
    """MySQL 数据库检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 MySQL 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="database",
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

        # 连接数检查
        findings.extend(self._check_connections(instance))

        # 慢查询检查
        findings.extend(self._check_slow_queries(instance))

        # 复制状态检查
        findings.extend(self._check_replication(instance))

        return ScanResult(
            target=instance,
            target_type="database",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_connections(self, instance: str) -> List[Finding]:
        """检查连接数"""
        query = self.query_builder.mysql_connections(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 100, 200)

            if severity != "normal":
                findings.append(Finding(
                    category="connection",
                    severity=severity,
                    message=f"MySQL 连接数: {int(value)}",
                    value=round(value, 2),
                    threshold=200,
                    recommendation="调整 max_connections 参数"
                ))

        return findings

    def _check_slow_queries(self, instance: str) -> List[Finding]:
        """检查慢查询"""
        query = self.query_builder.mysql_slow_queries(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 10:
                findings.append(Finding(
                    category="performance",
                    severity="warning",
                    message=f"慢查询数量: {int(value)}",
                    value=round(value, 2),
                    threshold=10,
                    recommendation="分析慢查询日志，优化 SQL 语句"
                ))

        return findings

    def _check_replication(self, instance: str) -> List[Finding]:
        """检查复制状态"""
        query = self.query_builder.mysql_replication_lag(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            if value > 10:  # 复制延迟超过 10 秒
                findings.append(Finding(
                    category="replication",
                    severity="warning",
                    message=f"复制延迟: {int(value)} 秒",
                    value=round(value, 2),
                    threshold=10,
                    recommendation="检查主从复制状态"
                ))

        return findings


class DMDatabaseChecker(BaseDatabaseChecker):
    """DM (达梦) 数据库检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查 DM 实例"""
        findings = []

        if not self._check_if_online(instance):
            return ScanResult(
                target=instance,
                target_type="database",
                status="offline",
                metrics={},
                findings=[Finding(
                    category="system",
                    severity="critical",
                    message="DM 数据库离线",
                    value=0,
                    threshold=1,
                    recommendation="检查 DM 服务状态"
                )],
                timestamp=datetime.now()
            )

        # 会话数检查
        findings.extend(self._check_sessions(instance))

        # 表空间检查
        findings.extend(self._check_tablespaces(instance))

        return ScanResult(
            target=instance,
            target_type="database",
            status=self._determine_status(findings),
            metrics={},
            findings=findings,
            timestamp=datetime.now()
        )

    def _check_sessions(self, instance: str) -> List[Finding]:
        """检查会话数"""
        query = self.query_builder.dm_sessions(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 100, 200)

            if severity != "normal":
                findings.append(Finding(
                    category="session",
                    severity=severity,
                    message=f"DM 会话数: {int(value)}",
                    value=round(value, 2),
                    threshold=200,
                    recommendation="检查会话配置，清理空闲会话"
                ))

        return findings

    def _check_tablespaces(self, instance: str) -> List[Finding]:
        """检查表空间使用率"""
        query = self.query_builder.dm_tablespace_usage(instance)
        points = self.datasource.query_instant(query)

        findings = []
        for point in points:
            value = point.value
            severity = self._get_severity(value, 80, 90)

            if severity != "normal":
                tablespace = point.labels.get("tablespace_name", "unknown")
                findings.append(Finding(
                    category="storage",
                    severity=severity,
                    message=f"表空间 {tablespace} 使用率 {value:.1f}%",
                    value=round(value, 2),
                    threshold=90,
                    recommendation="清理数据或扩容表空间"
                ))

        return findings


class UnknownDatabaseChecker(BaseDatabaseChecker):
    """未知数据库检查策略"""

    def check(self, instance: str) -> ScanResult:
        """检查未知类型数据库"""
        return ScanResult(
            target=instance,
            target_type="database",
            status="normal",
            metrics={},
            findings=[Finding(
                category="info",
                severity="info",
                message="未知数据库类型，暂不支持检查",
                value=0,
                threshold=0,
                recommendation=""
            )],
            timestamp=datetime.now()
        )
