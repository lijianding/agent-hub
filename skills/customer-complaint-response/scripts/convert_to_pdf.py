#!/usr/bin/env python3
"""
将回函文本转换为 PDF 格式
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
import os

def convert_to_pdf(input_text, output_path, company_logo=None):
    """
    将回函文本转换为 PDF 格式
    
    参数:
        input_text: 回函文本内容
        output_path: 输出 PDF 文件路径
        company_logo: 公司 logo 文件路径（可选）
    
    返回:
        生成的 PDF 文件路径
    """
    # 创建 PDF 对象
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    
    # 设置字体（使用 reportlab 支持的字体）
    c.setFont("Helvetica", 12)
    
    # 添加公司 logo（如果提供）
    if company_logo and os.path.exists(company_logo):
        try:
            c.drawImage(company_logo, 1*cm, height - 4*cm, width=3*cm, preserveAspectRatio=True)
        except Exception as e:
            print(f"添加 logo 时出错: {e}")
    
    # 添加文本内容
    lines = input_text.strip().split('\n')
    y_position = height - 5*cm if company_logo else height - 2*cm
    
    for line in lines:
        if line.strip():
            c.drawString(2*cm, y_position, line)
            y_position -= 0.8*cm
        else:
            y_position -= 0.4*cm
    
    # 保存 PDF 文件
    dir_name = os.path.dirname(output_path)
    if dir_name:
        os.makedirs(dir_name, exist_ok=True)
    c.save()
    
    return output_path

def main():
    """
    主函数，用于测试脚本
    """
    # 测试数据
    test_text = """
尊敬的张三先生/女士：

您好！

首先，非常感谢您选择我们的产品/服务，同时也对您遇到的问题表示诚挚的歉意。我们高度重视每一位客户的反馈，您的投诉对我们改进工作至关重要。

关于您提出的产品质量问题，具体情况如下：
购买的手机屏幕出现闪烁问题，使用仅一周

针对您遇到的问题，我们经过认真调查和分析，为您提供以下解决方案：
免费更换全新手机一台

同时，作为对给您带来不便的补偿，我们将为您提供：
赠送价值200元的手机配件套装

我们深知此次事件给您带来了不愉快的体验，我们已经采取了相应措施，以避免类似问题再次发生。

如果您对以上解决方案有任何疑问或需要进一步协助，请随时通过以下方式联系我们：
- 邮箱：zhangsan@example.com
- 电话：13800138000

我们将持续关注您的问题解决情况，确保您得到满意的答复。

再次感谢您的理解与支持，祝您生活愉快！

此致
敬礼！


[公司名称]
[公司地址]
[联系电话]
[公司邮箱]
2024年01月01日
"""
    
    # 输出路径
    output_path = "test_response.pdf"
    
    # 转换为 PDF
    try:
        result_path = convert_to_pdf(test_text, output_path)
        print(f"PDF 文件已生成：{result_path}")
    except Exception as e:
        print(f"生成 PDF 时出错: {e}")

if __name__ == "__main__":
    main()
