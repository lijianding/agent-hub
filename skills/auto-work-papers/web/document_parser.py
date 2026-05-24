"""
Document text extraction for the auto-work-papers web UI.

The parser keeps dependencies light by using the standard library and the
packages already required by the skill. Heavier extractors are optional and
produce actionable errors when unavailable.
"""
from __future__ import annotations

import csv
import io
import json
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, List
from xml.etree import ElementTree

import openpyxl


TEXT_EXTENSIONS = {".txt", ".md", ".markdown", ".csv", ".tsv", ".json", ".log"}
OFFICE_EXTENSIONS = {".docx", ".xlsx", ".xlsm"}
PDF_EXTENSIONS = {".pdf"}
SUPPORTED_DOCUMENT_EXTENSIONS = TEXT_EXTENSIONS | OFFICE_EXTENSIONS | PDF_EXTENSIONS


@dataclass
class ParsedDocument:
    file_name: str
    extension: str
    text: str
    source_type: str = "text"
    parser: str = "plain-text"
    warnings: List[str] = field(default_factory=list)


def supported_format_groups() -> List[dict[str, str]]:
    return [
        {"label": "文本", "extensions": ".txt, .md, .markdown, .log"},
        {"label": "表格文本", "extensions": ".csv, .tsv"},
        {"label": "Office", "extensions": ".docx, .xlsx, .xlsm"},
        {"label": "PDF", "extensions": ".pdf"},
        {"label": "图片 OCR", "extensions": ".png, .jpg, .jpeg, .bmp, .tif, .tiff, .webp"},
        {"label": "音频转写", "extensions": ".mp3, .wav, .m4a, .aac, .flac, .ogg, .amr, .mp4"},
    ]


def parse_document(path: str, file_name: str | None = None) -> ParsedDocument:
    file_path = Path(path)
    name = file_name or file_path.name
    ext = file_path.suffix.lower()

    if ext in {".txt", ".md", ".markdown", ".log"}:
        return ParsedDocument(name, ext, _read_text(file_path), parser="plain-text")
    if ext in {".csv", ".tsv"}:
        text = _read_delimited(file_path, delimiter="\t" if ext == ".tsv" else ",")
        return ParsedDocument(name, ext, text, source_type="table", parser="csv")
    if ext == ".json":
        return ParsedDocument(name, ext, _read_json(file_path), parser="json")
    if ext == ".docx":
        return ParsedDocument(name, ext, _read_docx(file_path), parser="docx-zip")
    if ext in {".xlsx", ".xlsm"}:
        return ParsedDocument(name, ext, _read_xlsx(file_path), source_type="table", parser="openpyxl")
    if ext == ".pdf":
        return ParsedDocument(name, ext, _read_pdf(file_path), parser="pdf")

    supported = ", ".join(sorted(SUPPORTED_DOCUMENT_EXTENSIONS))
    raise ValueError(f"暂不支持 {ext or '无扩展名'} 文件。当前文档解析支持: {supported}")


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore").strip()


def _read_delimited(path: Path, delimiter: str) -> str:
    raw = _read_text(path)
    rows = list(csv.reader(io.StringIO(raw), delimiter=delimiter))
    return "\n".join("\t".join(cell.strip() for cell in row) for row in rows).strip()


def _read_json(path: Path) -> str:
    data = json.loads(_read_text(path) or "null")
    if isinstance(data, list):
        lines = []
        for item in data:
            if isinstance(item, dict):
                lines.append("\t".join(f"{key}:{value}" for key, value in item.items()))
            else:
                lines.append(str(item))
        return "\n".join(lines).strip()
    if isinstance(data, dict):
        return "\n".join(f"{key}: {value}" for key, value in data.items()).strip()
    return str(data or "").strip()


def _read_docx(path: Path) -> str:
    paragraphs: List[str] = []
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    for paragraph in root.findall(".//w:p", ns):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", ns)).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs).strip()


def _read_xlsx(path: Path, max_rows_per_sheet: int = 500) -> str:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    chunks: List[str] = []
    try:
        for ws in wb.worksheets:
            chunks.append(f"[{ws.title}]")
            for row_index, row in enumerate(ws.iter_rows(values_only=True), start=1):
                if row_index > max_rows_per_sheet:
                    chunks.append(f"... 已截断，{ws.title} 仅解析前 {max_rows_per_sheet} 行")
                    break
                values = [_stringify(value) for value in row]
                if any(values):
                    chunks.append("\t".join(values))
    finally:
        wb.close()
    return "\n".join(chunks).strip()


def _read_pdf(path: Path) -> str:
    text = _read_pdf_with_pymupdf(path)
    if text:
        return text
    text = _read_pdf_with_pypdf(path)
    if text:
        return text
    raise ValueError("PDF 解析需要安装 PyMuPDF(fitz) 或 pypdf。")


def _read_pdf_with_pymupdf(path: Path) -> str:
    try:
        import fitz

        doc = fitz.open(path)
        try:
            return "\n".join(page.get_text("text") for page in doc).strip()
        finally:
            doc.close()
    except Exception:
        return ""


def _read_pdf_with_pypdf(path: Path) -> str:
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    except Exception:
        return ""


def _stringify(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()
