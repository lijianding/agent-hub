"""
PDF 格式分析 → FormatSpec
从 PyMuPDF 提取的原始报告中推断页面设置、字体、列宽等格式参数
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import math

from format_spec import (
    FormatSpec, PageSettings, StyleDef, ColumnDef,
    default_styles, default_columns, default_spec,
    PDF_TO_NIS_SCALE
)


@dataclass
class TableMetrics:
    """表格度量信息"""
    left: float = 0       # 表左边界 (pt)
    top: float = 0        # 表上边界 (pt)
    right: float = 0      # 表右边界 (pt)
    bottom: float = 0     # 表下边界 (pt)
    column_count: int = 0
    row_count: int = 0
    column_separators: list = None  # 垂直线 x 坐标列表
    header_y: float = 0   # 表头 y 坐标


class FormatAnalyzer:
    """从 PDF 格式报告分析出 FormatSpec"""

    def analyze(self, report: dict) -> FormatSpec:
        """分析 PDF 格式报告并返回 FormatSpec（v16：输出匹配 v13 实测单位）"""
        if not report.get("pages"):
            return default_spec()

        first_page = report["pages"][0]
        spec = default_spec()

        # 1. 页面设置：固定使用 v13 已验证的值（margins=100, paper=827×1169）
        # PDF 边距检测不可靠用于 NIS，因此直接用 v13 默认
        spec.page = PageSettings()

        # 2. 提取表格位置和列宽
        # PDF 中的列宽（pt）× PDF_TO_NIS_SCALE（≈3.39）→ NIS 单位
        table_metrics = self._extract_table_metrics(first_page)
        columns = self._extract_column_widths(first_page, table_metrics)
        spec.columns = columns

        # 3. 字号：使用固定紧凑值
        spec.document_title_font_size = 20  # pt（对齐 PDF/v13）
        spec.body_font_size = 10
        spec.header_font_size = 10
        spec.category_font_size = 10

        # 4. 重建样式定义
        spec.styles = default_styles()
        spec.styles[2].font_size = spec.document_title_font_size
        spec.styles[6].font_size = spec.body_font_size
        spec.styles[7].font_size = spec.body_font_size
        spec.styles[9].font_size = spec.header_font_size
        spec.styles[11].font_size = spec.category_font_size
        spec.styles[12].font_size = spec.category_font_size

        # 5. 内边距（1pt → 10 NIS 单位）
        spec.cell_padding_left = 1
        spec.cell_padding_top = 1
        spec.cell_padding_bottom = 1
        for si in [6, 11]:
            spec.styles[si].padding_left = 10
            spec.styles[si].padding_top = 10
            spec.styles[si].padding_bottom = 10

        return spec

    def _extract_page_settings(self, page: dict) -> PageSettings:
        """
        从页面文本块位置推断边距。
        使用所有文本块的最小 x/y 作为页面内容起始（含标题、患者信息等）。
        """
        rect = page["rect"]
        page_width = rect["width_pt"]
        page_height = rect["height_pt"]

        text_blocks = page.get("text_blocks", [])
        if not text_blocks:
            return PageSettings()

        # 用所有文本块的最小 x/y 计算页边距
        min_x = min(tb["bbox"][0] for tb in text_blocks)
        max_x = max(tb["bbox"][2] for tb in text_blocks)
        min_y = min(tb["bbox"][1] for tb in text_blocks)
        max_y = max(tb["bbox"][3] for tb in text_blocks)

        # 边距 = 页面边缘到第一个文本的距离
        left_margin = max(10, round(min_x))
        right_margin = max(10, round(page_width - max_x))
        top_margin = max(10, round(min_y))
        bottom_margin = max(10, round(page_height - max_y))

        # 规范化到 5 的倍数
        left_margin = self._round_to_5(left_margin)
        right_margin = self._round_to_5(right_margin)
        top_margin = self._round_to_5(top_margin)
        bottom_margin = self._round_to_5(bottom_margin)

        return PageSettings(
            left_margin=left_margin,
            top_margin=top_margin,
            right_margin=right_margin,
            bottom_margin=bottom_margin,
            header_distance=30,
            footer_distance=30,
            paper_width=int(round(page_width)),
            paper_height=int(round(page_height)),
        )

    @staticmethod
    def _find_table_outer_rect(drawings: list) -> Optional[tuple]:
        """从 drawings 中找到最大的矩形（表格外框）"""
        max_area = 0
        max_rect = None
        for d in drawings:
            rect = d["rect"]
            w = rect[2] - rect[0]
            h = rect[3] - rect[1]
            area = w * h
            if area > max_area and w > 100 and h > 100:
                max_area = area
                max_rect = rect
        return max_rect

    def _extract_font_sizes(self, page: dict) -> dict[str, float]:
        """
        从文本块统计字体大小分布。
        策略：
        - 最大字号 → 标题/医院名 (20pt)
        - 次大字号 → 文档标题 (20pt)
        - 最普遍字号 → 正文 (12pt)
        - 表头位置文本字号 → 表头 (12pt)
        """
        text_blocks = page.get("text_blocks", [])
        if not text_blocks:
            return {"title": 20, "body": 12, "header": 12, "category": 12}

        # 统计字号分布
        size_counts = {}
        for tb in text_blocks:
            size = tb["size_pt"]
            if size not in size_counts:
                size_counts[size] = {"count": 0, "bold": False, "texts": []}
            size_counts[size]["count"] += 1
            if tb["flags"] & 16:
                size_counts[size]["bold"] = True
            if len(size_counts[size]["texts"]) < 5:
                size_counts[size]["texts"].append(tb["text"][:30])

        # 排序字号
        sorted_sizes = sorted(size_counts.keys(), reverse=True)

        result = {"title": 20, "body": 12, "header": 12, "category": 12}

        if len(sorted_sizes) == 0:
            return result

        # 最大字号 = 标题
        max_size = sorted_sizes[0]
        result["title"] = max_size

        if len(sorted_sizes) >= 2:
            # 第二大字号也通常是标题（医院名和文档标题可能不同字号）
            result["title"] = max_size  # 取最大

        # 最普遍的字号 = 正文
        most_common_size = max(size_counts.keys(), key=lambda s: size_counts[s]["count"])
        result["body"] = most_common_size
        result["header"] = most_common_size  # 表头通常与正文同号
        result["category"] = most_common_size  # 分类列通常与正文同号

        return result

    def _extract_table_metrics(self, page: dict) -> TableMetrics:
        """
        从绘图路径提取表格边界。
        策略：找最大的矩形区域（通常是表格外框）。
        """
        drawings = page.get("drawings", [])
        text_blocks = page.get("text_blocks", [])
        metrics = TableMetrics()

        if not drawings and not text_blocks:
            return metrics

        # 方法 1：从绘图路径找表格外框
        if drawings:
            # 找最大的矩形
            max_area = 0
            max_rect = None
            for d in drawings:
                rect = d["rect"]
                w = rect[2] - rect[0]
                h = rect[3] - rect[1]
                area = w * h
                if area > max_area and w > 100 and h > 100:
                    max_area = area
                    max_rect = rect

            if max_rect:
                metrics.left = max_rect[0]
                metrics.top = max_rect[1]
                metrics.right = max_rect[2]
                metrics.bottom = max_rect[3]

        # 方法 2：从文本块推断（如果绘图不可用）
        if metrics.left == 0 and text_blocks:
            # 表格区域的文本通常 x > 页边距
            table_texts = [
                tb for tb in text_blocks
                if tb["bbox"][1] > 80  # 排除标题和患者信息
            ]
            if table_texts:
                metrics.left = min(tb["bbox"][0] for tb in table_texts) - 5
                metrics.right = max(tb["bbox"][2] for tb in table_texts) + 5
                metrics.top = min(tb["bbox"][1] for tb in table_texts) - 10
                metrics.bottom = max(tb["bbox"][3] for tb in table_texts) + 10

        # 从表格数据获取行列数
        tables = page.get("tables", [])
        if tables:
            tab = tables[0]
            metrics.column_count = tab.get("col_count", 0)
            metrics.row_count = tab.get("row_count", 0)

        return metrics

    def _extract_column_widths(self, page: dict, table_metrics: TableMetrics) -> list[ColumnDef]:
        """
        提取列宽定义（v15：支持 8 列布局，对齐 PDF 实测）
        策略：
        1. 从 drawings items 提取细矩形作为列分隔线
        2. 若列数不足，使用默认 8 列按比例缩放到表格宽度
        """
        drawings = page.get("drawings", [])
        tm = table_metrics

        if tm.right <= tm.left:
            return default_columns()

        table_width = tm.right - tm.left

        # 从 drawings 内部 items 提取垂直分隔线（细矩形）
        # length_ratio=0.1：允许只在一个 category 范围内（~15% 表高）的部分高度分隔线
        separators = self._extract_thin_rects(
            drawings, tm, direction="vertical",
            length_ratio=0.1, thickness_threshold=3.0
        )

        # 过滤：移除与表格左右边界重叠的分隔线（5pt 容差）
        separators = [s for s in separators
                      if s > tm.left + 5 and s < tm.right - 5]

        if len(separators) >= 7:
            # 8 列需要 7 条内部分隔线
            all_x = [tm.left] + separators + [tm.right]
            all_x = sorted(set(all_x))

            if len(all_x) >= 9:
                # 取前 9 条边 = 8 列
                widths = []
                xs = all_x[:9]
                for i in range(len(xs) - 1):
                    # PDF pt → NIS 单位（×3.39，匹配 v13 总宽 1830）
                    w = max(50, round((xs[i+1] - xs[i]) * PDF_TO_NIS_SCALE))
                    widths.append(w)

                labels_8 = ["分类", "序号", "教育内容", "指导日期",
                            "教育对象", "效果评价", "评价日期", "护士签名"]
                return [ColumnDef(width=w, label=l)
                        for w, l in zip(widths, labels_8)]

            elif len(all_x) >= 8:
                # 7 列（兼容旧格式）
                widths = []
                xs = all_x[:8]
                for i in range(len(xs) - 1):
                    w = max(50, round((xs[i+1] - xs[i]) * PDF_TO_NIS_SCALE))
                    widths.append(w)
                labels_7 = ["分类", "教育内容", "指导日期",
                            "教育对象", "效果评价", "评价日期", "护士签名"]
                return [ColumnDef(width=w, label=l)
                        for w, l in zip(widths, labels_7)]

        # 回退：直接使用默认列（已按 v13 总宽 1830 调好）
        return default_columns()

    def _extract_thin_rects(self, drawings: list, tm: TableMetrics,
                            direction: str = "vertical",
                            length_ratio: float = 0.3,
                            thickness_threshold: float = 3.0) -> list[float]:
        """
        从 drawings items 中提取细矩形的位置。
        direction: "vertical" 返回 x 坐标列表，"horizontal" 返回 y 坐标列表
        """
        table_height = tm.bottom - tm.top
        table_width = tm.right - tm.left
        min_length = (table_height if direction == "vertical" else table_width) * length_ratio

        positions = []
        for d in drawings:
            for item in d.get("items", []):
                if item.get("kind") != "re":
                    continue
                r = item["rect"]
                w = r[2] - r[0]
                h = r[3] - r[1]
                if direction == "vertical":
                    if w <= thickness_threshold and h >= min_length:
                        x = (r[0] + r[2]) / 2
                        if tm.left - 5 <= x <= tm.right + 5:
                            positions.append(round(x, 2))
                else:
                    if h <= thickness_threshold and w >= min_length:
                        y = (r[1] + r[3]) / 2
                        if tm.top - 5 <= y <= tm.bottom + 5:
                            positions.append(round(y, 2))

        # 去重（3pt 容差）
        result = []
        for p in sorted(positions):
            if not result or abs(p - result[-1]) > 3:
                result.append(p)
        return result

    def _find_vertical_separators(self, drawings: list, tm: TableMetrics) -> list[float]:
        """从绘图路径找垂直分隔线（兼容旧调用）"""
        return self._extract_thin_rects(drawings, tm, direction="vertical",
                                         length_ratio=0.5, thickness_threshold=5.0)

    def _find_text_column_clusters(self, text_blocks: list, tm: TableMetrics) -> list[float]:
        """从文本 x 坐标聚类找列位置"""
        # 只取表格区域内的文本
        table_texts = [
            tb for tb in text_blocks
            if tm.top - 5 <= tb["bbox"][1] <= tm.bottom + 5
            and tm.left <= tb["bbox"][0] <= tm.right
        ]

        if not table_texts:
            return []

        # 提取所有文本起始 x 坐标
        x_coords = sorted(tb["bbox"][0] for tb in table_texts)

        # 聚类（5pt 容差）
        clusters = []
        current_cluster = [x_coords[0]]
        for x in x_coords[1:]:
            if x - current_cluster[-1] <= 5:
                current_cluster.append(x)
            else:
                clusters.append(sum(current_cluster) / len(current_cluster))
                current_cluster = [x]
        clusters.append(sum(current_cluster) / len(current_cluster))

        return clusters

    def _round_to_5(self, value: float) -> float:
        """四舍五入到最近的 5 的倍数"""
        return round(value / 5) * 5


def analyze_pdf_report(report: dict) -> FormatSpec:
    """便捷函数：从 PDF 报告直接获取 FormatSpec"""
    analyzer = FormatAnalyzer()
    return analyzer.analyze(report)


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("用法: python format_analyzer.py <pdf_format_report.json>")
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        report = json.load(f)

    spec = analyze_pdf_report(report)
    print(json.dumps(spec.to_dict(), ensure_ascii=False, indent=2))
