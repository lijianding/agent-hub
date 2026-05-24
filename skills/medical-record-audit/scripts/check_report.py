#!/usr/bin/env python3
"""
检查生成的报告文件
"""

import os
import sys
import openpyxl
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 报告目录
REPORT_DIR = r"D:\AI\project\medical-record-audit\核查报告"

# 获取最新的报告文件
def get_latest_report():
    reports = []
    for file in os.listdir(REPORT_DIR):
        if file.endswith('.xlsx') and not file.startswith('~$'):
            file_path = os.path.join(REPORT_DIR, file)
            mod_time = os.path.getmtime(file_path)
            reports.append((mod_time, file_path))
    
    if not reports:
        return None
    
    # 按修改时间排序，返回最新的
    reports.sort(reverse=True)
    return reports[0][1]

# 检查报告内容
def check_report():
    latest_report = get_latest_report()
    if not latest_report:
        print("未找到报告文件")
        return
    
    print(f"检查最新报告: {os.path.basename(latest_report)}")
    print("=" * 60)
    
    try:
        wb = openpyxl.load_workbook(latest_report)
        
        # 遍历所有sheet
        for sheet_name in wb.sheetnames:
            print(f"\nSheet: {sheet_name}")
            print("-" * 40)
            
            ws = wb[sheet_name]
            
            # 读取对比标准信息
            for row in ws.iter_rows(min_row=1, max_row=20, values_only=True):
                if row[0] == '对比标准（Sheet）':
                    print(f"对比标准: {row[1]}")
                    break
        
    except Exception as e:
        print(f"读取报告时出错: {e}")

if __name__ == '__main__':
    check_report()
