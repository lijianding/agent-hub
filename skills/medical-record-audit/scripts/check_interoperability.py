#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check the actual values in the 互联互通规范 column
"""

import openpyxl
import os

# Path to the Excel file
EXCEL_FILE = "d:\AI\project\medical-record-audit\省市规范病历解读.xlsx"

def check_interoperability_values():
    print("检查Excel文件中互联互通规范的实际值...")
    print(f"Excel文件路径: {EXCEL_FILE}")
    
    if not os.path.exists(EXCEL_FILE):
        print("错误: Excel文件不存在")
        return
    
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        
        # Check each sheet
        for sheet_name in wb.sheetnames:
            if sheet_name in ['入院记录（西医+中医）', '24小时内入出院记录']:
                print(f"\n=== 检查 {sheet_name} 中的互联互通规范 ===")
                ws = wb[sheet_name]
                
                max_row = ws.max_row
                max_col = ws.max_column
                
                # Find the column index for 互联互通规范
                interoperability_col = None
                for col in range(1, max_col + 1):
                    cell_value = ws.cell(row=1, column=col).value
                    if cell_value and "互联互通" in str(cell_value):
                        interoperability_col = col
                        print(f"  互联互通规范列: {col}")
                        break
                
                if interoperability_col:
                    # For 入院记录（西医+中医）sheet, the actual data starts at row 3
                    # and the 互联互通字段 is in interoperability_col
                    start_row = 3
                    yes_count = 0
                    no_count = 0
                    total_count = 0
                    
                    print("  互联互通规范字段值统计:")
                    for row in range(start_row, max_row + 1):
                        # Get the medical record content
                        content_cell = ws.cell(row=row, column=2 if sheet_name == '入院记录（西医+中医）' else 1)
                        content = content_cell.value
                        
                        # Get the interoperability value
                        if sheet_name == '入院记录（西医+中医）':
                            # For this sheet, the field value is in interoperability_col
                            interop_value = ws.cell(row=row, column=interoperability_col).value
                        else:
                            # For 24小时内入出院记录, the value is in interoperability_col
                            interop_value = ws.cell(row=row, column=interoperability_col).value
                        
                        if content and interop_value:
                            total_count += 1
                            if str(interop_value).strip() == '是':
                                yes_count += 1
                                print(f"    行{row}: {content} -> {interop_value}")
                            elif str(interop_value).strip() == '否':
                                no_count += 1
                    
                    print(f"  总计: {total_count} 项")
                    print(f"  '是' (必需): {yes_count} 项")
                    print(f"  '否' (非必需): {no_count} 项")
                    
                    if yes_count == 0:
                        print("  ⚠ 注意: 互联互通规范中没有必需项，所有字段都是'否'")
                else:
                    print("  未找到互联互通规范列")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    check_interoperability_values()
