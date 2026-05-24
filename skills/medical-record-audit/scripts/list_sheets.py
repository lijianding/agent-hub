#!/usr/bin/env python3
"""
列出Excel文件中的所有sheet名称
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

def list_excel_sheets():
    """
    列出Excel文件中的所有sheet名称
    """
    try:
        wb = openpyxl.load_workbook(EXCEL_FILE)
        print(f"Excel文件: {EXCEL_FILE}")
        print(f"包含的sheet数量: {len(wb.sheetnames)}")
        print("\nSheet名称列表:")
        for i, sheet_name in enumerate(wb.sheetnames, 1):
            print(f"  {i}. {sheet_name}")
        return wb.sheetnames
    except Exception as e:
        print(f"✗ 读取Excel文件出错: {e}", file=sys.stderr)
        return []

if __name__ == "__main__":
    list_excel_sheets()
