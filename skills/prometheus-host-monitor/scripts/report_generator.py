"""
诊断报告生成器 - 体检报告风格
支持 JSON 和 Markdown 两种格式

Python >= 3.9
"""

import json
import logging
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class ReportGenerator:
    """诊断报告生成器"""

    SEVERITY_ICONS = {
        "critical": "🔴",
        "warning": "⚠️",
        "normal": "✅",
        "offline": "❌"
    }

    PRIORITY_ICONS = {
        "high": "[P0-立即]",
        "medium": "[P1-尽快]",
        "low": "[P2-后续]"
    }

    def generate(self, diagnostics_result: Dict[str, Any], format: str = "json") -> str:
        """
        生成诊断报告

        Args:
            diagnostics_result: 诊断结果
            format: "json" | "markdown"

        Returns:
            格式化的报告字符串
        """
        logger.info(f"生成报告: format={format}")

        # 判断是单台主机还是批量扫描
        if "linux_hosts" in diagnostics_result or "windows_hosts" in diagnostics_result:
            # 体检报告风格
            if format == "json":
                return self._generate_checkup_json(diagnostics_result)
            else:
                return self._generate_checkup_markdown(diagnostics_result)
        else:
            # 单台主机报告
            if format == "json":
                return self._generate_single_json(diagnostics_result)
            else:
                return self._generate_single_markdown(diagnostics_result)

    # ========================================================================
    # 体检报告风格
    # ========================================================================

    def _generate_checkup_json(self, result: Dict[str, Any]) -> str:
        """生成体检报告 JSON"""
        # 提取所有异常主机
        abnormal_hosts = []
        for host in result.get("linux_hosts", []):
            if host["status"] in ["critical", "warning", "offline"]:
                abnormal_hosts.append(host)
        for host in result.get("windows_hosts", []):
            if host["status"] in ["critical", "warning", "offline"]:
                abnormal_hosts.append(host)

        report = {
            "skill_id": "RCA-005",
            "skill_name": "prometheus-host-monitor",
            "report_type": "checkup",
            "timestamp": result["timestamp"],
            "summary": result["summary"],
            "abnormal_hosts": abnormal_hosts,
            "all_hosts": {
                "linux": result.get("linux_hosts", []),
                "windows": result.get("windows_hosts", [])
            }
        }
        return json.dumps(report, ensure_ascii=False, indent=2)

    def _generate_checkup_markdown(self, result: Dict[str, Any]) -> str:
        """生成体检报告 Markdown"""
        lines = [
            "# 主机监控体检报告",
            "",
            f"**诊断时间**: {result['timestamp']}",
            ""
        ]

        summary = result["summary"]

        # ====================================================================
        # 1. 概要统计
        # ====================================================================
        lines.extend([
            "---",
            "",
            "## 📊 概要统计",
            "",
            f"| 项目 | 数量 | 占比 |",
            f"|------|------|------|",
            f"| **总计主机** | {summary['total_hosts']} 台 | 100% |"
        ])

        if summary.get('offline', 0) > 0:
            offline_pct = summary['offline'] / summary['total_hosts'] * 100
            lines.append(f"| 🔴 **离线** | {summary['offline']} 台 | {offline_pct:.1f}% |")

        if summary.get('critical', 0) > 0:
            critical_pct = summary['critical'] / summary['total_hosts'] * 100
            lines.append(f"| 🔴 **严重问题** | {summary['critical']} 台 | {critical_pct:.1f}% |")

        if summary.get('warning', 0) > 0:
            warning_pct = summary['warning'] / summary['total_hosts'] * 100
            lines.append(f"| ⚠️ **警告问题** | {summary['warning']} 台 | {warning_pct:.1f}% |")

        if summary.get('normal', 0) > 0:
            normal_pct = summary['normal'] / summary['total_hosts'] * 100
            lines.append(f"| ✅ **正常** | {summary['normal']} 台 | {normal_pct:.1f}% |")

        # 按系统类型统计
        lines.extend([
            "",
            "**系统类型分布**:",
            f"- Linux: {summary.get('linux_count', 0)} 台",
            f"- Windows: {summary.get('windows_count', 0)} 台",
            ""
        ])

        # ====================================================================
        # 2. 异常主机详情
        # ====================================================================
        lines.extend([
            "---",
            "",
            "## 🔴 异常主机详情",
            ""
        ])

        # 提取异常主机
        abnormal_hosts = []
        for host in result.get("linux_hosts", []):
            if host["status"] in ["critical", "warning", "offline"]:
                host["category"] = "Linux"
                abnormal_hosts.append(host)
        for host in result.get("windows_hosts", []):
            if host["status"] in ["critical", "warning", "offline"]:
                host["category"] = "Windows"
                abnormal_hosts.append(host)

        if not abnormal_hosts:
            lines.extend([
                "✅ **无异常主机**",
                ""
            ])
        else:
            # 按严重程度分组
            offline_hosts = [h for h in abnormal_hosts if h["status"] == "offline"]
            critical_hosts = [h for h in abnormal_hosts if h["status"] == "critical"]
            warning_hosts = [h for h in abnormal_hosts if h["status"] == "warning"]

            if offline_hosts:
                lines.extend([
                    f"### ❌ 离线主机 ({len(offline_hosts)} 台)",
                    ""
                ])
                for host in offline_hosts[:20]:
                    lines.append(f"- {host['instance']} ({host.get('category', 'Unknown')})")
                if len(offline_hosts) > 20:
                    lines.append(f"- ... 还有 {len(offline_hosts) - 20} 台")
                lines.append("")

            if critical_hosts:
                lines.extend([
                    f"### 🔴 严重问题主机 ({len(critical_hosts)} 台)",
                    "",
                    "| 主机 | 系统 | 问题 |",
                    "|------|------|------|"
                ])
                for host in critical_hosts[:50]:
                    problems = self._format_problems(host.get("findings", []))
                    lines.append(f"| {host['instance']} | {host.get('category', '-')} | {problems} |")
                if len(critical_hosts) > 50:
                    lines.append(f"| ... 还有 {len(critical_hosts) - 50} 台 | - | - |")
                lines.append("")

            if warning_hosts:
                lines.extend([
                    f"### ⚠️ 警告问题主机 ({len(warning_hosts)} 台)",
                    "",
                    "| 主机 | 系统 | 问题 |",
                    "|------|------|------|"
                ])
                for host in warning_hosts[:50]:
                    problems = self._format_problems(host.get("findings", []))
                    lines.append(f"| {host['instance']} | {host.get('category', '-')} | {problems} |")
                if len(warning_hosts) > 50:
                    lines.append(f"| ... 还有 {len(warning_hosts) - 50} 台 | - | - |")
                lines.append("")

        # ====================================================================
        # 3. 修复建议汇总
        # ====================================================================
        lines.extend([
            "",
            "---",
            "",
            "## 🔧 修复建议汇总",
            ""
        ])

        # 收集所有建议
        all_recommendations = []
        for host in result.get("linux_hosts", []) + result.get("windows_hosts", []):
            for rec in host.get("recommendations", []):
                all_recommendations.append({
                    "host": host["instance"],
                    "priority": rec.get("priority", "low"),
                    "action": rec.get("action", ""),
                    "details": rec.get("details", "")
                })

        if all_recommendations:
            # 按优先级分组
            high_priority = [r for r in all_recommendations if r["priority"] == "high"]
            medium_priority = [r for r in all_recommendations if r["priority"] == "medium"]
            low_priority = [r for r in all_recommendations if r["priority"] == "low"]

            if high_priority:
                lines.extend([
                    "### P0 - 立即处理",
                    "",
                    "| 主机 | 建议 |",
                    "|------|------|"
                ])
                for rec in high_priority[:20]:
                    lines.append(f"| {rec['host']} | {rec['action']} - {rec['details']} |")
                lines.append("")

            if medium_priority:
                lines.extend([
                    "### P1 - 尽快处理",
                    "",
                    "| 主机 | 建议 |",
                    "|------|------|"
                ])
                for rec in medium_priority[:20]:
                    lines.append(f"| {rec['host']} | {rec['action']} - {rec['details']} |")
                lines.append("")

            if low_priority:
                lines.extend([
                    "### P2 - 建议优化",
                    "",
                    "| 主机 | 建议 |",
                    "|------|------|"
                ])
                for rec in low_priority[:20]:
                    lines.append(f"| {rec['host']} | {rec['action']} - {rec['details']} |")
                lines.append("")
        else:
            lines.extend(["✅ **无异常建议**", ""])

        # ====================================================================
        # 4. 全部主机列表（增强版：包含详细指标）
        # ====================================================================
        lines.extend([
            "",
            "---",
            "",
            "## 📋 全部主机列表",
            "",
            "**说明**: P99 = 99%的时间点低于此值，P90 = 90%的时间点低于此值，反映24小时内的波动趋势",
            ""
        ])

        # Linux 主机
        linux_hosts = result.get("linux_hosts", [])
        if linux_hosts:
            lines.extend([
            f"### Linux 主机 ({len(linux_hosts)} 台)",
            ""
            ])

            # 按状态分组
            linux_offline = [h for h in linux_hosts if h["status"] == "offline"]
            linux_critical = [h for h in linux_hosts if h["status"] == "critical"]
            linux_warning = [h for h in linux_hosts if h["status"] == "warning"]
            linux_normal = [h for h in linux_hosts if h["status"] == "normal"]

            lines.extend([
                f"状态分布: 🔴 {len(linux_critical)} 严重 | ⚠️ {len(linux_warning)} 警告 | ❌ {len(linux_offline)} 离线 | ✅ {len(linux_normal)} 正常",
                "",
                "| 主机 | IP | CPU核数 | CPU使用率(24h) | 单核CPU峰值 | CPU Steal(24h) | 内存(24h) | 磁盘(24h) | 负载(24h) | 状态 |",
                "|------|-----|--------|---------------|------------|---------------|-----------|-----------|-----------|------|"
            ])

            for host in linux_hosts:
                status_icon = self.SEVERITY_ICONS.get(host["status"], "❓")
                row_data = self._format_host_row_enhanced(host)
                lines.append(f"| {host['instance']} | {host.get('ip', '-')} | {row_data} | {status_icon} |")

        # Windows 主机
        windows_hosts = result.get("windows_hosts", [])
        if windows_hosts:
            lines.extend([
                "",
                f"### Windows 主机 ({len(windows_hosts)} 台)",
                ""
            ])

            # 按状态分组
            windows_offline = [h for h in windows_hosts if h["status"] == "offline"]
            windows_critical = [h for h in windows_hosts if h["status"] == "critical"]
            windows_warning = [h for h in windows_hosts if h["status"] == "warning"]
            windows_normal = [h for h in windows_hosts if h["status"] == "normal"]

            # 异常主机详情
            if windows_critical or windows_warning:
                if windows_critical:
                    lines.extend([
                        "",
                        "### 🔴 严重问题主机",
                        "",
                        "| 主机 | 问题 |",
                        "|------|------|"
                    ])
                    for host in windows_critical:
                        issues = []
                        for finding in host.get("findings", []):
                            severity = finding.get("severity", "")
                            if severity in ["critical", "warning"]:
                                issues.append(finding.get("message", ""))
                        lines.append(f"| {host['instance']} | {'; '.join(issues)} |")
                    lines.extend([""])

                if windows_warning:
                    lines.extend([
                        "### ⚠️ 警告问题主机",
                        "",
                        "| 主机 | 问题 |",
                        "|------|------|"
                    ])
                    for host in windows_warning:
                        issues = []
                        for finding in host.get("findings", []):
                            severity = finding.get("severity", "")
                            if severity == "warning":
                                issues.append(finding.get("message", ""))
                        lines.append(f"| {host['instance']} | {'; '.join(issues)} |")
                    lines.extend(["", ""])

            lines.extend([
                f"状态分布: 🔴 {len(windows_critical)} 严重 | ⚠️ {len(windows_warning)} 警告 | ❌ {len(windows_offline)} 离线 | ✅ {len(windows_normal)} 正常",
                "",
                "| 主机 | IP | CPU核数 | CPU使用率(24h) | 内存(24h) | 磁盘(24h) | 页文件 | 状态 |",
                "|------|-----|--------|---------------|-----------|-----------|--------|------|"
            ])

            for host in windows_hosts:
                status_icon = self.SEVERITY_ICONS.get(host["status"], "❓")
                row_data = self._format_windows_host_row(host)
                lines.append(f"| {host['instance']} | {host.get('ip', '-')} | {row_data} | {status_icon} |")

        # 报告结束
        lines.extend([
            "",
            "---",
            "",
            f"**报告生成者**: prometheus-host-monitor v1.0.0",
            ""
        ])

        return "\n".join(lines)

    def _format_status(self, status: str) -> str:
        """格式化状态，返回带图标的字符串"""
        icon = self.SEVERITY_ICONS.get(status, "❓")
        return f"{icon} {status.upper()}"

    def _format_problems(self, findings: List[Dict]) -> str:
        """格式化问题描述"""
        if not findings:
            return "-"
        problems = []
        for f in findings[:3]:
            msg = f.get("message", f.get("metric", ""))
            if msg:
                problems.append(msg)
        return "; ".join(problems) if problems else "-"

    def _format_host_details(self, host: Dict) -> str:
        """格式化主机详情（旧版，保留兼容）"""
        if host["status"] == "offline":
            return "离线"

        details = []
        findings = host.get("findings", [])

        for f in findings[:3]:
            if f.get("severity") in ["critical", "warning"]:
                msg = f.get("message", "")
                if msg:
                    # 简化消息
                    if "CPU Steal" in msg:
                        details.append(f"CPU Steal {f.get('value', 0)}%")
                    elif "内存" in msg:
                        details.append(f"内存 {f.get('value', 0)}%")
                    elif "磁盘" in msg:
                        mount = f.get("mountpoint", "")
                        details.append(f"磁盘{mount} {f.get('value', 0)}%")
                    elif "负载" in msg:
                        details.append(f"负载 {f.get('value', 0)}")
                    else:
                        details.append(msg[:30])

        return " | ".join(details) if details else "正常"

    def _format_host_row_enhanced(self, host: Dict) -> str:
        """格式化增强版主机行数据"""
        if host["status"] == "offline":
            return "- | - | - | - | - | - | - | - | -"

        hw = host.get("hardware", {})
        metrics_24h = host.get("metrics_24h", {})

        # CPU核数
        cpu_cores = hw.get('cpu_cores', '-')
        cpu_cores_str = f"{cpu_cores}核" if cpu_cores != '-' else "-"

        # CPU使用率(24h)
        cpu_metric = metrics_24h.get("cpu", {})
        cpu_usage = self._format_metric_with_percentile(
            cpu_metric, fmt=lambda v: f"{v:.0f}%" if v is not None else "-"
        )

        # 单核CPU峰值(24h)
        single_core_metric = metrics_24h.get("single_core_cpu", {})
        single_core_max = single_core_metric.get("max")
        single_core_cpu = single_core_metric.get("max_cpu", "")
        if single_core_max is not None:
            if single_core_max >= 90:
                single_core_str = f"🔴{single_core_max:.0f}%"
            elif single_core_max >= 80:
                single_core_str = f"🟠{single_core_max:.0f}%"
            else:
                single_core_str = f"{single_core_max:.0f}%"
            # 如果有具体的 CPU 核心，显示它
            if single_core_cpu and single_core_max >= 80:
                single_core_str += f"({single_core_cpu})"
        else:
            single_core_str = "-"

        # CPU Steal(24h)
        steal_metric = metrics_24h.get("cpu_steal", {})
        cpu_steal = self._format_metric_with_percentile(
            steal_metric, fmt=lambda v: f"{v:.1f}%" if v is not None else "-"
        )

        # 内存(24h) - 总量:XXG / 剩余:XXG / 使用率%🔯 / P99:XX%🔯 P90:XX%🔯 [Swap:XX%🔯]
        mem_metric = metrics_24h.get("memory", {})
        swap_metric = metrics_24h.get("swap", {})
        mem_info = self._format_memory_info(mem_metric, hw, swap_metric)

        # 磁盘(24h) - 显示每块磁盘的挂载点和使用率
        disks = metrics_24h.get("disks", [])
        disk_info = self._format_disk_info(disks)

        # 负载(24h)
        load_metric = metrics_24h.get("load", {})
        cpu_cores_val = hw.get("cpu_cores", 1)
        load_info = self._format_metric_with_percentile(
            load_metric,
            fmt=lambda v: f"{v:.1f}" if v is not None else "-",
            normalize=lambda v: v / cpu_cores_val if v is not None else None  # 转换为相对于核数
        )

        return f"{cpu_cores_str} | {cpu_usage} | {single_core_str} | {cpu_steal} | {mem_info} | {disk_info} | {load_info}"

    def _format_metric_with_percentile(
        self, metric: Dict, fmt, normalize=None
    ) -> str:
        """格式化带百分位数的指标：当前值 / Max:XX% / P99:XX% / P90:XX%

        无数据时返回空字符串
        """
        current = metric.get("current")
        max_val = metric.get("max")
        p99 = metric.get("p99")
        p90 = metric.get("p90")

        if current is None:
            return ""

        if normalize:
            current = normalize(current)
            max_val = normalize(max_val) if max_val is not None else None
            p99 = normalize(p99) if p99 is not None else None
            p90 = normalize(p90) if p90 is not None else None

        # 添加颜色标记
        current_str = fmt(current)
        max_str = fmt(max_val) if max_val is not None else "-"
        p99_str = fmt(p99) if p99 is not None else "-"
        p90_str = fmt(p90) if p90 is not None else "-"

        # 根据阈值添加颜色（这里简化处理，实际应根据指标类型判断）
        colors = self._get_metric_colors(current)

        result = f"{current_str}{colors['current']} / Max:{max_str} / P99:{p99_str} / P90:{p90_str}"
        return result

    def _get_metric_colors(self, value: float) -> Dict[str, str]:
        """根据值返回颜色标记"""
        colors = {"current": "", "p99": "", "p90": ""}

        # 简化的颜色规则，实际应根据不同指标类型使用不同阈值
        if value >= 90:
            colors["current"] = "🔴"
        elif value >= 80:
            colors["current"] = "🟠"

        return colors

    def _format_memory_info(self, mem_metric: Dict, hw: Dict, swap_metric: Dict = None) -> str:
        """格式化内存信息：总量:XXG / 剩余:XXG / 使用率%🔯 / P99:XX%🔯 P90:XX%🔯 [Swap:XX%🔯]

        无数据时返回空字符串
        """
        parts = []

        # 总量（如果有）
        total_gb = hw.get('memory_total_gb', None)
        if total_gb is not None:
            parts.append(f"总量:{total_gb}G")

        # 剩余和使用率（如果有数据）
        current = mem_metric.get("current")
        max_val = mem_metric.get("max")
        p99 = mem_metric.get("p99")
        p90 = mem_metric.get("p90")

        # 只要有 current 就显示当前使用率和剩余量
        if current is not None:
            used_gb = round(total_gb * (1 - current / 100), 1) if total_gb else None
            if used_gb is not None:
                parts.append(f"剩余:{used_gb:.1f}G")

            # 显示当前使用率（带颜色标记）
            color = "🔴" if current >= 90 else "🟠" if current >= 80 else ""
            parts.append(f"{current:.0f}%{color}")

            # P99/P90（如果有）
            percentiles = []
            if p99 is not None:
                percentiles.append(f"P99:{p99:.0f}%")
            if p90 is not None:
                percentiles.append(f"P90:{p90:.0f}%")
            if percentiles:
                parts.append(" / ".join(percentiles))

        # Swap（仅 Linux）
        if swap_metric is not None:
            swap_current = swap_metric.get("current")
            if swap_current is not None:
                color = "🔴" if swap_current >= 50 else "🟠" if swap_current >= 20 else ""
                parts.append(f"Swap:{swap_current:.0f}%{color}")

        return " / ".join(parts) if parts else ""

    def _format_disk_info(self, disks: List[Dict]) -> str:
        """格式化磁盘信息：显示每块磁盘的挂载点和使用率

        高使用率磁盘(>=80%): /oradata: 总量:500G / 剩余:80G / 84%🟠 / P99:87% P90:85%
        正常磁盘(<80%): /data:40% 或 /:16%
        """
        if not disks:
            return "-"

        disk_strs = []
        for disk in disks:
            mountpoint = disk.get("mountpoint", "?")
            current = disk.get("current")
            p99 = disk.get("p99")
            p90 = disk.get("p90")
            total_gb = disk.get("total_gb")
            used_gb = disk.get("used_gb")

            # 使用最高使用率（当前或P99）
            usage = max(current, p99) if p99 is not None else current

            if usage is not None:
                # 按使用率添加颜色
                color = "🔴" if usage >= 90 else "🟠" if usage >= 80 else ""

                # 高使用率磁盘显示详细信息
                if usage >= 80:
                    parts = [f"{mountpoint}:"]
                    # 总量
                    if total_gb is not None:
                        parts.append(f"总量:{total_gb:.0f}G")
                    # 剩余
                    if total_gb is not None and used_gb is not None:
                        remaining_gb = total_gb - used_gb
                        parts.append(f"剩余:{remaining_gb:.0f}G")
                    # 使用率
                    parts.append(f"{usage:.0f}%{color}")
                    # P99/P90
                    if p99 is not None or p90 is not None:
                        p99_str = f"P99:{p99:.0f}%" if p99 is not None else ""
                        p90_str = f"P90:{p90:.0f}%" if p90 is not None else ""
                        percentile_str = " ".join(filter(None, [p99_str, p90_str]))
                        if percentile_str:
                            parts.append(percentile_str)
                    disk_strs.append(" / ".join(parts))
                else:
                    # 正常磁盘显示简洁格式
                    disk_strs.append(f"{mountpoint}:{usage:.0f}%")

        return " / ".join(disk_strs) if disk_strs else "-"

    def _format_windows_disk_info(self, disks: List[Dict]) -> str:
        """格式化 Windows 磁盘信息：显示每个盘符的使用率

        格式: C:85%🔴 / D:75%🟠 / E:40%

        注意: 过滤系统保留卷（HarddiskVolume*），只显示有意义的盘符
        """
        if not disks:
            return ""

        disk_strs = []
        for disk in disks:
            volume = disk.get("volume", "?")

            # 跳过系统保留卷（HarddiskVolume1, HarddiskVolume2 等）
            if volume.startswith("HarddiskVolume"):
                continue

            current = disk.get("current")
            p99 = disk.get("p99")

            # 使用最高使用率（当前或P99）
            usage = max(current, p99) if p99 is not None else current

            if usage is not None:
                # 按使用率添加颜色
                color = "🔴" if usage >= 90 else "🟠" if usage >= 80 else ""
                disk_strs.append(f"{volume}:{usage:.0f}%{color}")

        return " / ".join(disk_strs) if disk_strs else ""

    def _format_pagefile_info(self, pagefile_metric: Dict, hw: Dict) -> str:
        """格式化 Windows 页文件信息：使用:XXG / 总量:XXG / 使用率%

        无数据时返回空字符串
        """
        if not pagefile_metric:
            return ""

        total_gb = hw.get('pagefile_total_gb', None)
        current = pagefile_metric.get("current")

        if current is None:
            return ""

        parts = []

        # 已用
        if total_gb is not None and current is not None:
            used_gb = round(total_gb * current / 100, 1)
            parts.append(f"使用:{used_gb}G")

        # 总量
        if total_gb is not None:
            parts.append(f"{total_gb}G")

        # 使用率
        color = "🔴" if current >= 90 else "🟠" if current >= 80 else ""
        parts.append(f"{current:.0f}%{color}")

        return " / ".join(parts) if parts else ""

    def _format_windows_host_row(self, host: Dict) -> str:
        """格式化 Windows 主机行数据

        无数据的字段显示为空字符串
        """
        if host["status"] == "offline":
            return " |  |  |  |  "  # 5个空字段

        hw = host.get("hardware", {})
        metrics_24h = host.get("metrics_24h", {})

        # CPU核数 - 无数据时显示空
        cpu_cores = hw.get('cpu_cores', None)
        cpu_cores_str = f"{cpu_cores}核" if cpu_cores is not None else ""

        # CPU使用率(24h) - 无数据时显示空（Windows 可能没有此指标）
        cpu_metric = metrics_24h.get("cpu", {})
        cpu_usage = self._format_metric_with_percentile(
            cpu_metric, fmt=lambda v: f"{v:.0f}%" if v is not None else ""
        )

        # 内存(24h)
        mem_metric = metrics_24h.get("memory", {})
        mem_info = self._format_memory_info(mem_metric, hw, swap_metric=None)

        # 磁盘(24h) - 显示每个盘符
        disks = metrics_24h.get("disks", [])
        disk_info = self._format_windows_disk_info(disks)

        # 页文件
        pagefile_metric = metrics_24h.get("pagefile", {})
        pagefile_info = self._format_pagefile_info(pagefile_metric, hw)

        return f"{cpu_cores_str} | {cpu_usage} | {mem_info} | {disk_info} | {pagefile_info}"

    # ========================================================================
    # 单台主机报告
    # ========================================================================

    def _generate_single_json(self, result: Dict[str, Any]) -> str:
        """生成单台主机 JSON 报告"""
        report = {
            "skill_id": "RCA-005",
            "skill_name": "prometheus-host-monitor",
            "timestamp": result["timestamp"],
            "host": result["host"],
            "status": result["status"],
            "findings": result["findings"],
            "recommendations": result["recommendations"],
            "summary": {
                "total_issues": len(result["findings"]),
                "critical_issues": len([f for f in result["findings"] if f["severity"] == "critical"]),
                "warning_issues": len([f for f in result["findings"] if f["severity"] == "warning"]),
                "total_recommendations": len(result["recommendations"])
            }
        }
        return json.dumps(report, ensure_ascii=False, indent=2)

    def _generate_single_markdown(self, result: Dict[str, Any]) -> str:
        """生成单台主机 Markdown 报告"""
        lines = [
            "# 主机诊断报告",
            "",
            f"**主机**: {result['host']}",
            f"**时间**: {result['timestamp']}",
            f"**状态**: {self.SEVERITY_ICONS[result['status']]} {result['status'].upper()}",
            ""
        ]

        # 添加摘要
        critical_count = len([f for f in result["findings"] if f["severity"] == "critical"])
        warning_count = len([f for f in result["findings"] if f["severity"] == "warning"])

        lines.extend([
            "## 摘要",
            "",
            f"- 🔴 严重问题: {critical_count}",
            f"- ⚠️ 警告问题: {warning_count}",
            f"- 📋 建议数量: {len(result['recommendations'])}",
            ""
        ])

        if result["findings"]:
            lines.extend([
                "## 发现的问题",
                ""
            ])

            for finding in result["findings"]:
                icon = self.SEVERITY_ICONS.get(finding["severity"], "")
                category = finding["category"].upper()
                metric = finding["metric"].replace("_", " ").title()

                lines.extend([
                    f"### {icon} {category} - {metric} ({finding['value']})",
                    f"- **阈值**: {finding.get('threshold', 'N/A')}",
                    f"- **说明**: {finding['message']}",
                    ""
                ])

        if result["recommendations"]:
            lines.extend([
                "## 修复建议",
                ""
            ])

            for rec in result["recommendations"]:
                priority_icon = self.PRIORITY_ICONS.get(rec["priority"], "")
                lines.extend([
                    f"### {priority_icon} {rec['action']}",
                    rec["details"],
                    ""
                ])

        return "\n".join(lines)

    # ========================================================================
    # 微服务报告
    # ========================================================================

    def generate_microservice_report(self, result: Dict[str, Any], format: str = "markdown") -> str:
        """
        生成微服务体检报告

        Args:
            result: 微服务扫描结果
            format: "json" | "markdown"

        Returns:
            格式化的报告字符串
        """
        if format == "json":
            return self._generate_microservice_json(result)
        else:
            return self._generate_microservice_markdown(result)

    def _generate_microservice_json(self, result: Dict[str, Any]) -> str:
        """生成微服务 JSON 报告"""
        return json.dumps(result, ensure_ascii=False, indent=2)

    def _generate_microservice_markdown(self, result: Dict[str, Any]) -> str:
        """生成微服务 Markdown 报告"""
        summary = result["summary"]
        lines = [
            "# 微服务监控体检报告",
            "",
            f"**诊断时间**: {result['timestamp']}",
            ""
        ]

        # 概要统计
        lines.extend([
            "---",
            "",
            "## 📊 概要统计",
            "",
            f"| 项目 | 数量 | 占比 |",
            f"|------|------|------|",
            f"| **总计实例** | {summary['total_instances']} 个 | 100% |"
        ])

        if summary.get('offline', 0) > 0:
            offline_pct = summary['offline'] / summary['total_instances'] * 100
            lines.append(f"| ❌ **离线** | {summary['offline']} 个 | {offline_pct:.1f}% |")

        if summary.get('critical', 0) > 0:
            critical_pct = summary['critical'] / summary['total_instances'] * 100
            lines.append(f"| 🔴 **严重问题** | {summary['critical']} 个 | {critical_pct:.1f}% |")

        if summary.get('warning', 0) > 0:
            warning_pct = summary['warning'] / summary['total_instances'] * 100
            lines.append(f"| ⚠️ **警告问题** | {summary['warning']} 个 | {warning_pct:.1f}% |")

        if summary.get('normal', 0) > 0:
            normal_pct = summary['normal'] / summary['total_instances'] * 100
            lines.append(f"| ✅ **正常** | {summary['normal']} 个 | {normal_pct:.1f}% |")

        # 按服务类型统计
        lines.extend([
            "",
            "**服务类型分布**:",
            ""
        ])

        for job, stats in summary.get("by_job", {}).items():
            lines.append(f"- {job}: {stats['total']} 个实例")

        # 异常实例详情
        lines.extend([
            "",
            "---",
            "",
            "## 🔴 异常实例详情",
            ""
        ])

        abnormal_instances = []
        for job, job_data in result.get("services", {}).items():
            for inst in job_data.get("instances", []):
                if inst["status"] in ["critical", "warning", "offline"]:
                    inst["job_name"] = job
                    abnormal_instances.append(inst)

        if not abnormal_instances:
            lines.extend(["✅ **无异常实例**", ""])
        else:
            # 按严重程度分组
            offline = [i for i in abnormal_instances if i["status"] == "offline"]
            critical = [i for i in abnormal_instances if i["status"] == "critical"]
            warning = [i for i in abnormal_instances if i["status"] == "warning"]

            if offline:
                lines.extend([
                    f"### ❌ 离线实例 ({len(offline)} 个)",
                    ""
                ])
                for inst in offline[:20]:
                    lines.append(f"- {inst['instance']} ({inst['job_name']})")
                if len(offline) > 20:
                    lines.append(f"- ... 还有 {len(offline) - 20} 个")
                lines.append("")

            if critical:
                lines.extend([
                    f"### 🔴 严重问题实例 ({len(critical)} 个)",
                    "",
                    "| 实例 | 服务 | 问题 |",
                    "|------|------|------|"
                ])
                for inst in critical[:50]:
                    problems = self._format_problems(inst.get("findings", []))
                    lines.append(f"| {inst['instance']} | {inst['job_name']} | {problems} |")
                if len(critical) > 50:
                    lines.append(f"| ... 还有 {len(critical) - 50} 个 | - | - |")
                lines.append("")

            if warning:
                lines.extend([
                    f"### ⚠️ 警告问题实例 ({len(warning)} 个)",
                    "",
                    "| 实例 | 服务 | 问题 |",
                    "|------|------|------|"
                ])
                for inst in warning[:50]:
                    problems = self._format_problems(inst.get("findings", []))
                    lines.append(f"| {inst['instance']} | {inst['job_name']} | {problems} |")
                if len(warning) > 50:
                    lines.append(f"| ... 还有 {len(warning) - 50} 个 | - | - |")
                lines.append("")

        # 全部实例列表（增强版：包含详细JVM指标）
        lines.extend([
            "",
            "---",
            "",
            "## 📋 全部实例列表",
            "",
            "**说明**: P99 = 99%的时间点低于此值，P90 = 90%的时间点低于此值，反映24小时内的波动趋势",
            ""
        ])

        for job, job_data in result.get("services", {}).items():
            instances = job_data.get("instances", [])
            if instances:
                # 获取第一个实例的JVM配置（假设同一服务的实例配置相同）
                first_inst = instances[0]
                jvm_config = first_inst.get("jvm_config", {})

                # 格式化JVM配置标题
                config_title = ""
                if jvm_config:
                    xmx = jvm_config.get("xmx_gb", "-")
                    max_meta = jvm_config.get("max_metaspace_mb", "-")
                    direct = jvm_config.get("max_direct_memory_mb", "-")
                    config_title = f"**JVM配置**: Xmx:{xmx}G / MaxMetaspace:{max_meta}M / Direct:{direct}M"

                lines.extend([
                    f"### {job} ({len(instances)} 个实例)",
                    ""
                ])
                if config_title:
                    lines.extend([config_title, ""])

                # 状态分布
                offline = len([i for i in instances if i["status"] == "offline"])
                critical = len([i for i in instances if i["status"] == "critical"])
                warning = len([i for i in instances if i["status"] == "warning"])
                normal = len([i for i in instances if i["status"] == "normal"])

                lines.extend([
                    f"状态分布: 🔴 {critical} 严重 | ⚠️ {warning} 警告 | ❌ {offline} 离线 | ✅ {normal} 正常",
                    "",
                    "| 实例地址 | 端口 | JVM配置 | 堆内存(24h) | YGC | FGC | 线程数(24h) | 堆外内存 | 状态 |",
                    "|---------|------|---------|-----------|-----|-----|-------------|----------|------|"
                ])

                for inst in instances:
                    status_icon = self.SEVERITY_ICONS.get(inst["status"], "❓")
                    port = inst.get("port", "-")
                    row_data = self._format_service_row_enhanced(inst)
                    lines.append(f"| {inst['instance']} | {port} | {row_data} | {status_icon} |")
                lines.append("")

        # ====================================================================
        # 修复建议汇总
        # ====================================================================
        lines.extend([
            "",
            "---",
            "",
            "## 🔧 修复建议汇总",
            ""
        ])

        # 收集所有建议
        all_recommendations = []
        for job, job_data in result.get("services", {}).items():
            for inst in job_data.get("instances", []):
                for rec in inst.get("recommendations", []):
                    all_recommendations.append({
                        "instance": inst["instance"],
                        "job": job,
                        "priority": rec.get("priority", "low"),
                        "action": rec.get("action", ""),
                        "details": rec.get("details", "")
                    })

        if all_recommendations:
            # 按优先级分组
            high_priority = [r for r in all_recommendations if r["priority"] == "high"]
            medium_priority = [r for r in all_recommendations if r["priority"] == "medium"]
            low_priority = [r for r in all_recommendations if r["priority"] == "low"]

            if high_priority:
                lines.extend([
                    "### P0 - 立即处理",
                    "",
                    "| 实例 | 服务 | 建议 |",
                    "|------|------|------|"
                ])
                for rec in high_priority[:20]:
                    lines.append(f"| {rec['instance']} | {rec['job']} | {rec['action']} - {rec['details']} |")
                lines.append("")

            if medium_priority:
                lines.extend([
                    "### P1 - 尽快处理",
                    "",
                    "| 实例 | 服务 | 建议 |",
                    "|------|------|------|"
                ])
                for rec in medium_priority[:20]:
                    lines.append(f"| {rec['instance']} | {rec['job']} | {rec['action']} - {rec['details']} |")
                lines.append("")

            if low_priority:
                lines.extend([
                    "### P2 - 建议优化",
                    "",
                    "| 实例 | 服务 | 建议 |",
                    "|------|------|------|"
                ])
                for rec in low_priority[:20]:
                    lines.append(f"| {rec['instance']} | {rec['job']} | {rec['action']} - {rec['details']} |")
                lines.append("")
        else:
            lines.extend(["✅ **无异常建议**", ""])

        lines.extend([
            "---",
            "",
            f"**报告生成者**: prometheus-host-monitor v1.0.0",
            ""
        ])

        return "\n".join(lines)

    def _format_service_details(self, service: Dict) -> str:
        """格式化服务详情（旧版，保留兼容）"""
        if service["status"] == "offline":
            return "离线"

        details = []
        findings = service.get("findings", [])

        for f in findings[:3]:
            if f.get("severity") in ["critical", "warning"]:
                msg = f.get("message", "")
                if msg:
                    if "堆内存" in msg:
                        details.append(f"堆内存 {f.get('value', 0)}%")
                    elif "GC" in msg:
                        details.append(f"GC {msg[:20]}")
                    elif "线程" in msg:
                        details.append(f"线程 {f.get('value', 0)}")
                    elif "Metaspace" in msg:
                        details.append(f"Metaspace {f.get('value', 0)}%")
                    else:
                        details.append(msg[:25])

        return " | ".join(details) if details else "正常"

    def _format_service_row_enhanced(self, service: Dict) -> str:
        """格式化增强版微服务行数据"""
        if service["status"] == "offline":
            return "- | - | - | - | - | - |"

        metrics_24h = service.get("metrics_24h", {})
        findings = service.get("findings", [])
        jvm_config = service.get("jvm_config", {})

        # JVM配置: Xmx:4G / MaxMeta:512M / Direct:512M
        jvm_config_str = self._format_jvm_config(jvm_config)

        # 堆内存(24h): 剩余:320M / 92%🔴 / P99:95%🔴 P90:88%🟠
        heap_metric = metrics_24h.get("heap_memory", {})
        heap_info = self._format_heap_info(heap_metric, jvm_config)

        # YGC: 间隔:5s / 耗时P99:120ms / (10分):75次
        ygc_info = self._extract_ygc_info(findings)

        # FGC: (30分):35次🔴 / (24h):120次🔴 / 耗时P99:2.1s
        fgc_info = self._extract_fgc_info(findings)

        # 线程数(24h): 1990🔴 / P99:2100🔴 / P90:2050🔴 / 阻塞P99:5🟡
        thread_metric = metrics_24h.get("threads", {})
        blocked_metric = metrics_24h.get("threads_blocked", {})
        thread_info = self._format_thread_info(thread_metric, blocked_metric)

        # 堆外内存: 使用:256M / 占比:50%
        offheap_info = self._extract_offheap_info(findings, jvm_config)

        return f"{jvm_config_str} | {heap_info} | {ygc_info} | {fgc_info} | {thread_info} | {offheap_info}"

    def _extract_ygc_info(self, findings: List[Dict]) -> str:
        """从findings中提取YGC信息"""
        ygc_parts = []

        for f in findings:
            if f.get("metric") == "ygc_interval":
                interval = f.get("value", 0)
                ygc_parts.append(f"间隔:{interval}s")
            elif f.get("metric") == "ygc_duration_p99":
                p99 = f.get("value", 0)
                color = "🔴" if p99 > 500 else "🟡" if p99 > 200 else ""
                ygc_parts.append(f"耗时P99:{p99:.0f}ms{color}")
            elif f.get("metric") == "ygc_count_10m":
                count = f.get("value", 0)
                ygc_parts.append(f"(10分):{count}次")

        return " / ".join(ygc_parts) if ygc_parts else "-"

    def _extract_fgc_info(self, findings: List[Dict]) -> str:
        """从findings中提取FGC信息"""
        fgc_parts = []

        for f in findings:
            if f.get("metric") == "fgc_count_30m":
                count = f.get("value", 0)
                color = "🔴" if count > 50 else "🟡" if count > 15 else ""
                fgc_parts.append(f"(30分):{count}次{color}")
            elif f.get("metric") == "fgc_count_24h":
                count = f.get("value", 0)
                color = "🔴" if count > 50 else ""
                fgc_parts.append(f"(24h):{count}次{color}")
            elif f.get("metric") == "fgc_duration_p99":
                p99 = f.get("value", 0)
                color = "🔴" if p99 > 5 else "🟡" if p99 > 3 else ""
                fgc_parts.append(f"耗时P99:{p99:.1f}s{color}")

        return " / ".join(fgc_parts) if fgc_parts else "-"

    def _format_thread_info(self, thread_metric: Dict, blocked_metric: Dict) -> str:
        """格式化线程信息"""
        current = thread_metric.get("current")
        p99 = thread_metric.get("p99")
        p90 = thread_metric.get("p90")
        blocked_p99 = blocked_metric.get("p99")

        parts = []

        if current is not None:
            color = "🔴" if current >= 4000 else "🟡" if current >= 3000 else ""
            parts.append(f"{int(current)}{color}")

        if p99 is not None:
            color = "🔴" if p99 >= 4000 else "🟡" if p99 >= 3000 else ""
            parts.append(f"P99:{int(p99)}{color}")

        if p90 is not None:
            parts.append(f"P90:{int(p90)}")

        # 阻塞线程
        if blocked_p99 is not None:
            color = "🔴" if blocked_p99 > 20 else "🟡" if blocked_p99 >= 10 else ""
            parts.append(f"阻塞P99:{int(blocked_p99)}{color}")

        return " / ".join(parts) if parts else "-"

    def _format_jvm_config(self, jvm_config: Dict) -> str:
        """格式化JVM配置：Xmx:4G / MaxMeta:512M / Direct:512M"""
        parts = []

        xmx = jvm_config.get("xmx_gb", None)
        if xmx is not None:
            parts.append(f"Xmx:{xmx}G")

        max_meta = jvm_config.get("max_metaspace_mb", None)
        if max_meta is not None:
            parts.append(f"MaxMeta:{max_meta}M")

        direct = jvm_config.get("max_direct_memory_mb", None)
        if direct is not None:
            parts.append(f"Direct:{direct}M")

        return " / ".join(parts) if parts else "-"

    def _format_heap_info(self, heap_metric: Dict, jvm_config: Dict) -> str:
        """格式化堆内存信息：剩余:320M / 92%🔴 / P99:95%🔴 P90:88%🟠"""
        parts = []

        xmx_gb = jvm_config.get("xmx_gb", 0)
        current_usage = heap_metric.get("current", 0)

        # 剩余堆内存（MB）
        if xmx_gb > 0 and current_usage is not None:
            remaining_mb = round(xmx_gb * (1 - current_usage / 100) * 1024, 0)
            parts.append(f"剩余:{int(remaining_mb)}M")

        # 使用率 + P99/P90
        usage_info = self._format_metric_with_percentile(
            heap_metric, fmt=lambda v: f"{v:.0f}%" if v is not None else "-"
        )
        parts.append(usage_info)

        return " / ".join(parts) if parts else "-"

    def _extract_offheap_info(self, findings: List[Dict], jvm_config: Dict) -> str:
        """提取堆外内存信息：使用:256M / 占比:50%"""
        parts = []

        # 获取堆外内存使用量
        used_mb = None
        for f in findings:
            if f.get("metric") == "offheap_memory_used":
                used_mb = f.get("value", 0)
                break

        if used_mb is not None:
            parts.append(f"使用:{used_mb}M")

            # 计算占比（相对于 MaxDirectMemory）
            max_direct_mb = jvm_config.get("max_direct_memory_mb", 0)
            if max_direct_mb > 0:
                ratio = round(used_mb / max_direct_mb * 100, 0)
                parts.append(f"占比:{int(ratio)}%")

        return " / ".join(parts) if parts else "-"

    # ========================================================================
    # 中间件报告
    # ========================================================================

    def generate_middleware_report(self, result: Dict[str, Any], format: str = "markdown") -> str:
        """
        生成中间件体检报告

        Args:
            result: 中间件扫描结果
            format: "json" | "markdown"

        Returns:
            格式化的报告字符串
        """
        if format == "json":
            return self._generate_middleware_json(result)
        else:
            return self._generate_middleware_markdown(result)

    def _generate_middleware_json(self, result: Dict[str, Any]) -> str:
        """生成中间件 JSON 报告"""
        return json.dumps(result, ensure_ascii=False, indent=2)

    def _generate_middleware_markdown(self, result: Dict[str, Any]) -> str:
        """生成中间件 Markdown 报告"""
        summary = result["summary"]
        lines = [
            "# 中间件监控体检报告",
            "",
            f"**诊断时间**: {result['timestamp']}",
            ""
        ]

        # 概要统计
        lines.extend([
            "---",
            "",
            "## 📊 概要统计",
            "",
            f"| 项目 | 数量 | 占比 |",
            f"|------|------|------|",
            f"| **总计实例** | {summary['total_instances']} 个 | 100% |"
        ])

        if summary.get('offline', 0) > 0:
            offline_pct = summary['offline'] / summary['total_instances'] * 100
            lines.append(f"| ❌ **离线** | {summary['offline']} 个 | {offline_pct:.1f}% |")

        if summary.get('critical', 0) > 0:
            critical_pct = summary['critical'] / summary['total_instances'] * 100
            lines.append(f"| 🔴 **严重问题** | {summary['critical']} 个 | {critical_pct:.1f}% |")

        if summary.get('warning', 0) > 0:
            warning_pct = summary['warning'] / summary['total_instances'] * 100
            lines.append(f"| ⚠️ **警告问题** | {summary['warning']} 个 | {warning_pct:.1f}% |")

        if summary.get('normal', 0) > 0:
            normal_pct = summary['normal'] / summary['total_instances'] * 100
            lines.append(f"| ✅ **正常** | {summary['normal']} 个 | {normal_pct:.1f}% |")

        # 按中间件类型统计
        lines.extend([
            "",
            "**中间件类型分布**:",
            ""
        ])

        for mw_type, stats in summary.get("by_type", {}).items():
            name = stats.get("name", mw_type)
            lines.append(f"- {name}: {stats['total']} 个实例")

        # 异常实例详情
        lines.extend([
            "",
            "---",
            "",
            "## 🔴 异常实例详情",
            ""
        ])

        abnormal_instances = []
        for mw_type, mw_data in result.get("middleware", {}).items():
            for inst in mw_data.get("instances", []):
                if inst["status"] in ["critical", "warning", "offline"]:
                    inst["middleware_name"] = mw_data.get("name", mw_type)
                    abnormal_instances.append(inst)

        if not abnormal_instances:
            lines.extend(["✅ **无异常实例**", ""])
        else:
            # 按严重程度分组
            offline = [i for i in abnormal_instances if i["status"] == "offline"]
            critical = [i for i in abnormal_instances if i["status"] == "critical"]
            warning = [i for i in abnormal_instances if i["status"] == "warning"]

            if offline:
                lines.extend([
                    f"### ❌ 离线实例 ({len(offline)} 个)",
                    ""
                ])
                for inst in offline[:20]:
                    lines.append(f"- {inst['instance']} ({inst['middleware_name']})")
                if len(offline) > 20:
                    lines.append(f"- ... 还有 {len(offline) - 20} 个")
                lines.append("")

            if critical:
                lines.extend([
                    f"### 🔴 严重问题实例 ({len(critical)} 个)",
                    "",
                    "| 实例 | 中间件 | 问题 |",
                    "|------|--------|------|"
                ])
                for inst in critical[:50]:
                    problems = self._format_problems(inst.get("findings", []))
                    lines.append(f"| {inst['instance']} | {inst['middleware_name']} | {problems} |")
                if len(critical) > 50:
                    lines.append(f"| ... 还有 {len(critical) - 50} 个 | - | - |")
                lines.append("")

            if warning:
                lines.extend([
                    f"### ⚠️ 警告问题实例 ({len(warning)} 个)",
                    "",
                    "| 实例 | 中间件 | 问题 |",
                    "|------|--------|------|"
                ])
                for inst in warning[:50]:
                    problems = self._format_problems(inst.get("findings", []))
                    lines.append(f"| {inst['instance']} | {inst['middleware_name']} | {problems} |")
                if len(warning) > 50:
                    lines.append(f"| ... 还有 {len(warning) - 50} 个 | - | - |")
                lines.append("")

        # 全部实例列表（增强版：按中间件类型显示不同详细列）
        lines.extend([
            "",
            "---",
            "",
            "## 📋 全部实例列表",
            ""
        ])

        for mw_type, mw_data in result.get("middleware", {}).items():
            instances = mw_data.get("instances", [])
            if instances:
                name = mw_data.get("name", mw_type)
                lines.extend([
                    f"### {name} ({len(instances)} 个实例)",
                    ""
                ])

                # 状态分布
                offline = len([i for i in instances if i["status"] == "offline"])
                critical = len([i for i in instances if i["status"] == "critical"])
                warning = len([i for i in instances if i["status"] == "warning"])
                normal = len([i for i in instances if i["status"] == "normal"])

                lines.extend([
                    f"状态分布: 🔴 {critical} 严重 | ⚠️ {warning} 警告 | ❌ {offline} 离线 | ✅ {normal} 正常",
                    ""
                ])

                # 根据中间件类型使用不同的表头和格式
                if mw_type == "redis":
                    lines.extend([
                        "| 实例地址 | 内存(24h) | 连接数(24h) | Keys数量 | 持久化 | 状态 |",
                        "|---------|-----------|-------------|----------|--------|------|"
                    ])
                    for inst in instances:
                        status_icon = self.SEVERITY_ICONS.get(inst["status"], "❓")
                        row_data = self._format_redis_row(inst)
                        lines.append(f"| {inst['instance']} | {row_data} | {status_icon} |")
                elif mw_type == "elasticsearch":
                    lines.extend([
                        "| 实例地址 | 集群状态 | JVM堆内存(24h) | 磁盘 | 分片 | 状态 |",
                        "|---------|---------|---------------|------|------|------|"
                    ])
                    for inst in instances:
                        status_icon = self.SEVERITY_ICONS.get(inst["status"], "❓")
                        row_data = self._format_elasticsearch_row(inst)
                        lines.append(f"| {inst['instance']} | {row_data} | {status_icon} |")
                elif mw_type == "mysql":
                    lines.extend([
                        "| 实例地址 | 连接数(24h) | QPS(24h) | 慢查询(1h) | 缓冲池 | 状态 |",
                        "|---------|-------------|----------|------------|--------|------|"
                    ])
                    for inst in instances:
                        status_icon = self.SEVERITY_ICONS.get(inst["status"], "❓")
                        row_data = self._format_mysql_row(inst)
                        lines.append(f"| {inst['instance']} | {row_data} | {status_icon} |")
                else:
                    # 其他中间件使用通用格式
                    lines.extend([
                        "| 实例 | 状态 | 详情 |",
                        "|------|------|------|"
                    ])
                    for inst in instances:
                        status_icon = self.SEVERITY_ICONS.get(inst["status"], "❓")
                        details = self._format_middleware_details(inst)
                        lines.append(f"| {inst['instance']} | {status_icon} {inst['status']} | {details} |")

                lines.append("")

        lines.extend([
            "---",
            "",
            f"**报告生成者**: prometheus-host-monitor v1.0.0",
            ""
        ])

        return "\n".join(lines)

    def _format_middleware_details(self, middleware: Dict) -> str:
        """格式化中间件详情（旧版，保留兼容）"""
        if middleware["status"] == "offline":
            return "离线"

        details = []
        findings = middleware.get("findings", [])

        for f in findings[:3]:
            if f.get("severity") in ["critical", "warning"]:
                msg = f.get("message", "")
                if msg:
                    if "内存" in msg:
                        details.append(f"内存 {f.get('value', 0)}%")
                    elif "分片" in msg:
                        details.append(f"分片 {f.get('value', 0)}")
                    elif "连接" in msg:
                        details.append(f"连接 {f.get('value', 0)}")
                    elif "max_memory" in msg:
                        details.append("未配置max_memory")
                    else:
                        details.append(msg[:25])

        return " | ".join(details) if details else "正常"

    def _format_redis_row(self, redis: Dict) -> str:
        """格式化Redis实例行数据"""
        if redis["status"] == "offline":
            return "- | - | - | -"

        findings = redis.get("findings", [])
        metrics_24h = redis.get("metrics_24h", {})
        config = redis.get("config", {})

        # 内存信息: 配置:4G / 剩余:512M / 87%🟠 / P99:92%🔴 P90:89%🟠
        mem_info = self._format_redis_memory_info(findings, metrics_24h, config)

        # 连接数: 450 / P99:520🟡 / P90:480 / 最大:10000
        conn_info = self._format_redis_conn_info(findings, metrics_24h, config)

        # Keys数量: 总计:1.2M / 过期:50K / 驱逐:0
        keys_info = self._format_redis_keys_info(findings)

        # 持久化: RDB:OK / AOF:OK
        persist_info = self._format_redis_persist_info(findings)

        return f"{mem_info} | {conn_info} | {keys_info} | {persist_info}"

    def _format_elasticsearch_row(self, es: Dict) -> str:
        """格式化Elasticsearch实例行数据"""
        if es["status"] == "offline":
            return "- | - | - | - | -"

        findings = es.get("findings", [])
        metrics_24h = es.get("metrics_24h", {})
        config = es.get("config", {})

        # 集群状态: 🟢green / 🟡yellow / 🔴red
        cluster_status = self._format_es_cluster_status(findings)

        # JVM堆内存: 剩余:512M / 使用率:85%🟠 / P99:90%🔴 P90:87%🟠
        heap_info = self._format_es_heap_info(findings, metrics_24h, config)

        # 磁盘: 总量:500G / 剩余:120G / 使用率:76%
        disk_info = self._format_es_disk_info(findings, config)

        # 分片: 主分片:120 / 副本:120 / 未分配:0🔴
        shards_info = self._format_es_shards_info(findings)

        return f"{cluster_status} | {heap_info} | {disk_info} | {shards_info}"

    def _format_mysql_row(self, mysql: Dict) -> str:
        """格式化MySQL实例行数据"""
        if mysql["status"] == "offline":
            return "- | - | - | -"

        findings = mysql.get("findings", [])
        metrics_24h = mysql.get("metrics_24h", {})
        config = mysql.get("config", {})

        # 连接数: 180 / P99:220🟡 / P90:200 / 最大:500
        conn_info = self._format_mysql_conn_info(findings, metrics_24h, config)

        # QPS: 850 / P99:1200 / P90:1000
        qps_info = self._format_mysql_qps_info(findings, metrics_24h)

        # 慢查询: 数量:5🔴 / 最慢:8.2s
        slow_info = self._format_mysql_slow_info(findings)

        # 缓冲池: 命中率:99.2% / 使用率:75% / 脏页:15%
        buffer_info = self._format_mysql_buffer_info(findings)

        return f"{conn_info} | {qps_info} | {slow_info} | {buffer_info}"

    # ========================================================================
    # 中间件辅助格式化方法
    # ========================================================================

    def _format_redis_memory_info(self, findings: List[Dict], metrics_24h: Dict, config: Dict) -> str:
        """格式化Redis内存信息：配置:4G / 剩余:512M / 87%🟠 / P99:92%🔴 P90:89%🟠"""
        parts = []

        # 配置内存
        max_memory_gb = config.get("max_memory_gb", None)
        if max_memory_gb is not None:
            parts.append(f"配置:{max_memory_gb}G")

        # 使用率和剩余
        for f in findings:
            if f.get("metric") == "memory_usage":
                usage = f.get("value", 0)
                color = "🔴" if usage >= 90 else "🟠" if usage >= 85 else ""
                if max_memory_gb and max_memory_gb > 0:
                    remaining_mb = round(max_memory_gb * (1 - usage / 100) * 1024, 0)
                    parts.append(f"剩余:{int(remaining_mb)}M")
                parts.append(f"{usage:.0f}%{color}")
                break

        # P99/P90
        mem_metric = metrics_24h.get("memory", {})
        if mem_metric.get("p99") is not None:
            p99_color = "🔴" if mem_metric["p99"] >= 90 else "🟠" if mem_metric["p99"] >= 85 else ""
            p90_color = "🔴" if mem_metric["p90"] >= 90 else "🟠" if mem_metric["p90"] >= 85 else ""
            parts.append(f"P99:{mem_metric['p99']:.0f}%{p99_color} P90:{mem_metric['p90']:.0f}%{p90_color}")

        return " / ".join(parts) if parts else "-"

    def _format_redis_conn_info(self, findings: List[Dict], metrics_24h: Dict, config: Dict) -> str:
        """格式化Redis连接数：450 / P99:520🟡 / P90:480 / 最大:10000"""
        parts = []

        # 当前连接数
        for f in findings:
            if f.get("metric") == "connections":
                conn = f.get("value", 0)
                parts.append(f"{int(conn)}")
                break

        # P99/P90
        conn_metric = metrics_24h.get("connections", {})
        if conn_metric.get("p99") is not None:
            p99_color = "🔴" if conn_metric["p99"] > 1500 else "🟡" if conn_metric["p99"] > 1000 else ""
            p90_color = "🔴" if conn_metric["p90"] > 1500 else "🟡" if conn_metric["p90"] > 1000 else ""
            parts.append(f"P99:{int(conn_metric['p99'])}{p99_color}")
            parts.append(f"P90:{int(conn_metric['p90'])}{p90_color}")

        # 最大连接数
        max_conn = config.get("max_clients", None)
        if max_conn is not None:
            parts.append(f"最大:{max_conn}")

        return " / ".join(parts) if parts else "-"

    def _format_redis_keys_info(self, findings: List[Dict]) -> str:
        """格式化Redis Keys数量：总计:1.2M / 过期:50K / 驱逐:0"""
        parts = []

        for f in findings:
            metric = f.get("metric", "")
            value = f.get("value", 0)

            if metric == "total_keys":
                parts.append(f"总计:{value}")
            elif metric == "expired_keys":
                parts.append(f"过期:{value}")
            elif metric == "evicted_keys":
                parts.append(f"驱逐:{value}")

        return " / ".join(parts) if parts else "-"

    def _format_redis_persist_info(self, findings: List[Dict]) -> str:
        """格式化Redis持久化状态：RDB:OK / AOF:OK"""
        parts = []

        # RDB状态
        rdb_ok = True
        for f in findings:
            if f.get("metric") == "rdb_last_save_time":
                # 如果RDB保存时间太久，认为有问题
                parts.append("RDB:⚠️")
                rdb_ok = False
                break
        if rdb_ok:
            parts.append("RDB:OK")

        # AOF状态
        aof_ok = True
        for f in findings:
            if f.get("metric") == "aof_enabled":
                if f.get("value") == 0:
                    parts.append("AOF:关闭")
                    aof_ok = False
                break
        if aof_ok:
            parts.append("AOF:OK")

        return " / ".join(parts) if parts else "-"

    def _format_es_cluster_status(self, findings: List[Dict]) -> str:
        """格式化Elasticsearch集群状态：🟢green / 🟡yellow / 🔴red"""
        for f in findings:
            if f.get("metric") == "cluster_health":
                status_val = f.get("value", "")
                if status_val == "red":
                    return "🔴red"
                elif status_val == "yellow":
                    return "🟡yellow"
                elif status_val == "green":
                    return "🟢green"
        return "🟢green"

    def _format_es_heap_info(self, findings: List[Dict], metrics_24h: Dict, config: Dict) -> str:
        """格式化Elasticsearch JVM堆内存：剩余:512M / 使用率:85%🟠 / P99:90%🔴 P90:87%🟠"""
        parts = []

        xmx_gb = config.get("heap_max_gb", None)

        # 当前使用率和剩余
        for f in findings:
            if f.get("metric") == "heap_memory":
                usage = f.get("value", 0)
                color = "🔴" if usage >= 90 else "🟠" if usage >= 85 else ""
                if xmx_gb and xmx_gb > 0:
                    remaining_mb = round(xmx_gb * (1 - usage / 100) * 1024, 0)
                    parts.append(f"剩余:{int(remaining_mb)}M")
                parts.append(f"使用率:{usage:.0f}%{color}")
                break

        # P99/P90
        heap_metric = metrics_24h.get("heap_memory", {})
        if heap_metric.get("p99") is not None:
            p99_color = "🔴" if heap_metric["p99"] >= 90 else "🟠" if heap_metric["p99"] >= 85 else ""
            p90_color = "🔴" if heap_metric["p90"] >= 90 else "🟠" if heap_metric["p90"] >= 85 else ""
            parts.append(f"P99:{heap_metric['p99']:.0f}%{p99_color} P90:{heap_metric['p90']:.0f}%{p90_color}")

        return " / ".join(parts) if parts else "-"

    def _format_es_disk_info(self, findings: List[Dict], config: Dict) -> str:
        """格式化Elasticsearch磁盘信息：总量:500G / 剩余:120G / 使用率:76%"""
        parts = []

        total_gb = config.get("disk_total_gb", None)
        if total_gb is not None:
            parts.append(f"总量:{total_gb}G")

        for f in findings:
            if f.get("metric") == "disk_usage":
                usage = f.get("value", 0)
                if total_gb and total_gb > 0:
                    remaining_gb = round(total_gb * (1 - usage / 100), 0)
                    parts.append(f"剩余:{int(remaining_gb)}G")
                parts.append(f"使用率:{usage:.0f}%")
                break

        return " / ".join(parts) if parts else "-"

    def _format_es_shards_info(self, findings: List[Dict]) -> str:
        """格式化Elasticsearch分片信息：主分片:120 / 副本:120 / 未分配:0🟠"""
        parts = []

        for f in findings:
            metric = f.get("metric", "")
            value = f.get("value", 0)

            if metric == "primary_shards":
                parts.append(f"主分片:{value}")
            elif metric == "replica_shards":
                parts.append(f"副本:{value}")
            elif metric == "unassigned_shards":
                # 未分配分片显示为橙色警告
                color = "🟠" if value > 0 else ""
                parts.append(f"未分配:{value}{color}")

        return " / ".join(parts) if parts else "未分配:0"

    def _format_mysql_conn_info(self, findings: List[Dict], metrics_24h: Dict, config: Dict) -> str:
        """格式化MySQL连接数：180 / P99:220🟡 / P90:200 / 最大:500"""
        parts = []

        # 当前连接数
        for f in findings:
            if f.get("metric") == "connections":
                conn = f.get("value", 0)
                parts.append(f"{int(conn)}")
                break

        # P99/P90
        conn_metric = metrics_24h.get("connections", {})
        if conn_metric.get("p99") is not None:
            p99_color = "🟡" if conn_metric["p99"] > 500 else ""
            p90_color = "🟡" if conn_metric["p90"] > 500 else ""
            parts.append(f"P99:{int(conn_metric['p99'])}{p99_color}")
            parts.append(f"P90:{int(conn_metric['p90'])}{p90_color}")

        # 最大连接数
        max_conn = config.get("max_connections", None)
        if max_conn is not None:
            parts.append(f"最大:{max_conn}")

        return " / ".join(parts) if parts else "-"

    def _format_mysql_qps_info(self, findings: List[Dict], metrics_24h: Dict) -> str:
        """格式化MySQL QPS：850 / P99:1200 / P90:1000"""
        parts = []

        # 当前QPS
        for f in findings:
            if f.get("metric") == "qps":
                qps = f.get("value", 0)
                parts.append(f"{int(qps)}")
                break

        # P99/P90
        qps_metric = metrics_24h.get("qps", {})
        if qps_metric.get("p99") is not None:
            parts.append(f"P99:{int(qps_metric['p99'])}")
            parts.append(f"P90:{int(qps_metric['p90'])}")

        return " / ".join(parts) if parts else "-"

    def _format_mysql_slow_info(self, findings: List[Dict]) -> str:
        """格式化MySQL慢查询：数量:5🔴 / 最慢:8.2s"""
        parts = []

        for f in findings:
            metric = f.get("metric", "")

            if metric == "slow_query_count":
                count = f.get("value", 0)
                color = "🔴" if count > 10 else "🟡" if count > 5 else ""
                parts.append(f"数量:{count}{color}")
            elif metric == "slow_query_max_time":
                max_time = f.get("value", 0)
                color = "🔴" if max_time > 10 else "🟡" if max_time > 5 else ""
                parts.append(f"最慢:{max_time:.1f}s{color}")

        return " / ".join(parts) if parts else "无"

    def _format_mysql_buffer_info(self, findings: List[Dict]) -> str:
        """格式化MySQL缓冲池：命中率:99.2% / 使用率:75% / 脏页:15%"""
        parts = []

        for f in findings:
            metric = f.get("metric", "")
            value = f.get("value", 0)

            if metric == "buffer_pool_hit_rate":
                parts.append(f"命中率:{value:.1f}%")
            elif metric == "buffer_pool_usage":
                parts.append(f"使用率:{value:.0f}%")
            elif metric == "buffer_pool_dirty_pages":
                parts.append(f"脏页:{value:.0f}%")

        return " / ".join(parts) if parts else "-"

    def generate_database_report(self, result: Dict[str, Any], format: str = "markdown") -> str:
        """
        生成数据库监控报告

        Args:
            result: 数据库扫描结果
            format: 报告格式 (markdown/json)

        Returns:
            报告内容
        """
        if format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        # Markdown 格式
        lines = [
            "# 数据库监控体检报告",
            "",
            f"**诊断时间**: {result['timestamp']}",
            f"**数据来源**: InfluxDB (I)",
            "",
            "---",
            "",
            "## 📊 总体概要",
            "",
            f"| 数据库类型 | 总数 | 离线 | 严重 | 警告 | 正常 |",
            f"|----------|------|------|------|------|------|"
        ]

        # 按类型统计
        summary = result["summary"]
        for db_type, stats in summary.get("by_type", {}).items():
            lines.append(f"| {db_type.upper()} | {stats['total']} | {stats.get('offline', 0)} | {stats['critical']} | {stats['warning']} | {stats['normal']} |")

        # 总计行
        lines.extend([
            f"| **总计** | **{summary['total_instances']}** | **{summary['offline']}** | **{summary['critical']}** | **{summary['warning']}** | **{summary['normal']}** |",
            "",
            "---",
            ""
        ])

        # 按数据库类型详细展示
        databases = result.get("databases", {})
        for db_type in ["oracle", "postgresql", "sqlserver"]:
            if db_type not in databases:
                continue

            db_result = databases[db_type]
            lines.extend([
                f"## {db_type.upper()} 数据库",
                ""
            ])

            # 如果没有实例
            if db_result["total"] == 0:
                lines.extend(["无实例", "", ""])
                continue

            # 生成表格
            if db_type == "oracle":
                lines.extend(self._generate_oracle_table(db_result))
            elif db_type == "postgresql":
                lines.extend(self._generate_postgresql_table(db_result))
            elif db_type == "sqlserver":
                lines.extend(self._generate_sqlserver_table(db_result))

            lines.append("")

        return "\n".join(lines)

    def _generate_oracle_table(self, result: Dict) -> List[str]:
        """生成 Oracle 数据库表格"""
        lines = [
            "| 实例 | 状态 | 问题详情 |",
            "|------|------|----------|"
        ]

        for inst in result["instances"]:
            instance = inst["instance"]
            status = self._format_status(inst["status"])

            # 格式化问题
            findings = inst.get("findings", [])
            if findings:
                problems = []
                for f in findings:
                    severity_icon = "🔴" if f["severity"] == "critical" else "🟡"
                    problems.append(f"{severity_icon} {f['message']}")
                problems_str = "<br>".join(problems)
            else:
                problems_str = "-"

            lines.append(f"| {instance} | {status} | {problems_str} |")

        return lines

    def _generate_postgresql_table(self, result: Dict) -> List[str]:
        """生成 PostgreSQL 数据库表格"""
        lines = [
            "| 实例 | 状态 | 问题详情 |",
            "|------|------|----------|"
        ]

        for inst in result["instances"]:
            instance = inst["instance"]
            status = self._format_status(inst["status"])

            # 格式化问题
            findings = inst.get("findings", [])
            if findings:
                problems = []
                for f in findings:
                    severity_icon = "🔴" if f["severity"] == "critical" else "🟡"
                    problems.append(f"{severity_icon} {f['message']}")
                problems_str = "<br>".join(problems)
            else:
                problems_str = "-"

            lines.append(f"| {instance} | {status} | {problems_str} |")

        return lines

    def _generate_sqlserver_table(self, result: Dict) -> List[str]:
        """生成 SQL Server 数据库表格"""
        lines = [
            "| 实例 | 状态 | 问题详情 |",
            "|------|------|----------|"
        ]

        for inst in result["instances"]:
            instance = inst["instance"]
            status = self._format_status(inst["status"])

            # 格式化问题
            findings = inst.get("findings", [])
            if findings:
                problems = []
                for f in findings:
                    severity_icon = "🔴" if f["severity"] == "critical" else "🟡"
                    problems.append(f"{severity_icon} {f['message']}")
                problems_str = "<br>".join(problems)
            else:
                problems_str = "-"

            lines.append(f"| {instance} | {status} | {problems_str} |")

        return lines

    def generate_fault_report(self, result: Dict[str, Any], format: str = "markdown") -> str:
        """
        生成故障定位报告

        Args:
            result: 故障扫描结果
            format: 报告格式 (markdown/json)

        Returns:
            报告内容
        """
        if format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        # Markdown 格式
        lines = [
            "# 故障定位分析报告",
            "",
            f"**诊断时间**: {result['timestamp']}",
            f"**数据来源**: InfluxDB (I)",
            "",
            "---",
            "",
            "## 📊 总体概要",
            "",
            f"| 故障类型 | 数量 |",
            f"|---------|------|"
        ]

        # 按类型统计
        summary = result["summary"]
        for fault_type, count in summary.get("by_type", {}).items():
            type_name = {
                "host": "主机故障",
                "service": "服务故障",
                "slow_interface": "慢接口"
            }.get(fault_type, fault_type)
            lines.append(f"| {type_name} | {count} |")

        lines.extend([
            f"| **总计** | **{summary['total']}** |",
            "",
            "---",
            ""
        ])

        # 按故障类型详细展示
        faults = result.get("faults", [])

        # 分组
        host_faults = [f for f in faults if f.get("fault_type") == "host"]
        service_faults = [f for f in faults if f.get("fault_type") == "service"]
        slow_interfaces = [f for f in faults if f.get("fault_type") == "slow_interface"]

        # 主机故障
        if host_faults:
            lines.extend([
                "## 🔴 主机故障",
                "",
                f"发现 **{len(host_faults)}** 个主机故障",
                ""
            ])

            if len(host_faults) <= 50:
                lines.extend([
                    "| 主机 ID | IP 地址 | CPU使用率 | 内存使用率 | 磁盘使用率 | 时间 |",
                    "|---------|--------|-----------|-----------|-----------|------|"
                ])
                for fault in host_faults:
                    lines.append(f"| {fault.get('host_id', '-')} | {fault.get('ip', '-')} | {fault.get('cpu_usage', '-')} | {fault.get('memory_usage', '-')} | {fault.get('disk_usage', '-')} | {fault.get('timestamp', '-')} |")
            else:
                lines.extend([
                    f"*（仅显示前 50 个，共 {len(host_faults)} 个）*",
                    "",
                    "| 主机 ID | IP 地址 | CPU使用率 | 内存使用率 | 磁盘使用率 |",
                    "|---------|--------|-----------|-----------|-----------|"
                ])
                for fault in host_faults[:50]:
                    lines.append(f"| {fault.get('host_id', '-')} | {fault.get('ip', '-')} | {fault.get('cpu_usage', '-')} | {fault.get('memory_usage', '-')} | {fault.get('disk_usage', '-')} |")
            lines.append("")

        # 服务故障
        if service_faults:
            lines.extend([
                "## 🔴 服务故障",
                "",
                f"发现 **{len(service_faults)}** 个服务故障",
                ""
            ])

            if len(service_faults) <= 50:
                lines.extend([
                    "| 服务 ID | 环境 ID | 环境名称 | 堆内存使用 | CPU使用率 | 时间 |",
                    "|---------|---------|----------|-----------|----------|------|"
                ])
                for fault in service_faults:
                    lines.append(f"| {fault.get('service_id', '-')} | {fault.get('env_id', '-')} | {fault.get('env_name', '-')} | {fault.get('heap_usage', '-')} | {fault.get('cpu_usage', '-')} | {fault.get('timestamp', '-')} |")
            else:
                lines.extend([
                    f"*（仅显示前 50 个，共 {len(service_faults)} 个）*",
                    "",
                    "| 服务 ID | 环境 ID | 环境名称 | 堆内存使用 | CPU使用率 |",
                    "|---------|---------|----------|-----------|----------|"
                ])
                for fault in service_faults[:50]:
                    lines.append(f"| {fault.get('service_id', '-')} | {fault.get('env_id', '-')} | {fault.get('env_name', '-')} | {fault.get('heap_usage', '-')} | {fault.get('cpu_usage', '-')} |")
            lines.append("")

        # 慢接口
        if slow_interfaces:
            lines.extend([
                "## ⚠️ 慢接口列表",
                "",
                f"发现 **{len(slow_interfaces)}** 个慢接口",
                ""
            ])

            if len(slow_interfaces) <= 100:
                lines.extend([
                    "| URI | 方法 | 平均响应时间 | 最大响应时间 | 请求次数 | 时间 |",
                    "|-----|------|-------------|-------------|---------|------|"
                ])
                for fault in slow_interfaces:
                    lines.append(f"| {fault.get('uri', '-')} | {fault.get('method', '-')} | {fault.get('response_time_avg', '-')} | {fault.get('response_time_max', '-')} | {fault.get('request_count', '-')} | {fault.get('timestamp', '-')} |")
            else:
                lines.extend([
                    f"*（仅显示前 100 个，共 {len(slow_interfaces)} 个）*",
                    "",
                    "| URI | 方法 | 平均响应时间 | 最大响应时间 | 请求次数 |",
                    "|-----|------|-------------|-------------|---------|"
                ])
                for fault in slow_interfaces[:100]:
                    lines.append(f"| {fault.get('uri', '-')} | {fault.get('method', '-')} | {fault.get('response_time_avg', '-')} | {fault.get('response_time_max', '-')} | {fault.get('request_count', '-')} |")
            lines.append("")

        # 如果没有故障
        if not faults:
            lines.extend([
                "✅ **未发现故障**",
                ""
            ])

        lines.extend([
            "---",
            "",
            f"**报告生成者**: prometheus-host-monitor v1.0.0",
            ""
        ])

        return "\n".join(lines)


def create_report_generator() -> ReportGenerator:
    """
    创建报告生成器

    Returns:
        ReportGenerator 实例
    """
    return ReportGenerator()
