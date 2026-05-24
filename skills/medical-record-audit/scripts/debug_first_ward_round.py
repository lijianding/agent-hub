#!/usr/bin/env python3
"""
调试上级医师首次查房记录sheet的处理逻辑
"""

import os
import sys
import openpyxl

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 设置Windows控制台UTF-8编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer)

# Get current script directory and construct paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
EXCEL_FILE = os.path.join(PROJECT_ROOT, "省市规范病历解读.xlsx")

# 标准映射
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

def debug_first_ward_round():
    """
    调试上级医师首次查房记录sheet的处理逻辑
    """
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        
        # 检查上级医师首次查房记录sheet
        sheet_name = '上级医师首次查房记录'
        if sheet_name not in wb.sheetnames:
            print(f"❌ 未找到 '{sheet_name}' sheet")
            return
        
        ws = wb[sheet_name]
        print(f"✅ 找到 '{sheet_name}' sheet")
        print(f"总行数: {ws.max_row}")
        print(f"总列数: {ws.max_column}")
        
        # 获取表头
        header_row = []
        for col in range(1, ws.max_column + 1):
            cell_value = ws.cell(row=1, column=col).value
            header_row.append(cell_value)
        
        print("\n表头信息:")
        for i, header in enumerate(header_row, 1):
            print(f"  列{i}: {header}")
        
        # 预定义关键词映射关系
        keyword_mappings = {
            '互联互通规范': ['互联互通', '国家通用'],
            '卫健委规范': ['卫健委', '国家卫健委'],
            '江苏省规范': ['江苏'],
            '山东省规范': ['山东'],
            '安徽省规范': ['安徽'],
            '湖南省规范': ['湖南'],
            '浙江省规范': ['浙江'],
            '湖北省规范': ['湖北'],
            '上海市规范': ['上海'],
            '河北省规范': ['河北'],
            '山西省规范': ['山西'],
            '广西省规范': ['广西'],
            '广东省规范': ['广东'],
            '福建省规范': ['福建'],
            '黑龙江省规范': ['黑龙江']
        }
        
        # 计算匹配分数的函数
        def calculate_match_score(standard_name, header_value):
            if not header_value:
                return 0
            
            header_str = str(header_value)
            score = 0
            
            # 检查标准名称是否完全匹配
            if standard_name == header_str:
                return 100
            
            # 检查标准名称是否在表头中
            if standard_name in header_str:
                score += 10
            
            # 检查关键词匹配
            for standard_key, keywords in keyword_mappings.items():
                if standard_key in standard_name:
                    for keyword in keywords:
                        if keyword in header_str:
                            score += len(keyword)  # 关键词越长，分数越高
            
            # 年份匹配加分
            if '20' in standard_name and any('20' in header_str for _ in range(1)):
                # 提取年份并匹配
                import re
                standard_year = re.search(r'20\d{2}', standard_name)
                header_year = re.search(r'20\d{2}', header_str)
                if standard_year and header_year:
                    if standard_year.group() == header_year.group():
                        score += 10
            
            return score
        
        # 为每个标准找到最佳匹配的列
        standard_col_map = {}
        for standard_name in STANDARDS.values():
            best_col_idx = -1
            best_score = 0
            
            for col_idx, header_value in enumerate(header_row):
                score = calculate_match_score(standard_name, header_value)
                if score > best_score:
                    best_score = score
                    best_col_idx = col_idx
            
            # 只有找到匹配才建立映射（最低分数阈值）
            if best_score >= 2:  # 至少要匹配到2个字符的关键词
                standard_col_map[standard_name] = best_col_idx
                print(f"  匹配成功: {standard_name} -> 列{chr(65+best_col_idx)} (分数: {best_score})")
            else:
                print(f"  ⚠ 未找到匹配: {standard_name}")
        
        print(f"\n标准列映射数量: {len(standard_col_map)}")
        
        # 动态识别数据元素列和类型列
        data_element_col = None
        element_type_col = None
        
        # 分析表头，自动识别关键列
        for col_idx, header_value in enumerate(header_row):
            if header_value:
                header_str = str(header_value).replace('\n', '').replace('\r', '').replace(' ', '').lower()
                
                # 识别数据元/标题列
                if any(keyword in header_str for keyword in ['数据元', '标题', '数据元/标题', '病历内容']):
                    data_element_col = col_idx
                    print(f"  识别数据元列: 列{chr(65+col_idx)} -> {header_value}")
                
                # 识别类型列
                elif any(keyword in header_str for keyword in ['类型', '字段备注', '字段类型']):
                    element_type_col = col_idx
                    print(f"  识别类型列: 列{chr(65+col_idx)} -> {header_value}")
        
        if data_element_col is None:
            # 默认使用B列作为数据元素列
            data_element_col = 1  # B列（0-based索引）
            print(f"  ⚠ 使用默认数据元列: 列{chr(65+data_element_col)}")
        
        if element_type_col is None:
            element_type_col = 2  # 默认C列
            print(f"  ⚠ 使用默认类型列: 列{chr(65+element_type_col)}")
        
        # 从第二行开始读取数据
        standards_data = {}
        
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
                    # 未找到对应列，默认为非必需
                    requirements[standard_name] = '否'

            standards_data[data_element] = {
                'type': element_type,
                'medical_record_type': medical_record_type,  # 保留病历类型信息
                'requirements': requirements,
                'row_idx': row_idx  # Store row index for filtering
            }
        
        print(f"\n解析后的数据元素数量: {len(standards_data)}")
        
        # 统计每个规范的必需项数量
        standard_required_counts = {}
        for element_name, element_data in standards_data.items():
            for standard_name, requirement in element_data['requirements'].items():
                if requirement == '是':
                    if standard_name not in standard_required_counts:
                        standard_required_counts[standard_name] = 0
                    standard_required_counts[standard_name] += 1
        
        print("\n各规范的必需项数量:")
        for standard, count in standard_required_counts.items():
            print(f"  {standard}: {count} 项必需元素")
        
        # 打印详细的数据元素信息
        print("\n数据元素详细信息:")
        for element_name, element_data in standards_data.items():
            print(f"\n  {element_name}:")
            # 打印前3个规范的要求
            for standard_name in list(STANDARDS.values())[:3]:
                requirement = element_data['requirements'].get(standard_name, '否')
                print(f"    {standard_name}: {requirement}")
        
    except Exception as e:
        print(f"✗ 出错: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_first_ward_round()
