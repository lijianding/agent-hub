#!/usr/bin/env python3
"""
生成关于系统升级导致数据漏传问题的回函
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from generate_complaint_response import generate_response
from convert_to_pdf import convert_to_pdf

def main():
    """
    主函数，生成系统升级数据漏传问题的回函
    """
    # 客户信息和投诉详情
    customer_info = {
        "customer_name": "尊敬的客户",
        "customer_email": "support@winning.com.cn",
        "customer_phone": "400-021-1006",
        "complaint_type": "系统升级导致数据漏传",
        "complaint_details": "在最近的系统升级过程中，出现了数据漏传的重大问题，导致部分业务数据未能及时同步，影响了正常的业务运营。",
        "solution": "1. 立即启动数据恢复机制，确保漏传数据全部找回并重新同步\n2. 成立专门的技术小组，对系统升级流程进行全面审查和优化\n3. 建立数据传输监控机制，实时监测数据传输状态\n4. 制定系统升级应急预案，确保类似问题不再发生"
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
    text_output = "系统升级数据漏传问题回函.txt"
    with open(text_output, "w", encoding="utf-8") as f:
        f.write(response)
    print(f"\n回函内容已保存到: {text_output}")
    
    # 保存为 MD 文件
    md_output = "系统升级数据漏传问题回函.md"
    with open(md_output, "w", encoding="utf-8") as f:
        f.write("# 系统升级数据漏传问题回函\n\n")
        f.write(response)
    print(f"MD 文件已生成：{md_output}")
    
    # 转换为 PDF
    pdf_output = "系统升级数据漏传问题回函.pdf"
    try:
        result_path = convert_to_pdf(response, pdf_output)
        print(f"PDF 文件已生成：{result_path}")
    except Exception as e:
        print(f"生成 PDF 时出错: {e}")

if __name__ == "__main__":
    main()
