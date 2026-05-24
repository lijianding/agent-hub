"""Prometheus 数据源扫描器"""
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from prometheus_client import create_client
from host_diagnostics import create_diagnostics, create_scanner
from microservice_scanner import create_microservice_scanner
from middleware_scanner import create_middleware_scanner

logger = logging.getLogger(__name__)


class PrometheusScanner:
    """Prometheus 数据源扫描器 - 封装 Prometheus 扫描逻辑"""

    def __init__(
        self,
        prometheus_url: str,
        proxy_url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        path_prefix: str = ""
    ):
        self.prometheus_url = prometheus_url
        self.proxy_url = proxy_url
        self.username = username
        self.password = password
        self.path_prefix = path_prefix
        self.client = create_client(prometheus_url, proxy_url, username, password, path_prefix)

    def scan(self) -> Dict[str, Any]:
        """执行扫描，返回原始数据"""
        results = {
            "hosts": self._scan_hosts(),
            "services": self._scan_services(),
            "middleware": self._scan_middleware()
        }
        return results

    def scan_and_save(self, output_path: str) -> str:
        """扫描并保存为 JSON"""
        logger.info(f"开始 Prometheus 扫描...")
        start_time = datetime.now()

        # 执行扫描
        results = {
            "hosts": self._scan_hosts(),
            "services": self._scan_services(),
            "middleware": self._scan_middleware()
        }

        duration = (datetime.now() - start_time).total_seconds()

        # 构建完整结果
        full_result = {
            "scan_type": "prometheus",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "prometheus_url": self.prometheus_url,
            "scan_duration_seconds": duration,
            "data": results
        }

        # 保存 JSON
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(full_result, f, ensure_ascii=False, indent=2)

        logger.info(f"Prometheus 扫描完成，结果已保存到: {output_path}")
        return str(output_path)

    def _scan_hosts(self) -> Dict[str, Any]:
        """扫描主机"""
        diag = create_diagnostics(self.client)
        scanner = create_scanner(self.client, diag)
        return scanner.scan_all_hosts()

    def _scan_services(self) -> Dict[str, Any]:
        """扫描微服务"""
        scanner = create_microservice_scanner(self.client)
        return scanner.scan_all()

    def _scan_middleware(self) -> Dict[str, Any]:
        """扫描中间件"""
        scanner = create_middleware_scanner(self.client)
        return scanner.scan_all()
