#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Debug script to check data element extraction
"""

import re
import os
import sys
from pathlib import Path

# Add current directory to path to import functions
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from audit import extract_text_from_pdf, extract_text_from_docx, extract_text_from_txt, extract_data_elements_from_template

# Paths
# 模板文件夹在项目根目录，不在medical-record-audit文件夹内
TEMPLATE_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "待核查模板")

print("=" * 60)
print("          数据元素提取调试")
print("=" * 60)

# Find template files
template_files = []
for filename in os.listdir(TEMPLATE_FOLDER):
    filepath = os.path.join(TEMPLATE_FOLDER, filename)
    if os.path.isfile(filepath):
        ext = os.path.splitext(filename)[1].lower()
        if ext in ['.pdf', '.docx', '.txt']:
            template_files.append(Path(filepath))

if not template_files:
    print(f"✗ 在 {TEMPLATE_FOLDER} 中未找到支持的模板文件")
    exit(1)

print(f"发现 {len(template_files)} 个模板文件")
print()

# Process each template
for template_file in template_files:
    print(f"处理文件: {template_file.name}")
    print("-" * 60)
    
    # Extract text
    if template_file.suffix.lower() == '.pdf':
        text = extract_text_from_pdf(template_file)
    elif template_file.suffix.lower() == '.docx':
        text = extract_text_from_docx(template_file)
    elif template_file.suffix.lower() == '.txt':
        text = extract_text_from_txt(template_file)
    else:
        print(f"✗ 不支持的文件格式: {template_file.suffix}")
        continue
    
    print(f"提取的文本长度: {len(text)} 字符")
    print()
    print("提取的文本预览:")
    print(text[:500] + "..." if len(text) > 500 else text)
    print()
    
    # Extract data elements
    elements = extract_data_elements_from_template(text)
    print(f"提取到 {len(elements)} 个数据元素:")
    print("-" * 60)
    
    # Sort elements for better readability
    sorted_elements = sorted(list(elements))
    for i, element in enumerate(sorted_elements, 1):
        print(f"{i:3d}. {element}")
    
    print()
    print("专门检查以下元素:")
    print(f"✓ '主诉' {'在' if '主诉' in elements else '不在'} 提取结果中")
    print(f"✓ '现病史' {'在' if '现病史' in elements else '不在'} 提取结果中")
    print(f"✓ '过去史' {'在' if '过去史' in elements else '不在'} 提取结果中")
    print(f"✓ '既往史' {'在' if '既往史' in elements else '不在'} 提取结果中")
    print()
    print("=" * 60)
    print()