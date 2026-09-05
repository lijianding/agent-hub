#!/usr/bin/env python3
"""
段落型文档式病历 XML 生成器
从 DOC/DOCX 生成段落型 NmrDocTemplet XML（告知书/同意书/须知类）
保留字体、字号、粗体、对齐、页面尺寸、页边距等格式信息
"""
from __future__ import annotations
import os
import re
import sys
import uuid
from dataclasses import dataclass, field
from typing import Optional, List
from pathlib import Path


# ──────────────────────────────────────────────
# 数据模型
# ──────────────────────────────────────────────

@dataclass
class FormattedRun:
    """格式化的文本段（run）"""
    text: str = ""
    font_name: str = "仿宋"
    font_size_pt: float = 14.0
    bold: bool = False
    italic: bool = False
    underline: bool = False


@dataclass
class FormattedParagraph:
    """格式化的段落"""
    text: str = ""
    runs: List[FormattedRun] = field(default_factory=list)
    alignment: Optional[str] = None  # LEFT / CENTER / RIGHT / JUSTIFY / None
    is_title: bool = False
    is_heading: bool = False
    style_name: str = "Normal"


@dataclass
class PageLayout:
    """页面布局"""
    width_emu: int = 7560310   # A4 默认
    height_emu: int = 10692130
    left_emu: int = 899795
    right_emu: int = 899795
    top_emu: int = 914400
    bottom_emu: int = 914400


@dataclass
class ParsedParagraphDocument:
    """解析后的段落型文档"""
    paragraphs: List[FormattedParagraph] = field(default_factory=list)
    hospital_name: str = ""
    document_title: str = ""
    page_layout: PageLayout = field(default_factory=PageLayout)


# ──────────────────────────────────────────────
# DOC/DOCX 解析（保留格式信息）
# ──────────────────────────────────────────────

def emu_to_pt(emu: int) -> float:
    """EMU → pt (914400 EMU = 1 inch = 72 pt)"""
    return round(emu / 12700, 1)


def emu_to_nis(emu: int) -> int:
    """EMU → NIS 单位 (1 NIS unit = 0.01 inch = 9144 EMU)
    与参考模板一致: A4 = 827x1169 (即 8.27x11.69 inch)
    """
    return max(1, round(emu / 9144))


def parse_doc_with_format(doc_path: str) -> ParsedParagraphDocument:
    """解析 DOC 文件（通过 WPS COM 转 DOCX 后解析，保留格式）"""
    if not os.path.isfile(doc_path):
        raise FileNotFoundError(f"找不到文件: {doc_path}")

    ext = os.path.splitext(doc_path)[1].lower()

    if ext == '.doc':
        return _parse_doc_via_wps(doc_path)
    elif ext == '.docx':
        return _parse_docx_with_format(doc_path)
    else:
        raise ValueError(f"不支持的文件格式: {ext}")


def _parse_doc_via_wps(doc_path: str) -> ParsedParagraphDocument:
    """通过 WPS COM 将 .doc 转为 .docx 后解析"""
    output_dir = os.path.dirname(doc_path) or "."
    stem = Path(doc_path).stem
    docx_path = os.path.join(output_dir, f"{stem}_nmr_temp.docx")

    try:
        import win32com.client
        wps = win32com.client.Dispatch('KWps.Application')
        wps.Visible = False
        doc = wps.Documents.Open(os.path.abspath(doc_path))
        doc.SaveAs(os.path.abspath(docx_path), FileFormat=16)
        doc.Close()
        wps.Quit()

        if not os.path.isfile(docx_path):
            raise RuntimeError("WPS COM 转换失败: 未生成 DOCX 文件")

        result = _parse_docx_with_format(docx_path)
        return result
    except ImportError:
        raise RuntimeError("pywin32 未安装，无法转换 .doc 文件。请运行: pip install pywin32")
    except Exception as e:
        raise RuntimeError(f"WPS COM 转换失败: {e}")
    finally:
        if os.path.isfile(docx_path):
            try:
                os.remove(docx_path)
            except OSError:
                pass


