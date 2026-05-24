#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check the latest Excel report to verify Heilongjiang standard values
"""

import openpyxl
import os
import glob

# Path to the reports directory
REPORTS_DIR = r"D:\AI\project\medical-record-audit\核查报告"

def check_latest_report():
    print("检查最新生成的Excel报告...")
    print(f"报告目录: {REPORTS_DIR}")
    
    if not os.path.exists(REPORTS_DIR):
        print("错误: 报告目录不存在")
        return
    
    # Find the latest Excel file
    excel_files = glob.glob(os.path.join(REPORTS_DIR, "*.xlsx"))
    if not excel_files:
        print("错误: 未找到Excel报告文件")
        return
    
    # Sort by modification time (newest first)
    excel_files.sort(key=os.path.getmtime, reverse=True)
    latest_file = excel_files[0]
    print(f"\n最新报告: {os.path.basename(latest_file)}")
    
    try:
        wb = openpyxl.load_workbook(latest_file)
        print(f"\n发现 {len(wb.sheetnames)} 个sheet:")
        for sheet_name in wb.sheetnames:
            print(f"  - {sheet_name}")
        
        # Check each sheet
        for sheet_name in wb.sheetnames:
            print(f"\n=== 检查 {sheet_name} ===")
            ws = wb[sheet_name]
            
            # Find the row with "黑龙江省规范（2008）"
            for row in ws.iter_rows(min_row=10, max_row=40, values_only=True):
                if row and row[0] == "黑龙江省规范（2008）":
                    print(f"黑龙江省规范（2008）数据:")
                    print(f"  符合率: {row[1]}")
                    print(f"  总必需项: {row[2]}")
                    print(f"  发现必需项: {row[3]}")
                    print(f"  缺失必需项数: {row[4]}")
                    
                    if row[2] == 0:
                        print("  ❌ 总必需项仍然为0，修复可能未生效")
                    else:
                        print("  ✅ 总必需项不为0，修复成功")
                    break
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    check_latest_report()
