#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试脚本：查看PDF提取的文本内容
"""

import PyPDF2
import os
import sys
import re

# 设置Windows控制台UTF-8编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

# 路径
pdf_path = r"D:\work\project\病历规范核查\待核查模板\入院记录(新生儿通用).pdf"

def extract_and_show_text():
    """提取PDF文本并显示"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            full_text = ""
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                full_text += text + "\n"
                print(f"\n{'='*60}")
                print(f"第 {page_num + 1} 页内容:")
                print('='*60)
                print(text[:2000])  # 显示前2000字符
                if len(text) > 2000:
                    print("... (内容过长，已截断)")
        
        # 分析提取到的数据元素
        print("\n" + "="*60)
        print("数据元素分析:")
        print("="*60)
        
        data_elements = set()
        
        # Pattern 1: 花括号 {数据元}
        braced_pattern = r'\{([^}]+)\}'
        matches = re.findall(braced_pattern, full_text)
        for match in matches:
            data_elements.add(match.strip())
        print(f"\n花括号模式找到 {len(matches)} 个匹配:")
        for m in matches[:20]:
            print(f"  - {m}")
        
        # Pattern 2: 标题后跟冒号
        heading_pattern = r'([^\s:：]{1,20})[：:]'
        matches = re.findall(heading_pattern, full_text)
        for match in matches:
            data_elements.add(match.strip())
        print(f"\n冒号模式找到 {len(matches)} 个匹配 (显示前30个):")
        for m in matches[:30]:
            print(f"  - '{m}'")
        
        # Pattern 3: 多个空格后的内容
        spaced_pattern = r'([^\s:：]{1,20})\s{2,}'
        matches = re.findall(spaced_pattern, full_text)
        for match in matches:
            data_elements.add(match.strip())
        print(f"\n空格模式找到 {len(matches)} 个匹配 (显示前30个):")
        for m in matches[:30]:
            print(f"  - '{m}'")
        
        # 查找可能的中文字符串（2-10个中文字符）
        chinese_pattern = r'[\u4e00-\u9fa5]{2,10}'
        chinese_matches = re.findall(chinese_pattern, full_text)
        print(f"\n中文词汇找到 {len(chinese_matches)} 个 (显示前50个):")
        seen = set()
        count = 0
        for m in chinese_matches:
            if m not in seen and len(m) >= 2:
                seen.add(m)
                print(f"  - {m}")
                count += 1
                if count >= 50:
                    break
        
        # 查找包含空格的词（如"姓    名"）
        spaced_words_pattern = r'[\u4e00-\u9fa5]\s{2,}[\u4e00-\u9fa5]'
        spaced_matches = re.findall(spaced_words_pattern, full_text)
        print(f"\n带空格的中文词找到 {len(spaced_matches)} 个:")
        for m in spaced_matches[:20]:
            print(f"  - '{m}' -> 去空格后: '{m.replace(' ', '')}'")
        
        print(f"\n\n总计提取到 {len(data_elements)} 个唯一数据元素")
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)

if __name__ == '__main__':
    extract_and_show_text()
