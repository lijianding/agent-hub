"""
DOC/DOCX → ExcelDocument 解析器
从 DOC 或 DOCX 文件中提取表格结构，转换为 ExcelDocument 格式
"""
from __future__ import annotations
import os
import re
from typing import Optional
from pathlib import Path

# PyMuPDF
try:
    import pymupdf
except ImportError:
    custom_path = r"C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages"
    if os.path.isdir(custom_path):
        import sys
        sys.path.insert(0, custom_path)
    import pymupdf


class ParsedCell:
    """解析出的单元格"""
    def __init__(self, text: str = "", row: int = 0, col: int = 0,
                 rowspan: int = 1, colspan: int = 1):
        self.text = text
        self.row = row
        self.col = col
        self.rowspan = rowspan
        self.colspan = colspan


class ParsedTable:
    """解析出的表格"""
    def __init__(self):
        self.cells: list[ParsedCell] = []
        self.row_count = 0
        self.col_count = 0
        self.title = ""  # 文档标题（从表格前提取）


class ParsedDocument:
    """解析出的文档"""
    def __init__(self):
        self.tables: list[ParsedTable] = []
        self.hospital_name = ""
        self.document_title = ""
        self.patient_info = ""
        self.footer_text = ""


class DocParser:
    """DOC/DOCX 文档解析器"""

    def parse_pdf(self, pdf_path: str) -> ParsedDocument:
        """解析 PDF 文件"""
        if not os.path.isfile(pdf_path):
            raise FileNotFoundError(f"找不到 PDF: {pdf_path}")

        doc = pymupdf.open(pdf_path)
        result = ParsedDocument()

        for page_idx in range(doc.page_count):
            page = doc[page_idx]

            # 1. 提取标题（页面上方大字号文本）
            if page_idx == 0:
                self._extract_header_info(page, result)

            # 2. 提取表格
            try:
                tables = page.find_tables()
                for table in tables.tables:
                    parsed_table = self._parse_pymupdf_table(table)
                    if parsed_table.row_count >= 3:  # 至少表头+1行内容+页脚
                        result.tables.append(parsed_table)
            except Exception as e:
                print(f"  表格提取失败 (页{page_idx+1}): {e}")

        doc.close()

        # 3. 提取页脚文本（最后一行合并单元格）
        if result.tables:
            self._extract_footer(result)

        return result

    def parse_docx(self, docx_path: str) -> ParsedDocument:
        """解析 DOCX 文件"""
        try:
            from docx import Document
        except ImportError:
            raise ImportError("需要安装 python-docx: pip install python-docx")

        if not os.path.isfile(docx_path):
            raise FileNotFoundError(f"找不到 DOCX: {docx_path}")

        doc = Document(docx_path)
        result = ParsedDocument()

        # 1. 提取标题（段落）
        for para in doc.paragraphs[:5]:
            text = para.text.strip()
            if not text:
                continue
            if not result.document_title:
                result.document_title = text
            elif "医院" in text or "中心" in text:
                result.hospital_name = text

        # 2. 提取表格
        for table in doc.tables:
            parsed_table = self._parse_docx_table(table)
            if parsed_table.row_count >= 3:
                result.tables.append(parsed_table)

        # 3. 提取页脚（最后一个段落）
        for para in reversed(doc.paragraphs):
            text = para.text.strip()
            if text and ("签名" in text or "日期" in text or "电话" in text):
                result.footer_text = text
                break

        return result

    def parse_doc(self, doc_path: str) -> ParsedDocument:
        """解析 DOC 文件（旧格式）— 通过 WPS COM 转为 DOCX 后解析"""
        output_dir = os.path.dirname(doc_path) or "."
        stem = Path(doc_path).stem
        docx_path = os.path.join(output_dir, f"{stem}.docx")

        # 尝试 WPS COM 转换
        try:
            import win32com.client
            wps = win32com.client.Dispatch('KWps.Application')
            wps.Visible = False
            doc = wps.Documents.Open(os.path.abspath(doc_path))
            doc.SaveAs(os.path.abspath(docx_path), FileFormat=16)  # 16 = docx
            doc.Close()
            wps.Quit()
            if os.path.isfile(docx_path):
                parsed = self.parse_docx(docx_path)
                os.remove(docx_path)  # 清理临时文件
                return parsed
        except ImportError:
            print("  pywin32 未安装，无法转换 .doc 文件")
        except Exception as e:
            print(f"  WPS COM 转换失败: {e}")

        raise ValueError(f"无法解析 DOC 文件: {doc_path}。请确保已安装 WPS Office 和 pywin32")

    def _extract_header_info(self, page, result: ParsedDocument):
        """从页面提取标题信息"""
        blocks = page.get_text("dict", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)["blocks"]

        # 找大字号文本作为标题
        title_candidates = []
        for block in blocks:
            if block["type"] != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span["text"].strip()
                    size = span["size"]
                    if size >= 16 and text:  # 大字号
                        title_candidates.append((size, text, span["bbox"][1]))

        # 按字号排序，取最大的
        title_candidates.sort(key=lambda x: (-x[0], x[2]))

        for size, text, y in title_candidates[:2]:
            if "医院" in text or "中心" in text or "卫生院" in text:
                result.hospital_name = text
            elif not result.document_title:
                result.document_title = text

    def _parse_pymupdf_table(self, table) -> ParsedTable:
        """解析 PyMuPDF 检测到的表格"""
        result = ParsedTable()
        result.row_count = table.row_count
        result.col_count = table.col_count

        # PyMuPDF 1.28+: table.extract() 返回 2D 文本列表
        # None 表示被 rowspan/colspan 覆盖的单元格
        data = table.extract()

        # 获取单元格 bbox（用于行列位置）
        # table.cells 是 bbox 元组列表
        cell_bboxes = table.cells if hasattr(table, 'cells') else []

        for row_idx, row_data in enumerate(data):
            for col_idx, cell_text in enumerate(row_data):
                if cell_text is None:
                    continue  # 跳过被合并覆盖的单元格

                # 清理文本：保留换行符（复选框选项需要）
                text = cell_text.replace("\r", "").strip()

                parsed_cell = ParsedCell(
                    text=text,
                    row=row_idx,
                    col=col_idx,
                    rowspan=1,  # PyMuPDF extract 已处理合并
                    colspan=1
                )
                result.cells.append(parsed_cell)

        # 检测 rowspan/colspan（通过 None 模式）
        self._detect_spans(data, result)

        return result

    def _detect_spans(self, data: list, result: ParsedTable):
        """从 None 模式检测 rowspan/colspan"""
        rows = len(data)
        cols = len(data[0]) if data else 0

        # 简单的列合并检测：同一行中连续 None 跟在有值的单元格后面
        for row_idx in range(rows):
            span_start = -1
            for col_idx in range(cols):
                cell = data[row_idx][col_idx] if col_idx < len(data[row_idx]) else None
                if cell is not None and cell.strip():
                    if span_start >= 0:
                        # 前面有 None，可能是 colspan
                        span_col = span_start
                        target_cell = next((c for c in result.cells
                                          if c.row == row_idx and c.col == span_col), None)
                        if target_cell:
                            target_cell.colspan = col_idx - span_start
                    span_start = -1
                elif cell is None and span_start < 0:
                    # 找到 None，可能是合并开始
                    # 往回找最后一个有值的单元格
                    for prev_col in range(col_idx - 1, -1, -1):
                        prev_cell = data[row_idx][prev_col] if prev_col < len(data[row_idx]) else None
                        if prev_cell is not None and prev_cell.strip():
                            span_start = prev_col
                            break

    def _parse_docx_table(self, table) -> ParsedTable:
        """解析 DOCX 表格"""
        result = ParsedTable()
        result.row_count = len(table.rows)
        result.col_count = len(table.columns) if table.rows else 0

        for row_idx, row in enumerate(table.rows):
            for col_idx, cell in enumerate(row.cells):
                text = cell.text.strip()
                text = text.replace("\r", "").replace("\n", " ").strip()

                # DOCX 不直接提供 rowspan/colspan，需要检测重复单元格
                parsed_cell = ParsedCell(
                    text=text,
                    row=row_idx,
                    col=col_idx,
                    rowspan=1,
                    colspan=1
                )
                result.cells.append(parsed_cell)

        return result

    def _extract_footer(self, result: ParsedDocument):
        """提取页脚文本（最后一行跨所有列的单元格）"""
        if not result.tables:
            return

        table = result.tables[0]
        if not table.cells:
            return

        # 找最后一行中 colspan 最大的单元格
        max_row = max(c.row for c in table.cells)
        last_row_cells = [c for c in table.cells if c.row >= max_row - 10]  # 容差

        for cell in last_row_cells:
            if cell.colspan >= table.col_count - 1:  # 几乎跨所有列
                result.footer_text = cell.text
                break


