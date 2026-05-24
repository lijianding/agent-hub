"""
故障定位器 - 从 InfluxDB 获取故障定位数据

支持主机故障、服务故障、慢接口查询
Python >= 3.9
"""

import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class FaultLocator:
    """故障定位器"""

    # 故障表定义
    FAULT_TABLES = {
        "host": [
            "location.fault.host.list",
            "location.fault.host.cpuload",
            "location.fault.host.cpuusage",
            "location.fault.host.diskusage",
            "location.fault.host.memusage",
            "location.fault.host.freemem"
        ],
        "service": [
            "location.fault.service.list",
            "location.fault.slowinterface.list"
        ],
        "middleware": [
            "location.fault.middleware.list"
        ]
    }

    def __init__(self, influxdb_client):
        """
        初始化故障定位器

        Args:
            influxdb_client: InfluxDB 客户端实例
        """
        self.client = influxdb_client
        logger.info("FaultLocator 初始化完成")

    def get_host_faults(
        self,
        env_id: Optional[str] = None,
        host_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        获取主机故障列表

        Args:
            env_id: 环境 ID 过滤
            host_id: 主机 ID 过滤
            limit: 返回数量限制

        Returns:
            主机故障列表，格式:
            [
                {
                    "host_id": "...",
                    "ip": "...",
                    "hostname": "...",
                    "cpu_usage": 85.5,
                    "memory_usage": 78.2,
                    "disk_usage": 90.1,
                    "fault_type": "host",
                    "timestamp": "..."
                }
            ]
        """
        if not self.client:
            logger.warning("InfluxDB 客户端未初始化，无法获取主机故障")
            return []

        # 构建查询
        where_conditions = []
        if env_id:
            where_conditions.append(f"envId = '{env_id}'")
        if host_id:
            where_conditions.append(f"hostId = '{host_id}'")

        where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
        query = f'SELECT * FROM "location.fault.host.list"{where_clause} ORDER BY time DESC LIMIT {limit}'

        result = self.client.query(query)

        faults = []
        if result:
            for fault in result:
                faults.append({
                    "host_id": fault.get("hostId"),
                    "ip": fault.get("ipAddr"),
                    "hostname": fault.get("hostname"),
                    "cpu_usage": self._parse_float(fault.get("cpuUsage")),
                    "memory_usage": self._parse_float(fault.get("memUsage")),
                    "disk_usage": self._parse_float(fault.get("PartitionUsage")),
                    "load_average": self._parse_float(fault.get("loadAverage")),
                    "fault_type": "host",
                    "env_id": fault.get("envId"),
                    "timestamp": fault.get("time")
                })

        logger.info(f"获取主机故障 {len(faults)} 个")
        return faults

    def get_service_faults(
        self,
        env_id: Optional[str] = None,
        service_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        获取服务故障列表

        Args:
            env_id: 环境 ID 过滤
            service_id: 服务 ID 过滤
            limit: 返回数量限制

        Returns:
            服务故障列表，格式:
            [
                {
                    "service_id": "...",
                    "service_name": "...",
                    "env_id": "...",
                    "env_name": "...",
                    "heap_usage": 90.5,
                    "cpu_usage": 85.2,
                    "thread_count": 245,
                    "fault_type": "service",
                    "timestamp": "..."
                }
            ]
        """
        if not self.client:
            logger.warning("InfluxDB 客户端未初始化，无法获取服务故障")
            return []

        # 构建查询
        where_conditions = []
        if env_id:
            where_conditions.append(f"env_id = '{env_id}'")
        if service_id:
            where_conditions.append(f"ser_id = '{service_id}'")

        where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
        query = f'SELECT * FROM "location.fault.service.list"{where_clause} ORDER BY time DESC LIMIT {limit}'

        result = self.client.query(query)

        faults = []
        if result:
            for fault in result:
                faults.append({
                    "service_id": fault.get("ser_id"),
                    "service_name": fault.get("service_name"),
                    "env_id": fault.get("env_id"),
                    "env_name": fault.get("env_name"),
                    "heap_usage": self._parse_float(fault.get("heap_used")),
                    "heap_max": self._parse_float(fault.get("heap_max")),
                    "cpu_usage": self._parse_float(fault.get("cpuUsage")),
                    "thread_count": self._parse_int(fault.get("thread_count")),
                    "gc_count": self._parse_int(fault.get("gc_count")),
                    "fault_type": "service",
                    "timestamp": fault.get("time")
                })

        logger.info(f"获取服务故障 {len(faults)} 个")
        return faults

    def get_slow_interfaces(
        self,
        env_id: Optional[str] = None,
        service_id: Optional[str] = None,
        min_response_time: Optional[float] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        获取慢接口列表

        Args:
            env_id: 环境 ID 过滤
            service_id: 服务 ID 过滤
            min_response_time: 最小响应时间过滤（毫秒）
            limit: 返回数量限制

        Returns:
            慢接口列表，格式:
            [
                {
                    "uri": "/api/endpoint",
                    "method": "POST",
                    "service_id": "...",
                    "env_id": "...",
                    "response_time_avg": 5000,
                    "response_time_max": 10000,
                    "response_time_min": 1000,
                    "request_count": 100,
                    "error_count": 5,
                    "fault_type": "slow_interface",
                    "timestamp": "..."
                }
            ]
        """
        if not self.client:
            logger.warning("InfluxDB 客户端未初始化，无法获取慢接口")
            return []

        # 构建查询
        where_conditions = []
        if env_id:
            where_conditions.append(f"env_id = '{env_id}'")
        if service_id:
            where_conditions.append(f"service_id = '{service_id}'")
        if min_response_time:
            where_conditions.append(f"responseTimeAvg >= {min_response_time}")

        where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
        query = f'SELECT * FROM "location.fault.slowinterface.list"{where_clause} ORDER BY time DESC LIMIT {limit}'

        result = self.client.query(query)

        interfaces = []
        if result:
            for interface in result:
                interfaces.append({
                    "uri": interface.get("uri"),
                    "method": interface.get("method"),
                    "service_id": interface.get("service_id"),
                    "service_name": interface.get("service_name"),
                    "env_id": interface.get("env_id"),
                    "response_time_avg": self._parse_float(interface.get("responseTimeAvg")),
                    "response_time_max": self._parse_float(interface.get("responseTimeMax")),
                    "response_time_min": self._parse_float(interface.get("responseTimeMin")),
                    "request_count": self._parse_int(interface.get("requestCnt")),
                    "error_count": self._parse_int(interface.get("errorCnt")),
                    "fault_type": "slow_interface",
                    "timestamp": interface.get("time")
                })

        logger.info(f"获取慢接口 {len(interfaces)} 个")
        return interfaces

    def get_middleware_faults(
        self,
        env_id: Optional[str] = None,
        middleware_type: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict]:
        """
        获取中间件故障列表

        Args:
            env_id: 环境 ID 过滤
            middleware_type: 中间件类型过滤 (redis, elasticsearch, rabbitmq, etc.)
            limit: 返回数量限制

        Returns:
            中间件故障列表
        """
        if not self.client:
            logger.warning("InfluxDB 客户端未初始化，无法获取中间件故障")
            return []

        # 构建查询
        where_conditions = []
        if env_id:
            where_conditions.append(f"env_id = '{env_id}'")
        if middleware_type:
            where_conditions.append(f"middleware_type = '{middleware_type}'")

        where_clause = f" WHERE {' AND '.join(where_conditions)}" if where_conditions else ""
        query = f'SELECT * FROM "location.fault.middleware.list"{where_clause} ORDER BY time DESC LIMIT {limit}'

        result = self.client.query(query)

        faults = []
        if result:
            for fault in result:
                faults.append({
                    "middleware_id": fault.get("middleware_id"),
                    "middleware_type": fault.get("middleware_type"),
                    "middleware_name": fault.get("middleware_name"),
                    "env_id": fault.get("env_id"),
                    "status": fault.get("status"),
                    "error_message": fault.get("error_message"),
                    "connection_count": self._parse_int(fault.get("connection_count")),
                    "fault_type": "middleware",
                    "timestamp": fault.get("time")
                })

        logger.info(f"获取中间件故障 {len(faults)} 个")
        return faults

    def get_all_faults(
        self,
        env_id: Optional[str] = None,
        limit: int = 100
    ) -> Dict[str, List[Dict]]:
        """
        获取所有类型故障

        Args:
            env_id: 环境 ID 过滤
            limit: 每种类型返回数量限制

        Returns:
            所有故障字典，按类型分组
        """
        logger.info(f"开始获取所有故障，环境: {env_id or '全部'}")

        return {
            "host": self.get_host_faults(env_id=env_id, limit=limit),
            "service": self.get_service_faults(env_id=env_id, limit=limit),
            "slow_interface": self.get_slow_interfaces(env_id=env_id, limit=limit),
            "middleware": self.get_middleware_faults(env_id=env_id, limit=limit)
        }

    def _parse_float(self, value: Any) -> Optional[float]:
        """安全解析浮点数"""
        if value is None:
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None

    def _parse_int(self, value: Any) -> Optional[int]:
        """安全解析整数"""
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None


def create_fault_locator(influxdb_client) -> FaultLocator:
    """
    创建故障定位器

    Args:
        influxdb_client: InfluxDB 客户端实例

    Returns:
        FaultLocator 实例
    """
    return FaultLocator(influxdb_client)
