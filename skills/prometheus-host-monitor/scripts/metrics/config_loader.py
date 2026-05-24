"""
Metrics 指标导出配置加载器
支持基于医院的 INI 格式配置

Python >= 3.9
"""

import configparser
from pathlib import Path
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)


class MetricsConfigLoader:
    """Metrics 配置加载器"""

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置加载器

        Args:
            config_path: 配置文件路径，如果为 None 则使用默认路径
        """
        self.config_path = config_path
        self.config = configparser.ConfigParser()

        if config_path:
            self._load_config(config_path)

    def _load_config(self, config_path: str) -> None:
        """
        加载配置文件

        Args:
            config_path: 配置文件路径

        Raises:
            FileNotFoundError: 配置文件不存在
            configparser.Error: 配置文件格式错误
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        self.config.read(config_path, encoding='utf-8')
        logger.info(f"Config loaded from: {config_path}")

    def get_default_config(self) -> Optional[Dict[str, any]]:
        """
        获取默认 Prometheus 配置

        读取 [prometheus.default] 节

        Returns:
            配置字典，如果节不存在返回 None
        """
        section = "prometheus.default"
        if not self.config.has_section(section):
            logger.warning(f"Default config section not found: {section}")
            return None

        return {
            "url": self.config.get(section, "url", fallback=""),
            "proxy_url": self.config.get(section, "proxy_url", fallback=""),
            "timeout": self.config.getint(section, "timeout", fallback=30),
            "username": self.config.get(section, "username", fallback=""),
            "password": self.config.get(section, "password", fallback=""),
            "path_prefix": self.config.get(section, "path_prefix", fallback=""),
        }

    def get_hospital_config(self, hospital_name: str) -> Optional[Dict[str, any]]:
        """
        获取指定医院的 Prometheus 配置

        读取 [prometheus.hospital "医院名称"] 节

        Args:
            hospital_name: 医院名称

        Returns:
            配置字典，如果医院配置不存在返回 None
        """
        section = f'prometheus.hospital "{hospital_name}"'
        if not self.config.has_section(section):
            logger.debug(f"Hospital config not found: {section}")
            return None

        return {
            "url": self.config.get(section, "url", fallback=""),
            "proxy_url": self.config.get(section, "proxy_url", fallback=""),
            "timeout": self.config.getint(section, "timeout", fallback=30),
            "username": self.config.get(section, "username", fallback=""),
            "password": self.config.get(section, "password", fallback=""),
            "path_prefix": self.config.get(section, "path_prefix", fallback=""),
        }

    def list_hospitals(self) -> List[str]:
        """
        列出所有已配置的医院

        Returns:
            医院名称列表
        """
        hospitals = []
        for section in self.config.sections():
            if section.startswith('prometheus.hospital "'):
                # 提取医院名称: prometheus.hospital "医院名" -> 医院名
                hospital_name = section.replace('prometheus.hospital "', '').replace('"', '')
                hospitals.append(hospital_name)

        logger.debug(f"Found {len(hospitals)} hospitals: {hospitals}")
        return hospitals
