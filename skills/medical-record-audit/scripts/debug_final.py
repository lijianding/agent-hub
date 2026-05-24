#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试脚本：测试最终版提取逻辑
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

pdf_path = r"D:\work\project\病历规范核查\待核查模板\入院记录(新生儿通用).pdf"

def final_extract_data_elements(text):
    """最终版数据元素提取函数"""
    data_elements = set()
    
    processed_text = text
    
    # Pattern 1: 花括号表示法 {数据元}
    braced_pattern = r'\{([^}]+)\}'
    matches = re.findall(braced_pattern, processed_text)
    for match in matches:
        data_elements.add(match.strip())

    # Pattern 2: 冒号前的标题
    heading_pattern = r'([^\s:：]{1,30})[：:]'
    matches = re.findall(heading_pattern, processed_text)
    for match in matches:
        cleaned = match.strip()
        if len(cleaned) >= 2 and not cleaned.isdigit():
            data_elements.add(cleaned)

    # Pattern 3: 多个空格后的内容
    spaced_pattern = r'([^\s:：]{1,30})\s{2,}'
    matches = re.findall(spaced_pattern, processed_text)
    for match in matches:
        cleaned = match.strip()
        if len(cleaned) >= 2 and not cleaned.isdigit():
            data_elements.add(cleaned)
    
    # Pattern 4: 处理带空格的常见医疗词汇
    spaced_chinese_pattern = r'([\u4e00-\u9fa5])\s{1,10}([\u4e00-\u9fa5])'
    spaced_matches = re.findall(spaced_chinese_pattern, processed_text)
    for match in spaced_matches:
        combined = match[0] + match[1]
        common_pairs = ['性别', '姓名', '年龄', '民族', '籍贯', '职业', '婚姻', 
                       '住址', '科室', '床号', '入院', '出生', '体温', '呼吸',
                       '血压', '体重', '身高', '血型', '诊断', '主诉', '病史']
        if combined in common_pairs or len(combined) == 2:
            data_elements.add(combined)
    
    # Pattern 5: 专门识别病史相关词汇
    history_keywords = [
        '疾病史', '过敏史', '家族史', '传染病史', '输血史', '手术外伤史', 
        '手术史', '外伤史', '预防接种史', '婚育史', '月经史', '生育史',
        '现病史', '既往史', '个人史', '系统回顾', '喂养史', '生长发育史',
        '感染史', '用药史', '抽搐史', '接触史'
    ]
    for keyword in history_keywords:
        pattern = r'(无|有|否认|孕期)?' + re.escape(keyword)
        if re.search(pattern, processed_text):
            data_elements.add(keyword)
    
    # Pattern 6: 识别常见医疗数据元素
    medical_keywords = [
        '姓名', '性别', '年龄', '民族', '籍贯', '职业', '婚姻', '住址',
        '出生地', '入院时间', '记录时间', '病史陈述者', '主诉', '诊断',
        '体温', '脉搏', '呼吸', '血压', '体重', '身高', '血型', '婚况',
        '床号', '住院号', '门诊号', '科室', '病区', '床位号', '记录者'
    ]
    for keyword in medical_keywords:
        pattern = r'(?<![\u4e00-\u9fa5])' + re.escape(keyword) + r'(?![\u4e00-\u9fa5])'
        if re.search(pattern, processed_text):
            data_elements.add(keyword)
    
    # Pattern 7: 提取"xx史"格式的词汇（去除前缀）
    history_pattern = r'(?:无|有|否认|孕期|个人|家族|婚育|既往|现病)?([\u4e00-\u9fa5]{1,6}史)'
    history_matches = re.findall(history_pattern, processed_text)
    for match in history_matches:
        if len(match) >= 3:
            data_elements.add(match)
    
    # Pattern 8: 特殊处理"家族遗传及代谢性疾病"
    if '家族' in processed_text and ('遗传' in processed_text or '史' in processed_text):
        data_elements.add('家族史')
    
    # Pattern 9: 从带前缀的病史中提取核心病史词
    prefixed_history_pattern = r'(?:无|有|否认|孕期|个人|家族|婚育|既往|现病)?([\u4e00-\u9fa5]{1,5}史)'
    prefixed_matches = re.findall(prefixed_history_pattern, processed_text)
    for match in prefixed_matches:
        if len(match) >= 3:
            data_elements.add(match)
    
    # Pattern 10: 提取复合病史词汇中的组成部分
    if '手术外伤史' in processed_text:
        data_elements.add('手术史')
        data_elements.add('外伤史')
        data_elements.add('手术外伤史')
    
    # Pattern 11: 智能识别病史相关段落
    context_keywords = [
        ('输血', '输血史'),
        ('手术', '手术史'),
        ('外伤', '外伤史'),
        ('过敏', '过敏史'),
        ('家族', '家族史'),
        ('传染病', '传染病史'),
        ('预防接种', '预防接种史'),
        ('婚育', '婚育史'),
        ('月经', '月经史'),
        ('生育', '生育史'),
        ('疾病', '疾病史'),
        ('个人', '个人史'),
        ('既往', '既往史'),
        ('现病', '现病史'),
    ]
    
    for context, element in context_keywords:
        if context in processed_text:
            idx = processed_text.find(context)
            if idx != -1:
                nearby_text = processed_text[max(0, idx-30):min(len(processed_text), idx+30)]
                if '史' in nearby_text:
                    data_elements.add(element)
    
    # 清理并过滤结果
    cleaned_elements = set()
    for element in data_elements:
        cleaned = re.sub(r'\s+', '', element).strip()
        if 2 <= len(cleaned) <= 20 and not re.match(r'^[\d\s\W]+$', cleaned):
            cleaned_elements.add(cleaned)
    
    return cleaned_elements

def test_final():
    """测试最终版本"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            full_text = ""
            for page in pdf_reader.pages:
                full_text += page.extract_text() + "\n"
        
        print("="*60)
        print("最终版数据元素提取测试")
        print("="*60)
        
        elements = final_extract_data_elements(full_text)
        
        print(f"\n共提取到 {len(elements)} 个数据元素")
        print("\n所有提取的元素（按字母排序）：")
        for elem in sorted(elements):
            print(f"  - {elem}")
        
        # 关键元素检查
        print("\n【关键元素检查】")
        key_elements = ['性别', '疾病史', '过敏史', '家族史', '输血史', 
                       '手术外伤史', '婚育史', '个人史', '既往史', '现病史',
                       '感染史', '用药史', '传染病史']
        for key in key_elements:
            status = "✓" if key in elements else "✗"
            print(f"  {status} {key}")
        
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_final()
