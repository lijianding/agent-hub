#!/usr/bin/env python3
"""
检查Excel文件中的工作表列表
"""

import openpyxl
import os

# Get current script directory and construct paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
EXCEL_FILE = os.path.join(PROJECT_ROOT, "省市规范病历解读.xlsx")

print(f"检查Excel文件: {EXCEL_FILE}")
print(f"文件存在: {os.path.exists(EXCEL_FILE)}")

try:
    wb = openpyxl.load_workbook(EXCEL_FILE)
    print(f"\n工作表列表:")
    for i, sheet in enumerate(wb.sheetnames, 1):
        print(f"{i}. {sheet}")
    print(f"\n总共有 {len(wb.sheetnames)} 个工作表")
    
    # 检查是否存在死亡病例讨论记录工作表
    death_discussion_found = any('死亡' in sheet or '讨论' in sheet for sheet in wb.sheetnames)
    print(f"\n是否存在死亡病例讨论相关工作表: {death_discussion_found}")
    
    if not death_discussion_found:
        print("\n建议: 添加死亡病例讨论记录工作表")
        
except Exception as e:
    print(f"\n出错: {e}")
