"""
Prometheus API 客户端
支持直接访问和代理访问两种方式

Python >= 3.9
"""

import requests
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class PrometheusClient:
    """Prometheus API 客户端"""

    def __init__(
        self,
        base_url: str,
        proxy_url: Optional[str] = None,
        timeout: int = 30,
        username: Optional[str] = None,
        password: Optional[str] = None,
        path_prefix: Optional[str] = None
    ):
        """
        初始化客户端

        Args:
            base_url: Prometheus 地址 (http://prometheus:9090)
            proxy_url: 可选代理地址
            timeout: 请求超时时间（秒）
            username: 可选用户名
            password: 可选密码
            path_prefix: 可选路径前缀，如 /cluster/prometheus
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.proxies = {"http": proxy_url, "https": proxy_url} if proxy_url else None
        self.session = requests.Session()
        self.path_prefix = path_prefix.rstrip('/') if path_prefix else None

        # 设置认证
        if username and password:
            self.session.auth = (username, password)

        logger.info(f"PrometheusClient 初始化: base_url={base_url}, proxy_url={proxy_url}, auth={'Yes' if username else 'No'}, path_prefix={path_prefix}")

    def query(self, promql: str, time: Optional[str] = None) -> Dict[str, Any]:
        """
        执行即时查询

        Args:
            promql: PromQL 查询语句
            time: 可选的时间戳 (Unix timestamp 或 RFC3339)

        Returns:
            查询结果字典
        """
        params = {"query": promql}
        if time:
            params["time"] = time

        api_path = f"{self.path_prefix}/api/v1/query" if self.path_prefix else "/api/v1/query"
        url = f"{self.base_url}{api_path}"
        logger.debug(f"Query: {url}, params={params}")

        try:
            response = self.session.get(
                url,
                params=params,
                proxies=self.proxies,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            logger.debug(f"Query result: {result.get('status')}")
            return result
        except requests.RequestException as e:
            logger.error(f"Query failed: {e}")
            return {"status": "error", "error": str(e)}

    def query_range(
        self,
        promql: str,
        start: str,
        end: str,
        step: str = "1m"
    ) -> Dict[str, Any]:
        """
        执行范围查询

        Args:
            promql: PromQL 查询语句
            start: 开始时间 (RFC3339 或 Unix timestamp)
            end: 结束时间
            step: 查询步长

        Returns:
            查询结果字典
        """
        params = {
            "query": promql,
            "start": start,
            "end": end,
            "step": step
        }

        api_path = f"{self.path_prefix}/api/v1/query_range" if self.path_prefix else "/api/v1/query_range"
        url = f"{self.base_url}{api_path}"
        logger.debug(f"Query range: {url}, params={params}")

        try:
            response = self.session.get(
                url,
                params=params,
                proxies=self.proxies,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            logger.debug(f"Query range result: {result.get('status')}")
            return result
        except requests.RequestException as e:
            logger.error(f"Query range failed: {e}")
            return {"status": "error", "error": str(e)}

    def get_metric_value(self, promql: str, instance: str) -> Optional[float]:
        """
        获取单个指标的值

        Args:
            promql: PromQL 查询语句
            instance: 实例标签值

        Returns:
            指标值，如果查询失败返回 None
        """
        try:
            result = self.query(promql)
            if result.get("status") == "success" and result.get("data", {}).get("result"):
                for item in result["data"]["result"]:
                    if item.get("metric", {}).get("instance") == instance:
                        value = float(item["value"][1])
                        logger.debug(f"Metric value: {promql} = {value}")
                        return value
            return None
        except (ValueError, KeyError, IndexError) as e:
            logger.error(f"Parse metric value failed: {e}")
            return None

    def get_label_values(self, label_name: str) -> list:
        """
        获取指定 label 的所有值

        Args:
            label_name: label 名称

        Returns:
            label 值列表，查询失败返回空列表
        """
        api_path = f"{self.path_prefix}/api/v1/label/{label_name}/values" if self.path_prefix else f"/api/v1/label/{label_name}/values"
        url = f"{self.base_url}{api_path}"
        logger.debug(f"Get label values: {url}")

        try:
            response = self.session.get(url, proxies=self.proxies, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            if result.get("status") == "success":
                return result.get("data", [])
            return []
        except Exception as e:
            logger.error(f"Get label values failed: {e}")
            return []

    def get_labels(self) -> list:
        """
        获取所有 label 名称

        Returns:
            label 名称列表，失败返回空列表
        """
        api_path = f"{self.path_prefix}/api/v1/labels" if self.path_prefix else "/api/v1/labels"
        url = f"{self.base_url}{api_path}"
        try:
            response = self.session.get(url, proxies=self.proxies, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            if result.get("status") == "success":
                return result.get("data", [])
            return []
        except Exception as e:
            logger.error(f"Get labels failed: {e}")
            return []

    def get_metadata(self, metric: str = "", limit: int = 1000) -> Dict[str, Any]:
        """
        获取指标元数据

        Args:
            metric: 可选的指标名称，为空时获取所有指标元数据
            limit: 限制返回数量（仅当指定 metric 时生效）

        Returns:
            指标元数据字典，格式: {"metric_name": {"type": "...", "help": "...", "unit": "..."}}
        """
        params = {}
        if metric:
            params["metric"] = metric
            params["limit"] = limit
        api_path = f"{self.path_prefix}/api/v1/metadata" if self.path_prefix else "/api/v1/metadata"
        url = f"{self.base_url}{api_path}"
        try:
            response = self.session.get(url, params=params, proxies=self.proxies, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()
            if result.get("status") == "success":
                return result.get("data", {})
            return {}
        except Exception as e:
            logger.error(f"Get metadata failed: {e}")
            return {}


def create_client(
    prometheus_url: str,
    proxy_url: Optional[str] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
    path_prefix: str = ""
) -> PrometheusClient:
    """
    创建 Prometheus 客户端

    Args:
        prometheus_url: Prometheus 地址
        proxy_url: 可选代理地址
        username: 可选用户名
        password: 可选密码
        path_prefix: 可选路径前缀，默认为空字符串

    Returns:
        PrometheusClient 实例
    """
    return PrometheusClient(prometheus_url, proxy_url, 30, username, password, path_prefix)
