#!/usr/bin/env python3
"""
分析首次病程记录sheet的内容，特别是中医相关字段
"""

import openpyxl
import sys

EXCEL_FILE = "省市规范病历解读.xlsx"

try:
    wb = openpyxl.load_workbook(EXCEL_FILE, data_only=True)
    ws = wb['首次病程记录']
    
    print("首次病程记录sheet分析结果:")
    print("=" * 60)
    
    # 打印表头
    header_row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
    print("表头行:")
    for i, value in enumerate(header_row, 1):
        if value:
            print(f"  列{i}({chr(64+i)}): {value}")
    
    print("\n数据行前15行:")
    print("-" * 60)
    
    # 打印前15行数据
    data_rows = []
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, max_row=16, values_only=True), start=2):
        data_rows.append(row)
        # 只打印有值的列
        row_values = []
        for i, value in enumerate(row):
            if value:
                row_values.append(f"{chr(64+i+1)}:{value}")
        if row_values:
            print(f"行{row_idx}: {', '.join(row_values)}")
    
    # 分析中医相关字段
    print("\n中医相关字段分析:")
    print("-" * 60)
    
    chinese_related_rows = []
    for row_idx, row in enumerate(data_rows, start=2):
        # 检查是否有中医相关内容
        has_chinese_content = False
        for value in row:
            if value and '中医' in str(value):
                has_chinese_content = True
                break
        if has_chinese_content:
            chinese_related_rows.append((row_idx, row))
    
    if chinese_related_rows:
        print(f"找到 {len(chinese_related_rows)} 行中医相关字段:")
        for row_idx, row in chinese_related_rows:
            row_values = []
            for i, value in enumerate(row):
                if value:
                    row_values.append(f"{chr(64+i+1)}:{value}")
            print(f"行{row_idx}: {', '.join(row_values)}")
    else:
        print("未找到明确的中医相关字段")
    
    # 分析各规范的必需项数量
    print("\n各规范必需项数量分析:")
    print("-" * 60)
    
    # 规范列映射
    standards = {
        'C': '互联互通规范',
        'E': '卫健委规范（2020）', 
        'G': '江苏省规范（2015）',
        'I': '山东省规范（2020）',
        'K': '安徽省规范（2015）',
        'M': '湖南省规范（2010）',
        'O': '浙江省规范（2018）',
        'Q': '湖北省规范（2016）',
        'S': '上海市规范',
        'U': '河北省规范（2013）',
        'W': '山西省规范（2003）',
        'Y': '广西省规范（2011）',
        '[': '广东省规范（2010）',
        ']': '福建省规范（2003）',
        '^': '黑龙江省规范（2008）'
    }
    
    # 统计各规范的必需项数量
    required_counts = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        for col_idx, value in enumerate(row):
            col_letter = chr(65 + col_idx)
            if col_letter in standards and value == '是':
                standard = standards[col_letter]
                required_counts[standard] = required_counts.get(standard, 0) + 1
    
    print("各规范必需项数量:")
    for standard, count in required_counts.items():
        print(f"  {standard}: {count}项")
    
    print("\n" + "=" * 60)
    print("分析完成！")
    
    wb.close()
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
