#!/usr/bin/env python3
"""
InfluxDB 主机标识映射管理器

用于建立和维护 IP 地址到 InfluxDB endpoint 哈希值的映射关系

Python >= 3.9
"""

import logging
import hashlib
from typing import Dict, Optional, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class EndpointMapper:
    """
    主机标识映射管理器

    处理 IP 地址到 InfluxDB endpoint 哈希值的映射关系
    """

    def __init__(self, influxdb_client):
        """
        初始化映射管理器

        Args:
            influxdb_client: InfluxDBClient 实例
        """
        self.influxdb = influxdb_client
        self._mapping_cache: Dict[str, str] = {}
        self._cache_timestamp: Optional[datetime] = None
        self._cache_ttl = timedelta(hours=1)  # 缓存有效期1小时

    def get_endpoint(self, ip: str, fallback_to_ip: bool = True) -> Optional[str]:
        """
        获取 IP 地址对应的 InfluxDB endpoint

        Args:
            ip: IP 地址
            fallback_to_ip: 如果找不到映射，是否直接使用 IP 地址

        Returns:
            InfluxDB endpoint（哈希值或IP地址）
        """
        # 检查缓存
        if ip in self._mapping_cache:
            return self._mapping_cache[ip]

        # 缓存过期或为空，刷新映射表
        if self._cache_timestamp is None or datetime.now() - self._cache_timestamp > self._cache_ttl:
            self._build_mapping()

        # 返回映射结果
        if ip in self._mapping_cache:
            return self._mapping_cache[ip]

        # 如果没有找到映射且允许回退，直接使用 IP
        if fallback_to_ip:
            logger.debug(f"未找到 IP {ip} 的哈希值映射，直接使用 IP")
            return ip

        return None

    def _build_mapping(self) -> None:
        """
        构建 IP 地址到 endpoint 哈希值的映射表
        """
        logger.info("开始构建 InfluxDB endpoint 映射表")

        # 方法1: 从 host.port.alive 表获取 IP 地址列表
        ip_list = self._get_ip_list_from_host_alive()

        # 方法2: 尝试通过查询系统资源表建立映射
        # 由于哈希值可能是基于 IP + 其他信息生成的，
        # 我们可以尝试查询多个表来建立关联

        self._mapping_cache.clear()

        # 直接将 IP 地址映射到自身（对于使用 IP 的表）
        for ip in ip_list:
            self._mapping_cache[ip] = ip

        # 尝试通过时间关联建立哈希值映射
        hash_mapping = self._build_hash_mapping_from_time_correlation(ip_list)
        self._mapping_cache.update(hash_mapping)

        self._cache_timestamp = datetime.now()
        logger.info(f"映射表构建完成，共 {len(self._mapping_cache)} 个映射")

    def _get_ip_list_from_host_alive(self) -> List[str]:
        """
        从 host.port.alive 表获取 IP 地址列表

        Returns:
            IP 地址列表
        """
        try:
            query = 'SELECT DISTINCT endpoint FROM "host.port.alive"'
            result = self.influxdb.query(query)

            if result:
                ip_list = []
                for item in result:
                    endpoint = item.get('endpoint', '')
                    if endpoint and self._is_ip_address(endpoint):
                        ip_list.append(endpoint)

                logger.info(f"从 host.port.alive 获取到 {len(ip_list)} 个 IP 地址")
                return ip_list

        except Exception as e:
            logger.error(f"从 host.port.alive 获取 IP 列表失败: {e}")

        return []

    def _build_hash_mapping_from_time_correlation(self, ip_list: List[str]) -> Dict[str, str]:
        """
        通过时间关联建立 IP 到哈希值的映射

        策略：查询最近的磁盘 I/O 或 CPU 数据，获取所有 endpoint 哈希值
        然后尝试通过某种规则建立映射关系

        Args:
            ip_list: IP 地址列表

        Returns:
            IP 到哈希值的映射字典
        """
        hash_mapping = {}

        try:
            # 查询最近的磁盘 I/O 数据，获取所有 endpoint
            query = 'SELECT DISTINCT endpoint FROM "disk.io.util" WHERE time > now() - 1h'
            result = self.influxdb.query(query)

            if result:
                # 收集所有哈希值
                hash_values = []
                for item in result:
                    endpoint = item.get('endpoint', '')
                    if endpoint and not self._is_ip_address(endpoint):
                        hash_values.append(endpoint)

                # 尝试建立映射关系
                # 这里使用简单的哈希生成规则，实际可能需要根据数据采集器的实现调整
                for ip in ip_list:
                    # 尝试多种可能的哈希生成方式
                    possible_hashes = [
                        self._generate_md5(ip),
                        self._generate_md5(ip + "_node"),
                        self._generate_md5(ip + ":9100"),
                        self._generate_md5(ip + "_host"),
                    ]

                    # 查找匹配的哈希值
                    for possible_hash in possible_hashes:
                        if possible_hash in hash_values:
                            hash_mapping[ip] = possible_hash
                            logger.debug(f"建立映射: {ip} -> {possible_hash}")
                            break

                logger.info(f"通过时间关联建立了 {len(hash_mapping)} 个哈希值映射")

        except Exception as e:
            logger.error(f"通过时间关联建立哈希映射失败: {e}")

        return hash_mapping

    def _generate_md5(self, input_string: str) -> str:
        """
        生成 MD5 哈希值

        Args:
            input_string: 输入字符串

        Returns:
            MD5 哈希值（32位小写十六进制）
        """
        return hashlib.md5(input_string.encode()).hexdigest()

    def _is_ip_address(self, value: str) -> bool:
        """
        判断字符串是否为 IP 地址格式

        Args:
            value: 要检查的字符串

        Returns:
            是否为 IP 地址
        """
        if not value:
            return False

        parts = value.split('.')
        if len(parts) != 4:
            return False

        try:
            return all(0 <= int(part) <= 255 for part in parts)
        except ValueError:
            return False

    def get_all_endpoints(self) -> List[str]:
        """
        获取所有可用的 endpoint（包括 IP 地址和哈希值）

        Returns:
            endpoint 列表
        """
        self._build_mapping()
        return list(set(self._mapping_cache.values()))

    def get_ip_mapping_summary(self) -> Dict[str, any]:
        """
        获取映射关系的摘要信息

        Returns:
            映射摘要信息
        """
        self._build_mapping()

        # 统计映射类型
        ip_count = sum(1 for v in self._mapping_cache.values() if self._is_ip_address(v))
        hash_count = len(self._mapping_cache) - ip_count

        return {
            "total_mappings": len(self._mapping_cache),
            "ip_direct_mappings": ip_count,
            "hash_mappings": hash_count,
            "cache_age": datetime.now() - self._cache_timestamp if self._cache_timestamp else None
        }


def create_endpoint_mapper(influxdb_client) -> EndpointMapper:
    """
    创建 EndpointMapper 实例

    Args:
        influxdb_client: InfluxDBClient 实例

    Returns:
        EndpointMapper 实例
    """
    return EndpointMapper(influxdb_client)
