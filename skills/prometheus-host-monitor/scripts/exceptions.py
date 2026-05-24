"""
异常类定义
Python >= 3.9
"""


class PrometheusHostMonitorError(Exception):
    """主机监控技能基础异常"""
    pass


class PrometheusConnectionError(PrometheusHostMonitorError):
    """Prometheus 连接异常"""
    pass


class PrometheusQueryError(PrometheusHostMonitorError):
    """Prometheus 查询异常"""
    pass


class ConfigLoadError(PrometheusHostMonitorError):
    """配置加载异常"""
    pass


class InvalidHostError(PrometheusHostMonitorError):
    """无效主机异常"""
    pass


class ThresholdConfigError(PrometheusHostMonitorError):
    """阈值配置异常"""
    pass