def _parse_docx_with_format(docx_path: str) -> ParsedParagraphDocument:
    """解析 DOCX 文件，提取段落和格式信息"""
    try:
        from docx import Document
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        raise RuntimeError("python-docx 未安装。请运行: pip install python-docx")

    doc = Document(docx_path)
    result = ParsedParagraphDocument()

    # 1. 提取页面设置（从第一个 section）
    if doc.sections:
        section = doc.sections[0]
        result.page_layout = PageLayout(
            width_emu=int(section.page_width) if section.page_width else 7560310,
            height_emu=int(section.page_height) if section.page_height else 10692130,
            left_emu=int(section.left_margin) if section.left_margin else 899795,
            right_emu=int(section.right_margin) if section.right_margin else 899795,
            top_emu=int(section.top_margin) if section.top_margin else 914400,
            bottom_emu=int(section.bottom_margin) if section.bottom_margin else 914400,
        )

    # 2. 提取段落（含格式）
    align_map = {
        WD_ALIGN_PARAGRAPH.LEFT: "LEFT",
        WD_ALIGN_PARAGRAPH.CENTER: "CENTER",
        WD_ALIGN_PARAGRAPH.RIGHT: "RIGHT",
        WD_ALIGN_PARAGRAPH.JUSTIFY: "JUSTIFY",
    } if hasattr(WD_ALIGN_PARAGRAPH, 'JUSTIFY') else {
        WD_ALIGN_PARAGRAPH.LEFT: "LEFT",
        WD_ALIGN_PARAGRAPH.CENTER: "CENTER",
        WD_ALIGN_PARAGRAPH.RIGHT: "RIGHT",
    }

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue

        fp = FormattedParagraph()
        fp.text = text
        fp.style_name = para.style.name if para.style else "Normal"

        # 对齐方式
        if para.alignment is not None and para.alignment in align_map:
            fp.alignment = align_map[para.alignment]

        # 判断是否为标题
        if fp.style_name and 'Heading' in fp.style_name:
            fp.is_heading = True
            fp.is_title = True
            if not result.document_title:
                result.document_title = text
            elif not result.hospital_name:
                # 如果之前已有标题，则当前为医院名或副标题
                if "医院" in text or "中心" in text or "卫生院" in text:
                    result.hospital_name = text
                else:
                    # 已有标题，新的可能是副标题，保持原文档顺序
                    pass
        elif fp.alignment == "CENTER":
            # 居中的段落可能是标题
            for run in para.runs:
                if run.font.size and run.font.size >= 200000:  # >= 15.7pt
                    fp.is_title = True
                    break

        # 提取 runs（保留格式）
        for run in para.runs:
            fr = FormattedRun()
            fr.text = run.text
            fr.bold = bool(run.font.bold) if run.font.bold is not None else False
            fr.italic = bool(run.font.italic) if run.font.italic is not None else False
            fr.underline = bool(run.font.underline) if run.font.underline is not None else False

            # 字体名
            if run.font.name:
                fr.font_name = run.font.name
            else:
                fr.font_name = "仿宋"

            # 字号 (EMU → pt)
            if run.font.size:
                fr.font_size_pt = emu_to_pt(run.font.size)
            else:
                fr.font_size_pt = 14.0  # 默认 14pt（四号）

            fp.runs.append(fr)

        # 如果段落没有 runs 但有文本，创建一个默认 run
        if not fp.runs and fp.text:
            fp.runs.append(FormattedRun(text=fp.text))

        result.paragraphs.append(fp)

    # 3. 智能识别医院名称和文档标题
    if not result.hospital_name or not result.document_title:
        _detect_title_info(result)

    return result


def _detect_title_info(result: ParsedParagraphDocument):
    """智能识别医院名称和文档标题"""
    title_candidates = []
    hospital_candidates = []

    for i, p in enumerate(result.paragraphs[:5]):  # 只检查前 5 个段落
        if p.alignment == "CENTER" or p.is_heading:
            if "医院" in p.text or "中心" in p.text or "卫生院" in p.text:
                hospital_candidates.append((i, p.text))
            else:
                title_candidates.append((i, p.text))

    if hospital_candidates:
        result.hospital_name = hospital_candidates[0][1]
    if title_candidates:
        result.document_title = title_candidates[0][1]

    # 情况 1: 只找到标题但没找到医院名 → 从标题中拆分
    if not result.hospital_name and result.document_title:
        _try_split_hospital_title(result, result.document_title)
    # 情况 2: 医院名和标题相同（合二为一） → 拆分
    elif result.hospital_name and result.hospital_name == result.document_title:
        _try_split_hospital_title(result, result.hospital_name)


