#!/usr/bin/env python3
"""
检查生成的Excel报告中24小时内入出院记录的内容
"""

import os
import openpyxl
import sys

# 获取最新生成的报告文件
report_folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "核查报告")

if not os.path.exists(report_folder):
    print(f"错误: 报告文件夹不存在: {report_folder}")
    sys.exit(1)

# 获取所有报告文件并按修改时间排序
report_files = []
for filename in os.listdir(report_folder):
    if filename.endswith('.xlsx') and not filename.startswith('~$'):  # 过滤掉Excel临时文件
        filepath = os.path.join(report_folder, filename)
        if os.path.isfile(filepath):
            mtime = os.path.getmtime(filepath)
            report_files.append((mtime, filepath))

if not report_files:
    print(f"错误: 报告文件夹中没有Excel文件")
    sys.exit(1)

# 获取最新的报告文件
report_files.sort(reverse=True)
mtime, latest_report = report_files[0]

print(f"检查最新生成的报告: {os.path.basename(latest_report)}")
print(f"修改时间: {os.path.getmtime(latest_report)}")
print("=" * 60)

try:
    wb = openpyxl.load_workbook(latest_report, data_only=True)
    
    print(f"报告中的sheet数量: {len(wb.sheetnames)}")
    print(f"sheet名称列表: {wb.sheetnames}")
    print("\n" + "=" * 60)
    
    # 检查是否有24小时内入出院记录相关的sheet
    found_24h_sheet = False
    for sheet_name in wb.sheetnames:
        if '24小时' in sheet_name or '入出院' in sheet_name:
            found_24h_sheet = True
            print(f"找到24小时内入出院记录相关的sheet: {sheet_name}")
            
            ws = wb[sheet_name]
            print(f"  行数: {ws.max_row}")
            print(f"  列数: {ws.max_column}")
            
            # 打印前20行内容
            print("  前20行内容:")
            print("  " + "-" * 50)
            for i, row in enumerate(ws.iter_rows(min_row=1, max_row=20, values_only=True), 1):
                # 只打印有值的列
                row_values = []
                for j, value in enumerate(row):
                    if value:
                        row_values.append(f"列{chr(64+j+1)}:{value}")
                if row_values:
                    print(f"  行{i}: {', '.join(row_values)}")
            
            print("  " + "=" * 50)
    
    if not found_24h_sheet:
        print("警告: 未找到24小时内入出院记录相关的sheet")
        print("所有sheet名称:")
        for sheet_name in wb.sheetnames:
            print(f"  - {sheet_name}")
    
    wb.close()
    
    print("\n" + "=" * 60)
    print("检查完成！")
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
