"""
参数化 NIS XML 生成器
从 FormatSpec + Excel 数据生成 NmrDocTemplet XML
复刻 NmrTemplateGenerator.cs 的 XML 结构，但所有格式参数从 FormatSpec 读取
"""
from __future__ import annotations
import subprocess
import uuid
import json
import os
import sys
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, List
import re

from format_spec import FormatSpec, StyleDef, default_spec


# ──────────────────────────────────────────────
# 数据模型（从 Excel 解析的结果）
# ──────────────────────────────────────────────

@dataclass
class FieldInfo:
    label: str = ""
    key: str = ""


@dataclass
class EducationItem:
    seq: int = 0
    content: str = ""
    sub_lines: list = field(default_factory=list)
    checkbox_target: str = ""
    checkbox_eval: str = ""


@dataclass
class CategoryInfo:
    name: str = ""
    items: list = field(default_factory=list)  # List[EducationItem]


@dataclass
class ExcelDocument:
    title: str = ""
    name: str = ""
    header_fields: list = field(default_factory=list)  # List[FieldInfo]
    categories: list = field(default_factory=list)     # List[CategoryInfo]
    footer_text: str = ""
    total_content_rows: int = 0
    total_content_rows: int = 0


# ──────────────────────────────────────────────
# Excel 解析（通过 .NET 工具 subprocess）
# ──────────────────────────────────────────────

_DOTNET_PATH = r"C:\Program Files\dotnet\dotnet.exe"
_PROJECT_PATH = os.path.join(os.path.dirname(__file__), "..", "dotnet", "NmrTemplateImport.csproj")


def _find_dotnet() -> str:
    """查找 dotnet 可执行文件"""
    if os.path.isfile(_DOTNET_PATH):
        return _DOTNET_PATH
    # 尝试 PATH
    for path in os.environ.get("PATH", "").split(os.pathsep):
        candidate = os.path.join(path, "dotnet.exe")
        if os.path.isfile(candidate):
            return candidate
    return _DOTNET_PATH


def _find_project() -> str:
    """查找 .NET 项目文件"""
    if os.path.isfile(_PROJECT_PATH):
        return _PROJECT_PATH
    # 搜索上级目录
    base = os.path.dirname(__file__)  # tool/python/
    candidate = os.path.join(base, "..", "dotnet", "NmrTemplateImport.csproj")
    if os.path.isfile(candidate):
        return candidate
    return _PROJECT_PATH


def parse_excel_via_dotnet(excel_path: str) -> ExcelDocument:
    """通过 .NET 工具解析 Excel 文件"""
    dotnet = _find_dotnet()
    project = _find_project()

    # 用 dump 命令获取原始数据
    result = subprocess.run(
        [dotnet, "run", "--project", project, "-c", "Release", "--", "dump", excel_path],
        capture_output=True, text=True, timeout=120
    )

    if result.returncode != 0:
        raise RuntimeError(f".NET dump 失败:\n{result.stderr}")

    return _parse_dump_output(result.stdout)


