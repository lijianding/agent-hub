"""
wxp-tunnel CLI wrapper

负责调用 wxp-tunnel CLI 命令,管理监控服务隧道的建立和状态
"""

import subprocess
import json
import logging
import shlex
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class TunnelError(Exception):
    """隧道操作错误"""
    pass


class TunnelManager:
    """管理 wxp-tunnel 隧道的建立和状态"""

    def __init__(self, wxp_tunnel_path: Optional[str] = None):
        """
        初始化 TunnelManager

        Args:
            wxp_tunnel_path: wxp-tunnel CLI 可执行文件路径(可选)
        """
        self.wxp_tunnel_path = wxp_tunnel_path or self._find_wxp_tunnel()
        logger.info(f"使用 wxp-tunnel: {self.wxp_tunnel_path}")

    def _find_wxp_tunnel(self) -> str:
        """查找 wxp-tunnel CLI 可执行文件"""
        # 优先使用项目中的 wxp-tunnel（src 版本）
        project_path = (
            Path(__file__).parent.parent.parent /
            "wxp-tunnel" /
            "assets" /
            "wxp-tunnel" /
            "src" /
            "cli.js"
        )
        if project_path.exists():
            logger.debug(f"使用项目中的 wxp-tunnel: {project_path}")
            return f"node {project_path}"

        # 尝试项目 dist 版本
        dist_path = (
            Path(__file__).parent.parent.parent /
            "wxp-tunnel" /
            "assets" /
            "wxp-tunnel" /
            "dist" /
            "cli.js"
        )
        if dist_path.exists():
            logger.debug(f"使用项目 dist 版本的 wxp-tunnel: {dist_path}")
            return f"node {dist_path}"

        # 最后尝试全局命令
        try:
            result = subprocess.run(
                ["which", "wxp-tunnel"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                logger.debug("使用全局 wxp-tunnel 命令")
                return "wxp-tunnel"
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
            logger.debug(f"Global wxp-tunnel not found: {e}")

        raise TunnelError(
            "未找到 wxp-tunnel CLI，请确保项目中的 wxp-tunnel 已正确安装"
        )

    def open_services(self, tenant_code: str) -> Dict[str, Optional[str]]:
        """
        打开租户的监控服务隧道

        Args:
            tenant_code: 租户代码

        Returns:
            {
                "prometheus": "http://proxy:port",
                "influxdb": "http://proxy:port",
                "ops": "http://proxy:port",
                "tenant_code": "租户代码"
            }

        Raises:
            TunnelError: 隧道创建失败
        """
        logger.info(f"正在为租户 {tenant_code} 创建监控服务隧道...")

        try:
            result = subprocess.run(
                shlex.split(self.wxp_tunnel_path) + ["open-services", tenant_code],
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode != 0:
                raise TunnelError(f"wxp-tunnel 失败: {result.stderr}")

            data = json.loads(result.stdout)

            if not data.get("success"):
                raise TunnelError(f"隧道创建失败: {data}")

            # 解析服务地址
            services_by_name = {
                svc["service"]: svc
                for svc in data.get("services", [])
            }

            def get_proxy_address(service_name: str) -> Optional[str]:
                """获取服务的代理地址"""
                svc = services_by_name.get(service_name)
                if svc and svc.get("status") in ["created", "already_running"]:
                    return f"http://{svc['proxyAddress']}"
                return None

            prometheus = get_proxy_address("Prometheus")
            influxdb = get_proxy_address("Influxdb")
            ops = get_proxy_address("运维平台")

            if not prometheus:
                raise TunnelError("Prometheus 服务不可用")

            logger.info(f"隧道建立完成:")
            logger.info(f"  - 运维平台: {ops or 'N/A'}")
            logger.info(f"  - Prometheus: {prometheus}")
            logger.info(f"  - InfluxDB: {influxdb or 'N/A'}")

            return {
                "prometheus": prometheus,
                "influxdb": influxdb,
                "ops": ops,
                "tenant_code": tenant_code
            }

        except subprocess.TimeoutExpired:
            raise TunnelError("wxp-tunnel 调用超时")
        except json.JSONDecodeError as e:
            raise TunnelError(f"解析 wxp-tunnel 输出失败: {e}")

    @staticmethod
    def get_tenant_code_from_hospital(hospital: Dict) -> str:
        """
        从医院信息中提取租户代码

        Args:
            hospital: 医院字典，包含 id, name 等字段

        Returns:
            租户代码字符串

        Raises:
            TunnelError: 无法提取租户代码
        """
        # 尝试多个字段
        for key in ["tenantCode", "tenant_code", "code"]:
            if key in hospital and hospital[key]:
                return hospital[key]

        # 从 ID 中提取（假设格式为 prefix-tenantcode）
        hospital_id = hospital.get("id", "")
        if "-" in hospital_id:
            return hospital_id.split("-")[-1]

        raise TunnelError(f"无法从医院信息中提取租户代码: {hospital}")
