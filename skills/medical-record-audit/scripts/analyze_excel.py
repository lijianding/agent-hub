#!/usr/bin/env python3
"""
分析Excel文件的sheet结构
"""

import openpyxl
import os

# Get current script directory and construct paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
EXCEL_FILE = os.path.join(PROJECT_ROOT, "省市规范病历解读.xlsx")

print(f"分析Excel文件: {EXCEL_FILE}")

if not os.path.exists(EXCEL_FILE):
    print(f"文件不存在: {EXCEL_FILE}")
    exit(1)

try:
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
    print(f"Excel文件加载成功，包含 {len(wb.sheetnames)} 个工作表:")
    
    for i, sheet_name in enumerate(wb.sheetnames, 1):
        print(f"  {i}. {sheet_name}")
    
    # 分析前几个工作表的结构
    print("\n分析前几个工作表的结构:")
    for sheet_name in wb.sheetnames[:5]:  # 分析前5个工作表
        print(f"\n工作表: {sheet_name}")
        ws = wb[sheet_name]
        
        # 分析表头
        print(f"  最大列数: {ws.max_column}")
        print(f"  最大行数: {ws.max_row}")
        
        # 读取表头行
        header_row = []
        try:
            for col in range(1, min(ws.max_column + 1, 20)):  # 只显示前20列
                cell_value = ws.cell(row=1, column=col).value
                header_row.append(cell_value)
            print(f"  表头 (前20列): {header_row}")
        except Exception as e:
            print(f"  ⚠ 分析表头时出错: {e}")
        
        # 读取前几行数据
        print("  前3行数据:")
        try:
            for row in range(2, min(ws.max_row + 1, 5)):  # 显示前3行数据
                row_data = []
                for col in range(1, min(ws.max_column + 1, 10)):  # 只显示前10列
                    cell_value = ws.cell(row=row, column=col).value
                    row_data.append(cell_value)
                print(f"    行{row}: {row_data}")
        except Exception as e:
            print(f"  ⚠ 分析数据时出错: {e}")
    
except Exception as e:
    print(f"加载Excel文件时出错: {e}")
    import traceback
    traceback.print_exc()