def _try_split_hospital_title(result: ParsedParagraphDocument, text: str):
    """尝试从合并文本中拆分医院名和文档标题
    如 "临沭县人民医院重症医学科入科须知" → 医院="临沭县人民医院", 标题="重症医学科入科须知"
    """
    for keyword in ["医院", "中心", "卫生院"]:
        idx = text.find(keyword)
        if idx >= 0:
            end = idx + len(keyword)
            rest = text[end:]
            if rest and not rest[0].isspace():
                result.hospital_name = text[:end]
                result.document_title = rest
                return


# ──────────────────────────────────────────────
# 患者信息字段检测
# ──────────────────────────────────────────────

# 已知的患者信息字段映射: (标签文本, Key, 名称)
PATIENT_FIELDS = [
    ("科室", "STATIC.0014", "科室"),
    ("病区", "STATIC.0017", "病区"),
    ("床号", "STATIC.0019", "床号"),
    ("姓名", "STATIC.0026", "姓名"),
    ("性别", "STATIC.0027", "性别"),
    ("年龄", "STATIC.0028", "年龄"),
    ("病案号", "STATIC.0023", "病案号"),
    ("住院号", "STATIC.0021", "住院号"),
    ("诊断", "STATIC.0086", "诊断"),
]


def detect_patient_info_fields(para_text: str) -> List[dict]:
    """检测段落中的患者信息字段，返回字段列表"""
    found = []
    for label, key, name in PATIENT_FIELDS:
        idx = para_text.find(label)
        if idx >= 0:
            found.append({"label": label, "key": key, "name": name, "pos": idx})
    return sorted(found, key=lambda x: x["pos"])


def build_patient_info_elements(para_text: str, fields: List[dict], escape_fn) -> List[dict]:
    """
    将含患者信息的段落拆分为 XML 元素序列
    返回 list of dict: {type: "string"|"input", ...}
    """
    elements = []
    pos = 0

    for f in fields:
        label = f["label"]
        key = f["key"]
        name = f["name"]
        idx = para_text.find(label, pos)
        if idx < 0:
            continue

        # 字段前的文本
        if idx > pos:
            prefix = para_text[pos:idx]
            if prefix.strip():
                elements.append({"type": "string", "text": prefix})

        # 字段标签 + 输入控件
        # 标签文本包含 "：" 后缀
        colon_pos = para_text.find("：", idx)
        if colon_pos >= 0 and colon_pos < idx + len(label) + 3:
            label_with_colon = para_text[idx:colon_pos + 1]
            elements.append({"type": "string", "text": label_with_colon})
        else:
            elements.append({"type": "string", "text": label + "："})

        field_id = str(uuid.uuid4())
        elements.append({
            "type": "input",
            "key": key,
            "name": name,
            "id": field_id,
        })

        # 跳过标签文本
        pos = colon_pos + 1 if colon_pos >= 0 and colon_pos < idx + len(label) + 3 else idx + len(label)

    # 剩余文本
    if pos < len(para_text):
        remaining = para_text[pos:]
        if remaining.strip():
            elements.append({"type": "string", "text": remaining})

    return elements


# ──────────────────────────────────────────────
# 签名/日期区域检测
# ──────────────────────────────────────────────

SIGNATURE_PATTERNS = [
    r"谈话.*签名",
    r"护士签名",
    r"医务人员签名",
    r"患者.*家属签名",
    r"患者或家属签名",
    r"签名[:：]",
    r"与患者关系",
]

DATE_PATTERNS = [
    r"签名日期",
    r"日期[:：]",
    r"\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日",
]


def is_signature_line(text: str) -> bool:
    """判断段落是否为签名行"""
    for pat in SIGNATURE_PATTERNS:
        if re.search(pat, text):
            return True
    return False


def contains_date_pattern(text: str) -> bool:
    """判断段落是否包含日期格式"""
    for pat in DATE_PATTERNS:
        if re.search(pat, text):
            return True
    return False