def _parse_dump_output(output: str) -> ExcelDocument:
    """解析 dump 命令输出为 ExcelDocument"""
    doc = ExcelDocument()
    lines = output.split("\n")

    current_row = -1
    current_category = ""
    all_items = []      # 当前分类的所有 items（跨行累积）
    current_item = None  # 当前正在构建的 EducationItem

    def save_current_item():
        """保存当前 item 到 all_items
        v19: 增强过滤，防止空行/伪空行进入 XML（解决"表格空白行"问题）
        条件：content 非空 且 去除序号/空白/标点后长度 >= 2
        """
        nonlocal current_item
        if current_item is not None and current_item.content:
            # 去除序号前缀（"1." "1、" "10." 等）和空白
            cleaned = re.sub(r'^\d+[.、．]\s*', '', current_item.content).strip()
            # 去除常见占位符
            cleaned = cleaned.replace('□', '').replace('■', '').replace('☐', '').strip()
            if len(cleaned) >= 2:  # 至少 2 个有效字符才算有效内容
                all_items.append(current_item)
        current_item = None

    def save_category():
        """保存当前分类到 doc.categories"""
        if current_category and all_items:
            doc.categories.append(CategoryInfo(name=current_category, items=list(all_items)))

    for line in lines:
        line_stripped = line.strip()

        # 匹配行头: === Row N ===
        row_match = re.match(r"=== Row (\d+) ===", line_stripped)
        if row_match:
            # 不保存 item（item 可能还有后续子内容行）
            current_row = int(row_match.group(1))
            continue

        # 匹配单元格: ColN: [text]
        col_match = re.match(r"Col(\d+): \[(.*?)\]$", line_stripped)
        if not col_match or current_row < 0:
            continue

        col_idx = int(col_match.group(1))
        col_text = col_match.group(2)

        if current_row == 0 and col_idx == 0:
            doc.title = col_text.replace("\\n", "\n")
            doc.name = doc.title
        elif current_row == 1 and col_idx == 0:
            doc.header_fields = _parse_header_fields(col_text)
        elif current_row >= 3:
            # 清理文本
            cleaned = col_text.replace("\\n", "\n").replace("\\r", "").strip()

            if col_idx == 0 and cleaned and not all(c in '□■ \n' for c in cleaned):
                # 新分类行：保存前一个分类（如果不同），重置 items
                save_current_item()
                if current_category and current_category != re.sub(r'(?<=[一-鿿])\s+(?=[一-鿿])', '', cleaned):
                    save_category()
                    all_items.clear()
                current_item = None
                # 清理中文间的空格（如"入   院   宣   教" → "入院宣教"）
                current_category = re.sub(r'(?<=[一-鿿])\s+(?=[一-鿿])', '', cleaned)

            elif col_idx == 1 and cleaned:
                # 主内容行：保存前一个 item（仅当有内容时），开始新的
                save_current_item()

                match = re.match(r"^(\d+)[.、．]\s*(.*)", cleaned, re.DOTALL)
                if match:
                    seq = int(match.group(1))
                    content = match.group(2).strip().replace("\n", "")
                else:
                    seq = len(all_items) + 1
                    content = cleaned.strip().replace("\n", "")

                current_item = EducationItem(seq=seq, content=content)

            elif col_idx == 2 and cleaned and current_item is not None:
                # 子内容
                current_item.sub_lines.append(
                    cleaned.replace("\r", "").replace("\n", "").strip()
                )
            elif col_idx == 4 and cleaned and current_item is not None:
                # 教育对象复选框
                current_item.checkbox_target = cleaned.replace("\r", "").strip()
            elif col_idx == 5 and cleaned and current_item is not None:
                # 效果评价复选框
                current_item.checkbox_eval = cleaned.replace("\r", "").strip()

    # 保存最后的 item 和分类
    save_current_item()
    save_category()

    # 计算总行数
    doc.total_content_rows = sum(len(cat.items) for cat in doc.categories)

    # 页脚文本
    for line in reversed(lines):
        line_stripped = line.strip()
        col_match = re.match(r"Col0: \[(.*?)\]$", line_stripped)
        if col_match and "签名" in col_match.group(1):
            doc.footer_text = col_match.group(1)
            break

    return doc


def _parse_header_fields(text: str) -> list:
    """解析患者信息文本"""
    fields = []
    field_map = [
        ("病案号", "STATIC.0023"),
        ("床号", "STATIC.0019"),
        ("姓名", "STATIC.0026"),
        ("性别", "STATIC.0027"),
        ("年龄", "STATIC.0028"),
    ]
    found = []
    for label, key in field_map:
        idx = text.find(label)
        if idx >= 0:
            found.append((idx, label, key))

    for _, label, key in sorted(found):
        fields.append(FieldInfo(label=label, key=key))

    return fields


