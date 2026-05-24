"""
InfluxDB 客户端 - 查询 InfluxDB 数据

用于查询中间件相关的 InfluxDB 监控数据
Python >= 3.9
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

try:
    from influxdb import InfluxDBClient as InfluxDBClientV1
    INFLUXDB_AVAILABLE = True
except ImportError:
    INFLUXDB_AVAILABLE = False

logger = logging.getLogger(__name__)


class InfluxDBClient:
    """InfluxDB 客户端封装"""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 8101,
        username: str = "admin",
        password: str = "admin",
        database: str = "monitor",
        timeout: int = 10
    ):
        """
        初始化 InfluxDB 客户端

        Args:
            host: InfluxDB 主机地址
            port: InfluxDB 端口
            username: 用户名
            password: 密码
            database: 数据库名称
            timeout: 查询超时时间（秒）
        """
        if not INFLUXDB_AVAILABLE:
            raise ImportError("influxdb-python 包未安装，请先安装: pip install influxdb")

        self.host = host
        self.port = port
        self.database = database
        self.timeout = timeout

        try:
            self.client = InfluxDBClientV1(
                host=host,
                port=port,
                username=username,
                password=password,
                database=database,
                timeout=timeout
            )
            logger.info(f"InfluxDB 客户端初始化成功: {host}:{port}/{database}")
        except Exception as e:
            logger.error(f"InfluxDB 客户端初始化失败: {e}")
            self.client = None

    def query(self, query: str) -> Optional[List[Dict[str, Any]]]:
        """
        执行查询

        Args:
            query: InfluxDB 查询语句

        Returns:
            查询结果列表，每个元素是一行数据的字典
            如果查询失败或无结果，返回 None
        """
        if not self.client:
            logger.warning("InfluxDB 客户端未初始化")
            return None

        try:
            result = self.client.query(query)

            if not result:
                return None

            # 将结果转换为字典列表
            points = list(result.get_points())
            return points if points else None

        except Exception as e:
            logger.error(f"InfluxDB 查询失败: {e}, 查询: {query}")
            return None

    def close(self):
        """关闭连接"""
        if self.client:
            self.client.close()
            logger.info("InfluxDB 连接已关闭")

    def get_alarm_status(
        self,
        measurement: str,
        tags: Optional[Dict[str, str]] = None,
        time_range: str = "1h"
    ) -> List[Dict[str, Any]]:
        """
        获取告警状态

        Args:
            measurement: 测量表名 (如: oracle.alarm.health)
            tags: 标签过滤条件
            time_range: 时间范围 (如: "1h", "24h", "7d")

        Returns:
            告警状态列表
        """
        where_conditions = []

        # 添加时间范围条件
        if time_range:
            where_conditions.append(f"time > now() - {time_range}")

        # 添加标签过滤条件
        if tags:
            for k, v in tags.items():
                where_conditions.append(f'"{k}" = \'{v}\'')

        where_clause = ""
        if where_conditions:
            where_clause = " WHERE " + " AND ".join(where_conditions)

        influxql = f'SELECT * FROM "{measurement}"{where_clause} ORDER BY time DESC'
        result = self.query(influxql)

        if result is None:
            return []

        return result

    def get_fault_list(
        self,
        measurement: str,
        env_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        获取故障列表

        Args:
            measurement: 故障定位表 (如: location.fault.host.list)
            env_id: 环境ID过滤
            limit: 返回数量限制

        Returns:
            故障列表
        """
        where_conditions = []

        if env_id:
            where_conditions.append(f'"envId" = \'{env_id}\'')

        where_clause = ""
        if where_conditions:
            where_clause = " WHERE " + " AND ".join(where_conditions)

        influxql = f'SELECT * FROM "{measurement}"{where_clause} ORDER BY time DESC LIMIT {limit}'
        result = self.query(influxql)

        if result is None:
            return []

        return result

    def get_latest_value(
        self,
        measurement: str,
        field: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Optional[Any]:
        """
        获取最新值

        Args:
            measurement: 测量表名
            field: 字段名
            tags: 标签过滤

        Returns:
            最新值或 None
        """
        where_conditions = []

        if tags:
            for k, v in tags.items():
                where_conditions.append(f'"{k}" = \'{v}\'')

        where_clause = ""
        if where_conditions:
            where_clause = " WHERE " + " AND ".join(where_conditions)

        influxql = f'SELECT last("{field}") FROM "{measurement}"{where_clause}'
        result = self.query(influxql)

        if result is None or len(result) == 0:
            return None

        # InfluxDB last() 函数返回格式: [{"time": ..., "last": value}]
        try:
            return result[0].get("last")
        except (KeyError, IndexError):
            return None


def create_influxdb_client(config: Dict[str, Any]) -> Optional[InfluxDBClient]:
    """
    创建 InfluxDB 客户端

    Args:
        config: 配置字典，包含:
            - host: 主机地址
            - port: 端口
            - username: 用户名
            - password: 密码
            - database: 数据库名

    Returns:
        InfluxDBClient 实例，如果初始化失败返回 None
    """
    try:
        return InfluxDBClient(
            host=config.get("host", "127.0.0.1"),
            port=config.get("port", 8101),
            username=config.get("username", "admin"),
            password=config.get("password", "admin"),
            database=config.get("database", "monitor")
        )
    except Exception as e:
        logger.error(f"创建 InfluxDB 客户端失败: {e}")
        return None
