#!/usr/bin/env python3
"""
检查24小时内入出院记录sheet的内容
"""

import openpyxl
import sys

EXCEL_FILE = "省市规范病历解读.xlsx"

try:
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
    
    # 检查sheet是否存在
    if '24小时内入出院记录' in wb.sheetnames:
        ws = wb['24小时内入出院记录']
        print("24小时内入出院记录sheet存在！")
        print(f"sheet名称: {ws.title}")
        print(f"最大行数: {ws.max_row}")
        print(f"最大列数: {ws.max_column}")
        
        print("\n前10行内容:")
        print("-" * 60)
        for i, row in enumerate(ws.iter_rows(min_row=1, max_row=10, values_only=True), 1):
            # 只打印有值的列
            row_values = []
            for j, value in enumerate(row):
                if value:
                    row_values.append(f"列{chr(64+j+1)}:{value}")
            if row_values:
                print(f"行{i}: {', '.join(row_values)}")
        
        print("\n" + "=" * 60)
        print("检查完成！")
    else:
        print("错误: 24小时内入出院记录sheet不存在")
        print(f"可用的sheet: {wb.sheetnames}")
    
    wb.close()
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
