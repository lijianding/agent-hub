#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试脚本：搜索"过去史"和"疾病史"
"""

import PyPDF2
import sys

# 设置Windows控制台UTF-8编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

pdf_path = r"D:\work\project\病历规范核查\待核查模板\入院记录(新生儿通用).pdf"

def search_specific_terms():
    """搜索特定术语"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            full_text = ""
            for i, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                full_text += f"\n--- 第{i+1}页 ---\n{text}\n"
        
        print("="*60)
        print("搜索特定术语")
        print("="*60)
        
        # 搜索关键词
        keywords = ['过去史', '疾病史', '既往史', '现病史', '个人史', 
                   '婚育史', '手术史', '外伤史', '史及']
        
        for keyword in keywords:
            if keyword in full_text:
                print(f"\n✓ 找到 '{keyword}':")
                # 找到所有出现位置
                idx = 0
                count = 0
                while True:
                    idx = full_text.find(keyword, idx)
                    if idx == -1 or count >= 3:  # 最多显示3处
                        break
                    context = full_text[max(0, idx-50):idx+50]
                    print(f"  位置 {idx}: ...{context}...")
                    idx += 1
                    count += 1
            else:
                print(f"\n✗ 未找到 '{keyword}'")
        
        # 查找所有包含"史"的3-8字词组
        import re
        print("\n" + "="*60)
        print("所有包含'史'的词组:")
        print("="*60)
        pattern = r'[\u4e00-\u9fa5]{1,5}史[\u4e00-\u9fa5]{0,3}'
        matches = re.findall(pattern, full_text)
        unique = sorted(set(matches))
        for m in unique:
            print(f"  - {m}")
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)

if __name__ == '__main__':
    search_specific_terms()
