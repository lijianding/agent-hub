#!/usr/bin/env python3
"""
病历模板规范核查工具
"""

import os
import sys
import re
from datetime import datetime
import openpyxl
import PyPDF2
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 设置Windows控制台UTF-8编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

# Get current script directory and construct paths
# Excel and templates are in the project root directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

# Paths
EXCEL_FILE = os.path.join(PROJECT_ROOT, "省市规范病历解读.xlsx")
TEMPLATE_FOLDER = os.path.join(PROJECT_ROOT, "待核查模板")
OUTPUT_FOLDER = PROJECT_ROOT

# Standard column mapping (E-S)
STANDARDS = {
    'E': '互联互通规范',
    'F': '卫健委规范（2020）',
    'G': '江苏省规范（2015）',
    'H': '山东省规范（2020）',
    'I': '安徽省规范（2015）',
    'J': '湖南省规范（2010）',
    'K': '浙江省规范（2018）',
    'L': '湖北省规范（2016）',
    'M': '上海市规范',
    'N': '河北省规范（2013）',
    'O': '山西省规范（2003）',
    'P': '广西省规范（2011）',
    'Q': '广东省规范（2010）',
    'R': '福建省规范（2003）',
    'S': '黑龙江省规范（2008）'
}

# 智能语义匹配：基于语义理解而非字面相似
# 定义语义概念映射，将相关但表述不同的概念关联起来
semantic_concept_mappings = {
    # 可靠性相关概念
    '陈述内容可靠标志': ['可靠性', '可靠', '陈述可靠', '内容可靠', '可靠标志', '陈述者可靠'],
    '可靠性': ['陈述内容可靠标志', '可靠', '陈述可靠', '内容可靠', '可靠标志'],
    
    # 签名相关概念
    '陈述者签名': ['医师签名', '医生签名', '签名', '签字'],
    '医师签名': ['签名', '签字', '医生签名'],
    
    # 病史相关概念
    '病史小结': ['既往史', '现病史', '个人史', '家族史', '病史'],
    '既往史': ['过去史', '既往史', '过去健康状况', '病史'],
    '现病史': ['现病史', '现在病史', '当前病史', '病史'],
    
    # 诊断相关概念
    '初步诊断': ['诊断', '入院诊断', '出院诊断', '临床诊断'],
    '入院诊断': ['初步诊断', '诊断'],
    '出院诊断': ['诊断'],
    
    # 检查相关概念
    '体格检查': ['体检', '查体', '检查', '身体检查'],
    '辅助检查': ['实验室检查', '检查结果', '化验', '检验'],
    
    # 一般健康状况相关概念
    '一般健康状况': ['一般情况', '健康状况', '一般状态', '全身情况', '整体状况'],
    '一般健康状况标志': ['发育', '营养', '精神', '神志', '状态', '发育情况', '营养状况', '体征情况', '一般健康状况'],
    
    # 婚育相关概念
    '婚育史': ['婚姻史', '生育史', '月经史', '婚育', '婚姻', '生育'],
    '生育史': ['婚育史', '月经史'],
    
    # 传染病相关概念
    '患者传染性标志': ['传染病史', '传染', '感染', '传染病'],
    '传染病史': ['传染', '感染', '患者传染性标志'],
    
    # 入院相关概念（注意：入院时间和入院情况是不同的概念）
    '入院时间': ['入院日期', '入院时刻', '入院时点', '入院日期时间'],
    '入院情况': ['入院时情况', '入院状态', '入院病情', '入院时病情', '入院病况'],
    
    # 出院相关概念
    '出院时间': ['出院日期', '出院时刻', '出院时点', '出院日期时间'],
    '出院情况': ['出院时情况', '出院状态', '出院病情', '出院时病情', '出院病况'],
    
    # 生命体征相关概念
    '生命体征': ['体温', '脉搏', '呼吸', '血压', '体征'],
    
    # 过敏相关概念
    '过敏史': ['过敏', '过敏反应', '变态反应'],
    
    # 输血相关概念
    '输血史': ['输血', '血液制品', '血制品'],
    
    # 手术外伤相关概念
    '手术外伤史': ['手术史', '外伤史', '手术', '外伤'],
    
    # 预防接种相关概念
    '预防接种史': ['接种史', '疫苗接种史', '预防接种'],
    
    # 系统回顾相关概念
    '系统回顾': ['系统查询', '各系统'],
    
    # 专科情况相关概念
    '专科情况': ['专科检查', '专科查体'],
    
    # 审阅相关概念
    '审阅时间': ['审核时间', '审查时间', '审阅日期'],
    
    # 出生相关概念
    '出生日期': ['出生时间', '出生年月', '出生年月日'],
    
    # 入院方式相关概念
    '入院方式': ['入院途径', '入院渠道', '收治方式'],
}

# 定义互斥概念（绝对不能互相匹配）
mutually_exclusive_pairs = [
    # 时间和状态/情况绝对互斥
    (['时间', '日期', '时刻', '时点'], ['情况', '状态', '状况', '病情', '病况']),
    # 入院和出院互斥
    (['入院', '住院', '收治', '接诊'], ['出院', '离院']),
    # 诊断和治疗互斥
    (['诊断', '确诊'], ['治疗', '诊疗', '处置', '医疗']),
    # 检查和诊断互斥
    (['检查', '检验', '化验', '检测'], ['诊断', '确诊']),
    # 签名和时间互斥
    (['签名', '签字', '签署'], ['时间', '日期', '时刻']),
    # 病史和诊断互斥
    (['病史', '既往史', '现病史', '过去史'], ['诊断', '确诊']),
    # 婚育和诊断互斥
    (['婚育', '婚姻', '生育', '月经'], ['诊断', '确诊']),
    # 生命体征和婚姻互斥
    (['生命体征', '体征', '体温', '脉搏', '呼吸', '血压'], ['婚姻', '婚育', '生育']),
]


def check_mutually_exclusive_strict(term1, term2):
    """严格检查两个术语是否互斥"""
    for group1, group2 in mutually_exclusive_pairs:
        # 检查term1是否包含group1中的词，且term2是否包含group2中的词
        has_group1_term1 = any(kw in term1 for kw in group1)
        has_group2_term2 = any(kw in term2 for kw in group2)
        if has_group1_term1 and has_group2_term2:
            return True
        # 反向检查
        has_group1_term2 = any(kw in term2 for kw in group1)
        has_group2_term1 = any(kw in term1 for kw in group2)
        if has_group1_term2 and has_group2_term1:
            return True
    return False


def is_semantically_related(term1, term2):
    """判断两个术语是否在语义上相关（基于预定义的概念映射）"""
    # 1. 首先检查是否互斥
    if check_mutually_exclusive_strict(term1, term2):
        return False, 0.0
    
    # 2. 检查是否在概念映射中
    if term1 in semantic_concept_mappings:
        related_terms = semantic_concept_mappings[term1]
        if term2 in related_terms:
            # 计算相似度（完全匹配最高，部分匹配次之）
            if term2 == related_terms[0]:  # 第一个是最相关的
                return True, 0.95
            else:
                return True, 0.85
    
    if term2 in semantic_concept_mappings:
        related_terms = semantic_concept_mappings[term2]
        if term1 in related_terms:
            if term1 == related_terms[0]:
                return True, 0.95
            else:
                return True, 0.85
    
    # 3. 检查直接包含关系（非互斥情况下）
    if term1 in term2 or term2 in term1:
        if not check_mutually_exclusive_strict(term1, term2):
            # 计算包含关系的强度
            if term1 == term2:
                return True, 1.0
            elif len(term1) >= 4 and len(term2) >= 4:
                # 较长的词互相包含，认为是同一概念
                return True, 0.9
            elif len(term1) >= 2 and len(term2) >= 2:
                # 较短的词互相包含，认为是相关概念
                return True, 0.8
    
    return False, 0.0


def check_element_found(element_name, found_elements):
    """
    检查元素是否在模板中找到
    支持模糊匹配和别名匹配
    """
    # 1. 精确匹配
    if element_name in found_elements:
        return True

    # 2. 空格不敏感匹配
    no_space_element = re.sub(r'\s+', '', element_name)
    for found in found_elements:
        no_space_found = re.sub(r'\s+', '', found)
        if no_space_element == no_space_found:
            print(f"  [空格不敏感匹配] '{element_name}' -> 在模板中找到 '{found}'")
            return True

    # 3. 别名匹配
    # 定义一些常见的别名映射
    aliases = {
        '现病史': ['现病史', '现在病史'],
        '既往史': ['既往史', '过去史'],
        '个人史': ['个人史'],
        '家族史': ['家族史'],
        '婚育史': ['婚育史', '婚姻史', '生育史'],
        '月经史': ['月经史'],
        '手术史': ['手术史', '手术外伤史'],
        '外伤史': ['外伤史', '手术外伤史'],
        '过敏史': ['过敏史'],
        '传染病史': ['传染病史'],
        '输血史': ['输血史'],
        '预防接种史': ['预防接种史', '接种史'],
        '系统回顾': ['系统回顾', '各系统'],
        '体格检查': ['体格检查', '体检', '查体'],
        '辅助检查': ['辅助检查', '实验室检查', '检查结果'],
        '初步诊断': ['初步诊断', '入院诊断'],
        '一般情况': ['一般情况', '一般健康状况'],
        '生命体征': ['生命体征', '体温', '脉搏', '呼吸', '血压'],
        '过敏史': ['过敏史', '过敏'],
        '生育史': ['生育史', '婚育史'],
        '入院诊断': ['入院诊断', '初步诊断'],
        '医师签名': ['医师签名', '签名'],
        '签名': ['医师签名', '签名'],
        '死亡时间': ['死亡时间', '死亡日期'],
        '死亡日期': ['死亡时间', '死亡日期'],
        '可靠性': ['可靠性', '可靠程度', '可靠'],
        '可靠程度': ['可靠性', '可靠程度', '可靠'],
        '科室': ['科室', '科别'],
        '科别': ['科室', '科别']
    }

    if element_name in aliases:
        for alias in aliases[element_name]:
            if alias in found_elements:
                print(f"  [别名匹配] '{element_name}' -> 在模板中找到 '{alias}'")
                return True

    # 4. 模糊匹配（检查是否包含关系）
    for found in found_elements:
        if element_name in found or found in element_name:
            print(f"  [模糊匹配] '{element_name}' -> 在模板中找到 '{found}'")
            return True

    # 5. 智能语义匹配
    for found in found_elements:
        is_related, similarity = is_semantically_related(element_name, found)
        if is_related and similarity >= 0.85:  # 提高阈值，确保语义真正相近
            print(f"  [智能语义匹配] '{element_name}' -> 在模板中找到语义相近词 '{found}' (相似度: {similarity:.2f}) ")
            return True

    # 6. 特殊处理健康状况相关词汇
    if element_name == '一般健康状况' or element_name == '一般健康状况标志':
        # 检查是否有健康状况相关的描述性词汇
        health_related_terms = ['发育', '营养', '精神', '神志', '状态']
        for term in health_related_terms:
            for found in found_elements:
                if term in found:
                    print(f"  [健康状况语义匹配] '{element_name}' -> 在模板中找到相关描述 '{found}'")
                    return True

    # 7. 特殊处理死亡时间相关词汇
    if element_name == '死亡时间' or element_name == '死亡日期':
        # 检查是否有死亡时间相关的描述性词汇
        death_time_terms = ['死亡时间', '死亡日期', '死亡时刻', '死亡时点']
        for term in death_time_terms:
            for found in found_elements:
                if term in found:
                    print(f"  [死亡时间匹配] '{element_name}' -> 在模板中找到相关描述 '{found}'")
                    return True

    # 8. 特殊处理可靠性相关词汇
    if element_name == '可靠性' or element_name == '可靠程度':
        # 检查是否有可靠性相关的描述性词汇
        reliability_terms = ['可靠性', '可靠程度', '可靠', '可靠标志', '陈述可靠', '内容可靠']
        for term in reliability_terms:
            for found in found_elements:
                if term in found:
                    print(f"  [可靠性匹配] '{element_name}' -> 在模板中找到相关描述 '{found}'")
                    return True

    return False


