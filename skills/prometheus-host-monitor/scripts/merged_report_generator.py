"""
融合报告生成器 - 整合 Prometheus 和 InfluxDB 数据

生成单一综合报告，数据完全融合，不标注来源。
Prometheus 优先，InfluxDB 补充。

Python >= 3.9
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

# 导入原报告生成器以复用详细的格式化方法
from report_generator import ReportGenerator


class MergedReportGenerator:
    """融合报告生成器 - 整合双源数据生成综合报告"""

    def __init__(self, prometheus_client, influxdb_client, scanners: Optional[Dict] = None):
        """
        初始化融合报告生成器

        Args:
            prometheus_client: Prometheus 客户端实例
            influxdb_client: InfluxDB 客户端实例
            scanners: 扫描器字典（可选）
        """
        self.prometheus = prometheus_client
        self.influxdb = influxdb_client
        self.scanners = scanners or {}

        # 数据源可用性标志
        self.has_prometheus = prometheus_client is not None
        self.has_influxdb = influxdb_client is not None

        # 创建原报告生成器实例以复用详细格式化方法
        self.detailed_generator = ReportGenerator()

        logger.info(f"MergedReportGenerator 初始化完成 - Prometheus: {self.has_prometheus}, InfluxDB: {self.has_influxdb}")

    def generate_comprehensive(
        self,
        output_path: str,
        include_prometheus: bool = True,
        include_influxdb: bool = True
    ) -> str:
        """
        生成综合报告

        Args:
            output_path: 输出文件路径
            include_prometheus: 是否包含 Prometheus 数据
            include_influxdb: 是否包含 InfluxDB 数据

        Returns:
            生成的报告文件路径
        """
        logger.info("开始生成综合报告...")

        # 收集各章节内容
        sections = []

        # 标题和概要
        sections.append(self._generate_header())
        sections.append(self._generate_summary_section())

        # 各监控章节
        if include_prometheus or include_influxdb:
            sections.append(self._generate_host_section())
            sections.append(self._generate_service_section())
            sections.append(self._generate_middleware_section())
            sections.append(self._generate_database_section())
            sections.append(self._generate_fault_section())

        # 处理建议
        sections.append(self._generate_recommendations_section())

        # 页脚
        sections.append(self._generate_footer())

        # 合并并写入文件
        report_content = "\n\n".join(sections)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)

        logger.info(f"综合报告已保存: {output_path}")
        return output_path

    def _generate_header(self) -> str:
        """生成报告头部 - 包含数据源说明"""
        sources = []
        if self.has_prometheus:
            sources.append("Prometheus")
        if self.has_influxdb:
            sources.append("InfluxDB")

        source_text = " + ".join(sources) if sources else "无数据源"

        return f"""# 综合监控体检报告

**诊断时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**数据源**: {source_text}

---

