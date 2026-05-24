"""
主机资源诊断核心逻辑

Python >= 3.9
"""

import yaml
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class HostDiagnostics:
    """主机资源诊断"""

    # 默认阈值
    DEFAULT_THRESHOLDS = {
        "cpu": {
            "steal": {"warning": 5, "critical": 10},
            "load": {"warning": 2.0, "critical": 4.0},
            "single_core": {"warning": 80, "critical": 90}
        },
        "memory": {
            "usage": {"warning": 80, "critical": 90},
            "swap": {"warning": 50, "critical": 80}
        },
        "disk": {
            "usage": {"warning": 80, "critical": 90},
            "io": {"warning": 70, "critical": 90}
        },
        "network": {
            "error_rate": {"warning": 0.01, "critical": 0.05}
        }
    }

    def __init__(self, prometheus_client, thresholds: Optional[Dict] = None):
        """
        初始化诊断器

        Args:
            prometheus_client: PrometheusClient 实例
            thresholds: 可选的阈值配置，默认使用 DEFAULT_THRESHOLDS
        """
        self.client = prometheus_client
        self.thresholds = thresholds or self.DEFAULT_THRESHOLDS.copy()
        self.findings: List[Dict[str, Any]] = []
        from recommendation_engine import create_recommendation_engine
        self.rec_engine = create_recommendation_engine()

    def diagnose_host(
        self,
        host: str,
        time_range: Optional[tuple] = None
    ) -> Dict[str, Any]:
        """
        执行完整主机诊断

        Args:
            host: 主机实例地址 (如: 10.8.16.24:9100)
            time_range: 可选的时间范围 (start, end)

        Returns:
            {
                "host": "10.8.16.24:9100",
                "timestamp": "2025-02-03T11:30:00Z",
                "status": "critical|warning|normal",
                "findings": [...],
                "recommendations": [...]
            }
        """
        self.findings = []
        logger.info(f"开始诊断主机: {host}")

        # CPU 检测
        self._check_cpu_steal(host)
        self._check_cpu_load(host)
        self._check_single_core_cpu(host)

        # 内存检测
        self._check_memory_usage(host)
        self._check_swap_usage(host)

        # 磁盘检测
        self._check_disk_usage(host)
        self._check_disk_io(host)

        # 网络检测
        self._check_network_errors(host)

        # 确定整体状态
        status = self._determine_status()

        # 生成建议
        recommendations = self._generate_recommendations()

        result = {
            "host": host,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "status": status,
            "findings": self.findings,
            "recommendations": recommendations
        }

        logger.info(f"诊断完成: {host}, status={status}, findings={len(self.findings)}")
        return result

    def _check_cpu_steal(self, host: str) -> None:
        """检测 CPU Steal"""
        promql = f'rate(node_cpu_seconds_total{{instance="{host}",mode="steal"}}[2m]) * 100'
        value = self.client.get_metric_value(promql, host)

        if value is not None:
            thresholds = self.thresholds["cpu"]["steal"]
            severity = self._get_severity(value, thresholds)

            if severity != "normal":
                self.findings.append({
                    "category": "cpu",
                    "metric": "cpu_steal",
                    "severity": severity,
                    "value": round(value, 2),
                    "threshold": thresholds["critical"],
                    "message": f"CPU Steal 达 {value:.1f}%，宿主机资源争用"
                })
                logger.warning(f"CPU Steal 异常: {value:.1f}%")

    def _check_cpu_load(self, host: str) -> None:
        """检测系统负载"""
        promql = f'node_load1{{instance="{host}"}}'
        value = self.client.get_metric_value(promql, host)

        if value is not None:
            # 假设默认 CPU 核心数为 4
            cpu_count = 4
            normalized_load = value / cpu_count
            thresholds = self.thresholds["cpu"]["load"]

            severity = self._get_severity(normalized_load, thresholds)

            if severity != "normal":
                self.findings.append({
                    "category": "cpu",
                    "metric": "system_load",
                    "severity": severity,
                    "value": round(value, 2),
                    "threshold": thresholds["critical"] * cpu_count,
                    "message": f"系统负载 {value:.2f} (CPU核心数: {cpu_count})"
                })
                logger.warning(f"系统负载异常: {value:.2f}")

    def _check_single_core_cpu(self, host: str) -> None:
        """检测单核 CPU 使用率 - 捕获单核 100% 的情况"""
        # 查询每个 CPU 核心的使用率
        promql = f'(1 - rate(node_cpu_seconds_total{{instance="{host}",mode="idle"}}[2m])) * 100'
        result = self.client.query(promql)

        if result.get("status") == "success":
            thresholds = self.thresholds["cpu"]["single_core"]
            high_cores = []

            for item in result.get("data", {}).get("result", []):
                cpu_id = item["metric"].get("cpu", "")
                value = float(item["value"][1])

                severity = self._get_severity(value, thresholds)

                if severity != "normal":
                    high_cores.append({
                        "cpu": cpu_id,
                        "usage": value,
                        "severity": severity
                    })

            if high_cores:
                # 按使用率降序排序
                high_cores.sort(key=lambda x: x["usage"], reverse=True)

                # 找出最高严重级别
                max_severity = max(c["severity"] for c in high_cores)

                # 获取高使用率的核心列表
                critical_cores = [c for c in high_cores if c["severity"] == "critical"]
                warning_cores = [c for c in high_cores if c["severity"] == "warning"]

                cores_detail = []
                if critical_cores:
                    cores_detail.extend([f"cpu{c['cpu']}={c['usage']:.0f}%" for c in critical_cores[:3]])
                if warning_cores and len(cores_detail) < 5:
                    cores_detail.extend([f"cpu{c['cpu']}={c['usage']:.0f}%" for c in warning_cores[:(5-len(cores_detail))]])

                message = f"单核 CPU 使用率过高: {', '.join(cores_detail)}"
                if len(high_cores) > len(cores_detail):
                    message += f" 等{len(high_cores)}个核心"

                self.findings.append({
                    "category": "cpu",
                    "metric": "single_core_cpu",
                    "severity": max_severity,
                    "value": round(high_cores[0]["usage"], 2),
                    "threshold": thresholds["critical"],
                    "message": message,
                    "details": high_cores
                })
                logger.warning(f"单核 CPU 异常: {message}")

    def _check_memory_usage(self, host: str) -> None:
        """检测内存使用率"""
        promql = f'(1 - node_memory_MemAvailable_bytes{{instance="{host}"}} / node_memory_MemTotal_bytes{{instance="{host}"}}) * 100'
        value = self.client.get_metric_value(promql, host)

        if value is not None:
            thresholds = self.thresholds["memory"]["usage"]
            severity = self._get_severity(value, thresholds)

            if severity != "normal":
                self.findings.append({
                    "category": "memory",
                    "metric": "memory_usage",
                    "severity": severity,
                    "value": round(value, 2),
                    "threshold": thresholds["critical"],
                    "message": f"内存使用率 {value:.1f}%"
                })
                logger.warning(f"内存使用率异常: {value:.1f}%")

    def _check_swap_usage(self, host: str) -> None:
        """检测 Swap 使用率"""
        # 首先检查 Swap 总量是否大于 0
        total_promql = f'node_memory_SwapTotal_bytes{{instance="{host}"}}'
        total = self.client.get_metric_value(total_promql, host)

        if total and total > 0:
            promql = f'(1 - node_memory_SwapFree_bytes{{instance="{host}"}} / node_memory_SwapTotal_bytes{{instance="{host}"}}) * 100'
            value = self.client.get_metric_value(promql, host)

            if value is not None:
                thresholds = self.thresholds["memory"]["swap"]
                severity = self._get_severity(value, thresholds)

                if severity != "normal":
                    self.findings.append({
                        "category": "memory",
                        "metric": "swap_usage",
                        "severity": severity,
                        "value": round(value, 2),
                        "threshold": thresholds["critical"],
                        "message": f"Swap 使用率 {value:.1f}%"
                    })
                    logger.warning(f"Swap 使用率异常: {value:.1f}%")

    def _check_disk_usage(self, host: str) -> None:
        """检测磁盘空间使用率"""
        promql = f'(1 - node_filesystem_avail_bytes{{instance="{host}",fstype!~"tmpfs|squashfs"}} / node_filesystem_size_bytes{{instance="{host}",fstype!~"tmpfs|squashfs"}}) * 100'
        result = self.client.query(promql)

        if result.get("status") == "success":
            for item in result["data"]["result"]:
                mountpoint = item["metric"].get("mountpoint", "unknown")
                value = float(item["value"][1])
                thresholds = self.thresholds["disk"]["usage"]
                severity = self._get_severity(value, thresholds)

                if severity != "normal":
                    self.findings.append({
                        "category": "disk",
                        "metric": "disk_usage",
                        "severity": severity,
                        "value": round(value, 2),
                        "mountpoint": mountpoint,
                        "threshold": thresholds["critical"],
                        "message": f"磁盘 {mountpoint} 使用率 {value:.1f}%"
                    })
                    logger.warning(f"磁盘使用率异常: {mountpoint} {value:.1f}%")

    def _check_disk_io(self, host: str) -> None:
        """检测磁盘 I/O"""
        promql = f'rate(node_disk_io_time_seconds_percentage{{instance="{host}"}}[2m])'
        result = self.client.query(promql)

        if result.get("status") == "success":
            for item in result["data"]["result"]:
                device = item["metric"].get("device", "unknown")
                value = float(item["value"][1])
                thresholds = self.thresholds["disk"]["io"]
                severity = self._get_severity(value, thresholds)

                if severity != "normal":
                    self.findings.append({
                        "category": "disk",
                        "metric": "disk_io",
                        "severity": severity,
                        "value": round(value, 2),
                        "device": device,
                        "threshold": thresholds["critical"],
                        "message": f"磁盘 {device} I/O 时间占比 {value:.1f}%"
                    })
                    logger.warning(f"磁盘 I/O 异常: {device} {value:.1f}%")

    def _check_network_errors(self, host: str) -> None:
        """检测网络错误率"""
        # 接收错误
        rx_promql = f'rate(node_network_receive_errs_total{{instance="{host}"}}[2m])'
        rx_result = self.client.query(rx_promql)

        if rx_result.get("status") == "success":
            for item in rx_result["data"]["result"]:
                device = item["metric"].get("device", "unknown")
                value = float(item["value"][1])
                thresholds = self.thresholds["network"]["error_rate"]
                severity = self._get_severity(value, thresholds)

                if severity != "normal":
                    self.findings.append({
                        "category": "network",
                        "metric": "network_receive_errors",
                        "severity": severity,
                        "value": round(value, 4),
                        "device": device,
                        "threshold": thresholds["critical"],
                        "message": f"网卡 {device} 接收错误率 {value:.4f}"
                    })
                    logger.warning(f"网络接收错误率异常: {device} {value:.4f}")

        # 发送错误
        tx_promql = f'rate(node_network_transmit_errs_total{{instance="{host}"}}[2m])'
        tx_result = self.client.query(tx_promql)

        if tx_result.get("status") == "success":
            for item in tx_result["data"]["result"]:
                device = item["metric"].get("device", "unknown")
                value = float(item["value"][1])
                thresholds = self.thresholds["network"]["error_rate"]
                severity = self._get_severity(value, thresholds)

                if severity != "normal":
                    self.findings.append({
                        "category": "network",
                        "metric": "network_transmit_errors",
                        "severity": severity,
                        "value": round(value, 4),
                        "device": device,
                        "threshold": thresholds["critical"],
                        "message": f"网卡 {device} 发送错误率 {value:.4f}"
                    })
                    logger.warning(f"网络发送错误率异常: {device} {value:.4f}")

    def _get_severity(self, value: float, thresholds: Dict[str, float]) -> str:
        """根据阈值获取严重程度"""
        if value >= thresholds.get("critical", 999):
            return "critical"
        elif value >= thresholds.get("warning", 999):
            return "warning"
        return "normal"

    def _determine_status(self) -> str:
        """确定整体状态"""
        if any(f["severity"] == "critical" for f in self.findings):
            return "critical"
        elif any(f["severity"] == "warning" for f in self.findings):
            return "warning"
        return "normal"

    def _generate_recommendations(self) -> List[Dict[str, Any]]:
        """
        根据发现的问题生成建议

        使用 RecommendationEngine 根据检测结果生成详细的修复建议
        """
        return self.rec_engine.generate(self.findings)