# ──────────────────────────────────────────────
# XML 生成
# ──────────────────────────────────────────────

class XmlGenerator:
    """参数化 XML 生成器"""

    def __init__(self, spec: FormatSpec = None):
        self.spec = spec or default_spec()

    def generate(self, doc: ExcelDocument, template_id: str = None, now: str = None) -> str:
        """生成完整的 NmrDocTemplet XML"""
        if template_id is None:
            template_id = str(uuid.uuid4()).upper()
        if now is None:
            now = datetime.now().strftime("%Y%m%d%H:%M:%S")

        # 构建 WinningEmrDocument XML
        emr_xml = self._build_winning_emr_document(doc)

        sb = []
        sb.append('<?xml version="1.0" encoding="utf-8"?>')
        sb.append('<NmrDocTemplet xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">')
        sb.append(f'  <Bldm>{template_id}</Bldm>')
        sb.append('  <Bljhm />')
        sb.append('  <Sfyg>false</Sfyg>')
        sb.append('  <Sfxz>false</Sfxz>')
        sb.append('  <Sfsc>false</Sfsc>')
        sb.append(f'  <Name>{self._escape(doc.name)}</Name>')
        sb.append('  <Fldm />')
        sb.append('  <Flmc />')
        sb.append('  <Jlzt>1</Jlzt>')
        sb.append('  <Pxxh>0</Pxxh>')
        sb.append(f'  <Cjsj>{now}</Cjsj>')
        sb.append('  <Cjczyh>00</Cjczyh>')
        sb.append('  <Sxcs>1</Sxcs>')
        sb.append('  <Sfbzbm>false</Sfbzbm>')
        sb.append('  <BLLX>3</BLLX>')
        sb.append(f'  <MXHS>{1 + doc.total_content_rows + 1}</MXHS>')
        sb.append(f'  <Content>{self._escape(emr_xml)}</Content>')
        sb.append('</NmrDocTemplet>')
        sb.append('/**************************************************/')
        sb.append(emr_xml)

        return '\n'.join(sb)

    def _build_winning_emr_document(self, doc: ExcelDocument) -> str:
        """构建 WinningEmrDocument XML"""
        sb = []
        sb.append('<WinningEmrDocument>')
        sb.append('  <DocumentInfo />')

        # v25: Header 包含医院名称 + 文档标题 + 患者信息（对齐 .NET 生成器结构）
        sb.append('  <Header>')
        sb.append('    <Elements>')

        # 提取医院名称和文档标题
        hospital_name = ""
        document_title = doc.title
        nl_idx = doc.title.find('\n')
        if nl_idx > 0:
            hospital_name = self._clean_text(doc.title[:nl_idx])
            document_title = self._clean_text(doc.title[nl_idx+1:])

        # 医院名称（最上面）
        if hospital_name:
            sb.append(f'      <StringElement ElementType="String" StyleIndex="0" Text="{self._escape(hospital_name)}" />')
            sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')

        # 文档标题
        sb.append(f'      <StringElement ElementType="String" StyleIndex="2" Text="{self._escape(document_title)}" />')
        sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="3" IsLineBreak="False" />')

        # 患者信息字段
        patient_fields = [
            ("床号：", "STATIC.0019", "床号"),
            ("姓名：", "STATIC.0026", "姓名"),
            ("性别：", "STATIC.0027", "性别"),
            ("年龄：", "STATIC.0028", "年龄"),
            ("病案号：", "STATIC.0023", "病案号"),
            ("诊断：", "STATIC.0086", "诊断"),
        ]
        for label, key, name in patient_fields:
            fid = str(uuid.uuid4())
            sb.append(f'      <StringElement ElementType="String" StyleIndex="5" Text="{self._escape(label)}" />')
            sb.append(f'      <TextElement ElementType="InputText" StyleIndex="5" Id="{fid}" Key="{key}" Name="{self._escape(name)}" BackgroundText="{self._escape(name)}" PDADisplayName="{self._escape(name)}" Deleteable="True" EnableHighlight="True" VisibleExpressions="All" EnableValueValidate="False" Print="True" ReadOnly="True" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" UserEditable="True" ExpressionMode="0" stringTyp="Single" IsDefaultCurrentTime="False">')
            sb.append(f'        <ElementValueBinding BindDataName="{key}" BindDataType="SystemData" AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />')
            sb.append('        <ElementVisibleCondition />')
            sb.append('        <ElementDataValidateStyle Required="False" ValueType="String" MaxLength="0" MinLength="0" MaxValue="0" MinValue="0" DateTimeMaxValue="0001-01-01 00:00:00" DateTimeMinValue="0001-01-01 00:00:00" DataValidateStyleValueType="Text" CheckMinValue="False" ContentVersion="0" MaxDecimalDigits="0" CheckDecimalDigits="False" CheckMaxValue="False" BinaryLength="False" />')
            sb.append('        <ElementDisplayFormat DataType="String" />')
            sb.append('        <ElementPropertyExpressions />')
            sb.append('      </TextElement>')

        # 患者信息段落结尾用 SI=1（Left）
        sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append('    </Elements>')
        sb.append('  </Header>')

        # Body: 仅表格（标题已移至 Header）
        col_count = len(self.spec.columns)  # v25: 7 列
        content_row_count = doc.total_content_rows
        row_count = 1 + content_row_count + 1  # 表头 + 内容 + Footer

        sb.append('  <Body>')
        sb.append('    <Elements>')

        # v25: 标题已移至 Header，Body 直接从表格开始
        sb.append(f'      <TableElement ElementType="Table" StyleIndex="5" Name="表格" Deleteable="False" EnableHighlight="False" EnableValueValidate="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowCount="{row_count}" ColumnCount="{col_count}" AllowUserToResizeRows="True" AllowUserToResizeColumns="True" CompressOwnerLineSpacing="False" IsTransverseTable="True" IsEvaluateTable="False" WinHeaderRowsCount="1" Id="table1" PrintVisibility="True">')
        sb.append('        <Rows>')

        # 表头行
        self._write_header_row(sb)

        # 内容行
        for cat in doc.categories:
            for i, item in enumerate(cat.items):
                self._write_content_row(sb, cat, i, item)

        # Footer 行
        self._write_footer_row(sb, doc.footer_text)

        sb.append('        </Rows>')

        # 列宽定义
        self._write_column_widths(sb)

        sb.append('      </TableElement>')
        sb.append('    </Elements>')
        sb.append('  </Body>')

        # Footer
        sb.append('  <Footer>')
        sb.append('    <Elements>')
        sb.append('      <PageNumberElement ElementType="PageNumber" StyleIndex="4" FormatString="第 [%PageIndex%] 页" AutoHeight="False" />')
        sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="3" IsLineBreak="False" />')
        sb.append('    </Elements>')
        sb.append('  </Footer>')

        # ContentStyles
        self._write_content_styles(sb)

        # PageSettings
        self._write_page_settings(sb)

        # CheckAndApprove
        sb.append('  <CheckAndApprove>')
        sb.append('    <Comments />')
        sb.append('    <UserHistories />')
        sb.append('  </CheckAndApprove>')

        sb.append('</WinningEmrDocument>')

        return '\n'.join(sb)

    def _write_title_section(self, sb: list, doc: ExcelDocument):
        """v25: 写入标题区域（医院名称 + 文档标题），居中对齐
        医院名称改用 StringElement（与 .NET v25 一致，确保 NIS 居中渲染）"""
        hospital_name = ""
        document_title = doc.title
        nl_idx = doc.title.find('\n')
        if nl_idx > 0:
            hospital_name = self._clean_text(doc.title[:nl_idx])
            document_title = self._clean_text(doc.title[nl_idx+1:])

        if hospital_name:
            # v25: 改用 StringElement（与文档标题相同渲染路径，SI=0 Align=Center 确保居中）
            sb.append(f'      <StringElement ElementType="String" StyleIndex="0" Text="{self._escape(hospital_name)}" />')
            sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')

        sb.append(f'      <StringElement ElementType="String" StyleIndex="2" Text="{self._escape(document_title)}" />')
        sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="3" IsLineBreak="True" />')

    def _write_header_row(self, sb: list):
        """写入表头行（7 列：分类 | 教育内容 | 指导日期 | 教育对象 | 效果评价 | 评价日期 | 护士签名）
        v25: Cell SI=9（有边框，形成表格网格）+ StringElement SI=12（无边框，粗体居中）
        这样 Cell 边框形成表格线，文字本身无边框
        """
        indent = "          "
        headers = ["分类", "教育内容", "指导日期", "教育对象", "效果评价", "评价日期", "护士签名"]
        sb.append(f'{indent}<ElementTableRow Height="0" HeaderRow="True">')
        sb.append(f'{indent}  <Cells>')
        for h in headers:
            # Cell SI=9（有边框，Center），Alignment=1（Center 兜底）
            sb.append(f'{indent}    <ElementTableCell ElementType="Cell" StyleIndex="9" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="1" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
            sb.append(f'{indent}      <Elements>')
            # v25: 内部文字用 SI=12（无边框，粗体居中）→ 文字无边框
            sb.append(f'{indent}        <StringElement ElementType="String" StyleIndex="12" Text="{self._escape(h)}" />')
            sb.append(f'{indent}        <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
            sb.append(f'{indent}      </Elements>')
            sb.append(f'{indent}    </ElementTableCell>')
        sb.append(f'{indent}  </Cells>')
        sb.append(f'{indent}</ElementTableRow>')

    def _write_content_row(self, sb: list, cat: CategoryInfo, item_index: int, item: EducationItem):
        """写入内容行（7 列：分类 | 教育内容 | 指导日期 | 教育对象 | 效果评价 | 评价日期 | 护士签名）
        v25: 去掉序号列，对齐 .NET 生成器
        """
        indent = "          "
        is_first = (item_index == 0)

        sb.append(f'{indent}<ElementTableRow Height="0" HeaderRow="False">')
        sb.append(f'{indent}  <Cells>')

        # Col 0: 分类名（RowSpan 合并）
        if is_first:
            item_count = len(cat.items)
            sb.append(f'{indent}    <ElementTableCell ElementType="Cell" StyleIndex="11" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="{item_count}" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
            sb.append(f'{indent}      <Elements>')
            sb.append(f'{indent}        <StringElement ElementType="String" StyleIndex="12" Text="{self._escape(cat.name)}" />')
            sb.append(f'{indent}        <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
            sb.append(f'{indent}      </Elements>')
            sb.append(f'{indent}    </ElementTableCell>')
        else:
            self._write_empty_cell(sb, "6", "4", indent + "    ")

        # Col 1: 教育内容（显式左对齐 Alignment=0）
        self._write_multiline_content_cell(sb, item, indent + "    ")

        # Col 2: 指导日期（DateTime 控件）
        self._write_datetime_cell(sb, indent + "    ")

        # Col 3: 教育对象复选框
        self._write_checkbox_cell(sb, item.checkbox_target, indent + "    ")

        # Col 4: 效果评价复选框
        self._write_checkbox_cell(sb, item.checkbox_eval, indent + "    ")

        # Col 5: 评价日期（DateTime 控件）
        self._write_datetime_cell(sb, indent + "    ")

        # Col 6: 护士签名（Signature 控件）
        self._write_signature_cell(sb, indent + "    ")

        sb.append(f'{indent}  </Cells>')
        sb.append(f'{indent}</ElementTableRow>')

    def _write_footer_row(self, sb: list, label: str):
        """写入页脚行（ColSpan=7 对齐 7 列）"""
        indent = "          "
        if not label or not label.strip():
            label = "患者家属签名：            联系电话：                   出院日期：    年   月   日"

        sb.append(f'{indent}<ElementTableRow Height="0" HeaderRow="False">')
        sb.append(f'{indent}  <Cells>')
        sb.append(f'{indent}    <ElementTableCell ElementType="Cell" StyleIndex="6" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="1" ColSpan="7" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
        sb.append(f'{indent}      <Elements>')
        sb.append(f'{indent}        <StringElement ElementType="String" StyleIndex="7" Text="{self._escape(label)}" />')
        sb.append(f'{indent}        <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append(f'{indent}      </Elements>')
        sb.append(f'{indent}    </ElementTableCell>')
        sb.append(f'{indent}  </Cells>')
        sb.append(f'{indent}</ElementTableRow>')

    def _write_column_widths(self, sb: list):
        """写入列宽定义"""
        indent = "        "
        sb.append(f'{indent}<Columns>')
        for col in self.spec.columns:
            sb.append(f'{indent}  <ElementTableColumn Width="{int(col.width)}" />')
        sb.append(f'{indent}</Columns>')

    def _write_multiline_content_cell(self, sb: list, item: EducationItem, indent: str):
        """写入多行内容单元格（v17: 显式 Alignment=0 左对齐，与原始文档格式一致）"""
        sb.append(f'{indent}<ElementTableCell ElementType="Cell" StyleIndex="6" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
        sb.append(f'{indent}  <Elements>')

        # 主内容（不含序号，左对齐）
        sb.append(f'{indent}    <StringElement ElementType="String" StyleIndex="7" Text="{self._escape(item.content)}" />')

        # 子内容
        for sub in item.sub_lines:
            sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="3" IsLineBreak="True" />')
            sb.append(f'{indent}    <StringElement ElementType="String" StyleIndex="7" Text="{self._escape(sub)}" />')

        sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append(f'{indent}  </Elements>')
        sb.append(f'{indent}</ElementTableCell>')

    def _write_seq_cell(self, sb: list, seq_num: int, indent: str):
        """写入序号单元格（居中显示）"""
        text = str(seq_num) if seq_num > 0 else ""
        sb.append(f'{indent}<ElementTableCell ElementType="Cell" StyleIndex="6" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="1" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
        sb.append(f'{indent}  <Elements>')
        sb.append(f'{indent}    <StringElement ElementType="String" StyleIndex="7" Text="{self._escape(text)}" />')
        sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append(f'{indent}  </Elements>')
        sb.append(f'{indent}</ElementTableCell>')

    def _write_checkbox_cell(self, sb: list, checkbox_text: str, indent: str):
        """写入复选框单元格 — 独立 CheckElement（对齐 Excel 导入效果）"""
        sb.append(f'{indent}<ElementTableCell ElementType="Cell" StyleIndex="6" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None" VerticalAlign="Middle">')
        sb.append(f'{indent}  <Elements>')

        if checkbox_text:
            lines = [l.strip() for l in checkbox_text.replace('\\n', '\n').split('\n') if l.strip()]
            for line in lines:
                option = line.replace("□", "").replace("■", "").replace("☐", "").strip()
                if not option:
                    continue
                cb_id = str(uuid.uuid4())
                # 每个选项：文字 + 独立复选框
                sb.append(f'{indent}    <StringElement ElementType="String" StyleIndex="7" Text="{self._escape(option)} " />')
                sb.append(f'{indent}    <CheckElement ElementType="CheckBox" StyleIndex="7" Id="{cb_id}" Key="STATIC.CHECKBOX" Name="{self._escape(option)}" BackgroundText="{self._escape(option)}" PDADisplayName="{self._escape(option)}" Deleteable="True" EnableHighlight="False" VisibleExpressions="All" EnableValueValidate="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" CheckDisplayStyle="CheckBox" CheckAline="TextLeft" Checked="False">')
                sb.append(f'{indent}      <ElementPropertyExpressions />')
                sb.append(f'{indent}    </CheckElement>')

        sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="8" IsLineBreak="False" />')
        sb.append(f'{indent}  </Elements>')
        sb.append(f'{indent}</ElementTableCell>')

    def _write_empty_cell(self, sb: list, cell_style: str, para_style: str, indent: str):
        """写入空单元格"""
        sb.append(f'{indent}<ElementTableCell ElementType="Cell" StyleIndex="{cell_style}" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
        sb.append(f'{indent}  <Elements>')
        sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="{para_style}" IsLineBreak="False" />')
        sb.append(f'{indent}  </Elements>')
        sb.append(f'{indent}</ElementTableCell>')

    def _write_datetime_cell(self, sb: list, indent: str):
        """写入日期时间单元格（时间选择控件，v17：参考 儿科入院护理评估记录单）
        每个单元格用独立 UUID 和 Key（SJY.1.1000.1/2），NIS 运行时用户可点击选日期
        """
        cell_id = str(uuid.uuid4())
        sb.append(f'{indent}<ElementTableCell ElementType="Cell" StyleIndex="6" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
        sb.append(f'{indent}  <Elements>')
        sb.append(f'{indent}    <TextElement ElementType="DateTime" StyleIndex="7" Id="{cell_id}" Key="SJY.1.1000.3" Name="日期时间" BackgroundText="日期时间" PDADisplayName="日期时间" Deleteable="True" EnableHighlight="True" VisibleExpressions="All" EnableValueValidate="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" UserEditable="False" ExpressionMode="0" stringTyp="Single" IsDefaultCurrentTime="False">')
        sb.append(f'{indent}      <ElementValueBinding BindDataName="SJY.1.1000.3" BindDataType="SystemData" AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />')
        sb.append(f'{indent}      <ElementDisplayFormat DataType="String" Format="yyyy-MM-dd" />')
        sb.append(f'{indent}      <ElementPropertyExpressions />')
        sb.append(f'{indent}    </TextElement>')
        sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append(f'{indent}  </Elements>')
        sb.append(f'{indent}</ElementTableCell>')

    def _write_signature_cell(self, sb: list, indent: str):
        """写入签名单元格（签名采集控件，v17：参考 出院评估与指导(互联互通)）
        每个单元格用独立 UUID，NIS 运行时弹出签名面板
        """
        sig_id = str(uuid.uuid4())
        sb.append(f'{indent}<ElementTableCell ElementType="Cell" StyleIndex="6" Deleteable="False" EnableHighlight="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="0" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" RowSpan="1" ColSpan="1" ContentReadonly="Inherit" EnableValueValidate="False" AcceptChildElementTypes2="All" SlantSplitLineStyle="None" AutoFixFontSizeMode="None">')
        sb.append(f'{indent}  <Elements>')
        sb.append(f'{indent}    <SignatureElement ElementType="Signature" StyleIndex="7" Id="{sig_id}" Key="STATIC.6000.001" Name="护士签名" BackgroundText="护士签名" PDADisplayName="护士签名" Deleteable="True" EnableHighlight="True" EnableValueValidate="False" Print="True" ReadOnly="True" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" SignatureType="None" IsHorizontal="False" IsShowGrade="False" IsShowPic="False" PicWidth="0" PicHeight="0" IsHealthEduSign="False">')
        sb.append(f'{indent}      <ElementValueBinding BindDataName="STATIC.6000.001" BindDataType="SystemData" AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />')
        sb.append(f'{indent}      <SignatureList />')
        sb.append(f'{indent}    </SignatureElement>')
        sb.append(f'{indent}    <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append(f'{indent}  </Elements>')
        sb.append(f'{indent}</ElementTableCell>')

    def _write_content_styles(self, sb: list):
        """写入 ContentStyles"""
        sb.append('  <ContentStyles>')

        # Default style (SI=-1)
        ds = self.spec.styles.get(-1, StyleDef(style_index=-1))
        sb.append(f'    <DefaultStyle StyleIndex="-1" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="{ds.font_name}" FontSize="{int(ds.font_size)}" Italic="{_bool(ds.italic)}" Underline="{_bool(ds.underline)}" Strikeout="False" Bold="{_bool(ds.bold)}" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="{ds.align}" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="{ds.line_spacing_style}" VerticalAlign="{ds.vertical_align}" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        sb.append('    <Styles>')

        for si in sorted(self.spec.styles.keys()):
            if si < 0:
                continue
            s = self.spec.styles[si]
            border_attrs = _border_attrs(s)
            padding_attrs = f'PaddingLeft="{int(s.padding_left)}" PaddingTop="{int(s.padding_top)}" PaddingRight="{int(s.padding_right)}" PaddingBottom="{int(s.padding_bottom)}"'

            sb.append(f'      <Style StyleIndex="{si}" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="{s.font_name}" FontSize="{int(s.font_size)}" Italic="{_bool(s.italic)}" Underline="{_bool(s.underline)}" Strikeout="False" Bold="{_bool(s.bold)}" Superscript="False" Subscript="False" Spacing="0" {border_attrs} BorderWidth="{int(s.border_width)}" BorderStyle="Solid" BorderSpacing="0" {padding_attrs} Align="{s.align}" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="{s.line_spacing_style}" VerticalAlign="{s.vertical_align}" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        sb.append('    </Styles>')
        sb.append('  </ContentStyles>')

    def _write_page_settings(self, sb: list):
        """写入 PageSettings"""
        p = self.spec.page
        sb.append(f'  <PageSettings Landscape="False" PaperKind="{p.paper_kind}" LeftMargin="{int(p.left_margin)}" TopMargin="{int(p.top_margin)}" RightMargin="{int(p.right_margin)}" BottomMargin="{int(p.bottom_margin)}" HeaderDistance="{int(p.header_distance)}" FooterDistance="{int(p.footer_distance)}" PaperHeight="{p.paper_height}" PaperWidth="{p.paper_width}" EnableHeaderFooter="True" HeaderFooterDifferentFirstPage="False" />')

    @staticmethod
    def _escape(text: str) -> str:
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

    @staticmethod
    def _clean_text(text: str) -> str:
        return text.replace("\r", "").replace("\n", "").replace("\t", " ").strip()


def _bool(v: bool) -> str:
    return "True" if v else "False"


def _border_attrs(s: StyleDef) -> str:
    parts = []
    for side in ["Left", "Top", "Right", "Bottom"]:
        attr = f"Border{side}"
        val = getattr(s, f"border_{side.lower()}", False)
        parts.append(f'{attr}="{_bool(val)}"')
        parts.append(f'{attr}Color="Black"')
        parts.append(f'{attr}ColorHtml="Black"')
    return " ".join(parts)


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="参数化 NIS XML 生成器")
    parser.add_argument("--excel", required=True, help="Excel 文件路径")
    parser.add_argument("--output", required=True, help="输出 XML 路径")
    parser.add_argument("--spec", help="FormatSpec JSON 文件路径（可选，使用默认 v14）")
    args = parser.parse_args()

    # 加载 FormatSpec
    if args.spec and os.path.isfile(args.spec):
        with open(args.spec, "r", encoding="utf-8") as f:
            spec_data = json.load(f)
        spec = FormatSpec.from_dict(spec_data)
    else:
        spec = default_spec()

    # 解析 Excel
    doc = parse_excel_via_dotnet(args.excel)

    # 生成 XML
    gen = XmlGenerator(spec)
    xml = gen.generate(doc)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"XML 生成成功: {args.output} ({len(xml)} bytes)")
