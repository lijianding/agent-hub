"""
统一数据访问层 - 智能选择 Prometheus 或 InfluxDB

Python >= 3.9
"""

import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


class SmartDataSource:
    """智能数据源 - 自动选择最佳数据源"""

    # 数据源优先级规则
    # 格式: (prometheus_available, influxdb_available)
    # True 表示该数据源可用/优先，False 表示不使用
    PRIORITY_RULES = {
        # 主机资源指标 - Prometheus 优先
        "host.cpu": (True, False),
        "host.memory": (True, False),
        "host.disk": (True, False),
        "host.swap": (True, False),
        "host.load": (True, False),
        "host.network": (True, False),

        # 主机告警和故障 - InfluxDB 优先
        "host.alarm": (False, True),
        "host.fault": (False, True),
        "host.alert": (False, True),

        # 数据库健康和告警 - InfluxDB 优先
        "database.health": (False, True),
        "database.tablespace": (False, True),
        "database.backup": (False, True),
        "database.performance": (False, True),
        "database.alarm": (False, True),

        # 中间件状态 - Prometheus 优先，深度检查 InfluxDB 补充
        "middleware.status": (True, True),
        "middleware.minio": (False, True),
        "middleware.xxljob": (False, True),
        "middleware.redis": (True, False),
        "middleware.elasticsearch": (True, False),
        "middleware.rabbitmq": (True, False),

        # JVM 指标 - Prometheus 优先
        "jvm.gc": (True, False),
        "jvm.memory": (True, False),
        "jvm.thread": (True, False),
        "jvm.class": (True, False),

        # 服务性能和故障 - InfluxDB 优先
        "service.slow": (False, True),
        "service.error": (False, True),
        "service.fault": (False, True),
        "service.apdex": (False, True),

        # 微服务调用链 - InfluxDB 优先
        "trace.slow": (False, True),
        "trace.error": (False, True),
    }

    def __init__(self, prometheus_client, influxdb_client):
        """
        初始化智能数据源

        Args:
            prometheus_client: Prometheus 客户端实例
            influxdb_client: InfluxDB 客户端实例
        """
        self.prometheus = prometheus_client
        self.influxdb = influxdb_client
        self.prometheus_available = prometheus_client is not None
        self.influxdb_available = influxdb_client is not None

        logger.info(
            f"SmartDataSource 初始化: "
            f"Prometheus={self.prometheus_available}, "
            f"InfluxDB={self.influxdb_available}"
        )

    def get_metric(self, metric_type: str, **kwargs) -> Dict[str, Any]:
        """
        智能获取指标

        Args:
            metric_type: 指标类型
            **kwargs: 查询参数

        Returns:
            {
                "source": "prometheus" | "influxdb" | "merged" | "none",
                "data": {...},
                "prometheus_data": {...},
                "influxdb_data": {...}
            }
        """
        rule = self.PRIORITY_RULES.get(metric_type)

        if not rule:
            # 默认策略：尝试两个数据源
            logger.debug(f"未定义优先级规则，尝试双源查询: {metric_type}")
            return self._merge_sources(metric_type, **kwargs)

        prom_prio, influx_prio = rule

        result = {
            "source": "none",
            "data": None,
            "prometheus_data": None,
            "influxdb_data": None
        }

        # 根据优先级查询
        if prom_prio and self.prometheus_available:
            result["prometheus_data"] = self._query_prometheus(metric_type, **kwargs)
            if result["prometheus_data"]:
                result["source"] = "prometheus"
                result["data"] = result["prometheus_data"]

        if influx_prio and self.influxdb_available:
            result["influxdb_data"] = self._query_influxdb(metric_type, **kwargs)
            if influx_prio and result["influxdb_data"]:
                result["source"] = "influxdb"
                result["data"] = result["influxdb_data"]

        # 如果优先源失败，尝试降级
        if result["data"] is None:
            if result["prometheus_data"] is not None:
                result["source"] = "prometheus"
                result["data"] = result["prometheus_data"]
            elif result["influxdb_data"] is not None:
                result["source"] = "influxdb"
                result["data"] = result["influxdb_data"]

        logger.debug(f"get_metric({metric_type}) -> source={result['source']}")
        return result

    def get_host_metrics(
        self,
        instance: str,
        metrics: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        获取主机指标

        Args:
            instance: 主机实例 (如: "10.8.16.24:9100")
            metrics: 指标列表，默认获取所有基本指标

        Returns:
            主机指标字典
        """
        if metrics is None:
            metrics = ["host.cpu", "host.memory", "host.disk", "host.load"]

        result = {"instance": instance, "metrics": {}}

        for metric in metrics:
            metric_data = self.get_metric(metric, instance=instance)
            result["metrics"][metric] = metric_data

        return result

    def get_database_health(
        self,
        db_type: str,
        instance: str
    ) -> Dict[str, Any]:
        """
        获取数据库健康状态

        Args:
            db_type: 数据库类型 (oracle/postgresql/sqlserver/mysql/dm)
            instance: 实例标识

        Returns:
            数据库健康状态
        """
        metric_type = f"database.health"
        return self.get_metric(metric_type, db_type=db_type, instance=instance)

    def get_service_faults(
        self,
        env_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        获取服务故障列表

        Args:
            env_id: 环境 ID
            limit: 返回数量限制

        Returns:
            故障列表
        """
        if not self.influxdb_available:
            logger.warning("InfluxDB 不可用，无法获取服务故障")
            return []

        faults = self.influxdb.get_fault_list(
            "location.fault.service.list",
            env_id=env_id,
            limit=limit
        )

        return faults

    def get_slow_interfaces(
        self,
        env_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        获取慢接口列表

        Args:
            env_id: 环境 ID
            limit: 返回数量限制

        Returns:
            慢接口列表
        """
        if not self.influxdb_available:
            logger.warning("InfluxDB 不可用，无法获取慢接口")
            return []

        interfaces = self.influxdb.get_fault_list(
            "location.fault.slowinterface.list",
            env_id=env_id,
            limit=limit
        )

        return interfaces

    def _query_prometheus(self, metric_type: str, **kwargs) -> Optional[Any]:
        """
        查询 Prometheus

        Args:
            metric_type: 指标类型
            **kwargs: 查询参数

        Returns:
            查询结果
        """
        if not self.prometheus_available:
            return None

        try:
            # 根据 metric_type 映射到 PromQL 查询
            promql = self._map_to_promql(metric_type, **kwargs)
            if not promql:
                return None

            result = self.prometheus.query(promql)
            return result
        except Exception as e:
            logger.error(f"Prometheus 查询失败 ({metric_type}): {e}")
            return None

    def _query_influxdb(self, metric_type: str, **kwargs) -> Optional[Any]:
        """
        查询 InfluxDB

        Args:
            metric_type: 指标类型
            **kwargs: 查询参数

        Returns:
            查询结果
        """
        if not self.influxdb_available:
            return None

        try:
            # 根据 metric_type 映射到 InfluxDB 查询
            measurement = kwargs.get("measurement")
            tags = kwargs.get("tags")
            time_range = kwargs.get("time_range", "1h")

            if metric_type == "host.alarm":
                measurement = measurement or "host.alarm.status"
                return self.influxdb.get_alarm_status(measurement, tags, time_range)

            elif metric_type == "database.health":
                db_type = kwargs.get("db_type", "oracle")
                instance = kwargs.get("instance")
                measurement = measurement or f"{db_type}.alarm.health"
                tags = tags or {"instance": instance} if instance else None
                return self.influxdb.get_alarm_status(measurement, tags, time_range)

            elif metric_type == "service.fault":
                env_id = kwargs.get("env_id")
                limit = kwargs.get("limit", 50)
                measurement = measurement or "location.fault.service.list"
                return self.influxdb.get_fault_list(measurement, env_id, limit)

            elif metric_type == "service.slow":
                env_id = kwargs.get("env_id")
                limit = kwargs.get("limit", 100)
                measurement = measurement or "location.fault.slowinterface.list"
                return self.influxdb.get_fault_list(measurement, env_id, limit)

            else:
                # 通用查询
                if measurement:
                    return self.influxdb.get_alarm_status(measurement, tags, time_range)

            return None
        except Exception as e:
            logger.error(f"InfluxDB 查询失败 ({metric_type}): {e}")
            return None

    def _merge_sources(self, metric_type: str, **kwargs) -> Dict[str, Any]:
        """
        合并双源数据

        Args:
            metric_type: 指标类型
            **kwargs: 查询参数

        Returns:
            合并后的结果
        """
        result = {
            "source": "none",
            "data": None,
            "prometheus_data": None,
            "influxdb_data": None
        }

        if self.prometheus_available:
            result["prometheus_data"] = self._query_prometheus(metric_type, **kwargs)

        if self.influxdb_available:
            result["influxdb_data"] = self._query_influxdb(metric_type, **kwargs)

        # 简单合并：优先 Prometheus，InfluxDB 作为补充
        if result["prometheus_data"]:
            result["data"] = result["prometheus_data"]
            result["source"] = "prometheus"
        elif result["influxdb_data"]:
            result["data"] = result["influxdb_data"]
            result["source"] = "influxdb"

        return result

    def _map_to_promql(self, metric_type: str, **kwargs) -> Optional[str]:
        """
        将指标类型映射到 PromQL 查询

        Args:
            metric_type: 指标类型
            **kwargs: 查询参数

        Returns:
            PromQL 查询语句
        """
        instance = kwargs.get("instance")

        if metric_type == "host.cpu":
            return f'node_cpu_seconds_total{{instance="{instance}"}}' if instance else 'node_cpu_seconds_total'

        elif metric_type == "host.memory":
            return f'node_memory_MemAvailable_bytes{{instance="{instance}"}}' if instance else 'node_memory_MemAvailable_bytes'

        elif metric_type == "host.disk":
            return f'node_filesystem_avail_bytes{{instance="{instance}"}}' if instance else 'node_filesystem_avail_bytes'

        elif metric_type == "host.load":
            return f'node_load1{{instance="{instance}"}}' if instance else 'node_load1'

        elif metric_type == "jvm.gc":
            return f'jvm_gc_pause_seconds_count{{instance="{instance}"}}' if instance else 'jvm_gc_pause_seconds_count'

        elif metric_type == "jvm.memory":
            return f'jvm_memory_used_bytes{{instance="{instance}"}}' if instance else 'jvm_memory_used_bytes'

        elif metric_type == "jvm.thread":
            return f'jvm_threads_live{{instance="{instance}"}}' if instance else 'jvm_threads_live'

        return None


def create_smart_data_source(
    prometheus_client,
    influxdb_client
) -> SmartDataSource:
    """
    创建智能数据源

    Args:
        prometheus_client: Prometheus 客户端实例
        influxdb_client: InfluxDB 客户端实例

    Returns:
        SmartDataSource 实例
    """
    return SmartDataSource(prometheus_client, influxdb_client)
