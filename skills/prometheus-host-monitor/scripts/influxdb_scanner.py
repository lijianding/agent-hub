"""InfluxDB 数据源扫描器"""
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from influxdb_client import create_influxdb_client
from fault_locator import FaultLocator
from database_scanner import DatabaseScanner

logger = logging.getLogger(__name__)


class InfluxDBScanner:
    """InfluxDB 数据源扫描器 - 封装 InfluxDB 查询逻辑"""

    def __init__(self, influxdb_config: Optional[Dict] = None):
        if influxdb_config:
            self.client = create_influxdb_client(influxdb_config)
            self.influxdb_config = influxdb_config
        else:
            self.client = None
            self.influxdb_config = None

    def scan(self) -> Dict[str, Any]:
        """执行扫描，返回原始数据"""
        results = {}

        if self.client:
            results["host_faults"] = self._get_host_faults()
            results["middleware_faults"] = self._get_middleware_faults()
            results["slow_interfaces"] = self._get_slow_interfaces()

        # 数据库扫描（使用 DatabaseScanner）
        results["databases"] = self._scan_databases()

        return results

    def scan_and_save(self, output_path: str) -> str:
        """扫描并保存为 JSON"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.client:
            # 创建空结果
            empty_result = {
                "scan_type": "influxdb",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "influxdb_url": None,
                "error": "InfluxDB 未配置",
                "data": {}
            }
            with open(output_path, 'w') as f:
                json.dump(empty_result, f, ensure_ascii=False, indent=2)
            return str(output_path)

        logger.info(f"开始 InfluxDB 扫描...")
        start_time = datetime.now()

        try:
            # 执行扫描
            results = self.scan()

            duration = (datetime.now() - start_time).total_seconds()

            # 构建 URL
            base_url = f"{self.influxdb_config.get('host', '')}:{self.influxdb_config.get('port', '')}"

            # 构建完整结果
            full_result = {
                "scan_type": "influxdb",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "influxdb_url": f"http://{base_url}",
                "database": "monitor",
                "scan_duration_seconds": duration,
                "data": results
            }

            # 保存 JSON
            with open(output_path, 'w') as f:
                json.dump(full_result, f, ensure_ascii=False, indent=2)

            logger.info(f"InfluxDB 扫描完成，结果已保存到: {output_path}")
            return str(output_path)

        except Exception as e:
            # 扫描失败，保存错误信息
            error_result = {
                "scan_type": "influxdb",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "influxdb_url": f"http://{self.influxdb_config.get('host', '')}:{self.influxdb_config.get('port', '')}",
                "error": f"扫描失败: {str(e)}",
                "data": {}
            }
            with open(output_path, 'w') as f:
                json.dump(error_result, f, ensure_ascii=False, indent=2)
            logger.error(f"InfluxDB 扫描失败，已保存错误信息: {e}")
            return str(output_path)

    def _get_host_faults(self) -> list:
        """获取主机故障"""
        if not self.client:
            return []
        locator = FaultLocator(self.client)
        return locator.get_host_faults(limit=100)

    def _get_middleware_faults(self) -> list:
        """获取中间件故障"""
        if not self.client:
            return []
        locator = FaultLocator(self.client)
        return locator.get_middleware_faults(limit=50)

    def _get_slow_interfaces(self) -> list:
        """获取慢接口"""
        if not self.client:
            return []
        locator = FaultLocator(self.client)
        return locator.get_slow_interfaces(limit=100)

    def _scan_databases(self) -> Dict[str, Any]:
        """扫描数据库"""
        # 只有当 InfluxDB 客户端可用时才扫描数据库
        # DatabaseScanner 需要 Prometheus 客户端来获取实例列表
        # 如果 InfluxDB 不可用，返回空结果
        if not self.client:
            return {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "summary": {
                    "total_instances": 0,
                    "offline": 0,
                    "critical": 0,
                    "warning": 0,
                    "normal": 0
                },
                "databases": {}
            }

        try:
            db_scanner = DatabaseScanner(prometheus_client=None, influxdb_client=self.client)
            return db_scanner.scan_all()
        except Exception as e:
            logger.warning(f"数据库扫描失败（可能需要 Prometheus 客户端）: {e}")
            return {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "summary": {
                    "total_instances": 0,
                    "offline": 0,
                    "critical": 0,
                    "warning": 0,
                    "normal": 0
                },
                "databases": {}
            }
