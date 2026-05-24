import fitz
import os

# 提取PDF文本
def extract_pdf_text(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page_num in range(len(doc)):
            page = doc[page_num]
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        print(f"提取PDF文本时出错: {e}")
        return ""

# 主函数
if __name__ == "__main__":
    pdf_path = "../待核查模板/24小时内入出院记录_1922179413361819648.pdf"
    text = extract_pdf_text(pdf_path)
    
    # 保存提取的文本到文件
    output_path = "../待核查模板/24小时内入出院记录_text.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)
    
    print(f"PDF文本已提取到: {output_path}")
    print("\n提取的文本内容:")
    print(text[:2000])  # 只打印前2000个字符
