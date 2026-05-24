#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check the structure of the Excel file to understand the column layout
"""

import openpyxl
import os

# Path to the Excel file
EXCEL_FILE = "d:\AI\project\medical-record-audit\省市规范病历解读.xlsx"

def check_excel_structure():
    print("检查Excel文件结构...")
    print(f"Excel文件路径: {EXCEL_FILE}")
    
    if not os.path.exists(EXCEL_FILE):
        print("错误: Excel文件不存在")
        return
    
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        print(f"\n发现 {len(wb.sheetnames)} 个sheet:")
        for sheet_name in wb.sheetnames:
            print(f"  - {sheet_name}")
        
        # Check the structure of each sheet
        for sheet_name in wb.sheetnames:
            print(f"\n=== 检查 {sheet_name} 结构 ===")
            ws = wb[sheet_name]
            
            # Get max row and column
            max_row = ws.max_row
            max_col = ws.max_column
            print(f"  行数: {max_row}, 列数: {max_col}")
            
            # Check header row
            print("  前10列的内容:")
            for col in range(1, min(max_col + 1, 11)):
                cell_value = ws.cell(row=1, column=col).value
                print(f"    列{col}: {cell_value}")
            
            # Check a few data rows
            print("  前5行数据:")
            for row in range(1, min(max_row + 1, 6)):
                row_data = []
                for col in range(1, min(max_col + 1, 11)):
                    cell_value = ws.cell(row=row, column=col).value
                    row_data.append(cell_value)
                print(f"    行{row}: {row_data}")
            
            # Check rows with "互联互通规范"
            print("  包含'互联互通规范'的行:")
            for row in range(1, min(max_row + 1, 20)):
                for col in range(1, max_col + 1):
                    cell_value = ws.cell(row=row, column=col).value
                    if cell_value and "互联互通规范" in str(cell_value):
                        print(f"    行{row}, 列{col}: {cell_value}")
                        # Print the next few columns
                        next_columns = []
                        for next_col in range(col + 1, min(col + 11, max_col + 1)):
                            next_value = ws.cell(row=row, column=next_col).value
                            next_columns.append(next_value)
                        print(f"    后续列: {next_columns}")
                        break
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    check_excel_structure()