def split_signature_line(text: str) -> List[dict]:
    """
    将签名行拆分为文本+控件序列
    如: "谈话护士签名：             签名日期：   年   月   日   时  分"
    → [string("谈话护士签名："), signature, string("  签名日期："), datetime]
    """
    elements = []

    # 检测签名部分
    sig_match = re.search(r'((?:谈话|护士|医务人员|患者.*?家属|).*签名)\s*[：:]', text)
    if sig_match:
        sig_label = sig_match.group(0)
        elements.append({"type": "string", "text": sig_label})
        elements.append({"type": "signature"})

        remaining = text[sig_match.end():]
    else:
        remaining = text

    # 检测日期部分
    date_match = re.search(r'(签名日期|日期)\s*[：:]\s*(.*)', remaining)
    if date_match:
        date_label = date_match.group(1) + "："
        date_value = date_match.group(2)

        # 日期前的间距文本
        pre_space = remaining[:date_match.start()]
        if pre_space.strip():
            elements.append({"type": "string", "text": pre_space})

        elements.append({"type": "string", "text": date_label})
        elements.append({"type": "datetime"})
    else:
        # 没有日期，剩余文本直接输出
        if remaining.strip():
            elements.append({"type": "string", "text": remaining})

    return elements


# ──────────────────────────────────────────────
# XML 生成
# ──────────────────────────────────────────────

