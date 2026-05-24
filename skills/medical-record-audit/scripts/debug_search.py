#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试脚本：查找缺失的病史词汇
"""

import PyPDF2
import sys
import re

# 设置Windows控制台UTF-8编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

pdf_path = r"D:\work\project\病历规范核查\待核查模板\入院记录(新生儿通用).pdf"

def search_keywords():
    """查找关键病史词汇在PDF中的出现情况"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            full_text = ""
            for page in pdf_reader.pages:
                full_text += page.extract_text() + "\n"
        
        print("="*60)
        print("查找关键病史词汇")
        print("="*60)
        
        keywords_to_check = [
            '疾病史', '手术外伤史', '手术史', '外伤史', 
            '婚育史', '个人史', '现病史', '既往史', 
            '传染病史', '预防接种史', '生长发育史'
        ]
        
        for keyword in keywords_to_check:
            if keyword in full_text:
                idx = full_text.find(keyword)
                context = full_text[max(0, idx-30):idx+30]
                print(f"\n✓ '{keyword}' 找到:")
                print(f"  上下文: ...{context}...")
            else:
                # 尝试部分匹配
                partial_matches = []
                if '手术' in full_text or '外伤' in full_text:
                    partial_matches.append("可能包含手术/外伤相关内容")
                if '婚' in full_text or '育' in full_text:
                    partial_matches.append("可能包含婚育相关内容")
                if '个人' in full_text:
                    partial_matches.append("可能包含个人相关内容")
                
                if partial_matches:
                    print(f"\n⚠ '{keyword}' 未直接找到，但: {', '.join(partial_matches)}")
                else:
                    print(f"\n✗ '{keyword}' 未找到")
        
        # 查找所有包含"史"的词
        print("\n" + "="*60)
        print("文本中所有包含'史'的词汇:")
        print("="*60)
        history_pattern = r'[\u4e00-\u9fa5]{0,6}史[\u4e00-\u9fa5]{0,3}'
        matches = re.findall(history_pattern, full_text)
        unique_matches = sorted(set(matches))
        for match in unique_matches:
            count = full_text.count(match)
            print(f"  - {match} (出现{count}次)")
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)

if __name__ == '__main__':
    search_keywords()
