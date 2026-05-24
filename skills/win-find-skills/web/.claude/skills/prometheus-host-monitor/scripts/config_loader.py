"""
配置加载模块
从运维平台 API 或本地文件加载配置

Python >= 3.9
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from urllib.parse import urljoin

import requests

from exceptions import ConfigLoadError

logger = logging.getLogger(__name__)


class ConfigLoader:
    """配置加载器"""

    def __init__(self, ops_api_base_url: Optional[str] = None, api_key: Optional[str] = None):
        """
        初始化配置加载器

        Args:
            ops_api_base_url: 运维平台 API 基础地址
            api_key: API 密钥
        """
        self.ops_api_base_url = ops_api_base_url
        self.api_key = api_key

    def load_from_ops_api(self, hospital_id: str, timeout: int = 10) -> Dict[str, Any]:
        """
        从运维平台 API 加载医院配置

        Args:
            hospital_id: 医院 ID
            timeout: 请求超时时间

        Returns:
            医院配置字典
        """
        if not self.ops_api_base_url:
            raise ConfigLoadError("运维平台 API 地址未配置")

        url = urljoin(self.ops_api_base_url, f"/api/v2/ops/config/{hospital_id}")
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        logger.info(f"从运维平台加载配置: {hospital_id}")

        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            config = response.json()
            logger.info(f"配置加载成功: {hospital_id}")
            return config
        except requests.RequestException as e:
            raise ConfigLoadError(f"从运维平台加载配置失败: {e}")

    def load_from_file(self, config_path: str) -> Dict[str, Any]:
        """
        从本地文件加载配置

        Args:
            config_path: 配置文件路径 (支持 JSON 和 YAML)

        Returns:
            配置字典
        """
        path = Path(config_path)
        if not path.exists():
            raise ConfigLoadError(f"配置文件不存在: {config_path}")

        logger.info(f"从文件加载配置: {config_path}")

        try:
            if path.suffix == ".json":
                with open(path, "r", encoding="utf-8") as f:
                    config = json.load(f)
            elif path.suffix in [".yaml", ".yml"]:
                import yaml
                with open(path, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
            else:
                raise ConfigLoadError(f"不支持的配置文件格式: {path.suffix}")

            logger.info("配置加载成功")
            return config
        except Exception as e:
            raise ConfigLoadError(f"加载配置文件失败: {e}")

    def load_prometheus_config(
        self,
        hospital_id: Optional[str] = None,
        config_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        加载 Prometheus 配置

        Args:
            hospital_id: 医院 ID (从运维平台 API 加载)
            config_path: 配置文件路径 (从本地文件加载)

        Returns:
            Prometheus 配置字典，包含:
            {
                "url": "http://prometheus:9090",
                "proxy_url": "http://wxp-client:8080"  # 可选
            }
        """
        if hospital_id:
            config = self.load_from_ops_api(hospital_id)
            prometheus_config = config.get("prometheus", {})
            proxy_via = prometheus_config.get("proxy_via")
            return {
                "url": prometheus_config.get("url"),
                "proxy_url": f"http://{proxy_via}" if proxy_via else None
            }
        elif config_path:
            config = self.load_from_file(config_path)
            prometheus_config = config.get("prometheus", {})
            proxy_via = prometheus_config.get("proxy_via")
            return {
                "url": prometheus_config.get("url"),
                "proxy_url": f"http://{proxy_via}" if proxy_via else None
            }
        else:
            raise ConfigLoadError("必须指定 hospital_id 或 config_path")

    def get_hosts_list(
        self,
        hospital_id: Optional[str] = None,
        config_path: Optional[str] = None
    ) -> list:
        """
        获取主机列表

        Args:
            hospital_id: 医院 ID (从运维平台 API 加载)
            config_path: 配置文件路径 (从本地文件加载)

        Returns:
            主机地址列表，如: ["10.8.16.24:9100", "10.8.16.25:9100"]
        """
        if hospital_id:
            config = self.load_from_ops_api(hospital_id)
        elif config_path:
            config = self.load_from_file(config_path)
        else:
            raise ConfigLoadError("必须指定 hospital_id 或 config_path")

        hosts = []
        for instance in config.get("instances", []):
            # instances 可能是服务实例列表，需要从中提取主机地址
            endpoints = instance.get("endpoints", [])
            for endpoint in endpoints:
                # endpoint 格式可能是 "ip:port" 或 "http://ip:port"
                # 转换为 Node Exporter 地址 "ip:9100"
                if "://" in endpoint:
                    endpoint = endpoint.split("://")[1]
                host = endpoint.split(":")[0]
                hosts.append(f"{host}:9100")

        return list(set(hosts))  # 去重


def create_config_loader(
    ops_api_base_url: Optional[str] = None,
    api_key: Optional[str] = None
) -> ConfigLoader:
    """
    创建配置加载器

    Args:
        ops_api_base_url: 运维平台 API 基础地址
        api_key: API 密钥

    Returns:
        ConfigLoader 实例
    """
    return ConfigLoader(ops_api_base_url, api_key)
