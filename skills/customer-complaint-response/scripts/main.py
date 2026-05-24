#!/usr/bin/env python3
"""
客户投诉回函主脚本
整合生成回函和转换为 PDF 的功能
"""

import sys
import os
from generate_complaint_response import generate_response
from convert_to_pdf import convert_to_pdf

def main():
    """
    主函数，用于处理客户投诉回函的完整流程
    """
    # 检查参数
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python main.py generate - 生成回函内容")
        print("  python main.py convert - 将文本转换为 PDF")
        print("  python main.py full - 完整流程：生成回函并转换为 PDF")
        return
    
    command = sys.argv[1]
    
    if command == "generate":
        # 生成回函内容
        print("=== 生成客户投诉回函 ===")
        
        # 获取用户输入
        customer_name = input("客户姓名: ")
        customer_email = input("客户邮箱: ")
        customer_phone = input("客户电话: ")
        complaint_type = input("投诉类型: ")
        complaint_details = input("投诉详情: ")
        solution = input("解决方案: ")
        
        # 生成回函
        response = generate_response(
            customer_name, 
            customer_email, 
            customer_phone, 
            complaint_type, 
            complaint_details, 
            solution
        )
        
        # 输出结果
        print("\n=== 生成的回函内容 ===")
        print(response)
        
        # 保存到文件
        output_txt = f"response_{customer_name}.txt"
        with open(output_txt, "w", encoding="utf-8") as f:
            f.write(response)
        print(f"\n回函内容已保存到: {output_txt}")
        
    elif command == "convert":
        # 将文本转换为 PDF
        print("=== 将文本转换为 PDF ===")
        
        # 获取用户输入
        input_file = input("输入文本文件路径: ")
        output_pdf = input("输出 PDF 文件路径: ")
        company_logo = input("公司 logo 文件路径 (可选，直接回车跳过): ")
        
        # 读取文本内容
        if not os.path.exists(input_file):
            print(f"错误: 文件 {input_file} 不存在")
            return
        
        with open(input_file, "r", encoding="utf-8") as f:
            input_text = f.read()
        
        # 转换为 PDF
        logo_path = company_logo if company_logo else None
        result_path = convert_to_pdf(input_text, output_pdf, logo_path)
        
        print(f"\nPDF 文件已生成: {result_path}")
        
    elif command == "full":
        # 完整流程：生成回函并转换为 PDF
        print("=== 完整流程：生成回函并转换为 PDF ===")
        
        # 获取用户输入
        customer_name = input("客户姓名: ")
        customer_email = input("客户邮箱: ")
        customer_phone = input("客户电话: ")
        complaint_type = input("投诉类型: ")
        complaint_details = input("投诉详情: ")
        solution = input("解决方案: ")
        output_pdf = input("输出 PDF 文件路径: ")
        company_logo = input("公司 logo 文件路径 (可选，直接回车跳过): ")
        
        # 生成回函
        response = generate_response(
            customer_name, 
            customer_email, 
            customer_phone, 
            complaint_type, 
            complaint_details, 
            solution
        )
        
        # 转换为 PDF
        logo_path = company_logo if company_logo else None
        result_path = convert_to_pdf(response, output_pdf, logo_path)
        
        print(f"\nPDF 文件已生成: {result_path}")
        
    else:
        print(f"错误: 未知命令 '{command}'")
        print("使用方法:")
        print("  python main.py generate - 生成回函内容")
        print("  python main.py convert - 将文本转换为 PDF")
        print("  python main.py full - 完整流程：生成回函并转换为 PDF")

if __name__ == "__main__":
    main()
