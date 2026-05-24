#!/usr/bin/env python3
"""
生成关于退药缺追溯码及药品单位转换问题造成医保局追缴罚款的回函
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from generate_complaint_response import generate_response
from convert_to_pdf import convert_to_pdf

def main():
    """
    主函数，生成退药缺追溯码及药品单位转换问题造成医保局追缴罚款的回函
    """
    # 客户信息和投诉详情
    customer_info = {
        "customer_name": "尊敬的客户",
        "customer_email": "support@winning.com.cn",
        "customer_phone": "400-021-1006",
        "complaint_type": "退药缺追溯码及药品单位转换问题",
        "complaint_details": "2026年1月19日，由于卫宁公司系统中退药缺少追溯码及药品单位转换问题，导致医保局追缴贵院罚款。",
        "solution": "1. 立即成立专项技术小组，对退药追溯码问题和药品单位转换问题进行全面排查和修复\n2. 优化系统中药品追溯码的管理和验证机制，确保所有退药操作都能正确生成和传递追溯码\n3. 完善药品单位转换逻辑，确保不同单位之间的转换准确无误\n4. 与医保局积极沟通，说明问题原因和整改措施，争取减少或免除罚款\n5. 建立定期系统检查机制，确保类似问题不再发生"
    }
    
    # 公司信息
    company_info = {
        "name": "卫宁健康科技集团股份有限公司",
        "address": "上海市浦东新区",
        "phone": "400-021-1006",
        "email": "support@winning.com.cn"
    }
    
    # 生成回函内容
    response = generate_response(
        customer_info["customer_name"],
        customer_info["customer_email"],
        customer_info["customer_phone"],
        customer_info["complaint_type"],
        customer_info["complaint_details"],
        customer_info["solution"]
    )
    
    # 替换公司信息
    response = response.replace("[公司名称]", company_info["name"])
    
    # 打印回函内容
    print("=== 生成的回函内容 ===")
    print(response)
    
    # 保存为文本文件
    text_output = "退药缺追溯码及药品单位转换问题回函.txt"
    with open(text_output, "w", encoding="utf-8") as f:
        f.write(response)
    print(f"\n回函内容已保存到: {text_output}")
    
    # 保存为 MD 文件
    md_output = "退药缺追溯码及药品单位转换问题回函.md"
    with open(md_output, "w", encoding="utf-8") as f:
        f.write("# 退药缺追溯码及药品单位转换问题回函\n\n")
        f.write(response)
    print(f"MD 文件已生成：{md_output}")
    
    # 转换为 PDF
    pdf_output = "退药缺追溯码及药品单位转换问题回函.pdf"
    try:
        result_path = convert_to_pdf(response, pdf_output)
        print(f"PDF 文件已生成：{result_path}")
    except Exception as e:
        print(f"生成 PDF 时出错: {e}")

if __name__ == "__main__":
    main()