## 一、总体概要"""

    def _generate_summary_section(self) -> str:
        """生成总体概要章节"""
        # 数据可用性说明
        missing_sources = []
        if not self.has_influxdb:
            missing_sources.append("数据库健康、慢接口分析")
        if not self.has_prometheus:
            missing_sources.append("主机资源、微服务、中间件状态")

        availability_note = ""
        if missing_sources:
            availability_note = f"\n⚠️ **数据说明**: 以下内容因数据源不可用而缺失: {', '.join(missing_sources)}\n\n"

        # 收集各类别统计数据
        summary_data = self._collect_summary_data()

        total_hosts = summary_data.get('hosts', {}).get('total', 0)
        total_services = summary_data.get('services', {}).get('total', 0)
        total_middleware = summary_data.get('middleware', {}).get('total', 0)
        total_databases = summary_data.get('databases', {}).get('total', 0)

        critical_hosts = summary_data.get('hosts', {}).get('critical', 0)
        warning_hosts = summary_data.get('hosts', {}).get('warning', 0)
        normal_hosts = summary_data.get('hosts', {}).get('normal', 0)

        critical_services = summary_data.get('services', {}).get('critical', 0)
        warning_services = summary_data.get('services', {}).get('warning', 0)
        normal_services = summary_data.get('services', {}).get('normal', 0)

        critical_middleware = summary_data.get('middleware', {}).get('critical', 0)
        warning_middleware = summary_data.get('middleware', {}).get('warning', 0)
        normal_middleware = summary_data.get('middleware', {}).get('normal', 0)

        critical_databases = summary_data.get('databases', {}).get('critical', 0)
        warning_databases = summary_data.get('databases', {}).get('warning', 0)
        normal_databases = summary_data.get('databases', {}).get('normal', 0)

        # 慢接口统计
        slow_interfaces = summary_data.get('slow_interfaces', {})
        total_slow = slow_interfaces.get('total', 0)
        critical_slow = slow_interfaces.get('critical', 0)
        warning_slow = slow_interfaces.get('warning', 0)

        return f"""## 一、总体概要

{availability_note}
### 监控范围统计

| 类别 | 总数 | 严重 | 警告 | 正常 |
|------|------|------|------|------|
| 主机 | {total_hosts} | {critical_hosts} | {warning_hosts} | {normal_hosts} |
| 微服务 | {total_services} | {critical_services} | {warning_services} | {normal_services} |
| 中间件 | {total_middleware} | {critical_middleware} | {warning_middleware} | {normal_middleware} |
| 数据库 | {total_databases} | {critical_databases} | {warning_databases} | {normal_databases} |
| 慢接口 | {total_slow} | {critical_slow} | {warning_slow} | - |

### 关键异常索引

{self._generate_critical_index(summary_data)}

---

"""

    def _generate_critical_index(self, summary_data: Dict) -> str:
        """生成关键异常索引"""
        critical_items = []

        # 主机严重异常
        host_critical = summary_data.get('hosts', {}).get('critical_details', [])
        for h in host_critical[:3]:
            ip = h.get('ip', h.get('hostname', 'unknown'))
            critical_items.append(f"• 主机 `{ip}`: {h.get('reason', '异常')}")

        # 慢接口严重异常
        slow_critical = summary_data.get('slow_interfaces', {}).get('critical_details', [])
        for s in slow_critical[:3]:
            uri = s.get('uri', 'unknown')[:40]
            critical_items.append(f"• 接口 `{s.get('method', '?')} {uri}`: {s.get('response_time', '?')}")

        # 数据库严重异常
        db_critical = summary_data.get('databases', {}).get('critical_details', [])
        for d in db_critical[:2]:
            critical_items.append(f"• 数据库 `{d.get('instance', 'unknown')}`: {d.get('reason', '异常')}")

        if critical_items:
            return "\n".join(critical_items)
        return "✅ 无严重异常"

    def _generate_host_section(self) -> str:
        """生成主机监控章节 - 使用详细格式化"""
        content = "## 二、主机监控\n\n"

        # Prometheus 主机资源数据
        host_resources = self._get_host_resources_from_prometheus()

        if host_resources and self.has_prometheus:
            # 使用 ReportGenerator 的详细格式化方法
            # 提取原始扫描器结果（包含 linux_hosts 和 windows_hosts）
            try:
                from host_diagnostics import HostDiagnostics, create_scanner
                diag = HostDiagnostics(self.prometheus)
                scanner = create_scanner(self.prometheus, diag)
                result = scanner.scan_all_hosts()

                if result:
                    # 使用 ReportGenerator 的详细格式化方法
                    full_report = self.detailed_generator._generate_checkup_markdown(result)

                    # 从完整报告中提取详细内容（去掉标题和概要部分）
                    lines = full_report.split('\n')
                    detail_start = False
                    detail_lines = []

                    for line in lines:
                        # 跳过标题和概要部分
                        if '## 🔴 异常主机详情' in line or '## 📋 全部主机列表' in line:
                            detail_start = True
                        if detail_start:
                            detail_lines.append(line)

                    if detail_lines:
                        content += "\n".join(detail_lines)
                    else:
                        content += self._format_host_resources(host_resources)
            except Exception as e:
                logger.warning(f"生成详细主机报告失败: {e}")
                content += self._format_host_resources(host_resources)

        # InfluxDB 主机故障数据
        host_faults = self._get_host_faults_from_influxdb()

        if host_faults:
            content += "\n"
            content += self._format_host_faults(host_faults)

        return content

    def _generate_service_section(self) -> str:
        """生成微服务监控章节 - 使用详细格式化"""
        content = "## 三、微服务监控\n\n"

        # Prometheus 微服务数据
        service_data = self._get_service_data_from_prometheus()

        if service_data and self.has_prometheus:
            # 使用 ReportGenerator 的详细格式化方法
            try:
                full_report = self.detailed_generator.generate_microservice_report(service_data, format="markdown")

                # 从完整报告中提取详细内容（去掉标题和概要部分）
                lines = full_report.split('\n')
                detail_start = False
                detail_lines = []

                for line in lines:
                    # 跳过标题和概要部分
                    if '## 🔴 异常实例详情' in line or '## 📋 全部实例列表' in line:
                        detail_start = True
                    if detail_start:
                        detail_lines.append(line)

                if detail_lines:
                    content += "\n".join(detail_lines)
                else:
                    content += self._format_service_data(service_data)
            except Exception as e:
                logger.warning(f"生成详细微服务报告失败: {e}")
                content += self._format_service_data(service_data)
        else:
            content += "无数据\n"

        return content

    def _generate_middleware_section(self) -> str:
        """生成中间件监控章节 - 使用详细格式化"""
        content = "## 四、中间件监控\n\n"

        # Prometheus 中间件数据
        middleware_data = self._get_middleware_data_from_prometheus()

        if middleware_data and self.has_prometheus:
            # 使用 ReportGenerator 的详细格式化方法
            try:
                full_report = self.detailed_generator.generate_middleware_report(middleware_data, format="markdown")

                # 从完整报告中提取详细内容（去掉标题和概要部分）
                lines = full_report.split('\n')
                detail_start = False
                detail_lines = []

                for line in lines:
                    # 跳过标题和概要部分
                    if '## 🔴 异常实例详情' in line or '## 📋 全部实例列表' in line:
                        detail_start = True
                    if detail_start:
                        detail_lines.append(line)

                if detail_lines:
                    content += "\n".join(detail_lines)
                else:
                    content += self._format_middleware_data(middleware_data)
            except Exception as e:
                logger.warning(f"生成详细中间件报告失败: {e}")
                content += self._format_middleware_data(middleware_data)
        else:
            content += "无数据\n"

        # InfluxDB 中间件故障（如有）
        middleware_faults = self._get_middleware_faults_from_influxdb()
        if middleware_faults:
            content += "\n"
            content += self._format_middleware_faults(middleware_faults)

        return content

    def _generate_database_section(self) -> str:
        """生成数据库监控章节"""
        content = "## 五、数据库监控\n\n"

        # InfluxDB 数据库健康数据
        db_data = self._get_database_data_from_influxdb()
        content += self._format_database_data(db_data)

        return content

    def _generate_fault_section(self) -> str:
        """生成故障定位分析章节"""
        content = "## 六、故障定位分析\n\n"

        # 慢接口详情
        slow_interfaces = self._get_slow_interfaces_from_influxdb()
        content += "### 慢接口详情\n\n"
        content += self._format_slow_interfaces_detail(slow_interfaces)

        return content

    def _generate_recommendations_section(self) -> str:
        """生成处理建议章节"""
        summary_data = self._collect_summary_data()

        recommendations = []

        # 根据统计生成建议
        critical_hosts = summary_data.get('hosts', {}).get('critical', 0)
        if critical_hosts > 0:
            recommendations.append(f"• 优先处理 {critical_hosts} 个严重异常主机")

        critical_slow = summary_data.get('slow_interfaces', {}).get('critical', 0)
        if critical_slow > 0:
            recommendations.append(f"• 优化 {critical_slow} 个严重慢接口")

        critical_db = summary_data.get('databases', {}).get('critical', 0)
        if critical_db > 0:
            recommendations.append(f"• 处理 {critical_db} 个异常数据库实例")

        if not recommendations:
            recommendations.append("✅ 当前系统运行状态良好，无严重异常需要处理")

        return f"""## 七、处理建议

{chr(10).join(recommendations)}

---

"""

    def _generate_footer(self) -> str:
        """生成报告页脚"""
        return f"""
---

**报告生成者**: prometheus-host-monitor v1.1.0 (融合报告版)
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

    # ============ 数据收集方法 ============

    def _collect_summary_data(self) -> Dict[str, Any]:
        """收集概要统计数据 - 支持优雅降级"""
        summary = {
            'hosts': {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0, 'critical_details': []},
            'services': {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0},
            'middleware': {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0},
            'databases': {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0},
            'slow_interfaces': {'total': 0, 'critical': 0, 'warning': 0, 'critical_details': []}
        }

        # 主机统计：InfluxDB 优先，无 InfluxDB 时用 Prometheus
        if self.has_influxdb:
            summary['hosts'] = self._get_host_summary_from_influxdb()
        elif self.has_prometheus:
            summary['hosts'] = self._get_host_summary_from_prometheus()

        # 服务统计：仅 Prometheus
        if self.has_prometheus:
            summary['services'] = self._get_service_summary_from_prometheus()

        # 中间件统计：仅 Prometheus
        if self.has_prometheus:
            summary['middleware'] = self._get_middleware_summary_from_prometheus()

        # 数据库统计：仅 InfluxDB
        if self.has_influxdb:
            summary['databases'] = self._get_database_summary_from_influxdb()

        # 慢接口统计：仅 InfluxDB
        if self.has_influxdb:
            summary['slow_interfaces'] = self._get_slow_interfaces_summary_from_influxdb()

        return summary

    # ============ Prometheus 数据获取 ============

    def _get_host_resources_from_prometheus(self) -> Optional[Dict]:
        """从 Prometheus 获取主机资源数据"""
        if not self.has_prometheus:
            return None
        try:
            from host_diagnostics import HostDiagnostics, create_scanner
            diag = HostDiagnostics(self.prometheus)
            scanner = create_scanner(self.prometheus, diag)
            result = scanner.scan_all_hosts()

            # 转换数据格式：合并 linux_hosts 和 windows_hosts 为 hosts
            if result:
                all_hosts = []
                all_hosts.extend(result.get('linux_hosts', []))
                all_hosts.extend(result.get('windows_hosts', []))
                return {'hosts': all_hosts}
            return None
        except Exception as e:
            logger.warning(f"获取 Prometheus 主机数据失败: {e}")
            return None

    def _get_service_data_from_prometheus(self) -> Optional[Dict]:
        """从 Prometheus 获取微服务数据"""
        if not self.has_prometheus:
            return None
        try:
            from microservice_scanner import MicroServiceScanner
            scanner = MicroServiceScanner(self.prometheus)
            return scanner.scan_all()
        except Exception as e:
            logger.warning(f"获取 Prometheus 服务数据失败: {e}")
            return None

    def _get_middleware_data_from_prometheus(self) -> Optional[Dict]:
        """从 Prometheus 获取中间件数据"""
        if not self.has_prometheus:
            return None
        try:
            from middleware_scanner import MiddlewareScanner
            scanner = MiddlewareScanner(self.prometheus)
            return scanner.scan_all()
        except Exception as e:
            logger.warning(f"获取 Prometheus 中间件数据失败: {e}")
            return None

    # ============ InfluxDB 数据获取 ============

    def _get_host_faults_from_influxdb(self) -> List[Dict]:
        """从 InfluxDB 获取主机故障数据"""
        if not self.has_influxdb:
            return []
        try:
            from fault_locator import FaultLocator
            locator = FaultLocator(self.influxdb)
            return locator.get_host_faults(limit=50)
        except Exception as e:
            logger.warning(f"获取 InfluxDB 主机故障失败: {e}")
            return []

    def _get_middleware_faults_from_influxdb(self) -> List[Dict]:
        """从 InfluxDB 获取中间件故障数据"""
        if not self.has_influxdb:
            return []
        try:
            from fault_locator import FaultLocator
            locator = FaultLocator(self.influxdb)
            return locator.get_middleware_faults(limit=20)
        except Exception as e:
            logger.warning(f"获取 InfluxDB 中间件故障失败: {e}")
            return []

    def _get_database_data_from_influxdb(self) -> Optional[Dict]:
        """从 InfluxDB 获取数据库健康数据"""
        if not self.has_influxdb:
            return None
        try:
            from database_scanner import DatabaseScanner
            scanner = DatabaseScanner(self.prometheus, self.influxdb)
            return scanner.scan_all()
        except Exception as e:
            logger.warning(f"获取 InfluxDB 数据库数据失败: {e}")
            return None

    def _get_slow_interfaces_from_influxdb(self) -> List[Dict]:
        """从 InfluxDB 获取慢接口数据"""
        if not self.has_influxdb:
            return []
        try:
            from fault_locator import FaultLocator
            locator = FaultLocator(self.influxdb)
            return locator.get_slow_interfaces(limit=50)
        except Exception as e:
            logger.warning(f"获取 InfluxDB 慢接口失败: {e}")
            return []

    # ============ 格式化方法 ============

    def _format_host_resources(self, data: Dict) -> str:
        """格式化主机资源数据"""
        hosts = data.get('hosts', [])

        if not hosts:
            return "### 主机资源\n\n无数据\n"

        # 只显示异常主机
        abnormal_hosts = [h for h in hosts if h.get('status') in ['critical', 'warning']]

        if not abnormal_hosts:
            return "### 主机资源\n\n✅ 所有主机正常\n"

        content = "### 主机资源状态\n\n"
        content += "| 实例 | CPU | 内存 | 磁盘 | 状态 |\n"
        content += "|------|-----|------|------|------|\n"

        for h in abnormal_hosts[:10]:
            instance = h.get('instance', 'unknown')
            cpu = h.get('cpu_usage', 'N/A')
            mem = h.get('memory_usage', 'N/A')
            disk = h.get('disk_usage', 'N/A')
            status = '🔴' if h.get('status') == 'critical' else '🟠'
            content += f"| {instance} | {cpu} | {mem} | {disk} | {status} |\n"

        return content

    def _format_host_faults(self, faults: List[Dict]) -> str:
        """格式化主机故障数据"""
        if not faults:
            return ""

        def safe_float(val):
            if val is None: return 0.0
            try: return float(val)
            except: return 0.0

        # 只显示异常主机
        abnormal = [f for f in faults if safe_float(f.get('cpu_usage')) > 50 or safe_float(f.get('memory_usage')) > 50]

        if not abnormal:
            return "### 主机异常详情\n\n✅ 无异常\n"

        content = "### 主机异常详情\n\n"
        content += "| IP | 主机名 | CPU | 内存 | 磁盘 | 负载 |\n"
        content += "|----|--------|-----|------|------|------|\n"

        for f in abnormal[:10]:
            ip = f.get('ip', 'N/A')
            hostname = f.get('hostname', 'N/A')
            cpu = f"{safe_float(f.get('cpu_usage')):.1f}%"
            mem = f"{safe_float(f.get('memory_usage')):.1f}%"
            disk = f"{safe_float(f.get('disk_usage')):.1f}%"
            load = f.get('load_average', 'N/A')

            emoji = '🔴' if safe_float(f.get('cpu_usage')) > 80 or safe_float(f.get('memory_usage')) > 80 else '🟠'
            content += f"| {ip} | {hostname} | {cpu} | {mem} | {disk} | {load} {emoji} |\n"

        return content

    def _format_service_data(self, data: Optional[Dict]) -> str:
        """格式化微服务数据"""
        if not data:
            return "### 微服务状态\n\n无数据\n"

        instances = data.get('instances', [])
        summary = data.get('summary', {})

        content = "### 微服务概要\n\n"
        content += f"总计: {summary.get('total_instances', 0)} 个实例\n"
        content += f"🔴 严重: {summary.get('critical', 0)} | "
        content += f"🟠 警告: {summary.get('warning', 0)} | "
        content += f"🟢 正常: {summary.get('normal', 0)}\n"

        # 显示异常实例
        abnormal = [i for i in instances if i.get('status') in ['critical', 'warning']]
        if abnormal:
            content += "\n### 异常实例\n\n"
            content += "| 实例 | 堆内存 | CPU | GC | 线程 | 状态 |\n"
            content += "|------|--------|-----|----|----|------|\n"
            for inst in abnormal[:10]:
                name = inst.get('instance', 'unknown')
                heap = inst.get('heap_usage', 'N/A')
                cpu = inst.get('cpu_usage', 'N/A')
                gc = inst.get('gc_count', 'N/A')
                threads = inst.get('thread_count', 'N/A')
                status = '🔴' if inst.get('status') == 'critical' else '🟠'
                content += f"| {name} | {heap} | {cpu} | {gc} | {threads} | {status} |\n"

        return content

    def _format_middleware_data(self, data: Optional[Dict]) -> str:
        """格式化中间件数据"""
        if not data:
            return "### 中间件状态\n\n无数据\n"

        summary = data.get('summary', {})
        by_type = summary.get('by_type', {})

        content = "### 中间件概要\n\n"
        content += f"总计: {summary.get('total_instances', 0)} 个实例\n\n"

        for m_type, m_data in by_type.items():
            if m_data.get('total', 0) > 0:
                status = '🔴' if m_data.get('critical', 0) > 0 else '🟠' if m_data.get('warning', 0) > 0 else '🟢'
                content += f"{status} **{m_type.upper()}**: 总计 {m_data['total']}, 正常 {m_data.get('normal', 0)}, 警告 {m_data.get('warning', 0)}, 严重 {m_data.get('critical', 0)}\n"

        return content

    def _format_middleware_faults(self, faults: List[Dict]) -> str:
        """格式化中间件故障数据"""
        if not faults:
            return ""

        content = "### 中间件异常详情\n\n"
        content += "| 类型 | 实例 | 状态 | 错误信息 |\n"
        content += "|------|------|------|----------|\n"

        for f in faults[:10]:
            m_type = f.get('middleware_type', 'unknown')
            name = f.get('middleware_name', f.get('middleware_id', 'unknown'))
            status = f.get('status', 'unknown')
            error = f.get('error_message', 'N/A')

            emoji = '🔴' if status == 'error' else '🟠'
            content += f"| {m_type} | {name} | {status} {emoji} | {error} |\n"

        return content

    def _format_database_data(self, data: Optional[Dict]) -> str:
        """格式化数据库数据"""
        if not data:
            return "### 数据库状态\n\n无数据\n"

        summary = data.get('summary', {})
        by_type = summary.get('by_type', {})

        content = "### 数据库概要\n\n"
        content += f"总计: {summary.get('total_instances', 0)} 个实例\n\n"

        for db_type, db_data in by_type.items():
            if db_data.get('total', 0) > 0:
                status = '🔴' if db_data.get('critical', 0) > 0 else '🟠' if db_data.get('warning', 0) > 0 else '🟢'
                content += f"{status} **{db_type.upper()}**: 总计 {db_data['total']}, 正常 {db_data.get('normal', 0)}, 警告 {db_data.get('warning', 0)}, 严重 {db_data.get('critical', 0)}\n"

        return content

    def _format_slow_interfaces_detail(self, interfaces: List[Dict]) -> str:
        """格式化慢接口详情"""
        if not interfaces:
            return "无慢接口数据\n"

        def safe_int(val):
            if val is None: return 0
            try: return int(val)
            except: return 0

        # 分类
        critical = [i for i in interfaces if safe_int(i.get('response_time_avg')) > 500]
        warning = [i for i in interfaces if 100 < safe_int(i.get('response_time_avg')) <= 500]

        content = f"总计: {len(interfaces)} 个慢接口\n"
        content += f"🔴 严重 (>500ms): {len(critical)}\n"
        content += f"🟠 警告 (>100ms): {len(warning)}\n\n"

        if critical:
            content += "### 严重慢接口 (Top 10)\n\n"
            content += "| 方法 | URI | 平均响应 | 最大响应 |\n"
            content += "|----|-----|----------|----------|\n"

            sorted_critical = sorted(critical, key=lambda x: safe_int(x.get('response_time_avg', 0)), reverse=True)[:10]
            for i in sorted_critical:
                method = i.get('method', '?')
                uri = (i.get('uri') or 'unknown')[:60]
                avg = safe_int(i.get('response_time_avg'))
                max_t = safe_int(i.get('response_time_max'))
                content += f"| {method} | {uri} | {avg}ms | {max_t}ms |\n"

        return content

    # ============ 专项统计提取方法（支持优雅降级） ============

    def _get_host_summary_from_influxdb(self) -> Dict:
        """从 InfluxDB 获取主机统计摘要"""
        try:
            from fault_locator import FaultLocator
            locator = FaultLocator(self.influxdb)
            host_faults = locator.get_host_faults(limit=100)

            def safe_float(val):
                if val is None: return 0.0
                try: return float(val)
                except: return 0.0

            critical = [h for h in host_faults if safe_float(h.get('cpu_usage')) > 80 or safe_float(h.get('memory_usage')) > 80]
            warning = [h for h in host_faults if 50 < safe_float(h.get('cpu_usage')) <= 80 or 50 < safe_float(h.get('memory_usage')) <= 80]

            return {
                'total': len(host_faults),
                'critical': len(critical),
                'warning': len(warning),
                'normal': len(host_faults) - len(critical) - len(warning),
                'critical_details': critical[:5]
            }
        except Exception as e:
            logger.warning(f"从 InfluxDB 获取主机统计失败: {e}")
            return {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0, 'critical_details': []}

    def _get_host_summary_from_prometheus(self) -> Dict:
        """从 Prometheus 获取主机统计摘要（降级方案）"""
        try:
            from host_diagnostics import create_scanner, HostDiagnostics
            diag = HostDiagnostics(self.prometheus)
            scanner = create_scanner(self.prometheus, diag)
            result = scanner.scan_all_hosts()

            all_hosts = []
            all_hosts.extend(result.get('linux_hosts', []))
            all_hosts.extend(result.get('windows_hosts', []))

            critical = [h for h in all_hosts if h.get('status') == 'critical']
            warning = [h for h in all_hosts if h.get('status') == 'warning']

            return {
                'total': len(all_hosts),
                'critical': len(critical),
                'warning': len(warning),
                'normal': len(all_hosts) - len(critical) - len(warning),
                'critical_details': critical[:5]
            }
        except Exception as e:
            logger.warning(f"从 Prometheus 获取主机统计失败: {e}")
            return {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0, 'critical_details': []}

    def _get_service_summary_from_prometheus(self) -> Dict:
        """从 Prometheus 获取服务统计摘要"""
        try:
            from microservice_scanner import MicroServiceScanner
            scanner = MicroServiceScanner(self.prometheus)
            result = scanner.scan_all()
            summ = result.get('summary', {})
            return summ if summ else {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0}
        except Exception as e:
            logger.warning(f"从 Prometheus 获取服务统计失败: {e}")
            return {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0}

    def _get_middleware_summary_from_prometheus(self) -> Dict:
        """从 Prometheus 获取中间件统计摘要"""
        try:
            from middleware_scanner import MiddlewareScanner
            scanner = MiddlewareScanner(self.prometheus)
            result = scanner.scan_all()
            summ = result.get('summary', {})
            return summ if summ else {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0}
        except Exception as e:
            logger.warning(f"从 Prometheus 获取中间件统计失败: {e}")
            return {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0}

    def _get_database_summary_from_influxdb(self) -> Dict:
        """从 InfluxDB 获取数据库统计摘要"""
        try:
            from database_scanner import DatabaseScanner
            scanner = DatabaseScanner(self.prometheus, self.influxdb)
            result = scanner.scan_all()
            summ = result.get('summary', {})
            return summ if summ else {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0}
        except Exception as e:
            logger.warning(f"从 InfluxDB 获取数据库统计失败: {e}")
            return {'total': 0, 'critical': 0, 'warning': 0, 'normal': 0}

    def _get_slow_interfaces_summary_from_influxdb(self) -> Dict:
        """从 InfluxDB 获取慢接口统计摘要"""
        try:
            from fault_locator import FaultLocator
            locator = FaultLocator(self.influxdb)
            slow_interfaces = locator.get_slow_interfaces(limit=100)

            def safe_int(val):
                if val is None: return 0
                try: return int(val)
                except: return 0

            critical = [s for s in slow_interfaces if safe_int(s.get('response_time_avg')) > 500]
            warning = [s for s in slow_interfaces if 100 < safe_int(s.get('response_time_avg')) <= 500]

            return {
                'total': len(slow_interfaces),
                'critical': len(critical),
                'warning': len(warning),
                'critical_details': critical[:5]
            }
        except Exception as e:
            logger.warning(f"从 InfluxDB 获取慢接口统计失败: {e}")
            return {'total': 0, 'critical': 0, 'warning': 0, 'critical_details': []}


def create_merged_report_generator(prometheus_client, influxdb_client) -> MergedReportGenerator:
    """
    创建融合报告生成器

    Args:
        prometheus_client: Prometheus 客户端实例
        influxdb_client: InfluxDB 客户端实例

    Returns:
        MergedReportGenerator 实例
    """
    return MergedReportGenerator(prometheus_client, influxdb_client)