class ParagraphXmlGenerator:
    """段落型文档 XML 生成器 — 保留源文件格式"""

    def __init__(self, hospital_name: str = None):
        self.hospital_name = hospital_name
        # 动态样式表：font_signature → style_index
        self._style_registry = {}
        self._next_style_idx = 10
        self._styles = {}  # idx → StyleDef dict

    def generate(self, doc: ParsedParagraphDocument,
                 template_id: str = None, now: str = None) -> str:
        """生成完整的 NmrDocTemplet XML"""
        if template_id is None:
            template_id = str(uuid.uuid4()).upper()
        if now is None:
            from datetime import datetime
            now = datetime.now().strftime("%Y%m%d%H:%M:%S")

        emr_xml = self._build_emr_document(doc)

        doc_name = doc.document_title or "护理文书"

        sb = []
        sb.append('<?xml version="1.0" encoding="utf-8"?>')
        sb.append('<NmrDocTemplet xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">')
        sb.append(f'  <Bldm>{template_id}</Bldm>')
        sb.append('  <Bljhm />')
        sb.append('  <Sfyg>false</Sfyg>')
        sb.append('  <Sfxz>false</Sfxz>')
        sb.append('  <Sfsc>false</Sfsc>')
        sb.append(f'  <Name>{self._esc(doc_name)}</Name>')
        sb.append('  <Fldm />')
        sb.append('  <Flmc />')
        sb.append('  <Jlzt>1</Jlzt>')
        sb.append('  <Pxxh>0</Pxxh>')
        sb.append(f'  <Cjsj>{now}</Cjsj>')
        sb.append('  <Cjczyh>00</Cjczyh>')
        sb.append('  <Sxcs>1</Sxcs>')
        sb.append('  <Sfbzbm>false</Sfbzbm>')
        sb.append('  <BLLX>0</BLLX>')
        sb.append('  <MXHS>0</MXHS>')
        sb.append('</NmrDocTemplet>')
        sb.append('/**************************************************/')
        sb.append(emr_xml)

        return '\n'.join(sb)

    def _build_emr_document(self, doc: ParsedParagraphDocument) -> str:
        """构建 WinningEmrDocument XML"""
        sb = []
        sb.append('<WinningEmrDocument>')
        sb.append('  <DocumentInfo />')

        # ── Header ──
        sb.append('  <Header>')
        sb.append('    <Elements>')

        hospital_id = str(uuid.uuid4())
        sb.append(f'      <TextElement ElementType="InputText" StyleIndex="0" Id="{hospital_id}" Key="STATIC.0001" Name="当前医院名称" BackgroundText="当前医院名称" PDADisplayName="当前医院名称" Deleteable="True" EnableHighlight="True" VisibleExpressions="All" EnableValueValidate="False" Print="True" ReadOnly="True" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="1" DataType="0" UserEditable="True" ExpressionMode="0" stringTyp="Single" IsDefaultCurrentTime="False">')
        sb.append('        <ElementValueBinding BindDataName="STATIC.0001" BindDataType="SystemData" AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />')
        sb.append('        <ElementVisibleCondition />')
        sb.append('        <ElementDataValidateStyle Required="False" ValueType="String" MaxLength="0" MinLength="0" MaxValue="0" MinValue="0" DateTimeMaxValue="0001-01-01 0:00:00" DateTimeMinValue="0001-01-01 0:00:00" DataValidateStyleValueType="Text" CheckMinValue="False" ContentVersion="0" MaxDecimalDigits="0" CheckDecimalDigits="False" CheckMaxValue="False" BinaryLength="False" />')
        sb.append('        <ElementDisplayFormat DataType="String" />')
        sb.append('        <ElementPropertyExpressions />')
        sb.append('      </TextElement>')
        sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="3" IsLineBreak="False" />')

        # 文档标题（如果有，且不在 Body 中重复）
        if doc.document_title:
            sb.append(f'      <StringElement ElementType="String" StyleIndex="2" Text="{self._esc(doc.document_title)}" />')
            sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="3" IsLineBreak="False" />')

        sb.append('    </Elements>')
        sb.append('  </Header>')

        # ── Body ──
        sb.append('  <Body>')
        sb.append('    <Elements>')

        # 收集已识别的标题段落索引（避免在 Body 中重复）
        title_indices = set()
        for i, p in enumerate(doc.paragraphs[:5]):
            if p.is_title or p.is_heading:
                title_indices.add(i)
            elif p.alignment == "CENTER" and p.runs and p.runs[0].font_size_pt >= 15:
                title_indices.add(i)

        # 跳过标题段落，处理正文
        body_paras = [(i, p) for i, p in enumerate(doc.paragraphs) if i not in title_indices]

        for idx, (para_idx, para) in enumerate(body_paras):
            is_last = (idx == len(body_paras) - 1)
            self._write_paragraph(sb, para, is_last)

        sb.append('    </Elements>')
        sb.append('  </Body>')

        # ── Footer ──
        sb.append('  <Footer>')
        sb.append('    <Elements>')
        sb.append('      <PageNumberElement ElementType="PageNumber" StyleIndex="2" FormatString="第[%PageIndex%]页" AutoHeight="False" />')
        sb.append('      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="1" IsLineBreak="False" />')
        sb.append('    </Elements>')
        sb.append('  </Footer>')

        # ── ContentStyles ──
        self._write_content_styles(sb, doc)

        # ── PageSettings ──
        self._write_page_settings(sb, doc)

        sb.append('  <CheckAndApprove>')
        sb.append('    <Comments />')
        sb.append('    <UserHistories />')
        sb.append('  </CheckAndApprove>')

        sb.append('</WinningEmrDocument>')
        return '\n'.join(sb)

    def _write_paragraph(self, sb: list, para: FormattedParagraph, is_last: bool):
        """写入单个段落"""
        text = para.text.strip()
        if not text:
            return

        # 获取段落的主格式（从第一个 run 取）
        main_run = para.runs[0] if para.runs else FormattedRun(text=text)

        # 检测患者信息字段
        fields = detect_patient_info_fields(text)
        if fields:
            elements = build_patient_info_elements(text, fields, self._esc)
            for elem in elements:
                if elem["type"] == "string":
                    si = self._get_or_create_style(
                        font_name=main_run.font_name,
                        font_size=main_run.font_size_pt,
                        bold=main_run.bold,
                        align=para.alignment or "LEFT",
                    )
                    ws_attr = self._whitespace_attr(elem["text"])
                    sb.append(f'      <StringElement ElementType="String" StyleIndex="{si}" Text="{self._esc(elem["text"])}"{ws_attr} />')
                elif elem["type"] == "input":
                    si = self._get_or_create_style(
                        font_name=main_run.font_name,
                        font_size=main_run.font_size_pt,
                        bold=False,
                        align="LEFT",
                    )
                    sb.append(self._text_element_xml(
                        elem["id"], elem["key"], elem["name"],
                        si, bind_data=True
                    ))
            # 段落结尾标记
            para_si = self._get_para_style_index(para)
            sb.append(f'      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="{para_si}" IsLineBreak="False" />')
            return

        # 检测签名行
        if is_signature_line(text):
            sig_elements = split_signature_line(text)
            for elem in sig_elements:
                if elem["type"] == "string":
                    si = self._get_or_create_style(
                        font_name=main_run.font_name,
                        font_size=main_run.font_size_pt,
                        bold=main_run.bold,
                        align=para.alignment or "LEFT",
                    )
                    ws_attr = self._whitespace_attr(elem["text"])
                    sb.append(f'      <StringElement ElementType="String" StyleIndex="{si}" Text="{self._esc(elem["text"])}"{ws_attr} />')
                elif elem["type"] == "signature":
                    si = self._get_or_create_style(
                        font_name=main_run.font_name,
                        font_size=main_run.font_size_pt,
                        bold=False,
                        align="LEFT",
                    )
                    sb.append(self._signature_element_xml(si))
                elif elem["type"] == "datetime":
                    si = self._get_or_create_style(
                        font_name=main_run.font_name,
                        font_size=main_run.font_size_pt,
                        bold=False,
                        align="LEFT",
                    )
                    sb.append(self._datetime_element_xml(si))
            para_si = self._get_para_style_index(para)
            sb.append(f'      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="{para_si}" IsLineBreak="False" />')
            return

        # 普通段落
        # 如果段落有多个不同格式的 run，分别输出
        if len(para.runs) > 1:
            self._write_multi_run_paragraph(sb, para)
        else:
            # 单格式段落
            si = self._get_or_create_style(
                font_name=main_run.font_name,
                font_size=main_run.font_size_pt,
                bold=main_run.bold,
                align=para.alignment or "LEFT",
            )
            ws_attr = self._whitespace_attr(text)
            sb.append(f'      <StringElement ElementType="String" StyleIndex="{si}" Text="{self._esc(text)}"{ws_attr} />')

        # 段落结尾标记
        if not is_last:
            para_si = self._get_para_style_index(para)
            sb.append(f'      <ParagraphFlagElement ElementType="ParagraphFlag" StyleIndex="{para_si}" IsLineBreak="False" />')

    def _write_multi_run_paragraph(self, sb: list, para: FormattedParagraph):
        """写入多格式段落（不同 run 有不同字体/粗体）"""
        for run in para.runs:
            if not run.text.strip():
                continue
            si = self._get_or_create_style(
                font_name=run.font_name,
                font_size=run.font_size_pt,
                bold=run.bold,
                align=para.alignment or "LEFT",
            )
            ws_attr = self._whitespace_attr(run.text)
            sb.append(f'      <StringElement ElementType="String" StyleIndex="{si}" Text="{self._esc(run.text)}"{ws_attr} />')

    def _get_or_create_style(self, font_name: str, font_size: float,
                             bold: bool, align: str) -> int:
        """获取或创建样式索引"""
        key = (font_name, round(font_size, 1), bold, align)
        if key in self._style_registry:
            return self._style_registry[key]

        idx = self._next_style_idx
        self._next_style_idx += 1

        self._style_registry[key] = idx
        self._styles[idx] = {
            "font_name": font_name,
            "font_size": round(font_size),
            "bold": bold,
            "align": align,
            "italic": False,
            "underline": False,
            "line_spacing_style": "SpaceSingle",
            "vertical_align": "Top",
        }
        return idx

    def _get_para_style_index(self, para: FormattedParagraph) -> int:
        """获取段落标记的 StyleIndex"""
        # SI=1 用于段落标记（SpaceSingle，Left）
        return 1

    def _whitespace_attr(self, text: str) -> str:
        """计算前导空格数，生成 WhiteSpaceLength 属性"""
        spaces = 0
        for ch in text:
            if ch == ' ':
                spaces += 1
            elif ch == '\t':
                spaces += 4
            else:
                break
        if spaces > 0:
            return f' WhiteSpaceLength="{spaces}"'
        return ""

    def _text_element_xml(self, elem_id: str, key: str, name: str,
                          si: int, bind_data: bool = False) -> str:
        """生成 InputText TextElement XML"""
        lines = []
        lines.append(f'      <TextElement ElementType="InputText" StyleIndex="{si}" Id="{elem_id}" Key="{key}" Name="{self._esc(name)}" BackgroundText="{self._esc(name)}" PDADisplayName="{self._esc(name)}" Deleteable="True" EnableHighlight="True" VisibleExpressions="All" EnableValueValidate="False" Print="True" ReadOnly="True" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" UserEditable="True" ExpressionMode="0" stringTyp="Single" IsDefaultCurrentTime="False">')
        if bind_data:
            lines.append(f'        <ElementValueBinding BindDataName="{key}" BindDataType="SystemData" AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />')
        lines.append('        <ElementVisibleCondition />')
        lines.append('        <ElementDataValidateStyle Required="False" ValueType="String" MaxLength="0" MinLength="0" MaxValue="0" MinValue="0" DateTimeMaxValue="0001-01-01 0:00:00" DateTimeMinValue="0001-01-01 0:00:00" DataValidateStyleValueType="Text" CheckMinValue="False" ContentVersion="0" MaxDecimalDigits="0" CheckDecimalDigits="False" CheckMaxValue="False" BinaryLength="False" />')
        lines.append('        <ElementDisplayFormat DataType="String" />')
        lines.append('        <ElementPropertyExpressions />')
        lines.append('      </TextElement>')
        return '\n'.join(lines)

    def _signature_element_xml(self, si: int) -> str:
        """生成 SignatureElement XML"""
        sig_id = str(uuid.uuid4())
        lines = []
        lines.append(f'      <SignatureElement ElementType="Signature" StyleIndex="{si}" Id="{sig_id}" Key="STATIC.6000.046" Name="护士签名" BackgroundText="护士签名" PDADisplayName="护士签名" Deleteable="True" EnableHighlight="True" EnableValueValidate="False" Print="True" ReadOnly="True" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" SignatureType="None" IsHorizontal="False" IsShowGrade="False" IsShowPic="False" PicWidth="0" PicHeight="0" IsHealthEduSign="False">')
        lines.append('        <ElementValueBinding BindDataName="STATIC.6000.046" BindDataType="SystemData" AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />')
        lines.append('        <SignatureList />')
        lines.append('      </SignatureElement>')
        return '\n'.join(lines)

    def _datetime_element_xml(self, si: int) -> str:
        """生成 DateTime TextElement XML"""
        dt_id = str(uuid.uuid4())
        lines = []
        lines.append(f'      <TextElement ElementType="DateTime" StyleIndex="{si}" Id="{dt_id}" Key="SJY.1.1000.3" Code="DE09.00.053.00" Name="签名日期时间" BackgroundText="签名日期" PDADisplayName="签名日期时间" Deleteable="True" EnableHighlight="True" VisibleExpressions="All" EnableValueValidate="False" Print="True" ReadOnly="False" MustInput="False" GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0" Alignment="0" DataType="0" UserEditable="False" ExpressionMode="0" stringTyp="Single" IsDefaultCurrentTime="False">')
        lines.append('        <ElementDisplayFormat DataType="String" Format="yyyy-MM-dd HH:mm" />')
        lines.append('        <ElementPropertyExpressions />')
        lines.append('      </TextElement>')
        return '\n'.join(lines)

    def _write_content_styles(self, sb: list, doc: ParsedParagraphDocument):
        """写入 ContentStyles"""
        sb.append('  <ContentStyles>')

        # 默认样式 SI=-1
        sb.append('    <DefaultStyle StyleIndex="-1" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="仿宋" FontSize="14" Italic="False" Underline="False" Strikeout="False" Bold="False" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="Left" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="SpaceSingle" VerticalAlign="Top" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        sb.append('    <Styles>')

        # SI=0: 医院名称（20pt 宋体 粗体 Center — 页眉居中显示）
        sb.append('      <Style StyleIndex="0" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="宋体" FontSize="20" Italic="False" Underline="False" Strikeout="False" Bold="True" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="Center" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="SpaceSingle" VerticalAlign="Top" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        # SI=1: 段落标记（Left — Body 正文段落默认左对齐）
        sb.append('      <Style StyleIndex="1" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="仿宋" FontSize="14" Italic="False" Underline="False" Strikeout="False" Bold="False" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="Left" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="SpaceSingle" VerticalAlign="Top" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        # SI=2: 文档标题（20pt 宋体 粗体 Center）
        sb.append('      <Style StyleIndex="2" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="宋体" FontSize="20" Italic="False" Underline="False" Strikeout="False" Bold="True" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="Center" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="SpaceSingle" VerticalAlign="Top" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        # SI=3: 页眉段落标记（Center — Header 段落居中显示）
        sb.append('      <Style StyleIndex="3" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="宋体" FontSize="14" Italic="False" Underline="False" Strikeout="False" Bold="False" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="Center" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="SpaceSingle" VerticalAlign="Top" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        # SI=3~9: 保留空位（与表格型模板兼容）

        # 动态注册的样式
        for idx in sorted(self._styles.keys()):
            s = self._styles[idx]
            align_str = {"LEFT": "Left", "CENTER": "Center", "RIGHT": "Right", "JUSTIFY": "Left"}.get(s["align"], "Left")
            line_spacing = s.get("line_spacing_style", "SpaceSingle")
            sb.append(f'      <Style StyleIndex="{idx}" BackgroundColorHtml="Transparent" ColorHtml="Black" FontName="{s["font_name"]}" FontSize="{int(s["font_size"])}" Italic="{_bool(s.get("italic", False))}" Underline="{_bool(s.get("underline", False))}" Strikeout="False" Bold="{_bool(s["bold"])}" Superscript="False" Subscript="False" Spacing="0" BorderLeft="False" BorderLeftColor="Black" BorderLeftColorHtml="Black" BorderTop="False" BorderTopColor="Black" BorderTopColorHtml="Black" BorderRight="False" BorderRightColor="Black" BorderRightColorHtml="Black" BorderBottom="False" BorderBottomColor="Black" BorderBottomColorHtml="Black" BorderWidth="0" BorderStyle="Solid" BorderSpacing="0" PaddingLeft="0" PaddingTop="0" PaddingRight="0" PaddingBottom="0" Align="{align_str}" SpacingBeforeParagraph="0" SpacingAfterParagraph="0" LineSpacing="0" LineSpacingStyle="{line_spacing}" VerticalAlign="{s.get("vertical_align", "Top")}" FirstLineIndent="0" LeftIndent="0" GridLineType="None" CommentIndex="-1" CreatorIndex="-1" DeleterIndex="-1" CharacterCircleStylesEnum="None" />')

        sb.append('    </Styles>')
        sb.append('  </ContentStyles>')

    def _write_page_settings(self, sb: list, doc: ParsedParagraphDocument):
        """写入 PageSettings（从源文件读取页面尺寸和边距）"""
        p = doc.page_layout

        # EMU → NIS 单位
        left = emu_to_nis(p.left_emu)
        top = emu_to_nis(p.top_emu)
        right = emu_to_nis(p.right_emu)
        bottom = emu_to_nis(p.bottom_emu)
        width = emu_to_nis(p.width_emu)
        height = emu_to_nis(p.height_emu)

        sb.append(f'  <PageSettings Landscape="False" PaperKind="Custom" LeftMargin="{left}" TopMargin="{top}" RightMargin="{right}" BottomMargin="{bottom}" HeaderDistance="50" FooterDistance="50" PaperHeight="{height}" PaperWidth="{width}" EnableHeaderFooter="True" HeaderFooterDifferentFirstPage="False" />')

    @staticmethod
    def _esc(text: str) -> str:
        """XML 转义"""
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _bool(v: bool) -> str:
    return "True" if v else "False"


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="段落型文档式病历 XML 生成器")
    parser.add_argument("--source", required=True, help="DOC/DOCX 文件路径")
    parser.add_argument("--output", required=True, help="输出 XML 路径")
    args = parser.parse_args()

    print(f"源文件: {args.source}")

    # 解析
    doc = parse_doc_with_format(args.source)
    print(f"  医院: {doc.hospital_name or '(未检测)'}")
    print(f"  标题: {doc.document_title or '(未检测)'}")
    print(f"  段落数: {len(doc.paragraphs)}")
    print(f"  页面: {doc.page_layout.width_emu}x{doc.page_layout.height_emu} EMU")
    print(f"  边距: L={emu_to_nis(doc.page_layout.left_emu)} T={emu_to_nis(doc.page_layout.top_emu)} R={emu_to_nis(doc.page_layout.right_emu)} B={emu_to_nis(doc.page_layout.bottom_emu)} NIS")

    # 生成 XML
    gen = ParagraphXmlGenerator()
    xml = gen.generate(doc)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"\nXML 生成成功: {args.output} ({len(xml)} bytes)")
