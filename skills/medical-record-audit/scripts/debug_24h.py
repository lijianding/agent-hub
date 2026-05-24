#!/usr/bin/env python3
"""
调试24小时内入出院记录的处理过程
"""

import os
import sys

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from scripts.audit import load_compliance_standards, extract_data_elements_from_template, extract_text_from_pdf, audit_template
from pathlib import Path

# 测试24小时内入出院记录的处理
print("=" * 60)
print("调试24小时内入出院记录处理")
print("=" * 60)

# 测试加载24小时内入出院记录的标准
print("\n1. 加载24小时内入出院记录标准:")
try:
    standards_data = load_compliance_standards('24小时内入出院记录')
    print(f"  加载成功！标准元素数量: {len(standards_data)}")
    
    # 打印前10个元素
    print("  前10个标准元素:")
    for i, (element_name, element_data) in enumerate(list(standards_data.items())[:10], 1):
        print(f"  {i}. {element_name}")
        # 打印各规范的要求
        reqs = element_data['requirements']
        for standard, req in list(reqs.items())[:3]:  # 只打印前3个规范
            print(f"      {standard}: {req}")
        if len(reqs) > 3:
            print(f"      ... 等{len(reqs) - 3}个规范")
    
    # 检查各规范的必需项数量
    print("\n2. 各规范必需项数量:")
    standard_required_counts = {}
    for element_name, element_data in standards_data.items():
        reqs = element_data['requirements']
        for standard, req in reqs.items():
            if req == '是':
                standard_required_counts[standard] = standard_required_counts.get(standard, 0) + 1
    
    for standard, count in sorted(standard_required_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {standard}: {count}项必需")
    
    # 测试提取数据元素
    print("\n3. 提取24小时内入出院记录数据元素:")
    template_path = Path(os.path.join(os.path.dirname(os.path.dirname(__file__)), "待核查模板", "24小时内入出院记录.pdf"))
    if template_path.exists():
        template_text = extract_text_from_pdf(template_path)
        found_elements = extract_data_elements_from_template(template_text)
        print(f"  成功提取 {len(found_elements)} 个数据元素:")
        print(f"  {found_elements}")
        
        # 测试audit_template函数
        print("\n4. 测试audit_template函数:")
        audit_results = audit_template(template_path, '24小时内入出院记录')
        print(f"  核查结果:")
        print(f"  模板名称: {audit_results['template_name']}")
        print(f"  对比标准: {audit_results['sheet_name']}")
        print(f"  识别的数据元素数量: {audit_results['found_count']}")
        print(f"  合规标准数量: {len(audit_results['compliance_by_standard'])}")
        
        # 打印各规范的合规率
        print("  各规范合规率:")
        for standard_name, compliance_data in audit_results['compliance_by_standard'].items():
            print(f"    {standard_name}: {compliance_data['compliance_percent']}% (总必需项: {compliance_data['total_required']}, 发现: {compliance_data['found_required']}, 缺失: {compliance_data['missing_required_count']})")
    else:
        print(f"  错误: 模板文件不存在: {template_path}")
    
    print("\n" + "=" * 60)
    print("调试完成！")
    
except Exception as e:
    print(f"  错误: {e}")
    import traceback
    traceback.print_exc()
