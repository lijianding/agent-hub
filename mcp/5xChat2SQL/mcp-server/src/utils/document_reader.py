"""读取 5xChat2SQL 上传的文本和 DOCX 文档。"""

from __future__ import annotations

import os
import zipfile
from xml.etree import ElementTree


_WORD_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def read_document_text(file_path: str) -> str:
    """按扩展名读取文档；DOCX 使用标准库解析正文和表格文本。"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Document not found: {file_path}")

    if file_path.lower().endswith(".docx"):
        return _read_docx(file_path)

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def _read_docx(file_path: str) -> str:
    """按文档顺序提取段落/表格单元格，表格列使用制表符分隔。"""
    try:
        with zipfile.ZipFile(file_path) as archive:
            xml = archive.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as exc:
        raise ValueError(f"Invalid DOCX document: {file_path}") from exc

    root = ElementTree.fromstring(xml)
    body = root.find("w:body", _WORD_NS)
    if body is None:
        return ""

    lines = []
    for block in body:
        if block.tag == f"{{{_WORD_NS['w']}}}p":
            text = _element_text(block)
            if text:
                lines.append(text)
        elif block.tag == f"{{{_WORD_NS['w']}}}tbl":
            for row in block.findall("w:tr", _WORD_NS):
                cells = [_element_text(cell) for cell in row.findall("w:tc", _WORD_NS)]
                lines.append("\t".join(cells))
    return "\n".join(lines)


def _element_text(element) -> str:
    values = [node.text or "" for node in element.findall(".//w:t", _WORD_NS)]
    return " ".join("".join(values).split())
