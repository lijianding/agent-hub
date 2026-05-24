#!/usr/bin/env python3
"""
提取 PDF 文件中的文本内容
"""

import PyPDF2
import sys

def extract_text_from_pdf(pdf_path):
    """
    从 PDF 文件中提取文本
    
    参数:
        pdf_path: PDF 文件路径
    
    返回:
        提取的文本内容
    """
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ''
            for page_num in range(len(reader.pages)):
                page = reader.pages[page_num]
                text += page.extract_text()
            return text
    except Exception as e:
        print(f"提取 PDF 文本时出错: {e}")
        return None

def main():
    """
    主函数
    """
    if len(sys.argv) != 2:
        print("使用方法: python extract_pdf_text.py <pdf文件路径>")
        return
    
    pdf_path = sys.argv[1]
    text = extract_text_from_pdf(pdf_path)
    
    if text:
        print("提取的文本内容:")
        print(text)

if __name__ == "__main__":
    main()
