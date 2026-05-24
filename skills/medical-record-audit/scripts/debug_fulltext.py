#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试脚本：分析模板是否以其他形式包含标准数据元素
"""

import PyPDF2
import sys

# 设置Windows控制台UTF-8编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

pdf_path = r"D:\work\project\病历规范核查\待核查模板\入院记录(新生儿通用).pdf"

def analyze_template():
    """分析模板结构"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            full_text = ""
            for page in pdf_reader.pages:
                full_text += page.extract_text() + "\n"
        
        print("="*60)
        print("模板结构分析")
        print("="*60)
        
        # 显示全文结构
        print("\n【模板全文内容】")
        print(full_text)
        
        print("\n" + "="*60)
        print("模板内容长度:", len(full_text), "字符")
        print("="*60)
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)

if __name__ == '__main__':
    analyze_template()
