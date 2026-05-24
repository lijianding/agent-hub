import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class MetricsExporter:
    CATEGORY_RULES = {
        "host": ["node_", "windows_", "systemd_", "process_"],
        "jvm": ["jvm_", "process_", "gc_", "classes_"],
        "middleware": ["redis_", "elasticsearch_", "nginx_", "kafka_", "rabbitmq_", "consul_"],
        "database": ["pg_", "mysql_", "oracle_", "mssql_", "mongodb_"],
        "kubernetes": ["kube_", "coredns_", "kubelet_"],
    }

    def __init__(self, client, output_dir: str):
        self.client = client
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"MetricsExporter 初始化: output_dir={self.output_dir}")

    def categorize_metrics(self, metrics: List[str]) -> Dict[str, List[str]]:
        categories = {category: [] for category in self.CATEGORY_RULES}
        categories["other"] = []
        for metric in metrics:
            categorized = False
            for category, prefixes in self.CATEGORY_RULES.items():
                if category == "other":
                    continue
                if any(metric.startswith(prefix) for prefix in prefixes):
                    categories[category].append(metric)
                    categorized = True
                    break
            if not categorized:
                categories["other"].append(metric)
        return categories

    def export_json(self) -> Dict[str, Any]:
        """
        导出指标元数据为 JSON 文件

        Returns:
            包含导出数据的字典，格式包括:
            - exported_at: 导出时间
            - prometheus_url: Prometheus URL
            - total_metrics: 总指标数
            - categories: 分类后的指标数据
            - all_labels: 所有标签列表
        """
        metadata = self.client.get_metadata()
        if not metadata:
            logger.warning("无元数据可导出")
            return {}

        all_metrics = list(metadata.keys())
        all_labels = self.client.get_labels()
        categorized = self.categorize_metrics(all_metrics)

        categories_data = {}
        total_count = 0
        for category, metrics in categorized.items():
            if metrics:
                categories_data[category] = {
                    "count": len(metrics),
                    "metrics": {
                        metric: {
                            "type": metadata.get(metric, {}).get("type", "unknown"),
                            "help": metadata.get(metric, {}).get("help", ""),
                            "unit": metadata.get(metric, {}).get("unit", ""),
                        }
                        for metric in metrics
                    }
                }
                total_count += len(metrics)

        output = {
            "exported_at": datetime.now().isoformat() + "Z",
            "prometheus_url": self.client.base_url,
            "total_metrics": total_count,
            "categories": categories_data,
            "all_labels": all_labels,
        }

        output_file = self.output_dir / "prometheus-metrics.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        logger.info(f"JSON 导出完成: {output_file}, 指标数量: {total_count}")
        return output

    def export_markdown(self) -> Dict[str, str]:
        """
        导出指标元数据为 Markdown 文件

        Returns:
            包含各类别文件路径的字典，格式: {"category": "file_path"}
        """
        metadata = self.client.get_metadata()
        if not metadata:
            logger.warning("无元数据可导出")
            return {}

        # 按分类组织指标
        metric_names = list(metadata.keys())
        categories = self.categorize_metrics(metric_names)

        result_files = {}

        for category, metrics in categories.items():
            if not metrics:
                continue

            lines = [
                f"# {category.title()} Metrics",
                "",
                f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"指标总数: {len(metrics)}",
                "",
                "---",
                "",
            ]

            for metric_name in sorted(metrics):
                metric_data = metadata.get(metric_name, {})
                # 处理两种可能的格式: 列表格式 [{...}] 或字典格式 {...}
                if isinstance(metric_data, list) and metric_data:
                    metric_info = metric_data[0]
                else:
                    metric_info = metric_data if isinstance(metric_data, dict) else {}
                metric_type = metric_info.get("type", "")
                metric_help = metric_info.get("help", "")
                metric_unit = metric_info.get("unit", "")

                lines.append(f"### {metric_name}")
                if metric_type:
                    lines.append(f"- **类型**: `{metric_type}`")
                if metric_unit:
                    lines.append(f"- **单位**: `{metric_unit}`")
                if metric_help:
                    lines.append(f"- **说明**: {metric_help}")
                lines.append("")

            output_file = self.output_dir / f"prometheus-{category}-metrics.md"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            result_files[category] = str(output_file)
            logger.info(f"Markdown 导出完成: {output_file}, 指标数量: {len(metrics)}")

        return result_files


def create_exporter(client, output_dir: str) -> MetricsExporter:
    return MetricsExporter(client, output_dir)
