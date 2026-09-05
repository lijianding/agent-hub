#!/usr/bin/env python3
"""
NIS 护理文书模板导入管道 — CLI 入口

子命令:
  generate  从 Excel/DOC/DOCX 生成 XML
  preview   从 XML 生成 PNG 预览
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import subprocess
from pathlib import Path

# 确保 tool 目录在 path 中（支持从任意目录运行）
TOOL_DIR = os.path.dirname(os.path.abspath(__file__))
if TOOL_DIR not in sys.path:
    sys.path.insert(0, TOOL_DIR)

from format_spec import FormatSpec, default_spec
from xml_generator import XmlGenerator, parse_excel_via_dotnet, ExcelDocument
from doc_parser import DocParser, parsed_doc_to_excel_document


def cmd_generate(args):
    """从源文件生成 XML（自动识别 Excel/DOC/DOCX）"""
    source_path = args.source
    output_path = args.output
    ext = Path(source_path).suffix.lower()

    print(f"源文件: {source_path}")
    print(f"输出: {output_path}")

    # 加载 FormatSpec
    if args.spec and os.path.isfile(args.spec):
        with open(args.spec, "r", encoding="utf-8") as f:
            spec_data = json.load(f)
        spec = FormatSpec.from_dict(spec_data)
        print(f"FormatSpec: {args.spec}")
    else:
        spec = default_spec()
        print("使用默认 FormatSpec (v25)")

    # 根据文件类型选择解析方式
    if ext in (".xls", ".xlsx"):
        # Excel 文件 — 使用 .NET 解析
        doc = parse_excel_via_dotnet(source_path)
        print(f"分类: {len(doc.categories)}, 总行数: {doc.total_content_rows}")
    elif ext in (".doc", ".docx"):
        # DOC/DOCX 文件 — 使用 Python 解析
        parser = DocParser()
        if ext == ".docx":
            parsed = parser.parse_docx(source_path)
        else:
            parsed = parser.parse_doc(source_path)

        print(f"  标题: {parsed.document_title}")
        print(f"  医院: {parsed.hospital_name or '(未检测)'}")
        print(f"  表格数: {len(parsed.tables)}")

        if not parsed.tables:
            print("错误: 未检测到表格（段落型文档需手动构建 XML）")
            return 1

        doc = parsed_doc_to_excel_document(parsed)
        print(f"  分类数: {len(doc.categories)}")
    else:
        print(f"不支持的文件格式: {ext}")
        return 1

    # 生成 XML
    gen = XmlGenerator(spec)
    xml = gen.generate(doc)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"\nXML 生成成功: {output_path} ({len(xml)} bytes)")

    return 0


def cmd_preview(args):
    """从 XML 生成 PNG 预览（调用 dotnet preview）"""
    dotnet = r"C:\Program Files\dotnet\dotnet.exe"
    project = os.path.join(TOOL_DIR, "..", "dotnet", "NmrTemplateImport.csproj")

    print(f"XML: {args.xml}")
    print(f"输出: {args.output}")

    result = subprocess.run(
        [dotnet, "run", "--project", project, "-c", "Release", "--",
         "preview", args.xml, args.output],
        capture_output=True, text=True
    )

    if result.returncode == 0:
        print(f"预览生成成功: {args.output}")
    else:
        print(f"预览生成失败: {result.stderr}")
        return 1

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="NIS 护理文书模板导入管道",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python nmr_pipeline.py generate --source data.xls --output template.xml
  python nmr_pipeline.py generate --source document.docx --output template.xml
  python nmr_pipeline.py preview --xml template.xml --output preview.png
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # generate
    p_generate = subparsers.add_parser("generate", help="生成 XML（自动识别 Excel/DOC/DOCX）")
    p_generate.add_argument("--source", required=True, help="源文件路径（Excel/DOC/DOCX）")
    p_generate.add_argument("--output", "-o", required=True, help="输出 XML 路径")
    p_generate.add_argument("--spec", help="FormatSpec JSON 路径（可选）")

    # preview
    p_preview = subparsers.add_parser("preview", help="生成 PNG 预览")
    p_preview.add_argument("--xml", required=True, help="XML 文件路径")
    p_preview.add_argument("--output", "-o", required=True, help="输出 HTML 路径")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    commands = {
        "generate": cmd_generate,
        "preview": cmd_preview,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
