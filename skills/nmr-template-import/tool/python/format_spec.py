"""
NIS 护理文书模板格式规格定义
Central data model shared by all pipeline modules.
"""
from __future__ import annotations
import copy
from dataclasses import dataclass, field
from typing import Optional


# ──────────────────────────────────────────────
# NIS XML 单位约定（已验证 v13/v14/v15 导入实测）：
#
# v13 导入实测：margins=100 能填满页面，columns=1830 总宽合适
# v14 导入实测：margins=25, columns=526 → 表格太窄、未填满
# v15 导入实测：margins=25, columns=540 (8列) → 同样未填满
#
# 结论：NIS 列宽/行高/页边距使用的"渲染单位" ≈ 0.34pt/单位
#   - v13 columns 总和 1830 → 渲染宽度 ≈ 622pt（加上 margins 100 = 34pt × 2，正好填满）
#   - v14 columns 总和 526 → 渲染宽度 ≈ 179pt（远小于预期 526pt）
#
# 因此：从 PDF pt 值转换为 NIS 单位时，缩放因子 ≈ 1/0.34 ≈ 3
# 但为保留 v13 已验证的列比例，采用"按 v13 总宽 1830 等比缩放"策略
# ──────────────────────────────────────────────

# 经验缩放系数：PDF pt → NIS 单位
# v13 实测：540pt PDF 宽度 → 1830 NIS 单位 → 系数 = 1830/540 ≈ 3.39
PDF_TO_NIS_SCALE = 3.39

# 目标总列宽（匹配 v13 实测）
TARGET_COLUMN_TOTAL = 1830

@dataclass
class PageSettings:
    paper_kind: str = "A4"
    left_margin: float = 59       # v25: 对齐 .NET 生成器
    top_margin: float = 60
    right_margin: float = 59
    bottom_margin: float = 60
    header_distance: float = 50
    footer_distance: float = 50
    paper_width: int = 827        # 与 v13 完全一致
    paper_height: int = 1169      # 与 v13 完全一致


@dataclass
class StyleDef:
    style_index: int = -1
    font_name: str = "宋体"
    font_size: float = 12
    bold: bool = False
    italic: bool = False
    underline: bool = False
    align: str = "Left"
    vertical_align: str = "Top"
    padding_left: float = 0
    padding_top: float = 0
    padding_right: float = 0
    padding_bottom: float = 0
    border_left: bool = False
    border_top: bool = False
    border_right: bool = False
    border_bottom: bool = False
    border_width: float = 0
    line_spacing: str = "SpaceSingle"
    line_spacing_style: str = "SpaceSingle"


@dataclass
class ColumnDef:
    width: float = 50    # pt
    label: str = ""


