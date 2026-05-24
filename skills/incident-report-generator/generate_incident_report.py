from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def create_pdf(filename):
    doc = SimpleDocTemplate(filename, pagesize=A4)
    story = []

    # Register Chinese Fonts (regular and bold)
    regular_font = None
    bold_font = None
    
    # Try to register fonts for Windows
    try:
        # Windows font path for SimHei (regular)
        pdfmetrics.registerFont(TTFont('SimHei', 'C:\\Windows\\Fonts\\simhei.ttf'))
        regular_font = 'SimHei'
        
        # Try to register a bold font
        try:
            pdfmetrics.registerFont(TTFont('SimHeiBold', 'C:\\Windows\\Fonts\\simhei.ttf'))
            bold_font = 'SimHeiBold'
        except Exception as e3:
            print(f"Error registering bold font: {e3}")
            bold_font = 'SimHei'  # Fallback to regular font if bold not available
            
    except Exception as e:
        print(f"Error registering SimHei font: {e}")
        try:
            # Fallback to STHeiti for macOS compatibility
            pdfmetrics.registerFont(TTFont('STHeiti', '/System/Library/Fonts/STHeiti Light.ttc'))
            regular_font = 'STHeiti'
            bold_font = 'STHeiti'
        except Exception as e2:
            print(f"Error registering STHeiti font: {e2}")
            # Exit if no font available
            return
    
    font_name = regular_font

    # Define Styles
    styles = getSampleStyleSheet()
    
    # Title Style - Blue
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontName=font_name,
        fontSize=18,
        textColor=colors.blue,
        spaceAfter=20
    )

    # Body Style - Black
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=12,
        textColor=colors.black,
        leading=18, # Line spacing
        spaceAfter=10
    )

    # Content
    title_text = "9月23日XX市人民医院重大事件汇报"
    story.append(Paragraph(title_text, title_style))
    story.append(Spacer(1, 12))

    # 1. 事件概述
    story.append(Paragraph("<b>一、事件概述</b>", body_style))
    overview_text = """
    门诊及急诊医生工作站出现严重卡顿，影响相关业务正常开展。<br/>
    <b>业务影响：</b>门急诊相关业务<br/>
    <b>发生时间：</b>2025年9月23日 08:50<br/>
    <b>恢复时间：</b>2025年9月23日 09:43
    """
    story.append(Paragraph(overview_text, body_style))
    story.append(Spacer(1, 12))

    # 2. 处置情况及原因分析
    story.append(Paragraph("<b>二、处置情况及原因分析</b>", body_style))
    
    # 普通文本部分
    story.append(Paragraph("初步排查发现WiNEX服务发生异常导致系统响应延迟，重启服务后，系统于09:43恢复正常运行，业务已恢复。", body_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("目前具体根因仍在进一步排查中，研发、运维、集成、现场及医院方正在分析复盘。", body_style))
    story.append(Spacer(1, 12))
    
    # 导入必要的模块
    from reportlab.lib.enums import TA_LEFT
    
    # 定义加粗样式（使用专门的粗体字体和更大的字体大小）
    bold_body_style = ParagraphStyle(
        'CustomBoldBody',
        parent=body_style,
        fontName=bold_font,  # 使用粗体字体
        fontSize=14,  # 明显大于普通文本
        leading=22,
        alignment=TA_LEFT
    )
    
    # 加粗的可能原因分析部分（使用更明显的视觉效果）
    story.append(Paragraph("可能原因分析：", bold_body_style))
    story.append(Paragraph("1. WiNEX服务内存泄漏，导致进程占用资源过高", bold_body_style))
    story.append(Paragraph("2. 服务配置参数不合理，连接超时设置过短", bold_body_style))
    story.append(Paragraph("3. 数据库连接异常，导致服务无法正常获取数据", bold_body_style))
    story.append(Paragraph("4. 网络波动或丢包，影响服务间通信", bold_body_style))
    story.append(Paragraph("5. 服务依赖的外部系统故障，导致级联影响", bold_body_style))
    story.append(Spacer(1, 12))

    doc.build(story)
    print(f"PDF generated successfully: {filename}")

if __name__ == "__main__":
    create_pdf("20250923_XX_Hospital_Incident_Report_v3.pdf")
