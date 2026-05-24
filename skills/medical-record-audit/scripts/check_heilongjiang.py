#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check the actual values of Heilongjiang standard in Excel file
"""

import openpyxl
import os

# Path to the Excel file
EXCEL_FILE = r"d:\AI\project\medical-record-audit\省市规范病历解读.xlsx"

def check_heilongjiang_values():
    print("检查Excel文件中黑龙江省规范的实际值...")
    print(f"Excel文件路径: {EXCEL_FILE}")
    
    if not os.path.exists(EXCEL_FILE):
        print("错误: Excel文件不存在")
        return
    
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
        
        # Check 24小时内入出院记录 sheet
        sheet_name = '24小时内入出院记录'
        if sheet_name in wb.sheetnames:
            print(f"\n=== 检查 {sheet_name} 中的黑龙江省规范 ===")
            ws = wb[sheet_name]
            
            max_row = ws.max_row
            max_col = ws.max_column
            print(f"  行数: {max_row}, 列数: {max_col}")
            
            # Find the column index for 黑龙江省规范
            heilongjiang_col = None
            for col in range(1, max_col + 1):
                cell_value = ws.cell(row=1, column=col).value
                if cell_value and "黑龙江" in str(cell_value):
                    heilongjiang_col = col
                    print(f"  黑龙江省规范列: {col}")
                    break
            
            if heilongjiang_col:
                # Check data rows
                print("  黑龙江省规范的字段值:")
                yes_count = 0
                no_count = 0
                
                for row in range(2, max_row + 1):
                    # Get data element name
                    data_element = ws.cell(row=row, column=1).value
                    if not data_element:
                        continue
                    
                    # Skip header rows
                    if any(keyword in str(data_element) for keyword in ['规范', '标准', '数据元', '必填', '可选', '缺失', '病历内容', '书写说明']):
                        continue
                    
                    # Get Heilongjiang standard value
                    heilongjiang_value = ws.cell(row=row, column=heilongjiang_col).value
                    if heilongjiang_value:
                        value_str = str(heilongjiang_value).strip()
                        print(f"    行{row}: {data_element} -> {value_str}")
                        if value_str == '是':
                            yes_count += 1
                        elif value_str == '否':
                            no_count += 1
                
                print(f"\n  统计结果:")
                print(f"  '是' (必需): {yes_count} 项")
                print(f"  '否' (非必需): {no_count} 项")
                
                if yes_count == 0:
                    print("  ⚠ 注意: 黑龙江省规范对24小时内入出院记录确实没有标记为'是'的必需项")
                else:
                    print(f"  ✓ 黑龙江省规范对24小时内入出院记录有 {yes_count} 项必需项")
            else:
                print("  错误: 未找到黑龙江省规范列")
        else:
            print(f"  错误: 未找到 {sheet_name} sheet")
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    check_heilongjiang_values()