@dataclass
class FormatSpec:
    """完整格式规格：页面设置 + 样式定义 + 列宽定义

    单位约定（NIS 实测经验值，渲染因子 ≈ 0.1pt/单位，但按 v13 验证）：
    - page.*margin, header_distance, footer_distance: NIS 单位（v13=100 实测有效）
    - paper_width, paper_height: NIS 单位（v13=827×1169 实测有效）
    - columns[].width: NIS 单位（v13=1830 总宽实测填满页面）
    - styles[].font_size: 实际 pt 值（不缩放，12 即 12pt）
    - styles[].padding_*: NIS 单位（渲染为 pt 的 1/10，10 NIS ≈ 1pt）
    - body_font_size 等: 实际 pt 值
    - cell_padding_*: 实际 pt 值（应用时 ×10 转 NIS 单位）
    """
    page: PageSettings = field(default_factory=PageSettings)
    styles: dict = field(default_factory=dict)   # StyleIndex → StyleDef
    columns: list = field(default_factory=list)   # list[ColumnDef]
    document_title_font_size: float = 20  # pt（对齐 PDF/v13）
    body_font_size: float = 10            # pt（紧凑）
    header_font_size: float = 10          # pt
    category_font_size: float = 10        # pt
    cell_padding_left: float = 1   # pt（NIS: 10）
    cell_padding_top: float = 1    # pt（NIS: 10）
    cell_padding_bottom: float = 1 # pt（NIS: 10）

    def clone(self) -> FormatSpec:
        return copy.deepcopy(self)

    def diff(self, other: FormatSpec) -> list[str]:
        """产生人类可读的差异列表"""
        diffs = []
        # Page settings
        for attr in ["left_margin", "top_margin", "right_margin", "bottom_margin",
                      "header_distance", "footer_distance"]:
            v1 = getattr(self.page, attr)
            v2 = getattr(other.page, attr)
            if abs(v1 - v2) > 0.5:
                diffs.append(f"Page.{attr}: {v1} → {v2}")

        # Font sizes
        if abs(self.document_title_font_size - other.document_title_font_size) > 0.5:
            diffs.append(f"TitleFontSize: {self.document_title_font_size} → {other.document_title_font_size}")
        if abs(self.body_font_size - other.body_font_size) > 0.5:
            diffs.append(f"BodyFontSize: {self.body_font_size} → {other.body_font_size}")
        if abs(self.header_font_size - other.header_font_size) > 0.5:
            diffs.append(f"HeaderFontSize: {self.header_font_size} → {other.header_font_size}")

        # Cell padding
        for attr in ["cell_padding_left", "cell_padding_top", "cell_padding_bottom"]:
            v1 = getattr(self, attr)
            v2 = getattr(other, attr)
            if abs(v1 - v2) > 0.5:
                diffs.append(f"Cell.{attr}: {v1} → {v2}")

        # Columns
        for i, (c1, c2) in enumerate(zip(self.columns, other.columns)):
            if abs(c1.width - c2.width) > 0.5:
                diffs.append(f"Column[{i}].width: {c1.width} → {c2.width}")

        return diffs

    def to_dict(self) -> dict:
        """序列化为 dict"""
        return {
            "page": {
                "paper_kind": self.page.paper_kind,
                "left_margin": self.page.left_margin,
                "top_margin": self.page.top_margin,
                "right_margin": self.page.right_margin,
                "bottom_margin": self.page.bottom_margin,
                "header_distance": self.page.header_distance,
                "footer_distance": self.page.footer_distance,
            },
            "styles": {
                str(k): {
                    "font_size": v.font_size,
                    "bold": v.bold,
                    "align": v.align,
                    "vertical_align": v.vertical_align,
                    "padding_left": v.padding_left,
                    "padding_top": v.padding_top,
                    "padding_bottom": v.padding_bottom,
                }
                for k, v in sorted(self.styles.items())
            },
            "columns": [
                {"width": c.width, "label": c.label}
                for c in self.columns
            ],
            "document_title_font_size": self.document_title_font_size,
            "body_font_size": self.body_font_size,
            "header_font_size": self.header_font_size,
            "category_font_size": self.category_font_size,
            "cell_padding_left": self.cell_padding_left,
            "cell_padding_top": self.cell_padding_top,
            "cell_padding_bottom": self.cell_padding_bottom,
        }

    @classmethod
    def from_dict(cls, data: dict) -> FormatSpec:
        """从 dict 反序列化"""
        spec = cls()
        p = data.get("page", {})
        spec.page = PageSettings(**{k: v for k, v in p.items() if hasattr(spec.page, k)})

        spec.document_title_font_size = data.get("document_title_font_size", 20)
        spec.body_font_size = data.get("body_font_size", 12)
        spec.header_font_size = data.get("header_font_size", 12)
        spec.category_font_size = data.get("category_font_size", 12)
        spec.cell_padding_left = data.get("cell_padding_left", 4)
        spec.cell_padding_top = data.get("cell_padding_top", 2)
        spec.cell_padding_bottom = data.get("cell_padding_bottom", 2)

        for idx_str, style_data in data.get("styles", {}).items():
            idx = int(idx_str)
            sd = StyleDef(style_index=idx)
            for k, v in style_data.items():
                if hasattr(sd, k):
                    setattr(sd, k, v)
            spec.styles[idx] = sd

        for col_data in data.get("columns", []):
            spec.columns.append(ColumnDef(**col_data))

        return spec


