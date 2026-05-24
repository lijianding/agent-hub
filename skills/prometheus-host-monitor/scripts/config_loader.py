"""配置加载模块"""
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin
import requests
import configparser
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

        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()

            # 返回完整的医院配置，包括 data_sources
            return response.json()
        except requests.RequestException as e:
            raise ConfigLoadError(f"从运维平台加载配置失败: {e}")

    def list_hospitals(self, timeout: int = 10) -> List[Dict[str, str]]:
        """
        从运维平台获取可用医院列表

        Args:
            timeout: 请求超时时间（秒）

        Returns:
            医院列表，格式:
            [
                {"id": "hospital-001", "name": "上海某医院"},
                {"id": "hospital-002", "name": "北京某医院"}
            ]
        """
        if not self.ops_api_base_url:
            raise ConfigLoadError("运维平台 API 地址未配置")

        url = urljoin(self.ops_api_base_url, "/api/v2/ops/hospitals")
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()

            hospitals = response.json()
            logger.info(f"获取到 {len(hospitals)} 个医院")
            return hospitals
        except requests.RequestException as e:
            raise ConfigLoadError(f"获取医院列表失败: {e}")

    def load_from_file(self, config_path: str) -> Dict[str, Any]:
        """
        从本地文件加载配置（支持 JSON、YAML、INI 格式）

        Args:
            config_path: 配置文件路径

        Returns:
            配置字典
        """
        try:
            path = Path(config_path)
            if not path.exists():
                raise ConfigLoadError(f"配置文件不存在: {config_path}")

            suffix = path.suffix.lower()

            if suffix == ".json":
                with open(path, "r", encoding="utf-8") as f:
                    config = json.load(f)
            elif suffix in [".yaml", ".yml"]:
                import yaml
                with open(path, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
            elif suffix in [".ini"]:
                parser = configparser.ConfigParser()
                parser.read(path, encoding="utf-8")
                config = {}

                # 按照新的架构格式：需要提取 prometheus 和 influxdb 子配置
                for section in parser.sections():
                    if section == "prometheus.default":
                        # 创建 prometheus.default 子配置
                        config[section] = dict(parser.items(section))
                        # 提取 data_sources.prometheus 配置
                        config[section]["data_sources"] = {
                            "prometheus": {
                                "url": parser.get(section, "url"),
                                "proxy_url": parser.get(section, "proxy_url", fallback="")
                            }
                        }
                    elif section == "influxdb.default":
                        config[section] = dict(parser.items(section))
                        # 提取 data_sources.influxdb 配置
                        config[section]["data_sources"] = {
                            "influxdb": {
                                "host": parser.get(section, "host"),
                                "port": parser.get(section, "port"),
                                "database": parser.get(section, "database"),
                                "username": parser.get(section, "username"),
                                "password": parser.get(section, "password"),
                                "timeout": parser.get(section, "timeout", fallback="10")
                            }
                        }

                logger.info("配置加载成功")
            else:
                raise ConfigLoadError(f"不支持的配置文件格式: {suffix}")

            return config
        except ConfigLoadError:
            raise
        except Exception as e:
            raise ConfigLoadError(f"加载配置文件失败: {e}")

    def load_prometheus_config(
        self,
        hospital_id: Optional[str] = None,
        config_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        加载 Prometheus 配置

        返回格式:
        {
            "url": "...",
            "proxy_url": "http://...",  # 可选
            "username": "...",  # 可选
            "password": "...",  # 可选
            "path_prefix": "..."  # 可选
        }
        """
        if hospital_id:
            config = self.load_from_ops_api(hospital_id)
        else:
            config = self.load_from_file(config_path)

        # 处理不同的配置格式
        if "prometheus.default" in config:
            prometheus_config = config["prometheus.default"]
        elif "prometheus" in config:
            prometheus_config = config["prometheus"]
        else:
            prometheus_config = {}

        # 如果有 data_sources.prometheus 配置，优先使用
        url = prometheus_config.get("url")
        if "data_sources" in prometheus_config and "prometheus" in prometheus_config["data_sources"]:
            ds_config = prometheus_config["data_sources"]["prometheus"]
            url = ds_config.get("url") or url

        proxy_via = prometheus_config.get("proxy_via")
        proxy_url = prometheus_config.get("proxy_url")
        if "data_sources" in prometheus_config and "prometheus" in prometheus_config["data_sources"]:
            ds_config = prometheus_config["data_sources"]["prometheus"]
            proxy_url = ds_config.get("proxy_url") or proxy_url

        if proxy_via and not proxy_url:
            proxy_url = f"http://{proxy_via}"

        return {
            "url": url,
            "proxy_url": proxy_url,
            "username": prometheus_config.get("username"),
            "password": prometheus_config.get("password"),
            "path_prefix": prometheus_config.get("path_prefix", "")
        }

    def load_influxdb_config(
        self,
        hospital_id: Optional[str] = None,
        config_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        加载 InfluxDB 配置

        返回格式:
        {
            "host": "127.0.0.1",
            "port": 8101,
            "database": "monitor",
            "username": "admin",
            "password": "admin",
            "timeout": 10
        }
        """
        if hospital_id:
            config = self.load_from_ops_api(hospital_id)
        else:
            config = self.load_from_file(config_path)

        # 处理不同的配置格式
        if "influxdb.default" in config:
            influxdb_config = config["influxdb.default"]
        elif "influxdb" in config:
            influxdb_config = config["influxdb"]
        else:
            influxdb_config = {}

        # 如果有 data_sources.influxdb 配置，优先使用
        if "data_sources" in influxdb_config and "influxdb" in influxdb_config["data_sources"]:
            ds_config = influxdb_config["data_sources"]["influxdb"]
            return {
                "host": ds_config.get("host") or influxdb_config.get("host", "127.0.0.1"),
                "port": int(ds_config.get("port") or influxdb_config.get("port", "8101")),
                "database": ds_config.get("database") or influxdb_config.get("database", "monitor"),
                "username": ds_config.get("username") or influxdb_config.get("username", "admin"),
                "password": ds_config.get("password") or influxdb_config.get("password", "admin"),
                "timeout": int(ds_config.get("timeout") or influxdb_config.get("timeout", "10"))
            }

        return {
            "host": influxdb_config.get("host", "127.0.0.1"),
            "port": int(influxdb_config.get("port", "8101")),
            "database": influxdb_config.get("database", "monitor"),
            "username": influxdb_config.get("username", "admin"),
            "password": influxdb_config.get("password", "admin"),
            "timeout": int(influxdb_config.get("timeout", "10"))
        }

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
