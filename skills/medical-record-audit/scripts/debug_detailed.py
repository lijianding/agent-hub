#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
详细调试脚本，检查模板中的具体内容和元素识别情况
"""

import re
import os
import sys
from pathlib import Path

# 添加当前目录到路径以导入函数
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from audit import extract_text_from_pdf, extract_text_from_docx, extract_text_from_txt, extract_data_elements_from_template, check_element_found, ELEMENT_ALIASES

# 模板文件夹路径
# 模板文件夹在项目根目录，不在medical-record-audit文件夹内
TEMPLATE_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "待核查模板")

print("=" * 60)
print("          详细元素识别调试")
print("=" * 60)

# 查找模板文件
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

# 处理每个模板
for template_file in template_files:
    print(f"处理文件: {template_file.name}")
    print("-" * 60)
    
    # 提取文本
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
    
    # 显示完整文本
    print("模板完整文本:")
    print("-" * 80)
    print(text)
    print("-" * 80)
    print()
    
    # 提取数据元素
    elements = extract_data_elements_from_template(text)
    print(f"提取到 {len(elements)} 个数据元素:")
    print("-" * 80)
    
    # 排序元素以提高可读性
    sorted_elements = sorted(list(elements))
    for i, element in enumerate(sorted_elements, 1):
        print(f"{i:3d}. {element}")
    print("-" * 80)
    print()
    
    # 专门检查特定元素
    print("专门检查以下关键元素:")
    print("-" * 80)
    
    check_elements = [
        '初步诊断', '辅助检查', '体格检查', '诊断', '检查', '体检'
    ]
    
    for element in check_elements:
        # 检查是否直接提取到
        if element in elements:
            print(f"✓ '{element}' - 直接提取到")
        else:
            # 检查别名匹配
            alias_found = False
            for canonical_name, aliases in ELEMENT_ALIASES.items():
                # 检查规范名是否匹配
                if element == canonical_name:
                    for alias in aliases:
                        if alias in elements:
                            print(f"✓ '{element}' - 通过别名 '{alias}' 匹配")
                            alias_found = True
                            break
                # 检查别名是否匹配
                elif element in aliases:
                    if canonical_name in elements:
                        print(f"✓ '{element}' - 通过规范名 '{canonical_name}' 匹配")
                        alias_found = True
                        break
            
            if not alias_found:
                # 检查文本中是否包含相关词汇
                if element in text:
                    print(f"⚠ '{element}' - 在文本中存在但未被提取")
                else:
                    # 检查无空格版本
                    no_space_text = re.sub(r'\s+', '', text)
                    no_space_element = re.sub(r'\s+', '', element)
                    if no_space_element in no_space_text:
                        print(f"⚠ '{element}' - 在文本中以空格分隔形式存在但未被提取")
                    else:
                        print(f"✗ '{element}' - 在文本中未找到")
    
    print("-" * 80)
    print()
    
    # 检查常见的诊断和检查相关词汇
    print("检查诊断和检查相关词汇:")
    print("-" * 80)
    
    diagnosis_related = ['诊断', '检查', '体检', '查体', '化验', '检验', '影像']
    for word in diagnosis_related:
        count = text.count(word)
        if count > 0:
            print(f"✓ '{word}' - 在文本中出现 {count} 次")
        else:
            print(f"✗ '{word}' - 在文本中未出现")
    
    print("-" * 80)
    print()
    print("=" * 60)
    print()