def parsed_doc_to_excel_document(parsed: ParsedDocument):
    """将 ParsedDocument 转换为 ExcelDocument 格式（供 XmlGenerator 使用）"""
    from xml_generator import ExcelDocument, CategoryInfo, EducationItem, FieldInfo

    doc = ExcelDocument()

    # 标题
    if parsed.hospital_name and parsed.document_title:
        doc.title = f"{parsed.hospital_name}\n{parsed.document_title}"
    elif parsed.document_title:
        doc.title = parsed.document_title
    else:
        doc.title = "护理记录"

    doc.name = doc.title

    # 患者信息字段（默认）
    doc.header_fields = [
        FieldInfo(label="床号：", key="STATIC.0019"),
        FieldInfo(label="姓名：", key="STATIC.0026"),
        FieldInfo(label="性别：", key="STATIC.0027"),
        FieldInfo(label="年龄：", key="STATIC.0028"),
        FieldInfo(label="病案号：", key="STATIC.0023"),
    ]

    # 页脚
    doc.footer_text = parsed.footer_text

    # 表格内容
    if not parsed.tables:
        return doc

    table = parsed.tables[0]

    # 识别表头行（第一行）
    header_cells = [c for c in table.cells if c.row == 0]
    headers = [c.text for c in sorted(header_cells, key=lambda x: x.col)]

    # 跳过表头行，从 row=1 开始处理内容
    content_cells = [c for c in table.cells if c.row >= 1]

    current_category = ""
    categories: dict[str, CategoryInfo] = {}
    seq_counter = 0  # 每个分类内序号重新计数

    for cell in content_cells:
        # 第 0 列：分类名（非空时更新当前分类）
        if cell.col == 0 and cell.text:
            # 跳过页脚（跨所有列的合并单元格）
            if cell.colspan >= table.col_count - 1:
                result.footer_text = cell.text
                continue

            if cell.text not in ("分类", "类型", "阶段"):
                current_category = cell.text
                seq_counter = 0  # 新分类，序号重置
                if current_category not in categories:
                    categories[current_category] = CategoryInfo(
                        name=current_category, items=[]
                    )

        # 第 1 列：教育内容
        elif cell.col == 1 and cell.text and current_category:
            # 跳过表头文字和复选框
            if cell.text in headers:
                continue
            if "□" in cell.text or "■" in cell.text:
                continue

            seq_counter += 1
            item = EducationItem(
                seq=seq_counter,
                content=cell.text
            )

            # 检查同行是否有复选框列（col 4=教育对象，col 5=效果评价）
            row_cells = [c for c in content_cells if c.row == cell.row]
            for rc in row_cells:
                if rc.col == 4 and rc.text and ("□" in rc.text or "■" in rc.text):
                    item.checkbox_target = rc.text.replace("\n", "\\n")
                elif rc.col == 5 and rc.text and ("□" in rc.text or "■" in rc.text):
                    item.checkbox_eval = rc.text.replace("\n", "\\n")

            categories[current_category].items.append(item)

    doc.categories = list(categories.values())

    # 计算总内容行数（用于 RowCount）
    doc.total_content_rows = sum(len(cat.items) for cat in doc.categories)

    return doc
