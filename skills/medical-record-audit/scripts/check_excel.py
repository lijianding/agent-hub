#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Check Excel file structure and content
"""

import openpyxl

# Load Excel file
EXCEL_FILE = "d:\\AI\\project\\medical-record-audit\\省市规范病历解读.xlsx"

try:
    wb = openpyxl.load_workbook(EXCEL_FILE)
    print("Available sheets:")
    for sheet_name in wb.sheetnames:
        print(f"  - {sheet_name}")
    
    # Check 24小时内入出院记录 sheet
    if '24小时内入出院记录' in wb.sheetnames:
        ws = wb['24小时内入出院记录']
        print(f"\nSheet: 24小时内入出院记录")
        print(f"Number of rows: {ws.max_row}")
        print(f"Number of columns: {ws.max_column}")
        
        print("\nFirst 15 rows:")
        for row_idx, row in enumerate(ws.iter_rows(min_row=1, max_row=15, values_only=True), start=1):
            print(f"Row {row_idx}: {row}")
    
    # Check 入院记录（西医+中医） sheet
    if '入院记录（西医+中医）' in wb.sheetnames:
        ws = wb['入院记录（西医+中医）']
        print(f"\nSheet: 入院记录（西医+中医）")
        print(f"Number of rows: {ws.max_row}")
        print(f"Number of columns: {ws.max_column}")
        
        print("\nFirst 10 rows:")
        for row_idx, row in enumerate(ws.iter_rows(min_row=1, max_row=10, values_only=True), start=1):
            print(f"Row {row_idx}: {row}")
            
except Exception as e:
    print(f"Error: {e}")
