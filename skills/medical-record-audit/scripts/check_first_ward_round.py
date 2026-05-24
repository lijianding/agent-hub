#!/usr/bin/env python3
"""
检查上级医师首次查房记录sheet的实际必需项数量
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

def check_first_ward_round_standards():
    """
    检查上级医师首次查房记录sheet的实际必需项数量
    """
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        
        # 检查是否存在上级医师首次查房记录sheet
        sheet_name = '上级医师首次查房记录'
        if sheet_name not in wb.sheetnames:
            print(f"❌ 未找到 '{sheet_name}' sheet")
            print(f"可用的sheet: {wb.sheetnames}")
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
        
        # 分析数据元素和必需项
        data_elements = []
        standard_columns = []
        
        # 识别数据元素列和规范列
        data_element_col = 1  # B列（0-based索引）- 病历内容列
        print(f"\n✅ 数据元列: {chr(65 + data_element_col + 1)} (病历内容)")
        
        # 识别规范列（从列6开始，每隔2列一个规范）
        standard_columns = []
        for i in range(5, len(header_row), 2):  # 从列6开始（0-based索引5），每隔2列
            header = header_row[i]
            if header:
                standard_columns.append(i)
        
        print(f"✅ 规范列数量: {len(standard_columns)}")
        for i, col_idx in enumerate(standard_columns):
            print(f"  规范{i+1}: {header_row[col_idx]} (列{chr(65 + col_idx + 1)})")
        
        # 统计每个规范的必需项数量
        standard_required_counts = {}
        
        # 从第二行开始读取数据
        for row_idx in range(2, ws.max_row + 1):
            # 获取数据元素名称
            data_element = ws.cell(row=row_idx, column=data_element_col + 1).value
            if not data_element:
                continue
            
            # 过滤掉表头样的行
            if any(keyword in str(data_element) for keyword in ['规范', '标准', '数据元', '必填', '可选', '缺失', '病历内容', '书写说明']):
                continue
            
            data_elements.append(data_element)
            
            # 检查每个规范列
            for col_idx in standard_columns:
                header = header_row[col_idx]
                if not header:
                    continue
                
                cell_value = ws.cell(row=row_idx, column=col_idx + 1).value
                requirement = str(cell_value).strip() if cell_value else '否'
                
                # 统计必需项（"是"表示必需）
                if requirement == '是':
                    if header not in standard_required_counts:
                        standard_required_counts[header] = 0
                    standard_required_counts[header] += 1
        
        # 打印前几行的详细数据，了解实际结构
        print("\n前5行数据详细信息:")
        for row_idx in range(1, min(6, ws.max_row + 1)):
            print(f"\n  行{row_idx}:")
            # 打印病历内容和几个主要规范的值
            data_element = ws.cell(row=row_idx, column=data_element_col + 1).value
            print(f"    病历内容: {data_element}")
            
            # 打印前3个规范的值
            for i, col_idx in enumerate(standard_columns[:3]):
                header = header_row[col_idx]
                cell_value = ws.cell(row=row_idx, column=col_idx + 1).value
                print(f"    {header}: {cell_value}")
        
        print(f"\n✅ 总数据元素数量: {len(data_elements)}")
        
        print("\n各规范的必需项数量:")
        for standard, count in standard_required_counts.items():
            print(f"  {standard}: {count} 项必需元素")
        
        # 检查是否有数据元素
        if not data_elements:
            print("\n⚠ 未找到数据元素，可能是列索引设置错误")
            # 尝试打印前10行数据查看实际结构
            print("\n前10行数据预览:")
            for row_idx in range(1, min(11, ws.max_row + 1)):
                row_data = []
                for col in range(1, min(10, ws.max_column + 1)):
                    cell_value = ws.cell(row=row_idx, column=col).value
                    row_data.append(str(cell_value) if cell_value else '')
                print(f"  行{row_idx}: {row_data}")
        
    except Exception as e:
        print(f"✗ 出错: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_first_ward_round_standards()
