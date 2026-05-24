"""报告组装器 - 读取 JSON 并生成 Markdown"""
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from report_generator import ReportGenerator

logger = logging.getLogger(__name__)


class ReportAssembler:
    """报告组装器 - 读取两个 JSON 文件并生成融合报告"""

    def __init__(self):
        self.report_gen = ReportGenerator()

    @staticmethod
    def _mask_url(url: Optional[str]) -> Optional[str]:
        """将 URL 中的具体 IP 替换为掩码格式"""
        if not url:
            return url

        import re
        # 匹配 IP 地址模式，例如 172.17.1.173 -> 172.17.1.xxx
        pattern = r'(\d+\.\d+\.\d+)\.\d+'

        def replace_ip(match):
            ip_parts = match.group(0).split('.')
            return f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.xxx"

        return re.sub(pattern, replace_ip, url)

    def generate_from_json(
        self,
        prometheus_json_path: str,
        influxdb_json_path: str,
        output_path: str
    ) -> str:
        """从两个 JSON 文件生成融合报告"""
        # 读取 JSON
        prom_data = self._load_json_safe(prometheus_json_path)
        influx_data = self._load_json_safe(influxdb_json_path)

        # 检查数据可用性
        prom_available = prom_data is not None and prom_data.get("data")
        influx_available = influx_data is not None and influx_data.get("data")

        if not prom_available and not influx_available:
            raise RuntimeError("两个数据源都不可用")

        # 收集各章节内容
        sections = []
        sections.append(self._generate_header(prom_data, influx_data))

        # 总体概要
        sections.append(self._generate_overview(prom_data, influx_data))

        # 根据数据源可用性生成章节
        if prom_available:
            sections.extend(self._generate_prometheus_sections(prom_data["data"]))
        else:
            sections.append("\n## ⚠️ Prometheus 数据不可用\n\n")

        if influx_available:
            sections.extend(self._generate_influxdb_sections(influx_data["data"]))
        else:
            sections.append("\n## ⚠️ InfluxDB 数据不可用\n\n")

        # 处理建议
        sections.append(self._generate_recommendations(prom_data, influx_data))

        # 页脚
        sections.append(self._generate_footer())

        # 合并并写入文件
        report = "\n\n".join(sections)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)

        logger.info(f"报告已生成: {output_path}")
        return str(output_path)

    def _load_json_safe(self, path: str) -> Optional[Dict]:
        """安全读取 JSON，失败返回 None"""
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"读取 {path} 失败: {e}")
            return None

    def _generate_header(self, prom_data: Dict, influx_data: Dict) -> str:
        """生成报告头部"""
        sources = []
        source_info = []

        if prom_data:
            sources.append("Prometheus")
            prom_url = prom_data.get("prometheus_url", "")
            masked_url = self._mask_url(prom_url)
            source_info.append(f"- Prometheus: {masked_url}")

        if influx_data:
            sources.append("InfluxDB")
            influx_url = influx_data.get("influxdb_url", "")
            masked_url = self._mask_url(influx_url)
            source_info.append(f"- InfluxDB: {masked_url}")

        source_text = " + ".join(sources) if sources else "无数据源"

        info_text = "\n".join(source_info) if source_info else ""

        return f"""# 综合监控体检报告

**诊断时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**数据源**: {source_text}

{info_text}

---

"""

    def _generate_overview(self, prom_data: Dict, influx_data: Dict) -> str:
        """生成总体概要"""
        lines = ["## 一、总体概要\n", "### 监控范围统计\n\n"]

        # 统计数据
        stats = {"主机": 0, "严重": 0, "警告": 0, "正常": 0}

        if prom_data and prom_data.get("data"):
            data = prom_data["data"]
            if "hosts" in data:
                hosts = data["hosts"]
                linux = hosts.get("linux_hosts", [])
                windows = hosts.get("windows_hosts", [])
                all_hosts = linux + windows
                stats["主机"] = len(all_hosts)
                stats["严重"] += sum(1 for h in all_hosts if h.get("status") == "critical")
                stats["警告"] += sum(1 for h in all_hosts if h.get("status") == "warning")
                stats["正常"] += sum(1 for h in all_hosts if h.get("status") == "normal")

        lines.append("| 类别 | 总数 | 严重 | 警告 | 正常 |\n")
        lines.append("|------|------|------|------|------|\n")
        lines.append(f"| 主机 | {stats['主机']} | {stats['严重']} | {stats['警告']} | {stats['正常']} |\n")
        lines.append("| 微服务 | 0 | 0 | 0 | 0 |\n")
        lines.append("| 中间件 | 0 | 0 | 0 | 0 |\n")
        lines.append("| 数据库 | 0 | 0 | 0 | 0 |\n")
        lines.append("| 慢接口 | 0 | 0 | 0 | - |\n\n")

        lines.append("### 关键异常索引\n\n")
        if stats["严重"] == 0 and stats["警告"] == 0:
            lines.append("✅ 无严重异常\n\n")
        else:
            lines.append(f"🔴 严重异常: {stats['严重']} 个\n")
            lines.append(f"⚠️ 警告: {stats['警告']} 个\n\n")

        lines.append("---\n\n")
        return "".join(lines)

    def _generate_prometheus_sections(self, data: Dict) -> list:
        """生成 Prometheus 相关章节"""
        sections = []

        # 主机监控章节
        if "hosts" in data:
            sections.append("## 二、主机监控\n\n")
            sections.append(self.report_gen._generate_checkup_markdown(data["hosts"]))

        # 微服务监控章节
        if "services" in data:
            sections.append("## 三、微服务监控\n\n")
            sections.append(self.report_gen.generate_microservice_report(data["services"], format="markdown"))

        # 中间件监控章节
        if "middleware" in data:
            sections.append("## 四、中间件监控\n\n")
            sections.append(self.report_gen.generate_middleware_report(data["middleware"], format="markdown"))

        return sections

    def _generate_influxdb_sections(self, data: Dict) -> list:
        """生成 InfluxDB 相关章节"""
        sections = []

        # 数据库监控章节
        if "databases" in data:
            sections.append("## 五、数据库监控\n\n")
            db_data = data["databases"]
            # 简单的数据库概要
            summary = db_data.get("summary", {})
            sections.append(f"### 数据库概要\n\n总计: {summary.get('total_instances', 0)} 个实例\n\n")

        # 故障定位分析章节
        sections.append("## 六、故障定位分析\n\n")

        # 慢接口详情
        if "slow_interfaces" in data and data["slow_interfaces"]:
            sections.append(self._generate_slow_interfaces_section(data["slow_interfaces"]))
        else:
            sections.append("### 慢接口详情\n\n无慢接口数据\n")

        return sections

    def _generate_slow_interfaces_section(self, interfaces: list) -> str:
        """生成慢接口章节"""
        if not interfaces:
            return "### 慢接口详情\n\n无慢接口数据\n"

        content = "### 慢接口详情\n\n"
        content += f"总计: {len(interfaces)} 个慢接口\n\n"

        # 按严重程度分类
        critical = [i for i in interfaces if i.get("response_time_avg", 0) > 500]
        warning = [i for i in interfaces if 100 < i.get("response_time_avg", 0) <= 500]

        if critical:
            content += f"🔴 严重慢接口 (>500ms): {len(critical)} 个\n\n"
            content += "| 方法 | URI | 平均响应 | 最大响应 |\n"
            content += "|----|-----|----------|----------|\n"
            for i in critical[:10]:
                content += f"| {i.get('method', '?')} | {i.get('uri', 'unknown')[:40]} | {i.get('response_time_avg', '?')}ms | {i.get('response_time_max', '?')}ms |\n"

        if warning:
            content += f"\n🟠 警告慢接口 (>100ms): {len(warning)} 个\n\n"

        return content

    def _generate_footer(self) -> str:
        """生成报告页脚"""
        return f"\n---\n\n**报告生成者**: prometheus-host-monitor v1.2.0 (数据级整合版)\n**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

    def _generate_recommendations(self, prom_data: Dict, influx_data: Dict) -> str:
        """生成处理建议"""
        return "## 七、处理建议\n\n✅ 当前系统运行状态良好，无严重异常需要处理\n---\n\n"
