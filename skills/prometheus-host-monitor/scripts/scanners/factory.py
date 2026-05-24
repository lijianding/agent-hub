# .claude/skills/prometheus-host-monitor/scripts/scanners/factory.py
"""扫描器工厂"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from typing import Dict, Any, Optional
from core.datasource import DataSource
from scanners.host_scanner import HostScanner
from scanners.microservice_scanner import MicroserviceScanner
from scanners.middleware_scanner import MiddlewareScanner
from scanners.database_scanner import DatabaseScanner


class ScannerFactory:
    """扫描器工厂 - 创建各种类型的扫描器"""

    @staticmethod
    def create_host_scanner(datasource: DataSource, thresholds: Dict[str, Any] = None) -> HostScanner:
        """
        创建主机扫描器

        Args:
            datasource: 数据源实例
            thresholds: 可选的阈值配置

        Returns:
            HostScanner 实例
        """
        return HostScanner(datasource, thresholds)

    @staticmethod
    def create_microservice_scanner(datasource: DataSource, thresholds: Dict[str, Any] = None) -> MicroserviceScanner:
        """
        创建微服务扫描器

        Args:
            datasource: 数据源实例
            thresholds: 可选的阈值配置

        Returns:
            MicroserviceScanner 实例
        """
        return MicroserviceScanner(datasource, thresholds)

    @staticmethod
    def create_middleware_scanner(
        datasource: DataSource,
        middleware_type: Optional[str] = None,
        thresholds: Dict[str, Any] = None
    ) -> MiddlewareScanner:
        """
        创建中间件扫描器

        Args:
            datasource: 数据源实例
            middleware_type: 中间件类型（redis、elasticsearch、nginx、rabbitmq、consul、mysql、kafka）
                            None 表示扫描所有类型
            thresholds: 可选的阈值配置

        Returns:
            MiddlewareScanner 实例
        """
        return MiddlewareScanner(datasource, middleware_type)

    @staticmethod
    def create_database_scanner(
        datasource: DataSource,
        db_type: Optional[str] = None,
        thresholds: Dict[str, Any] = None
    ) -> DatabaseScanner:
        """
        创建数据库扫描器

        Args:
            datasource: 数据源实例
            db_type: 数据库类型（oracle、postgresql、sqlserver、mysql、dm）
                    None 表示扫描所有类型
            thresholds: 可选的阈值配置

        Returns:
            DatabaseScanner 实例
        """
        return DatabaseScanner(datasource, db_type)