def default_styles() -> dict[int, StyleDef]:
    """生成默认 13 种样式定义 (SI -1 ~ 12)。
    FontSize 单位 pt（不缩放），Padding 单位 NIS 单位（渲染因子 ≈ 0.1pt/单位）。
    """
    styles = {}

    # SI=-1: 默认样式（10pt 正文基准）
    styles[-1] = StyleDef(style_index=-1, font_size=10, line_spacing_style="SpaceSingle")

    # SI=0: 医院名称 (20pt 粗体，显式 Center 避免 NIS 渲染器回落)
    styles[0] = StyleDef(style_index=0, font_size=20, bold=True, align="Center")

    # SI=1: 段落标记 (9pt 1.5倍行距, v18: 显式 Left 避免 NIS 渲染器回落到 Center)
    styles[1] = StyleDef(style_index=1, font_size=9, align="Left", line_spacing_style="Space1pt5")

    # SI=2: 文档标题 (20pt 粗体，v22: 显式 Center 居中)
    styles[2] = StyleDef(style_index=2, font_size=20, bold=True, align="Center")

    # SI=3: 段落换行 (9pt 居中)
    styles[3] = StyleDef(style_index=3, font_size=9, align="Center")

    # SI=4: 页码 (9pt)
    styles[4] = StyleDef(style_index=4, font_size=9)

    # SI=5: 表格/患者信息 (10pt, 显式 Left 对齐 —— 用户要求"床号等默认居左")
    styles[5] = StyleDef(style_index=5, font_size=10, align="Left")

    # SI=6: 单元格（Padding 10 NIS ≈ 1pt，紧凑）
    styles[6] = StyleDef(
        style_index=6, font_size=10,
        border_left=True, border_top=True, border_right=True, border_bottom=True,
        border_width=1,
        padding_left=10, padding_top=10, padding_bottom=10,
        align="Left", vertical_align="Top",
    )

    # SI=7: 正文
    styles[7] = StyleDef(style_index=7, font_size=10)

    # SI=8: 复选框段落 (9pt 1.5倍行距)
    styles[8] = StyleDef(style_index=8, font_size=9, line_spacing_style="Space1pt5")

    # SI=9: 表头（粗体，v22: 加边框 + 显式 Center 居中）
    styles[9] = StyleDef(
        style_index=9, font_size=10, bold=True,
        border_left=True, border_top=True, border_right=True, border_bottom=True,
        border_width=1,
        padding_left=10, padding_top=10, padding_bottom=10,
        align="Center", vertical_align="Top",
    )

    # SI=10: 下划线 (12pt)
    styles[10] = StyleDef(style_index=10, font_size=12, underline=True)

    # SI=11: 分类单元格（粗体，居中，带边框）
    styles[11] = StyleDef(
        style_index=11, font_size=10, bold=True,
        border_left=True, border_top=True, border_right=True, border_bottom=True,
        border_width=1,
        padding_left=10, padding_top=10, padding_bottom=10,
        align="Center", vertical_align="Middle",
    )

    # SI=12: 分类文本（粗体，居中）
    styles[12] = StyleDef(
        style_index=12, font_size=10, bold=True,
        align="Center", vertical_align="Middle",
    )

    return styles


def default_columns() -> list[ColumnDef]:
    """默认 7 列宽度定义 (v25: 对齐 .NET NmrTemplateGenerator)
    布局: 分类 | 教育内容 | 指导日期 | 教育对象 | 效果评价 | 评价日期 | 护士签名
    列宽总和 2130（匹配参考模板标准值，填满 A4 页面）
    """
    labels = ["分类", "教育内容", "指导日期", "教育对象", "效果评价", "评价日期", "护士签名"]
    widths = [95, 940, 260, 260, 258, 178, 139]  # 总和 2130
    return [ColumnDef(width=w, label=l) for w, l in zip(widths, labels)]


def default_spec() -> FormatSpec:
    """生成 v16 默认格式规格"""
    spec = FormatSpec()
    spec.styles = default_styles()
    spec.columns = default_columns()
    # 应用字体大小参数到对应样式（FontSize 单位 pt，不缩放）
    spec.styles[2].font_size = spec.document_title_font_size
    spec.styles[6].font_size = spec.body_font_size
    spec.styles[7].font_size = spec.body_font_size
    spec.styles[9].font_size = spec.header_font_size
    spec.styles[11].font_size = spec.category_font_size
    spec.styles[12].font_size = spec.category_font_size
    # 应用内边距（NIS 单位，渲染因子 ≈ 0.1pt/单位）
    # 10 NIS 单位 ≈ 1pt
    for si in [6, 11]:
        spec.styles[si].padding_left = int(spec.cell_padding_left * 10)
        spec.styles[si].padding_top = int(spec.cell_padding_top * 10)
        spec.styles[si].padding_bottom = int(spec.cell_padding_bottom * 10)
    return spec
