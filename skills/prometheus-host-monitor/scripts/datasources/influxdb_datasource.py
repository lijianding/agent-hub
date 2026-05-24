# .claude/skills/prometheus-host-monitor/scripts/datasources/influxdb_datasource.py
"""InfluxDB 数据源适配器"""

from typing import List, Optional
from datetime import datetime, timedelta
import logging
import sys
from pathlib import Path

# 添加父目录到路径以导入现有的客户端
sys.path.insert(0, str(Path(__file__).parent.parent))

from influxdb_client import InfluxDBClient as ExistingInfluxDBClient
from core.models import MetricPoint, MetricSeries

logger = logging.getLogger(__name__)

class InfluxDBDataSource:
    """InfluxDB 适配器，实现 DataSource 协议"""

    def __init__(self, host: str = "127.0.0.1", port: int = 8101, 
                 username: str = "admin", password: str = "admin", 
                 database: str = "monitor", timeout: int = 10):
        """
        初始化 InfluxDB 数据源

        Args:
            host: InfluxDB 主机地址
            port: InfluxDB 端口
            username: 用户名
            password: 密码
            database: 数据库名称
            timeout: 查询超时时间（秒）
        """
        self.client = ExistingInfluxDBClient(
            host=host,
            port=port,
            username=username,
            password=password,
            database=database,
            timeout=timeout
        )
        self.host = host
        self.port = port
        self.database = database
        logger.info(f"InfluxDBDataSource 初始化: {host}:{port}/{database}")

    def query_instant(self, query: str) -> List[MetricPoint]:
        """即时查询 - 将 InfluxQL 查询转换为统一格式"""
        # InfluxDB 即时查询需要指定时间范围，这里用最近 5 分钟
        result = self.client.query(query)
        return self._parse_influxql_result(result)

    def query_range(
        self,
        query: str,
        start: datetime,
        end: datetime,
        step: str = "1m"
    ) -> List[MetricSeries]:
        """范围查询"""
        # InfluxDB 查询已经在 query 中包含时间范围
        result = self.client.query(query)
        return self._parse_influxql_series_result(result)

    def get_label_values(self, label: str, query: str = "") -> List[str]:
        """获取标签值列表 - InfluxDB 中对应 tag values"""
        # InfluxDB 中需要通过 SHOW TAG VALUES 获取
        influxql = f'SHOW TAG VALUES FROM /.*/ WITH KEY = "{label}"'
        result = self.client.query(influxql)
        
        values = []
        if result:
            for row in result:
                value = row.get('value')
                if value:
                    values.append(value)
        return list(set(values))  # 去重

    def healthy(self) -> bool:
        """健康检查"""
        try:
            # 简单的 ping 查询
            query = 'SELECT * FROM "jvm.fgc.time" LIMIT 1'
            self.client.query(query)
            return True
        except Exception as e:
            logger.error(f"InfluxDB 健康检查失败: {e}")
            return False

    def _parse_influxql_result(self, result) -> List[MetricPoint]:
        """解析 InfluxQL 查询结果为 MetricPoint"""
        points = []
        if result is None:
            return points
            
        for row in result:
            try:
                # 提取标签
                labels = {}
                for key, value in row.items():
                    if key in ['time', 'value'] or key.startswith('_'):
                        continue
                    labels[key] = str(value)

                # 获取 measurement 名称
                name = row.get('_measurement', 'unknown')

                points.append(MetricPoint(
                    name=name,
                    labels=labels,
                    value=float(row.get('value', 0)),
                    timestamp=datetime.fromisoformat(row.get('time')) if row.get('time') else None
                ))
            except (ValueError, AttributeError) as e:
                logger.warning(f"解析 InfluxQL 结果失败: {e}")
        return points

    def _parse_influxql_series_result(self, result) -> List[MetricSeries]:
        """解析 InfluxQL 时间序列结果"""
        # 按序列分组数据
        series_dict = {}

        if result is None:
            return []

        for row in result:
            try:
                # 创建序列键
                labels = {}
                for key, value in row.items():
                    if key in ['time', 'value'] or key.startswith('_'):
                        continue
                    labels[key] = str(value)

                name = row.get('_measurement', 'unknown')
                series_key = (name, frozenset(labels.items()))

                if series_key not in series_dict:
                    series_dict[series_key] = {
                        "name": name,
                        "labels": labels,
                        "points": []
                    }

                series_dict[series_key]["points"].append(MetricPoint(
                    name=name,
                    labels=labels,
                    value=float(row.get('value', 0)),
                    timestamp=datetime.fromisoformat(row.get('time')) if row.get('time') else None
                ))
            except (ValueError, AttributeError) as e:
                logger.warning(f"解析 InfluxQL 序列失败: {e}")

        return [
            MetricSeries(
                name=data["name"],
                labels=data["labels"],
                points=data["points"]
            )
            for data in series_dict.values()
        ]
