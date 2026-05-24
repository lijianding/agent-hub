# .claude/skills/prometheus-host-monitor/scripts/datasources/factory.py
"""数据源工厂"""

import sys
from pathlib import Path
from typing import Dict, Any

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.datasource import DataSource
from .prometheus_datasource import PrometheusDataSource
from .influxdb_datasource import InfluxDBDataSource

class DataSourceFactory:
    """数据源工厂"""

    @staticmethod
    def create(config: Dict[str, Any]) -> DataSource:
        """
        根据配置创建数据源

        Args:
            config: 配置字典，必须包含 "type" 字段

        Returns:
            数据源实例

        Raises:
            ValueError: 未知的数据源类型
        """
        ds_type = config.get("type", "").lower()

        if ds_type == "prometheus":
            return PrometheusDataSource(
                base_url=config["url"],
                proxy_url=config.get("proxy"),
                timeout=config.get("timeout", 30)
            )
        elif ds_type == "influxdb":
            return InfluxDBDataSource(
                host=config.get("host", "127.0.0.1"),
                port=config.get("port", 8101),
                username=config.get("username", "admin"),
                password=config.get("password", "admin"),
                database=config.get("database", "monitor"),
                timeout=config.get("timeout", 10)
            )
        else:
            raise ValueError(f"Unknown datasource type: {ds_type}")
