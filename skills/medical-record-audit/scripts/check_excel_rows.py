#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查Excel文件中82-87行的内容，了解中医模板的特定要求
"""

import openpyxl
import os

# Excel文件路径
# Excel文件在项目根目录，不在medical-record-audit文件夹内
EXCEL_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "省市规范病历解读.xlsx")

print("=" * 60)
print("          Excel文件82-87行内容检查")
print("=" * 60)

try:
    # 加载Excel文件
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
    print(f"✓ 成功加载Excel文件: {EXCEL_FILE}")
    print()
    
    # 检查入院记录工作表
    if '入院记录（西医+中医）' in wb.sheetnames:
        ws = wb['入院记录（西医+中医）']
        print(f"工作表: '入院记录（西医+中医）'")
        print(f"最大行数: {ws.max_row}")
        print()
        
        # 显示80-90行的内容，包含82-87行
        print("80-90行内容:")
        print("-" * 120)
        
        # 获取列标题
        headers = []
        for col in range(1, 20):
            header = ws.cell(row=1, column=col).value
            headers.append(str(header) if header else '')
        print(f"列标题: {headers[:5]}...")
        print("-" * 120)
        
        for row_idx in range(80, min(91, ws.max_row + 1)):
            row_data = []
            for col in range(1, 20):
                cell_value = ws.cell(row=row_idx, column=col).value
                row_data.append(str(cell_value) if cell_value else '')
            print(f"行 {row_idx}: {row_data[:5]}...")
        print("-" * 120)
        print()
        
        # 专门查看B列（病历内容）在82-87行的值
        print("82-87行的B列（病历内容）值:")
        print("-" * 80)
        for row_idx in range(82, 88):
            cell_value = ws.cell(row=row_idx, column=2).value
            print(f"行 {row_idx}: {cell_value}")
        print("-" * 80)
        
    else:
        print("✗ 未找到'入院记录（西医+中医）'工作表")
        print("可用工作表:", wb.sheetnames)
        
except Exception as e:
    print(f"✗ 检查Excel文件时出错: {e}")

print()
print("=" * 60)
print("检查完成！")
print("=" * 60)