def load_thresholds(config_path: str) -> Dict:
    """从 YAML 文件加载阈值配置"""
    path = Path(config_path)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
                logger.info(f"加载阈值配置: {config_path}")
                return config
        except Exception as e:
            logger.error(f"加载阈值配置失败: {e}")
    return HostDiagnostics.DEFAULT_THRESHOLDS.copy()


def create_diagnostics(prometheus_client, thresholds_path: Optional[str] = None) -> HostDiagnostics:
    """
    创建主机诊断器

    Args:
        prometheus_client: PrometheusClient 实例
        thresholds_path: 可选的阈值配置文件路径

    Returns:
        HostDiagnostics 实例
    """
    thresholds = None
    if thresholds_path:
        thresholds = load_thresholds(thresholds_path)
    return HostDiagnostics(prometheus_client, thresholds)


class HostScanner:
    """主机扫描器 - 批量扫描所有主机"""

    # 离线过滤天数阈值
    OFFLINE_DAYS_THRESHOLD = 7

    def __init__(self, prometheus_client, diagnostics: HostDiagnostics):
        """
        初始化扫描器

        Args:
            prometheus_client: PrometheusClient 实例
            diagnostics: HostDiagnostics 实例
        """
        self.client = prometheus_client
        self.diagnostics = diagnostics
        self.excluded_long_term_offline = []  # 记录被排除的长期离线实例

    def scan_all_hosts(self) -> Dict[str, Any]:
        """
        扫描所有主机（Linux + Windows）
        离线超过 3 天的主机不纳入统计

        Returns:
            {
                "timestamp": "2025-02-03T...",
                "summary": {...},
                "linux_hosts": [...],
                "windows_hosts": [...],
                "excluded_long_term_offline": [...]  # 长期离线被排除的实例
            }
        """
        logger.info("开始扫描所有主机...")
        self.excluded_long_term_offline = []

        # 扫描 Linux 主机
        linux_hosts = self._scan_linux_hosts()
        logger.info(f"Linux 主机: {len(linux_hosts)} 台")

        # 扫描 Windows 主机
        windows_hosts = self._scan_windows_hosts()
        logger.info(f"Windows 主机: {len(windows_hosts)} 台")

        # 统计汇总
        all_hosts = linux_hosts + windows_hosts
        summary = self._generate_summary(all_hosts)

        result = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "summary": summary,
            "linux_hosts": linux_hosts,
            "windows_hosts": windows_hosts,
            "excluded_long_term_offline": self.excluded_long_term_offline
        }

        excluded_count = len(self.excluded_long_term_offline)
        logger.info(f"扫描完成: {summary['total_hosts']} 台主机, "
                   f"{summary['critical']} 严重, {summary['warning']} 警告, "
                   f"{excluded_count} 台长期离线已排除")

        return result

    def _is_long_term_offline(self, instance: str) -> bool:
        """
        检查实例是否长期离线（超过阈值天数）

        Args:
            instance: 实例地址

        Returns:
            True 如果离线超过阈值天数，False 否则
        """
        now = datetime.utcnow()
        start_time = now - timedelta(days=self.OFFLINE_DAYS_THRESHOLD)

        # 查询过去 N 天的 up 指标
        promql = f'up{{instance="{instance}"}}'
        result = self.client.query_range(
            promql,
            start=int(start_time.timestamp()),
            end=int(now.timestamp()),
            step="1h"  # 每小时一个点
        )

        if result.get("status") != "success":
            # 查询失败，保守处理，不排除
            return False

        data = result.get("data", {}).get("result", [])
        if not data:
            # 没有历史数据，可能是新实例，不排除
            return False

        # 检查所有数据点的值
        values = data[0].get("values", [])
        if not values:
            return False

        # 如果所有值都是 0（离线），则认为是长期离线
        all_down = all(float(v[1]) == 0 for v in values)
        return all_down

    def _scan_linux_hosts(self) -> List[Dict[str, Any]]:
        """扫描所有 Linux 主机"""
        promql = 'up{job="wxp_linux"}'
        result = self.client.query(promql)

        hosts = []
        if result.get("status") == "success":
            for item in result.get("data", {}).get("result", []):
                instance = item["metric"].get("instance", "")
                if instance:
                    # 先检查是否在线
                    is_up = item.get("value", [None, "0"])[1] == "1"

                    if not is_up:
                        # 离线主机，检查是否长期离线
                        if self._is_long_term_offline(instance):
                            # 长期离线，排除并记录
                            ip = instance.split(":")[0]
                            self.excluded_long_term_offline.append({
                                "instance": instance,
                                "system_type": "linux",
                                "ip": ip,
                                "reason": f"离线超过 {self.OFFLINE_DAYS_THRESHOLD} 天"
                            })
                            logger.info(f"排除长期离线 Linux 主机: {instance}")
                            continue

                    host_info = self._get_host_info(instance, "linux")
                    hosts.append(host_info)

        # 按状态排序：critical > warning > normal
        return sorted(hosts, key=lambda x: self._status_sort_key(x["status"]))

    def _scan_windows_hosts(self) -> List[Dict[str, Any]]:
        """扫描所有 Windows 主机"""
        promql = 'up{job="wxp_windows"}'
        result = self.client.query(promql)

        hosts = []
        if result.get("status") == "success":
            for item in result.get("data", {}).get("result", []):
                instance = item["metric"].get("instance", "")
                if instance:
                    # 先检查是否在线
                    is_up = item.get("value", [None, "0"])[1] == "1"

                    if not is_up:
                        # 离线主机，检查是否长期离线
                        if self._is_long_term_offline(instance):
                            # 长期离线，排除并记录
                            ip = instance.split(":")[0]
                            self.excluded_long_term_offline.append({
                                "instance": instance,
                                "system_type": "windows",
                                "ip": ip,
                                "reason": f"离线超过 {self.OFFLINE_DAYS_THRESHOLD} 天"
                            })
                            logger.info(f"排除长期离线 Windows 主机: {instance}")
                            continue

                    host_info = self._get_host_info(instance, "windows")
                    hosts.append(host_info)

        # 按状态排序：critical > warning > normal
        return sorted(hosts, key=lambda x: self._status_sort_key(x["status"]))

    def _get_host_info(self, instance: str, system_type: str) -> Dict[str, Any]:
        """
        获取单台主机的详细信息（增强版：包含24h趋势）

        Args:
            instance: 主机地址 (如: 10.8.16.24:9100)
            system_type: 系统类型 (linux | windows)

        Returns:
            主机信息字典，包含详细指标和24h趋势
        """
        # 检查是否在线
        up_result = self.client.query(f'up{{instance="{instance}"}}')
        is_up = False
        if up_result.get("status") == "success":
            data = up_result.get("data", {}).get("result", [])
            if data:
                is_up = data[0]["value"][1] == "1"

        if not is_up:
            return {
                "instance": instance,
                "system_type": system_type,
                "status": "offline",
                "ip": instance.split(":")[0],
                "findings": [{"severity": "critical", "message": "主机离线"}]
            }

        # 在线主机，执行诊断
        diagnosis = self.diagnostics.diagnose_host(instance)

        # 提取 IP
        ip = instance.split(":")[0]

        # 获取系统信息
        os_info = self._get_os_info(instance)

        # 获取详细硬件指标
        hw_info = self._get_hardware_info(instance)

        # 获取24h趋势指标
        metrics_24h = self._get_24h_metrics(instance)

        host_info = {
            "instance": instance,
            "system_type": system_type,
            "status": diagnosis["status"],
            "ip": ip,
            "os_info": os_info,
            "hardware": hw_info,
            "metrics_24h": metrics_24h,
            "findings": diagnosis["findings"],
            "recommendations": diagnosis["recommendations"]
        }

        return host_info

    def _get_hardware_info(self, instance: str) -> Dict[str, Any]:
        """获取硬件信息：CPU核数、内存总量、磁盘总量"""
        hw_info = {}

        # 判断是否为 Windows 主机
        is_windows = ":9182" in instance

        if is_windows:
            # Windows 主机使用 windows_* 指标
            # CPU核数 - 使用 windows_cpu_time_total 统计核心数
            promql = f'count(windows_cpu_time_total{{instance="{instance}",mode="idle"}})'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    hw_info["cpu_cores"] = int(float(data[0]["value"][1]))

            # 内存总量 - 使用 cs_physical_memory_bytes (ComputerSystem)
            promql = f'windows_cs_physical_memory_bytes{{instance="{instance}"}} / 1024 / 1024 / 1024'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    hw_info["memory_total_gb"] = round(float(data[0]["value"][1]), 1)

            # 页文件配置总量
            promql = f'windows_os_paging_file_size_bytes{{instance="{instance}"}} / 1024 / 1024 / 1024'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    # 可能有多个页文件，取总量
                    total_gb = sum(float(item["value"][1]) for item in data if item["value"] and item["value"][1] != "None")
                    hw_info["pagefile_total_gb"] = round(total_gb, 1)

            # 磁盘总量（取最大值）
            promql = f'max(windows_logical_disk_size_bytes{{instance="{instance}"}}) / 1024 / 1024 / 1024'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    hw_info["disk_max_gb"] = round(float(data[0]["value"][1]), 1)
        else:
            # Linux 主机使用 node_* 指标
            # CPU核数
            promql = f'count(node_cpu_seconds_total{{instance="{instance}",mode="idle"}})'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    hw_info["cpu_cores"] = int(float(data[0]["value"][1]))

            # 内存总量
            promql = f'node_memory_MemTotal_bytes{{instance="{instance}"}} / 1024 / 1024 / 1024'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    hw_info["memory_total_gb"] = round(float(data[0]["value"][1]), 1)

            # 磁盘总量（取最大值）
            promql = f'max(node_filesystem_size_bytes{{instance="{instance}",fstype!~"tmpfs|squashfs"}}) / 1024 / 1024 / 1024'
            result = self.client.query(promql)
            if result.get("status") == "success":
                data = result.get("data", {}).get("result", [])
                if data:
                    hw_info["disk_max_gb"] = round(float(data[0]["value"][1]), 1)

        return hw_info

    def _get_24h_metrics(self, instance: str) -> Dict[str, Any]:
        """获取24小时趋势指标（P99/P90）"""
        metrics = {}

        # 计算时间范围
        now = datetime.utcnow()
        start_time = now - timedelta(hours=24)

        # 判断是否为 Windows 主机（通过端口判断）
        is_windows = ":9182" in instance

        if is_windows:
            # Windows 主机使用 windows_* 指标
            # CPU使用率趋势 - 使用 windows_cpu_time_total 计算
            cpu_usage_promql = f'(1 - sum(rate(windows_cpu_time_total{{instance="{instance}",mode="idle"}}[2m])) / count(windows_cpu_time_total{{instance="{instance}",mode="idle"}})) * 100'
            metrics["cpu"] = self._calculate_percentiles(cpu_usage_promql, start_time, now)
            metrics["cpu_steal"] = {}

            # 内存使用率趋势 - Windows 使用 memory_available_bytes 指标
            # 尝试多个可能的指标名称以兼容不同版本的 Windows Exporter
            mem_metrics = {}
            for available_metric in [
                f'(1 - windows_memory_available_bytes{{instance="{instance}"}} / windows_cs_physical_memory_bytes{{instance="{instance}"}}) * 100',
                f'(1 - windows_os_memory_available_bytes{{instance="{instance}"}} / windows_cs_physical_memory_bytes{{instance="{instance}"}}) * 100',
                f'(1 - windows_os_physical_memory_available_bytes{{instance="{instance}"}} / windows_cs_physical_memory_bytes{{instance="{instance}"}}) * 100',
            ]:
                mem_metrics = self._calculate_percentiles(available_metric, start_time, now)
                # 如果即时查询有数据，则使用该指标
                if mem_metrics.get("current") is None:
                    instant_result = self.client.query(available_metric)
                    if instant_result.get("status") == "success":
                        data = instant_result.get("data", {}).get("result", [])
                        if data and data[0].get("value") and data[0]["value"][1] != "None":
                            mem_metrics["current"] = float(data[0]["value"][1])
                # 如果获取到数据，跳出循环
                if mem_metrics.get("current") is not None or mem_metrics.get("max") is not None:
                    break

            metrics["memory"] = mem_metrics

            # 磁盘使用率趋势（收集所有盘符）
            metrics["disks"] = self._collect_all_windows_disk_metrics(instance, start_time, now)

            # 页文件使用率趋势
            pagefile_promql = f'(windows_os_paging_file_usage_bytes{{instance="{instance}"}} / windows_os_paging_file_size_bytes{{instance="{instance}"}}) * 100'
            metrics["pagefile"] = self._calculate_percentiles(pagefile_promql, start_time, now)

            # Windows 无负载指标
            metrics["load"] = {}
        else:
            # Linux 主机使用 node_* 指标
            # CPU使用率趋势
            cpu_usage_promql = f'(1 - avg(rate(node_cpu_seconds_total{{instance="{instance}",mode="idle"}}[2m])) by (instance)) * 100'
            metrics["cpu"] = self._calculate_percentiles(cpu_usage_promql, start_time, now)

            # CPU Steal趋势
            cpu_steal_promql = f'rate(node_cpu_seconds_total{{instance="{instance}",mode="steal"}}[2m]) * 100'
            metrics["cpu_steal"] = self._calculate_percentiles(cpu_steal_promql, start_time, now)

            # 单核 CPU 使用率趋势（检测单核 100% 的情况）
            metrics["single_core_cpu"] = self._get_single_core_cpu_metrics(instance, start_time, now)

            # 内存使用率趋势
            mem_usage_promql = f'(1 - node_memory_MemAvailable_bytes{{instance="{instance}"}} / node_memory_MemTotal_bytes{{instance="{instance}"}}) * 100'
            metrics["memory"] = self._calculate_percentiles(mem_usage_promql, start_time, now)

            # Swap 使用率趋势
            swap_promql = f'(1 - node_memory_SwapFree_bytes{{instance="{instance}"}} / node_memory_SwapTotal_bytes{{instance="{instance}"}}) * 100'
            metrics["swap"] = self._calculate_percentiles(swap_promql, start_time, now)

            # 磁盘使用率趋势（收集所有挂载点）
            metrics["disks"] = self._collect_all_disk_metrics(instance, start_time, now)

            # 负载趋势
            load_promql = f'node_load1{{instance="{instance}"}}'
            metrics["load"] = self._calculate_percentiles(load_promql, start_time, now)

        return metrics

    def _calculate_percentiles(self, promql: str, start: datetime, end: datetime) -> Dict[str, Any]:
        """计算P99/P90百分位数"""
        result = {
            "current": None,
            "p99": None,
            "p90": None,
            "min": None,
            "max": None
        }

        # 查询范围数据
        query_result = self.client.query_range(
            promql,
            start=int(start.timestamp()),
            end=int(end.timestamp()),
            step="1m"
        )

        if query_result.get("status") == "success":
            data = query_result.get("data", {}).get("result", [])
            if data:
                values = data[0].get("values", [])
                if values:
                    # 提取所有数值
                    numeric_values = [float(v[1]) for v in values if v[1] != "None"]

                    if numeric_values:
                        numeric_values.sort()
                        count = len(numeric_values)

                        # 当前值（最后一个）
                        result["current"] = numeric_values[-1]

                        # 最小/最大值
                        result["min"] = numeric_values[0]
                        result["max"] = numeric_values[-1]

                        # P90/P99
                        p90_idx = int(count * 0.90)
                        p99_idx = int(count * 0.99)
                        result["p90"] = numeric_values[p90_idx] if p90_idx < count else numeric_values[-1]
                        result["p99"] = numeric_values[p99_idx] if p99_idx < count else numeric_values[-1]

        return result

    def _get_single_core_cpu_metrics(self, instance: str, start: datetime, end: datetime) -> Dict[str, Any]:
        """
        获取单核 CPU 使用率指标（检测单核 100% 的情况）

        Returns:
            {
                "max": float,           # 最高单核使用率
                "max_cpu": str,         # 最高使用率的 CPU 核心
                "high_cores": [         # 高使用率的核心列表
                    {"cpu": "0", "max": 95.2},
                    ...
                ],
                "current": float        # 当前最高单核使用率
            }
        """
        result = {
            "max": None,
            "max_cpu": None,
            "high_cores": [],
            "current": None
        }

        # 查询每个 CPU 核心的使用率
        promql = f'(1 - rate(node_cpu_seconds_total{{instance="{instance}",mode="idle"}}[2m])) * 100'
        query_result = self.client.query_range(
            promql,
            start=int(start.timestamp()),
            end=int(end.timestamp()),
            step="5m"
        )

        if query_result.get("status") == "success":
            cpu_metrics = {}  # {cpu: [values]}

            for item in query_result.get("data", {}).get("result", []):
                cpu_id = item["metric"].get("cpu", "")
                if cpu_id.isdigit():  # 只处理数字 CPU 核心ID
                    values = [float(v[1]) for v in item.get("values", []) if v[1] != "None"]
                    if values:
                        cpu_metrics[cpu_id] = values

            if cpu_metrics:
                # 计算每个 CPU 核心的最大使用率
                core_max_values = []
                for cpu_id, values in cpu_metrics.items():
                    max_val = max(values)
                    current_val = values[-1]
                    core_max_values.append({
                        "cpu": cpu_id,
                        "max": max_val,
                        "current": current_val
                    })

                # 按最大使用率降序排序
                core_max_values.sort(key=lambda x: x["max"], reverse=True)

                # 获取最高单核使用率
                result["max"] = round(core_max_values[0]["max"], 1)
                result["max_cpu"] = f"cpu{core_max_values[0]['cpu']}"
                result["current"] = round(core_max_values[0]["current"], 1)

                # 获取高使用率的核心（>80%）
                high_cores = [
                    {"cpu": f"cpu{c['cpu']}", "max": round(c["max"], 1)}
                    for c in core_max_values if c["max"] > 80
                ]
                result["high_cores"] = high_cores[:5]  # 最多显示 5 个

        return result

    def _calculate_disk_delta_and_range(self, instance: str, start: datetime, end: datetime) -> Dict[str, Any]:
        """
        计算磁盘24h增量和波动范围（GB）

        Returns:
            {
                "delta_24h_gb": float,  # 24h增量（GB）
                "min_24h_gb": float,    # 24h最小剩余空间（GB）
                "max_24h_gb": float     # 24h最大剩余空间（GB）
            }
        """
        result = {
            "delta_24h_gb": None,
            "min_24h_gb": None,
            "max_24h_gb": None
        }

        # 查询磁盘剩余空间（字节）趋势
        disk_avail_promql = f'node_filesystem_avail_bytes{{instance="{instance}",fstype!~"tmpfs|squashfs",mountpoint=~"^/|^[\\\\\\\\]",mountpoint!~"/run.*"}} / 1024 / 1024 / 1024'
        query_result = self.client.query_range(
            disk_avail_promql,
            start=int(start.timestamp()),
            end=int(end.timestamp()),
            step="1m"
        )

        if query_result.get("status") == "success":
            data = query_result.get("data", {}).get("result", [])
            if data:
                values = data[0].get("values", [])
                if values and len(values) >= 2:
                    # 提取所有数值（GB）
                    numeric_values = [float(v[1]) for v in values if v[1] != "None"]

                    if numeric_values:
                        # 24h增量 = 当前剩余 - 24h前剩余（负值表示增长）
                        result["delta_24h_gb"] = round(numeric_values[-1] - numeric_values[0], 2)

                        # 波动范围
                        result["min_24h_gb"] = round(min(numeric_values), 1)
                        result["max_24h_gb"] = round(max(numeric_values), 1)

        return result

    def _collect_all_disk_metrics(self, instance: str, start: datetime, end: datetime) -> List[Dict[str, Any]]:
        """收集所有磁盘挂载点的指标

        Returns:
            [
                {
                    "mountpoint": "/",
                    "current": 85.5,
                    "p99": 87.2,
                    "p90": 86.1,
                    "total_gb": 100.0,
                    "used_gb": 85.5
                },
                ...
            ]
        """
        disks = []

        # 查询所有磁盘使用率（按挂载点分组）
        disk_usage_promql = f'(1 - node_filesystem_avail_bytes{{instance="{instance}",fstype!~"tmpfs|squashfs",mountpoint=~"^/|^[\\\\\\\\]",mountpoint!~"/run.*"}} / node_filesystem_size_bytes{{instance="{instance}",fstype!~"tmpfs|squashfs",mountpoint=~"^/|^[\\\\\\\\]",mountpoint!~"/run.*"}}) * 100'
        query_result = self.client.query_range(
            disk_usage_promql,
            start=int(start.timestamp()),
            end=int(end.timestamp()),
            step="5m"
        )

        # 查询磁盘总量（字节）
        disk_size_promql = f'node_filesystem_size_bytes{{instance="{instance}",fstype!~"tmpfs|squashfs",mountpoint=~"^/|^[\\\\\\\\]",mountpoint!~"/run.*"}} / 1024 / 1024 / 1024'
        size_result = self.client.query(disk_size_promql)

        # 构建挂载点到总量的映射
        size_map = {}
        if size_result.get("status") == "success":
            for item in size_result.get("data", {}).get("result", []):
                mountpoint = item["metric"].get("mountpoint", "unknown")
                total_gb = float(item["value"][1]) if item["value"] and item["value"][1] != "None" else None
                size_map[mountpoint] = total_gb

        if query_result.get("status") == "success":
            data = query_result.get("data", {}).get("result", [])
            for item in data:
                mountpoint = item["metric"].get("mountpoint", "unknown")
                values = item.get("values", [])

                if not values:
                    continue

                # 提取所有数值
                numeric_values = [float(v[1]) for v in values if v[1] != "None"]

                if numeric_values:
                    numeric_values.sort()
                    count = len(numeric_values)

                    # 计算百分位数
                    current = numeric_values[-1]
                    p99 = numeric_values[int(count * 0.99)] if count >= 100 else None
                    p90 = numeric_values[int(count * 0.90)] if count >= 10 else None

                    # 获取磁盘总量
                    total_gb = size_map.get(mountpoint)

                    disk_info = {
                        "mountpoint": mountpoint,
                        "current": round(current, 1),
                        "p99": round(p99, 1) if p99 is not None else None,
                        "p90": round(p90, 1) if p90 is not None else None,
                        "total_gb": round(total_gb, 1) if total_gb is not None else None,
                        "used_gb": round(total_gb * current / 100, 1) if total_gb is not None else None
                    }
                    disks.append(disk_info)

        # 按挂载点去重（保留使用率最高的）
        disk_map = {}
        for disk in disks:
            mountpoint = disk["mountpoint"]
            current = disk.get("current", 0)
            # 如果挂载点已存在，保留使用率更高的
            if mountpoint not in disk_map or current > disk_map[mountpoint].get("current", 0):
                disk_map[mountpoint] = disk

        # 按使用率降序排序（问题磁盘在前）
        unique_disks = list(disk_map.values())
        unique_disks.sort(key=lambda d: d.get("current", 0), reverse=True)
        return unique_disks

    def _collect_all_windows_disk_metrics(self, instance: str, start: datetime, end: datetime) -> List[Dict[str, Any]]:
        """收集 Windows 所有磁盘盘符的指标

        Returns:
            [
                {
                    "volume": "C:",
                    "current": 85.5,
                    "p99": 87.2,
                    "p90": 86.1,
                    "total_gb": 100.0,
                    "used_gb": 85.5
                },
                ...
            ]
        """
        disks = []

        # 查询所有磁盘使用率（按卷标分组）
        disk_usage_promql = f'(1 - windows_logical_disk_free_bytes{{instance="{instance}"}} / windows_logical_disk_size_bytes{{instance="{instance}"}}) * 100'
        query_result = self.client.query_range(
            disk_usage_promql,
            start=int(start.timestamp()),
            end=int(end.timestamp()),
            step="5m"
        )

        # 查询磁盘总量（字节）
        disk_size_promql = f'windows_logical_disk_size_bytes{{instance="{instance}"}} / 1024 / 1024 / 1024'
        size_result = self.client.query(disk_size_promql)

        # 构建卷标到总量的映射
        size_map = {}
        if size_result.get("status") == "success":
            for item in size_result.get("data", {}).get("result", []):
                volume = item["metric"].get("volume", "unknown")
                total_gb = float(item["value"][1]) if item["value"] and item["value"][1] != "None" else None
                size_map[volume] = total_gb

        if query_result.get("status") == "success":
            data = query_result.get("data", {}).get("result", [])
            for item in data:
                volume = item["metric"].get("volume", "unknown")
                values = item.get("values", [])

                if not values:
                    continue

                # 提取所有数值
                numeric_values = [float(v[1]) for v in values if v[1] != "None"]

                if numeric_values:
                    numeric_values.sort()
                    count = len(numeric_values)

                    # 计算百分位数
                    current = numeric_values[-1]
                    p99 = numeric_values[int(count * 0.99)] if count >= 100 else None
                    p90 = numeric_values[int(count * 0.90)] if count >= 10 else None

                    # 获取磁盘总量
                    total_gb = size_map.get(volume)

                    disk_info = {
                        "volume": volume,
                        "current": round(current, 1),
                        "p99": round(p99, 1) if p99 is not None else None,
                        "p90": round(p90, 1) if p90 is not None else None,
                        "total_gb": round(total_gb, 1) if total_gb is not None else None,
                        "used_gb": round(total_gb * current / 100, 1) if total_gb is not None else None
                    }
                    disks.append(disk_info)

        # 按使用率降序排序（问题磁盘在前）
        disks.sort(key=lambda d: d.get("current", 0), reverse=True)
        return disks

    def _get_os_info(self, instance: str) -> Dict[str, Any]:
        """获取操作系统信息"""
        os_info = {}

        # 获取操作系统版本
        promql = f'node_os_info{{instance="{instance}"}}'
        result = self.client.query(promql)
        if result.get("status") == "success":
            data = result.get("data", {}).get("result", [])
            if data:
                metrics = data[0].get("metric", {})
                os_info["name"] = metrics.get("name", "unknown")
                os_info["version"] = metrics.get("version", "unknown")
                os_info["family"] = metrics.get("family", "unknown")

        # 获取内核版本
        promql = f'node_uname_info{{instance="{instance}"}}'
        result = self.client.query(promql)
        if result.get("status") == "success":
            data = result.get("data", {}).get("result", [])
            if data:
                metrics = data[0].get("metric", {})
                os_info["kernel_release"] = metrics.get("release", "unknown")
                os_info["kernel_version"] = metrics.get("version", "unknown")

        return os_info

    def _generate_summary(self, all_hosts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成汇总统计"""
        total = len(all_hosts)
        critical = len([h for h in all_hosts if h["status"] == "critical"])
        warning = len([h for h in all_hosts if h["status"] == "warning"])
        normal = len([h for h in all_hosts if h["status"] == "normal"])
        offline = len([h for h in all_hosts if h["status"] == "offline"])
        excluded = len(self.excluded_long_term_offline)

        linux_count = len([h for h in all_hosts if h["system_type"] == "linux"])
        windows_count = len([h for h in all_hosts if h["system_type"] == "windows"])

        return {
            "total_hosts": total,
            "critical": critical,
            "warning": warning,
            "normal": normal,
            "offline": offline,
            "excluded_long_term_offline": excluded,
            "linux_count": linux_count,
            "windows_count": windows_count
        }

    @staticmethod
    def _status_sort_key(status: str) -> int:
        """状态排序键"""
        order = {"critical": 0, "offline": 1, "warning": 2, "normal": 3}
        return order.get(status, 999)


def create_scanner(prometheus_client, diagnostics: HostDiagnostics) -> HostScanner:
    """
    创建主机扫描器

    Args:
        prometheus_client: PrometheusClient 实例
        diagnostics: HostDiagnostics 实例

    Returns:
        HostScanner 实例
    """
    return HostScanner(prometheus_client, diagnostics)