def load_compliance_standards(sheet_name):
    """
    Load compliance standards from Excel file for a specific sheet
    Returns: dict mapping data elements to their requirements, including row information
    """
    try:
        print(f"  正在加载Excel文件: {EXCEL_FILE}")
        # 检查Excel文件是否存在
        if not os.path.exists(EXCEL_FILE):
            raise FileNotFoundError(f"Excel文件不存在: {EXCEL_FILE}")
        
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        print(f"  Excel文件加载成功，包含 {len(wb.sheetnames)} 个工作表")
        
        # Find the specified sheet
        if sheet_name not in wb.sheetnames:
            # If exact match not found, try partial match with enhanced fuzzy matching
            found_sheets = []
            # 改进的工作表名称匹配逻辑 - 增强版
            for available_sheet in wb.sheetnames:
                # 跳过系统保留的工作表
                if 'WpsReserved' in available_sheet:
                    continue
                
                score = 0
                
                # 1. 标准化sheet名称（去除空格、括号等）用于更准确的匹配
                def normalize_sheet_name(name):
                    # 去除空格
                    name = name.replace(' ', '')
                    # 去除括号及内容
                    import re
                    name = re.sub(r'[（\(].*?[）\)]', '', name)
                    # 转为小写
                    return name.lower()
                
                normalized_target = normalize_sheet_name(sheet_name)
                normalized_available = normalize_sheet_name(available_sheet)
                
                # 2. 检查标准化名称的精确匹配
                if normalized_target == normalized_available:
                    score += 100
                # 3. 检查标准化名称的包含关系
                elif normalized_target in normalized_available:
                    score += 90
                elif normalized_available in normalized_target:
                    score += 80
                # 4. 关键词匹配（基于原始名称）
                else:
                    # 提取关键词
                    target_keywords = [word for word in sheet_name.split() if len(word) >= 2]
                    available_keywords = [word for word in available_sheet.split() if len(word) >= 2]
                    
                    # 计算匹配的关键词数量
                    match_count = 0
                    for keyword in target_keywords:
                        if keyword in available_sheet:
                            match_count += 1
                    
                    if match_count > 0:
                        # 基于匹配关键词数量和长度计算分数
                        score += 60 + match_count * 15
                        # 关键词越长，分数越高
                        for keyword in target_keywords:
                            if keyword in available_sheet:
                                score += len(keyword)
                
                # 5. 特殊情况：处理西医/中医标识
                if '西医' in sheet_name and '西医' in available_sheet:
                    score += 20
                if '中医' in sheet_name and '中医' in available_sheet:
                    score += 20
                
                if score > 0:
                    found_sheets.append((available_sheet, score))
            
            if found_sheets:
                # 按分数排序，选择最高分的sheet
                found_sheets.sort(key=lambda x: x[1], reverse=True)
                best_sheet, best_score = found_sheets[0]
                ws = wb[best_sheet]
                print(f"  ⚠ 未找到精确匹配的'{sheet_name}'，使用'{best_sheet}' (匹配分数: {best_score})")
            else:
                # Raise error with available sheets
                available_sheets_str = ', '.join([s for s in wb.sheetnames if 'WpsReserved' not in s])
                raise ValueError(f"Could not find '{sheet_name}' sheet in Excel file. Available sheets: {available_sheets_str}")
        else:
            ws = wb[sheet_name]
            print(f"  找到工作表: '{sheet_name}'")

        standards_data = {}

        # Get the actual sheet name being used
        actual_sheet_name = ws.title
        
        # 动态列映射：通过表头内容动态确定各规范的列位置
        # 首先获取表头行（第一行）的内容
        header_row = []
        try:
            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=1, column=col).value
                header_row.append(cell_value)
            print(f"  表头分析完成，共 {len(header_row)} 列")
            print(f"  表头内容: {header_row[:10]}...")  # 显示前10列表头
        except Exception as e:
            print(f"  ⚠ 分析表头时出错: {e}，使用空表头继续")
            header_row = []
        
        # 建立规范名称到列索引的映射 - 增强版智能匹配算法
        standard_col_map = {}
        
        # 预定义关键词映射关系 - 增强版
        keyword_mappings = {
            '互联互通规范': ['互联互通', '国家通用', '互联互通规范'],
            '卫健委规范（2020）': ['卫健委', '国家卫健委', '卫健委规范'],
            '江苏省规范（2015）': ['江苏', '江苏省'],
            '山东省规范（2020）': ['山东', '山东省'],
            '安徽省规范（2015）': ['安徽', '安徽省'],
            '湖南省规范（2010）': ['湖南', '湖南省'],
            '浙江省规范（2018）': ['浙江', '浙江省'],
            '湖北省规范（2016）': ['湖北', '湖北省'],
            '上海市规范': ['上海', '上海市'],
            '河北省规范（2013）': ['河北', '河北省'],
            '山西省规范（2003）': ['山西', '山西省'],
            '广西省规范（2011）': ['广西', '广西省'],
            '广东省规范（2010）': ['广东', '广东省'],
            '福建省规范（2003）': ['福建', '福建省'],
            '黑龙江省规范（2008）': ['黑龙江', '黑龙江省']
        }
        
        # 计算匹配分数的函数 - 增强版
        def calculate_match_score(standard_name, header_value):
            if not header_value:
                return 0
            
            header_str = str(header_value)
            score = 0
            
            # 1. 标准化处理
            def normalize_header(header):
                # 去除空格
                header = header.replace(' ', '')
                # 去除换行符
                header = header.replace('\n', '')
                # 去除括号及内容
                import re
                header = re.sub(r'[（\(].*?[）\)]', '', header)
                # 转为小写
                return header.lower()
            
            normalized_standard = normalize_header(standard_name)
            normalized_header = normalize_header(header_str)
            
            # 2. 检查标准名称是否完全匹配
            if normalized_standard == normalized_header:
                return 100
            
            # 3. 检查标准名称是否在表头中
            if normalized_standard in normalized_header:
                score += 20
            
            # 4. 检查关键词匹配
            for standard_key, keywords in keyword_mappings.items():
                if standard_key in standard_name:
                    for keyword in keywords:
                        if keyword.lower() in normalized_header:
                            score += len(keyword) * 2  # 关键词越长，分数越高
            
            # 5. 年份匹配加分
            if '20' in standard_name:
                import re
                standard_year = re.search(r'20\d{2}', standard_name)
                header_year = re.search(r'20\d{2}', header_str)
                if standard_year and header_year:
                    if standard_year.group() == header_year.group():
                        score += 15
            
            # 6. 部分匹配加分
            if any(keyword.lower() in normalized_header for keyword in keyword_mappings.get(standard_name, [])):
                score += 10
            
            return score
        
        # 为每个标准找到最佳匹配的列
        for standard_name in STANDARDS.values():
            best_col_idx = -1
            best_score = 0
            
            for col_idx, header_value in enumerate(header_row):
                score = calculate_match_score(standard_name, header_value)
                if score > best_score:
                    best_score = score
                    best_col_idx = col_idx
            
            # 降低匹配阈值，提高匹配率 - 更宽松的匹配
            if best_score >= 5:  # 进一步降低阈值，只要有一点匹配就尝试使用
                standard_col_map[standard_name] = best_col_idx
                print(f"  匹配成功: {standard_name} -> 列{chr(65+best_col_idx)} (分数: {best_score})")
            else:
                print(f"  ⚠ 未找到匹配: {standard_name}")
        

        
        # 动态识别数据元素列和类型列 - 增强版
        data_element_col = None
        element_type_col = None
        
        # 分析表头，自动识别关键列
        # 第一遍：优先寻找"病历内容"列作为数据元列
        for col_idx, header_value in enumerate(header_row):
            if header_value:
                # 标准化处理
                header_str = str(header_value).replace('\n', '').replace('\r', '').replace(' ', '').lower()
                if '病历内容' in header_str:
                    data_element_col = col_idx
                    print(f"  优先识别数据元列: 列{chr(65+col_idx)} -> {header_value}")
                    break
        
        # 第二遍：如果没有找到"病历内容"列，寻找其他数据元列
        if data_element_col is None:
            for col_idx, header_value in enumerate(header_row):
                if header_value:
                    header_str = str(header_value).replace('\n', '').replace('\r', '').replace(' ', '').lower()
                    # 扩展的数据元列关键词
                    data_element_keywords = ['数据元', '标题', '数据元/标题', '项目', '元素', '字段', '数据项', '内容', '项目名称', '数据元素', '病历项目', '记录项目', '信息项', '医学数据', '临床数据']
                    if any(keyword in header_str for keyword in data_element_keywords):
                        data_element_col = col_idx
                        print(f"  识别数据元列: 列{chr(65+col_idx)} -> {header_value}")
                        break
        
        # 第三遍：识别类型列
        for col_idx, header_value in enumerate(header_row):
            if header_value:
                header_str = str(header_value).replace('\n', '').replace('\r', '').replace(' ', '').lower()
                # 扩展的类型列关键词
                element_type_keywords = ['类型', '字段类型', '字段含义', '元素类型', '数据类型', '含义', '说明', '类别', '病历类型', '记录类型', '数据类别', '信息类型']
                if any(keyword in header_str for keyword in element_type_keywords):
                    # 避免将包含'字段备注'的列识别为类型列
                    if '备注' not in header_str:
                        element_type_col = col_idx
                        print(f"  识别类型列: 列{chr(65+col_idx)} -> {header_value}")
                        break
        
        # 如果自动识别失败，智能推断列位置 - 增强版
        if data_element_col is None:
            # 智能推断：遍历所有列，寻找包含最多数据元素的列
            print(f"  ⚠ 尝试智能推断数据元列...")
            
            try:
                # 读取更多行数据进行分析（前30行）
                sample_rows = []
                max_sample_rows = min(30, ws.max_row - 1)
                for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=2+max_sample_rows, values_only=True), start=2):
                    sample_rows.append(row)
                
                # 扩展的常见医疗数据元素关键词 - 更全面
                medical_keywords = {
                    '基本信息': ['姓名', '性别', '年龄', '民族', '职业', '婚姻', '住址', '出生地', '联系方式', '身份证号'],
                    '就诊信息': ['主诉', '现病史', '既往史', '个人史', '家族史', '婚育史', '月经史', '生育史', '病史陈述者'],
                    '临床信息': ['体温', '脉搏', '呼吸', '血压', '体重', '身高', '血型', '生命体征', '一般情况'],
                    '诊断信息': ['初步诊断', '入院诊断', '出院诊断', '临床诊断', '病理诊断', '影像诊断'],
                    '检查信息': ['体格检查', '辅助检查', '实验室检查', '影像检查', '特殊检查'],
                    '治疗信息': ['治疗方案', '手术方案', '用药情况', '护理措施'],
                    '时间信息': ['入院时间', '记录时间', '手术时间', '出院时间', '死亡时间'],
                    '标识信息': ['床号', '住院号', '门诊号', '科室', '病区', '床位号'],
                    '签名信息': ['医师签名', '护士签名', '患方签名', '家属签名'],
                    '其他信息': ['过敏史', '传染病史', '输血史', '手术史', '外伤史', '预防接种史', '系统回顾']
                }
                
                # 分析每列包含医疗关键词的数量
                column_scores = {}
                for col_idx in range(len(header_row)):
                    score = 0
                    for row in sample_rows:
                        if col_idx < len(row) and row[col_idx]:
                            cell_value = str(row[col_idx])
                            # 检查关键词是否在单元格值中
                            for category, keywords in medical_keywords.items():
                                for keyword in keywords:
                                    if keyword in cell_value:
                                        score += 1.5  # 提高关键词匹配分数
                            # 额外加分：如果单元格值是纯中文且长度适中（可能是数据元素名称）
                            if re.match(r'^[\u4e00-\u9fa5]{2,15}$', cell_value):  # 扩展长度范围
                                score += 1
                            # 额外加分：如果单元格值包含常见的医疗术语结构
                            if any(term in cell_value for term in ['史', '检查', '诊断', '时间', '记录', '签名', '信息']):
                                score += 0.5
                    column_scores[col_idx] = score
                
                # 选择得分最高的列作为数据元列
                if column_scores:
                    best_col = max(column_scores, key=column_scores.get)
                    if column_scores[best_col] > 1:
                        data_element_col = best_col
                        print(f"  智能推断数据元列: 列{chr(65+data_element_col)} (匹配{column_scores[best_col]:.1f}个关键词)")
                    else:
                        # 如果没有匹配到关键词，使用第二列（通常是病历内容列）
                        data_element_col = 1
                        print(f"  未找到明显数据元列，使用默认列: 列{chr(65+data_element_col)}")
                else:
                    # 如果无法分析，使用第二列
                    data_element_col = 1
                    print(f"  无法分析列结构，使用默认列: 列{chr(65+data_element_col)}")
            except Exception as e:
                print(f"  ⚠ 智能推断数据元列时出错: {e}，使用默认列")
                data_element_col = 1
                print(f"  使用默认数据元列: 列{chr(65+data_element_col)}")
        
        if element_type_col is None:
            # 智能推断：通常类型列在数据元列旁边
            if data_element_col is not None:
                # 1. 首先尝试数据元列左侧的列（通常是病历类型）
                candidate_col = data_element_col - 1
                if candidate_col >= 0:
                    # 检查该列是否包含类型相关内容
                    has_type_content = False
                    try:
                        # 检查前几行数据
                        for row in ws.iter_rows(min_row=2, max_row=10, min_col=candidate_col+1, max_col=candidate_col+1, values_only=True):
                            if row[0] and str(row[0]).strip():
                                has_type_content = True
                                break
                    except Exception:
                        pass
                    
                    if has_type_content:
                        element_type_col = candidate_col
                        print(f"  智能推断类型列: 列{chr(65+element_type_col)} (数据元列左侧，包含类型内容)")
                    else:
                        # 2. 尝试数据元列右侧的列
                        candidate_col = data_element_col + 1
                        if candidate_col < len(header_row):
                            element_type_col = candidate_col
                            print(f"  智能推断类型列: 列{chr(65+element_type_col)} (数据元列右侧)")
                        else:
                            # 3. 如果右侧没有列，使用第一列
                            element_type_col = 0
                            print(f"  无法推断类型列位置，使用默认列: 列{chr(65+element_type_col)}")
                else:
                    # 4. 如果数据元列已经是第一列，使用右侧列
                    candidate_col = data_element_col + 1
                    if candidate_col < len(header_row):
                        element_type_col = candidate_col
                        print(f"  智能推断类型列: 列{chr(65+element_type_col)} (数据元列右侧)")
                    else:
                        # 5. 如果无法推断，使用第一列
                        element_type_col = 0
                        print(f"  无法推断类型列位置，使用默认列: 列{chr(65+element_type_col)}")
            else:
                # 如果数据元列也未找到，使用第一列
                element_type_col = 0
                print(f"  无法推断类型列位置，使用默认列: 列{chr(65+element_type_col)}")
        
        # 从第二行开始读取数据
        try:
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, min_col=1, values_only=True), start=2):
                # 使用动态识别的列位置
                if data_element_col < len(row):
                    data_element = row[data_element_col]
                else:
                    data_element = None
                    
                if element_type_col < len(row):
                    element_type = row[element_type_col]
                else:
                    element_type = None
                
                # 获取病历类型（A列）
                medical_record_type = row[0] if len(row) > 0 else None

                if not data_element:
                    continue
                
                # 过滤掉表头样的行
                if data_element in STANDARDS.values() or any(keyword in str(data_element) for keyword in ['规范', '标准', '数据元', '必填', '可选', '缺失', '书写说明']):
                    continue
                
                # 过滤掉元素类型为'是'或'否'的行（可能是表头值）
                if element_type and str(element_type) in ['是', '否']:
                    continue

                # 解析各规范的要求 - 支持不同的数据格式
                requirements = {}
                for standard_name in STANDARDS.values():
                    if standard_name in standard_col_map:
                        col_idx = standard_col_map[standard_name]
                        if col_idx < len(row):
                            value = row[col_idx]
                            if value:
                                value_str = str(value).strip()
                                # 支持多种合规性表示方式
                                if value_str in ['是', '否']:
                                    # 直接的是/否值
                                    requirements[standard_name] = value_str
                                elif value_str in ['应填', '必填', '必需', 'required']:
                                    # 其他表示必需的方式
                                    requirements[standard_name] = '是'
                                elif value_str in ['选填', '可选', 'optional']:
                                    # 其他表示可选的方式  
                                    requirements[standard_name] = '否'
                                else:
                                    # 默认情况下，对于有值的列，"是"表示必需
                                    requirements[standard_name] = '是' if value_str == '是' else '否'
                            else:
                                # 空值的处理
                                requirements[standard_name] = '否'  # 空值=可选
                        else:
                            # 列索引超出范围
                            requirements[standard_name] = '否'
                    else:
                        # 未找到对应列，默认为非必需
                        requirements[standard_name] = '否'

                standards_data[data_element] = {
                    'type': element_type,
                    'medical_record_type': medical_record_type,  # 保留病历类型信息
                    'requirements': requirements,
                    'row_idx': row_idx  # Store row index for filtering
                }
        except Exception as e:
            print(f"  ⚠ 读取工作表数据时出错: {e}，可能导致数据不完整")

        if not standards_data:
            print(f"  ⚠ 未从工作表中读取到任何标准数据，可能工作表结构不符合预期")
            # 返回空字典，允许程序继续运行
            return {}

        print(f"  成功加载 {len(standards_data)} 个标准数据元素")
        return standards_data

    except FileNotFoundError as e:
        print(f"✗ Excel文件不存在: {e}", file=sys.stderr)
        print(f"  请确保Excel文件位于: {EXCEL_FILE}")
        # 返回空字典，允许程序继续运行
        return {}
    except ValueError as e:
        print(f"✗ 工作表不存在: {e}", file=sys.stderr)
        # 返回空字典，允许程序继续运行
        return {}
    except Exception as e:
        print(f"✗ 加载合规标准时出错: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        # 返回空字典，允许程序继续运行
        return {}


def get_template_sheet_name(template_name):
    """
    根据模板文件名确定应该使用的Excel sheet名称
    使用语义匹配提高准确性
    """
    template_name_lower = template_name.lower()
    
    # 添加调试信息
    if '急诊' in template_name or '术后' in template_name:
        print(f"\n[调试] 处理模板: {template_name}")
    
    # 定义模板匹配规则，按优先级排序
    # 格式：(关键词列表, 对应的sheet名称, 优先级分数)
    template_rules = [
        # 高优先级规则
        (['24小时内入出院', '24小时入出院'], '24小时内入出院记录', 100),
        (['24小时内入院死亡'], '24小时内入院死亡记录', 100),
        (['24小时'], '24小时内入出院记录', 90),
        (['入出院'], '24小时内入出院记录', 80),
        (['再次入院', '多次入院'], '再次或多次入院记录', 95),
        (['首次病程记录', '首次病程'], '首次病程记录 （西医）', 95),
        (['上级医师首次查房', '主任医师首次查房', '首次查房'], '上级医师首次查房记录', 90),
        (['上级医师查房', '主任医师查房', '查房记录'], '上级医师查房记录', 85),
        (['主任医师'], '上级医师查房记录', 70),  # 较低优先级
        (['交班记录', '交班'], '交班记录', 90),
        (['接班记录', '接班'], '接班记录', 90),
        (['转入记录', '转入'], '转入记录', 90),
        (['转出记录', '转出'], '转出记录', 90),
        (['阶段小结'], '阶段小结', 90),
        (['抢救记录'], '抢救记录', 90),
        (['输血记录'], '输血记录', 90),
        (['术前小结'], '术前小结', 90),
        (['术前讨论'], '术前讨论记录', 90),
        (['手术记录'], '手术记录', 90),
        # 术后相关 - 提高优先级
        (['术后首次病程记录', '术后首次病程', '术后首次'], '术后首次病程记录', 110),
        (['术后病程'], '术后病程记录', 90),
        (['会诊记录'], '会诊记录', 90),
        (['会诊病程'], '会诊病程记录', 90),
        (['疑难危重病例讨论', '疑难病例讨论'], '疑难危重病例讨论（结论）记录', 95),
        (['死亡病例讨论', '死亡讨论', '病例讨论'], '死亡病例讨论（结论）记录', 95),
        (['出院记录'], '出院记录', 90),
        (['死亡记录'], '死亡记录', 90),
        (['有创诊疗', '有创操作'], '有创诊疗操作记录', 90),
        # 急诊相关 - 提高优先级
        (['急诊病历（复诊）', '急诊复诊病历', '急诊复诊'], '急诊复诊病历（西医）', 110),
        (['急诊病历（初诊）', '急诊初诊病历', '急诊初诊', '急诊首次'], '急诊初诊病历（西医）', 105),
        (['急诊留观病历', '急诊留观记录'], '急诊留观记录（西医）', 110),
        (['急诊出观病历', '急诊出观记录', '急诊出观'], '急诊出观记录（西医）', 100),
        (['急诊留观病程'], '急诊留观病程记录（西医）', 95),
        (['急诊留观抢救'], '急诊留观抢救记录（西医）', 95),
        (['急诊'], '急诊初诊病历（西医）', 80),
        # 门诊相关
        (['门诊初诊', '门诊首次'], '门诊初诊病历（西医）', 90),
        (['门诊复诊'], '门诊复诊病历（西医）', 90),
        (['门诊'], '门诊初诊病历（西医）', 80),
        # 入院记录
        (['入院记录中医', '中医入院'], '入院记录（中医）', 95),
        (['入院记录'], '入院记录（西医）', 90),
        # 中优先级规则
        (['日常病程', '病程记录'], '日常病程记录', 85),
        (['病程'], '日常病程记录', 75),
    ]
    
    # 查找最佳匹配
    best_match = None
    best_score = 0
    
    # 1. 首先进行精确关键词匹配
    for keywords, sheet_name, base_score in template_rules:
        for keyword in keywords:
            if keyword.lower() in template_name_lower:
                # 计算匹配分数：基础分数 + 关键词长度（越长越准确）
                score = base_score + len(keyword)
                if score > best_score:
                    best_score = score
                    best_match = sheet_name
                    # 添加调试信息
                    if '急诊' in template_name or '术后' in template_name:
                        print(f"[调试] 找到匹配: '{keyword}' -> '{sheet_name}' (分数: {score})")
    
    # 2. 如果没有找到精确匹配，进行语义匹配
    if best_match is None:
        print(f"  尝试语义匹配: '{template_name}'")
        
        # 语义相似度分析 - 改进版
        # 格式: {sheet_name: {'core_keywords': [核心关键词], 'secondary_keywords': [次要关键词], 'negative_keywords': [否定关键词]}}
        semantic_patterns = {
            # 新增：门诊相关
            '门诊初诊病历（西医）': {
                'core_keywords': ['门诊初诊', '门诊首次'],
                'secondary_keywords': ['门诊', '初诊', '首次'],
                'negative_keywords': ['急诊', '住院', '手术', '死亡']
            },
            '门诊复诊病历（西医）': {
                'core_keywords': ['门诊复诊'],
                'secondary_keywords': ['门诊', '复诊'],
                'negative_keywords': ['急诊', '住院', '手术', '死亡']
            },
            # 新增：急诊相关
            '急诊初诊病历（西医）': {
                'core_keywords': ['急诊初诊', '急诊首次'],
                'secondary_keywords': ['急诊', '初诊', '首次'],
                'negative_keywords': ['门诊', '住院', '手术', '死亡']
            },
            '急诊复诊病历（西医）': {
                'core_keywords': ['急诊复诊'],
                'secondary_keywords': ['急诊', '复诊'],
                'negative_keywords': ['门诊', '住院', '手术', '死亡']
            },
            '急诊留观记录（西医）': {
                'core_keywords': ['急诊留观'],
                'secondary_keywords': ['急诊', '留观'],
                'negative_keywords': ['门诊', '住院', '手术', '死亡']
            },
            '急诊留观病程记录（西医）': {
                'core_keywords': ['急诊留观病程'],
                'secondary_keywords': ['急诊', '留观', '病程'],
                'negative_keywords': ['门诊', '住院', '手术', '死亡']
            },
            '急诊留观抢救记录（西医）': {
                'core_keywords': ['急诊留观抢救'],
                'secondary_keywords': ['急诊', '留观', '抢救'],
                'negative_keywords': ['门诊', '住院', '手术', '死亡']
            },
            '急诊出观记录（西医）': {
                'core_keywords': ['急诊出观'],
                'secondary_keywords': ['急诊', '出观'],
                'negative_keywords': ['门诊', '住院', '手术', '死亡']
            },
            # 新增：入院相关
            '入院记录（西医）': {
                'core_keywords': ['入院记录', '西医入院'],
                'secondary_keywords': ['入院', '住院'],
                'negative_keywords': ['死亡', '手术', '讨论', '术前', '术后']
            },
            '入院记录（中医）': {
                'core_keywords': ['入院记录中医', '中医入院'],
                'secondary_keywords': ['入院', '中医'],
                'negative_keywords': ['死亡', '手术', '讨论', '术前', '术后']
            },
            '再次或多次入院记录': {
                'core_keywords': ['再次入院', '多次入院'],
                'secondary_keywords': ['再次', '多次', '入院'],
                'negative_keywords': ['首次', '死亡', '手术']
            },
            # 新增：病程相关
            '首次病程记录 （西医）': {
                'core_keywords': ['首次病程记录', '首次病程'],
                'secondary_keywords': ['首次', '病程'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '首次病程记录 （中医）': {
                'core_keywords': ['首次病程记录中医', '中医首次病程'],
                'secondary_keywords': ['首次', '病程', '中医'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '日常病程记录': {
                'core_keywords': ['日常病程', '病程记录'],
                'secondary_keywords': ['日常', '病程'],
                'negative_keywords': ['首次', '死亡', '手术']
            },
            # 现有模式
            '死亡病例讨论（结论）记录': {
                'core_keywords': ['死亡病例', '死亡讨论'],
                'secondary_keywords': ['讨论', '病例'],
                'negative_keywords': ['术前', '术后', '入院', '出院']
            },
            '手术记录': {
                'core_keywords': ['手术记录', '手术小结'],
                'secondary_keywords': ['手术', '操作', '开刀'],
                'negative_keywords': ['死亡', '讨论', '病例']
            },
            '术前小结': {
                'core_keywords': ['术前小结', '术前讨论'],
                'secondary_keywords': ['术前', '小结', '讨论'],
                'negative_keywords': ['死亡', '术后', '病例']
            },
            '术前讨论记录': {
                'core_keywords': ['术前讨论'],
                'secondary_keywords': ['术前', '讨论'],
                'negative_keywords': ['死亡', '术后', '病例']
            },
            '术后首次病程记录': {
                'core_keywords': ['术后首次病程'],
                'secondary_keywords': ['术后', '首次', '病程'],
                'negative_keywords': ['术前', '死亡', '讨论']
            },
            '术后病程记录': {
                'core_keywords': ['术后病程'],
                'secondary_keywords': ['术后', '病程'],
                'negative_keywords': ['术前', '死亡', '讨论']
            },
            '交班记录': {
                'core_keywords': ['交班记录'],
                'secondary_keywords': ['交班', '交接'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '接班记录': {
                'core_keywords': ['接班记录'],
                'secondary_keywords': ['接班', '接收'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '转入记录': {
                'core_keywords': ['转入记录'],
                'secondary_keywords': ['转入', '转来'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '转出记录': {
                'core_keywords': ['转出记录'],
                'secondary_keywords': ['转出', '转往'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '阶段小结': {
                'core_keywords': ['阶段小结'],
                'secondary_keywords': ['阶段', '小结'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '抢救记录': {
                'core_keywords': ['抢救记录'],
                'secondary_keywords': ['抢救'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '输血记录': {
                'core_keywords': ['输血记录'],
                'secondary_keywords': ['输血'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '会诊记录': {
                'core_keywords': ['会诊记录', '会诊单'],
                'secondary_keywords': ['会诊'],
                'negative_keywords': ['死亡', '手术', '护理']
            },
            '会诊病程记录': {
                'core_keywords': ['会诊病程'],
                'secondary_keywords': ['会诊', '病程'],
                'negative_keywords': ['死亡', '手术', '护理']
            },
            '疑难危重病例讨论（结论）记录': {
                'core_keywords': ['疑难危重', '疑难病例'],
                'secondary_keywords': ['疑难', '危重', '讨论'],
                'negative_keywords': ['死亡', '手术', '术前', '术后']
            },
            '出院记录': {
                'core_keywords': ['出院记录'],
                'secondary_keywords': ['出院'],
                'negative_keywords': ['入院', '死亡', '手术']
            },
            '死亡记录': {
                'core_keywords': ['死亡记录'],
                'secondary_keywords': ['死亡'],
                'negative_keywords': ['入院', '手术', '讨论']
            },
            '24小时内入出院记录': {
                'core_keywords': ['24小时', '入出院'],
                'secondary_keywords': ['入院', '出院'],
                'negative_keywords': ['死亡', '手术', '讨论']
            },
            '24小时内入院死亡记录': {
                'core_keywords': ['24小时入院死亡'],
                'secondary_keywords': ['24小时', '入院', '死亡'],
                'negative_keywords': ['出院', '手术', '讨论']
            }
        }
        
        # 计算语义相似度分数
        semantic_scores = {}
        for sheet_name, pattern_data in semantic_patterns.items():
            score = 0
            
            # 检查否定关键词（如果包含否定关键词，直接跳过）
            has_negative = any(keyword in template_name_lower for keyword in pattern_data['negative_keywords'])
            if has_negative:
                continue
            
            # 计算核心关键词分数（权重更高）
            for keyword in pattern_data['core_keywords']:
                if keyword in template_name_lower:
                    score += 50  # 核心关键词权重最高
            
            # 计算次要关键词分数
            for keyword in pattern_data['secondary_keywords']:
                if keyword in template_name_lower:
                    score += 20  # 次要关键词权重
            
            # 计算关键词组合分数（关键词在文件名中出现的顺序越接近，分数越高）
            if score > 0:
                # 检查核心关键词的组合
                core_count = sum(1 for keyword in pattern_data['core_keywords'] if keyword in template_name_lower)
                secondary_count = sum(1 for keyword in pattern_data['secondary_keywords'] if keyword in template_name_lower)
                
                # 组合分数
                combination_score = (core_count * 3 + secondary_count) * 10
                score += combination_score
                
                # 长度相似度加分
                len_similarity = min(len(template_name_lower), len(sheet_name)) / max(len(template_name_lower), len(sheet_name))
                score += int(len_similarity * 10)
            
            semantic_scores[sheet_name] = score
        
        # 找到语义相似度最高的
        if semantic_scores:
            # 按分数排序
            sorted_matches = sorted(semantic_scores.items(), key=lambda x: x[1], reverse=True)
            best_semantic_match, best_semantic_score = sorted_matches[0]
            
            # 只有当语义相似度超过阈值时才使用
            if best_semantic_score > 50:
                best_match = best_semantic_match
                best_score = best_semantic_score
                print(f"  语义匹配成功: '{template_name}' -> '{best_match}' (语义分数: {best_score})")
            else:
                # 如果分数不够高，尝试更通用的匹配
                print(f"  语义匹配分数过低，尝试通用匹配")
                # 通用匹配：根据核心关键词
                general_matches = []
                for sheet_name, pattern_data in semantic_patterns.items():
                    if any(keyword in template_name_lower for keyword in pattern_data['core_keywords']):
                        general_matches.append((sheet_name, semantic_scores.get(sheet_name, 0)))
                
                if general_matches:
                    general_matches.sort(key=lambda x: x[1], reverse=True)
                    best_general_match, best_general_score = general_matches[0]
                    if best_general_score > 30:
                        best_match = best_general_match
                        best_score = best_general_score
                        print(f"  通用语义匹配成功: '{template_name}' -> '{best_general_match}' (分数: {best_general_score})")
    
    # 如果找到匹配，返回最佳匹配
    if best_match:
        print(f"  模板匹配: '{template_name}' -> '{best_match}' (分数: {best_score})")
        return best_match
    
    # 入院记录（默认）
    print(f"  模板匹配: '{template_name}' -> '入院记录（西医）' (默认)")
    return '入院记录（西医）'

def is_chinese_template(template_path):
    """
    判断模板是否为中医模板
    Returns: bool - True if it's a Chinese medicine template
    """
    # 通过文件名判断
    filename = template_path.name.lower()
    if any(keyword in filename for keyword in ['中医', '中药', 'chinese', 'tcmm']):
        return True
    
    # 通过文件内容判断（如果是PDF或DOCX，这里简化处理，实际项目中可以读取内容）
    # 这里暂时只基于文件名判断
    return False

def filter_standards_by_template_type(standards_data, is_chinese):
    """
    根据模板类型过滤标准数据
    - 非中医模板：保留病历类型为西医的元素、具体记录类型的元素或无明确类型的元素
    - 中医模板：保留病历类型为中医的元素，以及无明确类型的通用元素
    """
    filtered_data = {}
    
    for data_element, element_data in standards_data.items():
        # 获取病历类型信息
        medical_record_type = element_data.get('medical_record_type', '')
        record_type_str = str(medical_record_type).lower()
        
        if is_chinese:
            # 中医模板：保留病历类型为中医的元素，以及无明确类型的通用元素
            if '中医' in record_type_str or not medical_record_type:
                filtered_data[data_element] = element_data
        else:
            # 西医模板：保留病历类型为西医的元素、具体记录类型的元素或无明确类型的元素
            # 具体记录类型包括：24小时内入出院记录、首次病程记录等
            if '西医' in record_type_str or not medical_record_type or ('中医' not in record_type_str):
                filtered_data[data_element] = element_data

    return filtered_data


def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file"""
    text = ""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"✗ 读取PDF文件出错 {pdf_path}: {e}", file=sys.stderr)
        return ""


def extract_text_from_docx(docx_path):
    """Extract text from DOCX file"""
    try:
        from docx import Document
        doc = Document(docx_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        print(f"✗ 读取DOCX文件出错 {docx_path}: {e}", file=sys.stderr)
        return ""





def extract_data_elements_from_template(text):
    """
    从模板文本中提取数据元素
    返回：模板中找到的数据元素名称列表，保持原始顺序
    """
    data_elements = []
    
    # 预处理：清理文本中的多余空格和换行
    # 处理PDF提取时的格式问题
    
    # 处理页眉数据：识别并排除页眉相关的关键词
    lines = text.split('\n')
    content_lines = []
    
    # 定义页眉关键词
    header_keywords = [
        # 医疗机构名称
        '医院', '医疗机构', '医疗单位', '人民医院', '中心医院', '附属医院', '中医院', 
        '中西医结合医院', '第一医院', '第二医院', '第三医院', '第四医院', '第五医院',
        '市医院', '县医院', '区医院', '乡医院', '镇医院', '大学医院', '医学院附属医院',
        '军医医院', '部队医院', '专科医院', '综合医院', '骨科医院', '眼科医院', '儿科医院',
        '妇产科医院', '传染病医院', '精神病医院', '肿瘤医院', '心血管医院',
        # 病历名称
        '病历', '病历记录', '记录', '模板', '住院病历', '门诊病历', '病历模板', '医疗记录', 
        '医学记录', '病历首页', '入院记录', '出院记录', '病程记录', '手术记录', '会诊记录',
        '抢救记录', '死亡记录', '护理记录', '医嘱记录', '检查记录', '检验记录'
        # 移除基本信息标识，这些不应被视为页眉
    ]
    
    # 定义基本信息元素，这些元素所在的行不应被视为页眉
    basic_info_elements = ['科室', '床号', '病案号', '住院号', '门诊号', '科别', '病区', '病房', '急诊号']
    
    # 逐行处理，排除页眉数据
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 检查是否包含基本信息元素
        has_basic_info = False
        for basic_info in basic_info_elements:
            if basic_info in line:
                has_basic_info = True
                break
        
        # 如果包含基本信息元素，排除该行
        if has_basic_info:
            continue
        
        # 检查是否包含页眉关键词
        is_header = False
        for keyword in header_keywords:
            if keyword in line:
                is_header = True
                break
        
        # 如果不是页眉数据，添加到内容行
        if not is_header:
            content_lines.append(line)
    
    # 构建处理后的文本
    if content_lines:
        processed_text = '\n'.join(content_lines)
    else:
        # 如果所有行都是页眉数据，不提取数据元素
        return []
    
    # 清理乱码和特殊字符
    processed_text = re.sub(r'[\x00-\x1f\x7f]', '', processed_text)  # 移除控制字符
    processed_text = processed_text.strip()
    
    # 预处理1：创建无空格版本用于匹配
    no_space_text = re.sub(r'\s+', '', processed_text)
    
    # 预处理2：保留原始空格的文本用于模式匹配
    original_text = processed_text
    
    # 预处理3：创建空格标准化版本（保留单个空格）
    normalized_text = re.sub(r'\s+', ' ', processed_text)
    
    # 排除列表：不需要识别的元素
    EXCLUDE_ELEMENTS = {
        # 医院相关
        '医院', '医院名称', '医疗', '医学', '医疗机构', '医疗单位', '医疗机构名称',
        # 病历相关
        '病历', '病历记录', '记录', '模板', '住院病历', '门诊病历', '病历模板', '医疗记录', '医学记录',
        '病历首页', '入院记录', '出院记录', '病程记录', '手术记录', '会诊记录',
        '抢救记录', '死亡记录', '护理记录', '医嘱记录', '检查记录', '检验记录',
        # 医院名称相关模式
        '人民医院', '中心医院', '附属医院', '中医院', '中西医结合医院',
        '第一医院', '第二医院', '第三医院', '第四医院', '第五医院',
        '市医院', '县医院', '区医院', '乡医院', '镇医院',
        '大学医院', '医学院附属医院', '军医医院', '部队医院',
        '专科医院', '综合医院', '骨科医院', '眼科医院', '儿科医院',
        '妇产科医院', '传染病医院', '精神病医院', '肿瘤医院', '心血管医院',
        '中医院', '中医医院', '中西医结合医院',
        # 页眉常见元素 - 仅排除页眉特有的元素
        '病历号', '病案号', '医师', '医生', '护士', '护理',
        # 页眉基本信息元素
        '科别', '床号', '住院号', '科室', '病区'
    }
    
    # 检查元素是否应该排除
    def should_exclude(element):
        # 检查是否在排除列表中
        if element in EXCLUDE_ELEMENTS:
            return True
        # 检查是否包含医院相关关键词（医疗机构名称）
        hospital_keywords = ['医院', '医学院', '军医', '部队', '大学', '医疗机构', '医疗单位']
        if any(keyword in element for keyword in hospital_keywords):
            return True
        # 检查是否包含病历名称相关关键词
        record_keywords = ['病历', '记录', '模板']
        if any(keyword in element for keyword in record_keywords):
            # 排除病历名称，但保留具体的病历内容元素
            # 例如：排除"住院病历"，但保留"主诉"
            # 1. 直接匹配常见病历名称
            common_record_names = ['住院病历', '门诊病历', '病历首页', '入院记录', '出院记录', '病程记录', 
                                  '手术记录', '会诊记录', '抢救记录', '死亡记录', '护理记录', '医嘱记录', 
                                  '检查记录', '检验记录', '病历记录', '医疗记录', '医学记录', '病历模板']
            if element in common_record_names:
                return True
            # 2. 检查是否以病历相关关键词结尾
            if any(element.endswith(keyword) for keyword in record_keywords):
                # 排除长度较短的病历名称
                if len(element) <= 8:
                    return True
            # 3. 检查是否包含病历名称的典型模式
            if any(pattern in element for pattern in ['病历', '记录', '模板']):
                # 排除可能的病历名称组合
                if len(element) <= 10 and not any(term in element for term in ['主诉', '现病史', '既往史', '个人史', '家族史', '婚育史', '月经史', '体格检查', '辅助检查', '诊断', '治疗']):
                    return True
        # 检查长度是否过长（可能是医院名称或其他页眉元素）
        if len(element) > 10:
            return True
        return False
    
    # 拆分错误合并的元素
    def split_merged_elements(element):
        """
        拆分错误合并的元素，例如"为主诉入院入院时间" -> ["主诉", "入院时间"]
        """
        if len(element) <= 2:
            return [element]
        
        # 常见的医疗数据元素关键词（扩展版）
        common_medical_keywords = [
            # 基本信息
            '姓名', '性别', '年龄', '民族', '职业', '婚姻', '住址', '工作单位', '出生地', '联系方式', '身份证号',
            '床号', '住院号', '门诊号', '科室', '病区', '床位号',
            
            # 时间信息
            '入院时间', '记录时间', '出院时间', '手术时间', '死亡时间', '死亡日期', '交班日期', '接班日期',
            
            # 病史信息
            '主诉', '现病史', '既往史', '个人史', '家族史', '婚育史', '月经史', '生育史',
            '过敏史', '传染病史', '输血史', '手术史', '外伤史', '手术外伤史', '预防接种史',
            
            # 临床信息
            '系统回顾', '体格检查', '辅助检查', '生命体征', '一般情况', '专科情况',
            
            # 诊断信息
            '初步诊断', '入院诊断', '出院诊断', '临床诊断', '病理诊断', '影像诊断', '鉴别诊断', '诊断依据', '术中诊断',
            
            # 手术信息
            '手术名称', '手术方案', '手术经过', '手术记录', '麻醉方式',
            
            # 治疗信息
            '诊疗经过', '治疗方案', '用药情况', '护理措施', '出院医嘱',
            
            # 状态信息
            '入院情况', '出院情况', '目前情况', '病情变化', '抢救经过', '抢救结果',
            
            # 其他信息
            '病史陈述者', '医师签名', '护士签名', '患方签名', '家属签名', '可靠性', '陈述内容可靠标志',
            '交班注意事项', '接班注意事项', '转入原因', '转出原因'
        ]
        
        # 按长度降序排序，优先匹配长元素
        common_keywords_sorted = sorted(common_medical_keywords, key=len, reverse=True)
        
        # 检查是否包含常见元素
        found_elements = []
        remaining = element
        
        # 第一轮：匹配常见医疗元素
        for common_elem in common_keywords_sorted:
            if common_elem in remaining:
                found_elements.append(common_elem)
                remaining = remaining.replace(common_elem, '')
        
        # 第二轮：特殊处理常见的合并模式
        special_patterns = {
            '床号住院号': ['床号', '住院号'],
            '过敏史主': ['过敏史', '主诉'],
            '入院时间民': ['入院时间'],
            '工作单位性': ['工作单位', '性别'],
            '患者本人婚': ['患者本人', '婚姻'],
            '住址年': ['住址'],
            '入院情况诊疗经过': ['入院情况', '诊疗经过'],
            '诊疗经过目前情况': ['诊疗经过', '目前情况'],
            '目前情况诊疗计划': ['目前情况', '诊疗计划'],
            '诊断依据鉴别诊断': ['诊断依据', '鉴别诊断'],
            '目前情况交班注意事项': ['目前情况', '交班注意事项'],
            '诊断手术名称': ['诊断', '手术名称']
        }
        
        if element in special_patterns:
            return special_patterns[element]
        
        # 如果找到了拆分的元素，返回它们
        if found_elements:
            # 过滤掉空元素和不需要的元素
            found_elements = [e for e in found_elements if len(e) >= 2 and not should_exclude(e)]
            # 检查是否存在过度拆分，例如"术中诊断"被拆分为"术中"和"诊断"
            if len(found_elements) == 2:
                combined = ''.join(found_elements)
                if combined in common_medical_keywords:
                    return [combined]
            return found_elements if found_elements else [element]
        
        # 第三轮：智能拆分 - 基于词汇边界的拆分
        # 尝试从右到左查找词汇边界
        if len(element) > 4:
            # 常见的医疗术语后缀
            medical_suffixes = ['史', '检查', '诊断', '时间', '日期', '医嘱', '签名', '入院', '出院', '记录', '床号', '住院号',
                               '情况', '经过', '计划', '依据', '措施', '注意事项', '原因', '名称', '方案', '经过', '方式']
            
            # 常见的医疗术语前缀
            medical_prefixes = ['术中', '术后', '术前', '入院', '出院', '目前', '诊疗', '诊断', '交班', '接班', '转入', '转出']
            
            # 从右到左查找可能的拆分点
            for i in range(len(element)-1, 1, -1):
                # 检查当前位置是否是一个常见医疗术语的结尾
                suffix = element[i:]
                if any(suffix == medical_suffix or suffix.endswith(medical_suffix) for medical_suffix in medical_suffixes):
                    # 检查前半部分是否是一个有效的医疗术语
                    part1 = element[:i]
                    part2 = element[i:]
                    
                    # 检查两部分是否都有意义
                    if len(part1) >= 2 and len(part2) >= 2:
                        # 检查是否是常见的医疗术语结构
                        if any(keyword in part1 for keyword in medical_prefixes) or \
                           any(keyword in part2 for keyword in medical_suffixes):
                            # 检查是否存在过度拆分，例如"术中诊断"不应该被拆分
                            combined = part1 + part2
                            if combined in common_medical_keywords:
                                return [combined]
                            return [part1, part2]
        
        # 尝试基于关键词拆分
        if len(element) > 4:
            # 基于常见关键词拆分
            keywords = ['史', '检查', '诊断', '时间', '日期', '医嘱', '签名', '入院', '出院', '记录', '床号', '住院号',
                       '情况', '经过', '计划', '依据', '措施', '注意事项', '原因', '名称', '方案', '方式']
            for keyword in keywords:
                if keyword in element:
                    # 找到关键词位置
                    idx = element.find(keyword)
                    if idx > 0:
                        # 拆分前半部分和后半部分
                        part1 = element[:idx]
                        part2 = element[idx:]
                        if len(part1) >= 2 and len(part2) >= 2:
                            # 检查是否存在过度拆分
                            combined = part1 + part2
                            if combined in common_medical_keywords:
                                return [combined]
                            return [part1, part2]
        
        return [element]
    
    # 辅助函数：检查两个字符串是否有两个以上相同的关键词
    def has_common_keywords(str1, str2):
        # 提取关键词（按常见医疗术语后缀拆分）
        keywords = ['史', '检查', '诊断', '时间', '日期', '医嘱', '签名', '入院', '出院', '记录', '床号', '住院号',
                   '情况', '经过', '计划', '依据', '措施', '注意事项', '原因', '名称', '方案', '方式', '程度', '可靠']
        
        # 提取str1中的关键词
        str1_keywords = set()
        for keyword in keywords:
            if keyword in str1:
                str1_keywords.add(keyword)
        
        # 提取str2中的关键词
        str2_keywords = set()
        for keyword in keywords:
            if keyword in str2:
                str2_keywords.add(keyword)
        
        # 提取共同字符
        common_chars = set(str1) & set(str2)
        
        # 检查是否有两个以上相同的关键词或三个以上相同的字符
        return len(str1_keywords & str2_keywords) >= 2 or len(common_chars) >= 3
    
    # Pattern 0: 标题+花括号组合模式 "标题：{数据元}"
    # 处理用户要求的情况：当文字后面只有一个{数据元}格式的内容，且两者可以模糊匹配时，处理为一个数据元
    combined_pattern = r'(?<!\w)([\u4e00-\u9fa5]{2,15})\s*[：:]\s*\{([^}]+)\}'
    combined_matches = re.findall(combined_pattern, normalized_text)
    for heading, braced_content in combined_matches:
        heading_clean = heading.strip()
        braced_clean = braced_content.strip()
        
        # 检查标题和花括号内容是否有共同关键词
        if has_common_keywords(heading_clean, braced_clean):
            # 如果匹配，只保留标题作为数据元
            no_space_heading = re.sub(r'\s+', '', heading_clean)
            split_headings = split_merged_elements(no_space_heading)
            for elem in split_headings:
                if len(elem) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', elem) and not should_exclude(elem) and elem not in data_elements:
                    data_elements.append(elem)
        else:
            # 如果不匹配，分别处理标题和花括号内容
            # 处理标题
            no_space_heading = re.sub(r'\s+', '', heading_clean)
            # 直接使用原始元素，不进行拆分
            if len(no_space_heading) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', no_space_heading) and not should_exclude(no_space_heading) and no_space_heading not in data_elements:
                data_elements.append(no_space_heading)
            # 处理花括号内容
            # 直接使用原始元素，不进行拆分
            if len(braced_clean) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', braced_clean) and not should_exclude(braced_clean) and braced_clean not in data_elements:
                data_elements.append(braced_clean)

    # Pattern 1: 花括号表示法 {数据元}
    # 注意：这里只处理单独的花括号，不处理已经在combined_pattern中处理过的
    # 当花括号里面的文字内容和花括号前面的文字内容不一致时，以花括号前面的文字内容为准
    braced_pattern = r'(?<![:：])([\u4e00-\u9fa5]{2,15})?\s*\{([^}]+)\}'
    matches = re.findall(braced_pattern, processed_text)
    for prefix, content in matches:
        # 清理内容
        content_cleaned = content.strip()
        prefix_cleaned = prefix.strip() if prefix else ""
        
        # 确定数据元名称：优先使用前缀，如果没有前缀则使用花括号内容
        if prefix_cleaned and len(prefix_cleaned) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', prefix_cleaned):
            element_name = prefix_cleaned
        else:
            element_name = content_cleaned
        
        # 直接使用确定的元素名称，不进行拆分
        if len(element_name) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', element_name) and not should_exclude(element_name) and element_name not in data_elements:
            data_elements.append(element_name)

    # Pattern 2: 冒号前的标题 "标题："
    # 提取冒号前的部分，支持中英文冒号，支持带空格的标题
    # 使用更精确的正则表达式，确保只匹配单个标题
    # 增加长度限制到15，确保能够匹配"记录日期时间"这样的长数据元
    heading_pattern = r'(?<!\w)([\u4e00-\u9fa5]{2,15})\s*[：:]'
    matches = re.findall(heading_pattern, normalized_text)
    for match in matches:
        cleaned = match.strip()
        # 过滤掉纯数字和不相关的内容
        if len(cleaned) >= 2 and not cleaned.isdigit():
            # 移除空格，以便与白名单匹配
            no_space_cleaned = re.sub(r'\s+', '', cleaned)
            # 直接使用原始元素，不进行拆分
            if len(no_space_cleaned) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', no_space_cleaned) and not should_exclude(no_space_cleaned) and no_space_cleaned not in data_elements:
                data_elements.append(no_space_cleaned)

    # 额外处理：使用更宽松的模式捕获可能被遗漏的标题
    loose_heading_pattern = r'(?<!\w)([\u4e00-\u9fa5]{2,15})\s*[：:]'
    loose_matches = re.findall(loose_heading_pattern, normalized_text)
    for match in loose_matches:
        cleaned = match.strip()
        if len(cleaned) >= 2 and not cleaned.isdigit():
            no_space_cleaned = re.sub(r'\s+', '', cleaned)
            # 直接使用原始元素，不进行拆分
            if len(no_space_cleaned) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', no_space_cleaned) and not should_exclude(no_space_cleaned) and no_space_cleaned not in data_elements:
                data_elements.append(no_space_cleaned)

    # Pattern 2b: 专门处理带空格的常见医疗数据元素
    # 针对"主 诉"这样的情况
    common_elements_with_spaces = ['主 诉', '现 病 史', '既 往 史', '个 人 史', '家 族 史', '婚 育 史', '月 经 史', '体 格 检 查', '辅 助 检 查']
    for element_with_spaces in common_elements_with_spaces:
        if element_with_spaces in processed_text:
            # 移除空格，得到标准元素名
            standard_element = re.sub(r'\s+', '', element_with_spaces)
            if not should_exclude(standard_element) and standard_element not in data_elements:
                data_elements.append(standard_element)

    # Pattern 3: 多个空格后的内容（表单常见格式）
    # 改进：使用更严格的边界识别，确保只匹配完整的词语
    # 增加长度限制到15，确保能够匹配"记录日期时间"这样的长数据元
    spaced_pattern = r'(?<![\u4e00-\u9fa5])([\u4e00-\u9fa5]{2,15})\s{2,}'
    matches = re.findall(spaced_pattern, processed_text)
    for match in matches:
        cleaned = match.strip()
        if len(cleaned) >= 2 and not cleaned.isdigit():
            # 检查是否是有效的医疗数据元素
            if not should_exclude(cleaned):
                # 直接使用原始元素，不进行拆分
                if len(cleaned) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', cleaned) and not should_exclude(cleaned) and cleaned not in data_elements:
                    data_elements.append(cleaned)

    # Pattern 4: 基本信息元素匹配
    # 匹配常见的基本信息元素，这些元素通常在模板开头以表格形式出现
    basic_info_elements = ['姓名', '性别', '年龄', '民族', '职业', '婚姻', '住址', '出生地', '工作单位', '联系方式', '身份证号', '床号', '住院号', '门诊号', '科室', '科别', '病区', '床位号', '可靠性', '记录时间', '记录日期', '记录年月日', '记录日', '记录日期时间', '时间']
    for element in basic_info_elements:
        # 创建带空格的正则模式，例如'姓\s*名'匹配'姓名'、'姓 名'等
        element_pattern = re.sub(r'(.)', r'\1\\s*', element)
        # 使用更宽松的边界匹配，确保能匹配到表格中的元素
        pattern = r'(' + element_pattern + r')'
        if re.search(pattern, normalized_text) and not should_exclude(element) and element not in data_elements:
            data_elements.append(element)

    # 清理和最终过滤
    cleaned_elements = []
    # 保持元素在模板中出现的顺序
    # 1. 首先按行处理文本，提取元素顺序
    line_elements = []
    lines = processed_text.split('\n')
    
    # 记录元素的位置（行号和列顺序）
    element_positions = {}
    
    for line_idx, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        
        # 提取当前行中的元素，按从左到右的顺序
        line_matches = []
        
        # 按从左到右的顺序处理不同模式
        # 1. 花括号表示法 {数据元} - 优先级最高，因为通常是明确的数据元标记
        braced_pattern = r'\{([^}]+)\}'
        matches = re.finditer(braced_pattern, line)
        for match in matches:
            item = match.group(1).strip()
            if not should_exclude(item):
                # 直接使用原始元素，不进行拆分
                if len(item) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', item) and not should_exclude(item):
                    line_matches.append(item)
                    # 记录元素的位置
                    if item not in element_positions:
                        element_positions[item] = (line_idx, len(line_matches) - 1)
        
        # 2. 冒号前的标题 "标题：" - 常见的表格标题格式
        heading_pattern = r'(?<!\w)([\u4e00-\u9fa5]{2,15})\s*[：:]'
        # 标准化当前行
        normalized_line = re.sub(r'\s+', ' ', line)
        matches = re.finditer(heading_pattern, normalized_line)
        for match in matches:
            cleaned = match.group(1).strip()
            if len(cleaned) >= 2 and not cleaned.isdigit():
                item = re.sub(r'\s+', '', cleaned)
                # 直接使用原始元素，不进行拆分
                if len(item) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', item) and not should_exclude(item):
                    line_matches.append(item)
                    # 记录元素的位置
                    if item not in element_positions:
                        element_positions[item] = (line_idx, len(line_matches) - 1)
        
        # 3. 多个空格后的内容（表单常见格式） - 表格中常见的格式
        spaced_pattern = r'(?<![\u4e00-\u9fa5])([\u4e00-\u9fa5]{2,15})\s{2,}'
        matches = re.finditer(spaced_pattern, line)
        for match in matches:
            item = match.group(1).strip()
            if len(item) >= 2 and not item.isdigit() and not should_exclude(item):
                # 直接使用原始元素，不进行拆分
                if len(item) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', item) and not should_exclude(item):
                    line_matches.append(item)
                    # 记录元素的位置
                    if item not in element_positions:
                        element_positions[item] = (line_idx, len(line_matches) - 1)
        
        # 4. 专门处理带空格的常见医疗数据元素
        common_elements_with_spaces = ['主 诉', '现 病 史', '既 往 史', '个 人 史', '家 族 史', '婚 育 史', '月 经 史', '体 格 检 查', '辅 助 检 查']
        for element_with_spaces in common_elements_with_spaces:
            if element_with_spaces in line:
                item = re.sub(r'\s+', '', element_with_spaces)
                if not should_exclude(item) and item not in line_matches:
                    line_matches.append(item)
                    # 记录元素的位置
                    if item not in element_positions:
                        element_positions[item] = (line_idx, len(line_matches) - 1)
        
        # 5. 基本信息元素匹配 - 确保表格中的基本信息元素被捕获
        basic_info_elements = ['姓名', '性别', '年龄', '民族', '职业', '婚姻', '住址', '出生地', '工作单位', '联系方式', '身份证号', '床号', '住院号', '门诊号', '科室', '科别', '病区', '床位号', '可靠性', '记录时间', '记录日期', '记录年月日', '记录日', '记录日期时间', '时间']
        for element in basic_info_elements:
            # 创建带空格的正则模式，例如'姓\s*名'匹配'姓名'、'姓 名'等
            element_pattern = re.sub(r'(.)', r'\1\\s*', element)
            # 使用更宽松的边界匹配，确保能匹配到表格中的元素
            pattern = r'(' + element_pattern + r')'
            if re.search(pattern, line) and not should_exclude(element) and element not in line_matches:
                line_matches.append(element)
                # 记录元素的位置
                if element not in element_positions:
                    element_positions[element] = (line_idx, len(line_matches) - 1)
        
        # 去重并添加到line_elements，保持从左到右的顺序
        seen_in_line = set()
        for item in line_matches:
            if item not in seen_in_line and not should_exclude(item):
                seen_in_line.add(item)
                line_elements.append(item)
    
    # 按元素在模板中出现的顺序排序：先按行号，再按列顺序
    # 3. 按顺序添加到cleaned_elements，确保去重
    seen = set()
    
    # 按行号和列顺序排序所有元素
    sorted_elements = sorted(line_elements, key=lambda x: element_positions.get(x, (9999, 9999)))
    
    # 添加排序后的元素
    for element in sorted_elements:
        if element not in seen and not should_exclude(element):
            seen.add(element)
            cleaned_elements.append(element)
    
    # 4. 添加剩余的元素（如果有）
    for element in data_elements:
        if element not in seen and len(element) >= 2 and re.match(r'^[\u4e00-\u9fa5]+$', element) and not should_exclude(element):
            seen.add(element)
            cleaned_elements.append(element)

    # 4. 最终清理：处理错误数据元
    final_elements = []
    error_mappings = {
        '入院时间民': '入院时间',
        '过敏史主': '过敏史',
        '住址年': '住址',
        '可靠职': '职业',
        '工作单位性': '工作单位',
        '患者本人婚': '婚姻'
    }
    
    # 5. 数据元合并：将语义相似的数据元合并为一个主要数据元
    def merge_similar_elements(elements):

        
        # 相似数据元映射表
        similar_groups = {
            '入院时间': ['入院时间', '入院日期', '入院年月日', '入院日', '入院日期时间'],
            '出院时间': ['出院时间', '出院日期', '出院年月日', '出院日', '出院日期时间'],
            '记录时间': ['记录时间', '记录日期', '记录年月日', '记录日', '记录日期时间', '时间'],
            '手术时间': ['手术时间', '手术日期', '手术年月日', '手术日', '手术日期时间'],
            '死亡时间': ['死亡时间', '死亡日期', '死亡年月日', '死亡日', '死亡日期时间'],
            '出生时间': ['出生时间', '出生日期', '出生年月日', '出生日', '出生日期时间'],
            '病史可靠程度': ['病史可靠程度', '可靠程度', '可靠性', '病史可靠性'],
            '主诉': ['主诉', '主 诉'],
            '现病史': ['现病史', '现 病 史'],
            '既往史': ['既往史', '既 往 史'],
            '个人史': ['个人史', '个 人 史'],
            '家族史': ['家族史', '家 族 史'],
            '婚育史': ['婚育史', '婚 育 史'],
            '月经史': ['月经史', '月 经 史'],
            '体格检查': ['体格检查', '体 格 检 查'],
            '辅助检查': ['辅助检查', '辅 助 检 查']
        }
        
        # 反向映射：从相似元素到主要元素
        reverse_mapping = {}
        for main_elem, similar_elems in similar_groups.items():
            for elem in similar_elems:
                reverse_mapping[elem] = main_elem
        
        # 合并元素
        merged = []
        seen_main = set()
        
        # 检查是否有时间相关元素
        has_time_element = False
        
        for elem in elements:
            # 检查是否在相似元素映射中
            if elem in reverse_mapping:
                main_elem = reverse_mapping[elem]
                if main_elem not in seen_main and not should_exclude(main_elem):
                    seen_main.add(main_elem)
                    merged.append(main_elem)
                    # 标记是否有时间相关元素
                    if main_elem in ['入院时间', '出院时间', '记录时间', '手术时间', '死亡时间', '出生时间']:
                        has_time_element = True
            else:
                # 如果不在映射中，直接添加
                if elem not in seen_main and not should_exclude(elem):
                    seen_main.add(elem)
                    merged.append(elem)
                    # 标记是否有时间相关元素
                    if '时间' in elem or '日期' in elem:
                        has_time_element = True
        
        # 如果没有记录时间，但有其他时间元素，添加记录时间
        if '记录时间' not in seen_main and has_time_element:
            # 尝试找到其他时间元素的位置，将记录时间插入到附近
            time_element_positions = []
            for i, elem in enumerate(merged):
                if elem in ['入院时间', '出院时间', '手术时间', '死亡时间', '出生时间']:
                    time_element_positions.append(i)
            
            if time_element_positions:
                # 找到最后一个时间元素的位置，将记录时间插入到其后
                last_time_pos = max(time_element_positions)
                merged.insert(last_time_pos + 1, '记录时间')
                seen_main.add('记录时间')
            else:
                # 如果没有找到其他时间元素，添加到列表末尾
                seen_main.add('记录时间')
                merged.append('记录时间')
        
        return merged
    
    # 先处理错误数据元
    temp_elements = []
    for elem in cleaned_elements:
        if elem in error_mappings:
            # 替换错误数据元为正确的
            corrected = error_mappings[elem]
            if corrected not in seen and not should_exclude(corrected):
                seen.add(corrected)
                temp_elements.append(corrected)
        else:
            temp_elements.append(elem)
    
    # 然后合并相似数据元
    final_elements = merge_similar_elements(temp_elements)

    return final_elements

def audit_template(template_path, sheet_name, selected_standards=None):
    """
    根据合规标准核查单个模板
    返回：包含核查结果的字典
    """
    print(f"\n  📄 模板文件: {template_path.name}")
    print(f"  对比标准: {sheet_name}")

    try:
        # 加载对应sheet的合规标准
        standards_data = load_compliance_standards(sheet_name)
        
        # 检查是否成功加载标准数据
        if not standards_data:
            print(f"  ✗ 未能加载标准数据，可能工作表不存在或结构不符合要求")
            # 返回包含错误信息的结果
            results = {
                'template_name': template_path.name,
                'template_path': str(template_path),
                'audit_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'sheet_name': sheet_name,
                'found_elements': [],
                'compliance_by_standard': {},
                'missing_required': {},
                'present_optional': {},
                'total_elements': 0,
                'found_count': 0,
                'is_chinese_template': False,
                'error': '未能加载标准数据'
            }
            return results

        # 判断模板类型
        is_chinese = is_chinese_template(template_path)
        print(f"  模板类型: {'中医模板' if is_chinese else '西医模板'}")

        # 根据模板类型过滤标准数据
        filtered_standards = filter_standards_by_template_type(standards_data, is_chinese)
        print(f"  过滤后标准元素数量: {len(filtered_standards)}")

        # Extract text from template
        template_text = ""
        if template_path.suffix.lower() == '.pdf':
            template_text = extract_text_from_pdf(template_path)
        elif template_path.suffix.lower() == '.docx':
            template_text = extract_text_from_docx(template_path)
        else:
            print(f"  ✗ 不支持的文件格式: {template_path.suffix}", file=sys.stderr)
            return None

        # Extract data elements from template
        found_elements = extract_data_elements_from_template(template_text)
        print(f"  ✓ 从模板中提取到 {len(found_elements)} 个数据元素")

        # Analyze compliance
        results = {
            'template_name': template_path.name,
            'template_path': str(template_path),
            'audit_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'sheet_name': sheet_name,
            'found_elements': found_elements,
            'compliance_by_standard': {},
            'missing_required': {},
            'present_optional': {},
            'total_elements': len(filtered_standards),
            'found_count': len(found_elements),
            'is_chinese_template': is_chinese
        }

        # Get standards to check
        standards_to_check = selected_standards if selected_standards else STANDARDS.values()

        # Check each standard
        for standard_name in standards_to_check:
            required_missing = []
            required_found = []
            optional_found = []
            compliance_score = 0
            total_required = 0
            all_required_elements = []

            # 检查该标准是否存在（至少有一个必需项）
            has_requirements = False
            for element_name, element_data in filtered_standards.items():
                requirement = element_data['requirements'].get(standard_name, '否')
                if requirement == '是':
                    has_requirements = True
                    all_required_elements.append(element_name)
                    break
            
            # 如果标准不存在（没有必需项），跳过
            if not has_requirements:
                print(f"    ⚠ 跳过标准: {standard_name} (无必需项)")
                continue

            # 分析合规性
            for element_name, element_data in filtered_standards.items():
                requirement = element_data['requirements'].get(standard_name, '否')
                is_found = check_element_found(element_name, found_elements)

                # 通用逻辑：适用于所有工作表
                # "是" = 必需（必须包含）
                # "否" = 可选（可以包含）
                if requirement == '是':
                    # 必需项：应该包含
                    total_required += 1
                    if not is_found:
                        required_missing.append(element_name)
                    else:
                        compliance_score += 1
                        required_found.append(element_name)
                else:
                    # 可选项：可以包含
                    if is_found:
                        optional_found.append(element_name)

            # 确保all_required_elements包含所有必需项
            if len(all_required_elements) != total_required:
                all_required_elements = []
                for element_name, element_data in filtered_standards.items():
                    requirement = element_data['requirements'].get(standard_name, '否')
                    if requirement == '是':
                        all_required_elements.append(element_name)

            # Calculate compliance percentage
            compliance_percent = (compliance_score / total_required * 100) if total_required > 0 else 100

            results['compliance_by_standard'][standard_name] = {
                'compliance_percent': round(compliance_percent, 2),
                'total_required': total_required,
                'found_required': compliance_score,
                'missing_required_count': len(required_missing),
                'optional_found_count': len(optional_found)
            }

            results['missing_required'][standard_name] = required_missing
            results['present_optional'][standard_name] = optional_found
            # 新增：存储每个标准的完整必需项列表
            if 'all_required_elements' not in results:
                results['all_required_elements'] = {}
            results['all_required_elements'][standard_name] = all_required_elements

            # 显示合规结果
            status_icon = "✓" if compliance_percent >= 80 else "⚠" if compliance_percent >= 50 else "✗"
            print(f"    {status_icon} {standard_name}: 合规率 {compliance_percent:.2f}% (缺失{len(required_missing)}项必需元素)")

        return results
    except Exception as e:
        print(f"  ✗ 核查模板时出错: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        # 返回包含错误信息的结果
        results = {
            'template_name': template_path.name,
            'template_path': str(template_path),
            'audit_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'sheet_name': sheet_name,
            'found_elements': [],
            'compliance_by_standard': {},
            'missing_required': {},
            'present_optional': {},
            'total_elements': 0,
            'found_count': 0,
            'is_chinese_template': False,
            'error': str(e)
        }
        return results

def generate_excel_report(all_audit_results, output_path):
    """
    Generate an Excel report with multiple sheets, one for each template audit result
    """
    try:
        # Create a new Excel workbook
        wb = openpyxl.Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            del wb['Sheet']
        
        for audit_results in all_audit_results:
            if not audit_results:
                continue
            
            # Create a new sheet for this template
            template_name = audit_results['template_name']
            # Excel sheet names have 31 character limit
            sheet_name = template_name[:31].replace('/', '_').replace('\\', '_').replace(':', '_')
            ws = wb.create_sheet(title=sheet_name)
            
            # Set column widths to ensure full display
            ws.column_dimensions['A'].width = 35
            ws.column_dimensions['B'].width = 30
            ws.column_dimensions['C'].width = 30
            ws.column_dimensions['D'].width = 30
            ws.column_dimensions['E'].width = 20
            ws.column_dimensions['F'].width = 20
            
            # Header with better formatting
            ws['A1'] = '📋 病历模板规范核查报告'
            ws.merge_cells('A1:F1')
            ws['A1'].font = openpyxl.styles.Font(bold=True, size=18, color='1F497D')
            ws['A1'].alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
            ws['A1'].fill = openpyxl.styles.PatternFill(start_color='E6F3FF', end_color='E6F3FF', fill_type='solid')
            
            # Basic info with better formatting
            info_start_row = 3
            ws['A' + str(info_start_row)] = '模板名称'
            ws['B' + str(info_start_row)] = audit_results['template_name']
            ws['A' + str(info_start_row + 1)] = '核查日期'
            ws['B' + str(info_start_row + 1)] = audit_results['audit_date']
            ws['A' + str(info_start_row + 2)] = '模板路径'
            ws['B' + str(info_start_row + 2)] = audit_results['template_path']
            ws['A' + str(info_start_row + 3)] = '识别的数据元素数量'
            ws['B' + str(info_start_row + 3)] = audit_results['found_count']
            ws['A' + str(info_start_row + 4)] = '模板类型'
            ws['B' + str(info_start_row + 4)] = '中医模板' if audit_results['is_chinese_template'] else '西医模板'
            ws['A' + str(info_start_row + 5)] = '对比标准（Sheet）'
            ws['B' + str(info_start_row + 5)] = audit_results['sheet_name']
            
            # Format info cells
            for row in range(info_start_row, info_start_row + 6):
                ws['A' + str(row)].font = openpyxl.styles.Font(bold=True)
                ws['A' + str(row)].fill = openpyxl.styles.PatternFill(start_color='F5F5F5', end_color='F5F5F5', fill_type='solid')
            
            # Compliance summary table header
            summary_start_row = info_start_row + 7
            ws['A' + str(summary_start_row)] = '规范名称'
            ws['B' + str(summary_start_row)] = '符合率'
            ws['C' + str(summary_start_row)] = '总必需项'
            ws['D' + str(summary_start_row)] = '发现必需项'
            ws['E' + str(summary_start_row)] = '缺失必需项数'
            
            # Apply header formatting
            for col in range(1, 6):
                cell = ws.cell(row=summary_start_row, column=col)
                cell.font = openpyxl.styles.Font(bold=True, color='FFFFFF')
                cell.alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
                cell.fill = openpyxl.styles.PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
            
            # Compliance summary data
            row_idx = summary_start_row + 1
            for standard_name, compliance_data in audit_results['compliance_by_standard'].items():
                ws.cell(row=row_idx, column=1, value=standard_name)
                ws.cell(row=row_idx, column=2, value=f"{compliance_data['compliance_percent']}%")
                ws.cell(row=row_idx, column=3, value=compliance_data['total_required'])
                ws.cell(row=row_idx, column=4, value=compliance_data['found_required'])
                ws.cell(row=row_idx, column=5, value=compliance_data['missing_required_count'])
                # Alternating row colors for better readability
                if row_idx % 2 == 0:
                    for col in range(1, 6):
                        cell = ws.cell(row=row_idx, column=col)
                        cell.fill = openpyxl.styles.PatternFill(start_color='F9F9F9', end_color='F9F9F9', fill_type='solid')
                row_idx += 1

            # All found elements - moved above comparison section
            all_elements_start_row = summary_start_row + len(audit_results['compliance_by_standard']) + 3
            ws['A' + str(all_elements_start_row)] = '📊 模板中识别的所有数据元'
            ws.merge_cells(f'A{all_elements_start_row}:E{all_elements_start_row}')
            ws['A' + str(all_elements_start_row)].font = openpyxl.styles.Font(bold=True, size=14, color='1F497D')
            ws['A' + str(all_elements_start_row)].fill = openpyxl.styles.PatternFill(start_color='E6F3FF', end_color='E6F3FF', fill_type='solid')
            
            # Write elements in separate cells with bullet points - 分四列展示
            ws.cell(row=all_elements_start_row + 1, column=2, value='识别的数据元:')
            ws.cell(row=all_elements_start_row + 1, column=2).font = openpyxl.styles.Font(bold=True)
            
            # 分四列展示数据元
            elements = audit_results['found_elements']
            elements_per_column = (len(elements) + 3) // 4  # 每列元素数量
            columns = [2, 3, 4, 5]  # B, C, D, E列
            
            for i, element in enumerate(elements):
                col_idx = i // elements_per_column
                if col_idx < len(columns):
                    row = all_elements_start_row + 2 + (i % elements_per_column)
                    ws.cell(row=row, column=columns[col_idx], value=f'• {element}')
            
            # Adjust row height
            row_height = elements_per_column + 2

            # Required elements comparison section - moved after all found elements
            comparison_start_row = all_elements_start_row + row_height + 3
            ws['A' + str(comparison_start_row)] = '🔍 必需项对比分析'
            ws.merge_cells(f'A{comparison_start_row}:D{comparison_start_row}')
            ws['A' + str(comparison_start_row)].font = openpyxl.styles.Font(bold=True, size=14, color='1F497D')
            ws['A' + str(comparison_start_row)].fill = openpyxl.styles.PatternFill(start_color='E6F3FF', end_color='E6F3FF', fill_type='solid')
            
            # Comparison table header
            comparison_header_row = comparison_start_row + 1
            ws['A' + str(comparison_header_row)] = '规范名称'
            ws['B' + str(comparison_header_row)] = '标准必需项'
            ws['C' + str(comparison_header_row)] = '模板包含的必需项'
            ws['D' + str(comparison_header_row)] = '模板包含的其他数据元'
            
            # Apply header formatting
            for col in range(1, 5):
                cell = ws.cell(row=comparison_header_row, column=col)
                cell.font = openpyxl.styles.Font(bold=True, color='FFFFFF')
                cell.alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
                cell.fill = openpyxl.styles.PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
            
            # Comparison data with better formatting
            comparison_row_idx = comparison_header_row + 1
            for standard_name in audit_results['compliance_by_standard']:
                # Get all required elements for this standard
                missing_elements = audit_results['missing_required'].get(standard_name, [])
                
                # 使用从audit_template函数传递的完整必需项列表
                all_required_elements = audit_results.get('all_required_elements', {}).get(standard_name, [])
                
                # 如果没有完整的必需项列表，使用原有逻辑计算
                if not all_required_elements:
                    # 原有的逻辑：找到的必需项 + 缺失的必需项
                    found_required_elements = []
                    for element in audit_results['found_elements']:
                        if element not in missing_elements:
                            found_required_elements.append(element)
                    
                    # Combine missing and found to get all required elements
                    all_required_elements = list(set(missing_elements + found_required_elements))
                
                # 计算找到的必需项 - 使用模板中识别的原始数据元
                # 从模板识别的所有数据元中找出与标准必需项语义匹配的元素
                found_required_elements = []
                for element in audit_results['found_elements']:
                    # 检查这个元素是否与标准必需项中的任何一个语义匹配
                    is_required = False
                    for required_element in all_required_elements:
                        # 使用check_element_found函数来检查语义匹配
                        if check_element_found(required_element, [element]):
                            is_required = True
                            break
                    if is_required:
                        found_required_elements.append(element)
                
                # Get optional elements for this standard
                optional_elements = audit_results['present_optional'].get(standard_name, [])
                
                # Write standard name with larger font and center alignment
                ws.cell(row=comparison_row_idx, column=1, value=standard_name)
                max_elements = max(len(all_required_elements), len(found_required_elements), len(optional_elements))
                ws.merge_cells(f'A{comparison_row_idx}:A{comparison_row_idx + max_elements}')
                cell = ws.cell(row=comparison_row_idx, column=1)
                cell.alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
                cell.font = openpyxl.styles.Font(bold=True, size=14, color='1F497D')
                
                # Write standard required elements in separate cells
                ws.cell(row=comparison_row_idx, column=2, value='标准必需项:')
                ws.cell(row=comparison_row_idx, column=2).font = openpyxl.styles.Font(bold=True)
                
                # Write template included required elements in separate cells
                ws.cell(row=comparison_row_idx, column=3, value='模板包含的标准项:')
                ws.cell(row=comparison_row_idx, column=3).font = openpyxl.styles.Font(bold=True)
                
                # Write elements with matching positions
                for i, required_element in enumerate(all_required_elements):
                    ws.cell(row=comparison_row_idx + i + 1, column=2, value=f'• {required_element}')
                    
                    # 查找与标准必需项匹配的模板识别数据元
                    matched_template_element = None
                    for template_element in audit_results['found_elements']:
                        if check_element_found(required_element, [template_element]):
                            matched_template_element = template_element
                            break
                    
                    # 如果找到匹配的模板元素，显示模板中的原始数据元
                    if matched_template_element:
                        ws.cell(row=comparison_row_idx + i + 1, column=3, value=f'• {matched_template_element}')
                    else:
                        # Leave empty if not found
                        ws.cell(row=comparison_row_idx + i + 1, column=3, value='')
                
                # Write optional elements in separate cells
                ws.cell(row=comparison_row_idx, column=4, value='模板包含的其他项:')
                ws.cell(row=comparison_row_idx, column=4).font = openpyxl.styles.Font(bold=True)
                for i, element in enumerate(optional_elements):
                    ws.cell(row=comparison_row_idx + i + 1, column=4, value=f'• {element}')
                
                # Highlight missing elements
                for i, element in enumerate(all_required_elements):
                    if element in missing_elements:
                        cell = ws.cell(row=comparison_row_idx + i + 1, column=2)
                        cell.font = openpyxl.styles.Font(color='C00000')
                        cell.fill = openpyxl.styles.PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')
                
                # Calculate row height needed
                row_height = max_elements + 1
                
                # Add border only between standards (top and bottom borders for the section)
                # Add top border to the first row of the section
                for col in range(1, 5):
                    cell = ws.cell(row=comparison_row_idx, column=col)
                    cell.border = openpyxl.styles.Border(
                        top=openpyxl.styles.Side(style='thin')
                    )
                
                # Add bottom border to the last row of the section
                for col in range(1, 5):
                    cell = ws.cell(row=comparison_row_idx + row_height - 1, column=col)
                    cell.border = openpyxl.styles.Border(
                        bottom=openpyxl.styles.Side(style='thin')
                    )
                
                comparison_row_idx += row_height
            
            # Missing required elements
            missing_start_row = comparison_row_idx + 3
            if any(len(missing) > 0 for missing in audit_results['missing_required'].values()):
                ws['A' + str(missing_start_row)] = '❌ 缺失的必需数据元'
                ws.merge_cells(f'A{missing_start_row}:E{missing_start_row}')
                ws['A' + str(missing_start_row)].font = openpyxl.styles.Font(bold=True, size=14, color='C00000')
                ws['A' + str(missing_start_row)].fill = openpyxl.styles.PatternFill(start_color='FFE6E6', end_color='FFE6E6', fill_type='solid')
                
                missing_row_idx = missing_start_row + 1
                for standard_name, missing_elements in audit_results['missing_required'].items():
                    if missing_elements:
                        ws['B' + str(missing_row_idx)] = standard_name
                        ws['C' + str(missing_row_idx)] = ', '.join(missing_elements)
                        ws.merge_cells(f'C{missing_row_idx}:E{missing_row_idx}')
                        missing_row_idx += 1
                row_idx = missing_row_idx
            else:
                row_idx = missing_start_row

        
        # Save the workbook
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        wb.save(output_path)
        print(f"✓ Excel报告已生成: {output_path}")
        
    except Exception as e:
        print(f"✗ 生成Excel报告时出错: {e}", file=sys.stderr)
        raise

def main():
    """
    Main audit function
    """
    print("=" * 60)
    print("          病历模板规范核查系统")
    print("=" * 60)

    # Check paths
    if not os.path.exists(EXCEL_FILE):
        print(f"✗ 错误: 未找到Excel文件: {EXCEL_FILE}", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(TEMPLATE_FOLDER):
        print(f"✗ 错误: 未找到模板文件夹: {TEMPLATE_FOLDER}", file=sys.stderr)
        sys.exit(1)

    # Find template files
    template_files = []
    for filename in os.listdir(TEMPLATE_FOLDER):
        filepath = os.path.join(TEMPLATE_FOLDER, filename)
        if os.path.isfile(filepath):
            ext = os.path.splitext(filename)[1].lower()
            if ext in ['.pdf', '.docx', '.txt']:
                template_files.append(Path(filepath))

    if not template_files:
        print(f"✗ 在 {TEMPLATE_FOLDER} 中未找到支持的模板文件", file=sys.stderr)
        sys.exit(1)

    print(f"\n【步骤2】发现 {len(template_files)} 个待核查模板文件")

    # 获取所有可用的标准
    available_standards = list(STANDARDS.values())
    print(f"\n可用的标准列表:")
    for i, standard in enumerate(available_standards, 1):
        print(f"{i}. {standard}")
    
    # 自动选择全部标准
    print(f"\n自动选择全部标准进行核查")
    selected_standards = available_standards
    
    print(f"\n选择的标准: {selected_standards}")

    # Audit each template
    print("\n【步骤3】开始核查模板...")
    print("-" * 60)
    
    all_audit_results = []
    
    for idx, template_file in enumerate(template_files, 1):
        print(f"\n[{idx}/{len(template_files)}] 正在核查: {template_file.name}")
        
        # Get the appropriate sheet name for this template
        sheet_name = get_template_sheet_name(template_file.name)
        print(f"  正在加载标准: {sheet_name}")
        
        # Audit the template with the corresponding sheet standards
        audit_results = audit_template(template_file, sheet_name, selected_standards)

        if audit_results:
            all_audit_results.append(audit_results)

    # Generate combined Excel report
    if all_audit_results:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_name = f"病历模板核查报告_{timestamp}.xlsx"
        report_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "核查报告", report_name)
        generate_excel_report(all_audit_results, report_path)

    print("\n" + "=" * 60)
    print("          核查完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()