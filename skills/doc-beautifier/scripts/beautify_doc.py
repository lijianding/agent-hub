#!/usr/bin/env python3
"""
doc-beautifier: 将操作说明文档的文字 + 截图生成排版规范的 .docx

用法:
    python3 beautify_doc.py \
        --images /tmp/doc_images \
        --text /tmp/doc_extract.txt \
        --output ./output.docx \
        --title "操作说明标题" \
        --subtitle "系统版本信息"

参数:
    --images    提取的截图目录（包含 image_png_1.png, image_png_2.png 等）
    --text      提取的纯文本文件路径
    --output    输出 .docx 文件路径
    --title     文档主标题
    --subtitle  文档副标题（可选）
    --author    编制人（可选，默认"运维组"）
"""

import argparse
import os
import re
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


# ══════════════════════════════════════════════
# Configuration
# ═══════════════════════════════════════════════

COLORS = {
    'title_blue':  RGBColor(0x1A, 0x56, 0xDB),
    'body_gray':   RGBColor(0x33, 0x33, 0x33),
    'light_gray':  RGBColor(0x66, 0x66, 0x66),
    'note_bg':     'FFF3CD',
    'note_border': 'FFC107',
    'note_text':   RGBColor(0x85, 0x64, 0x04),
    'caption':     RGBColor(0x99, 0x99, 0x99),
}

FONT = '微软雅黑'

STEP_PATTERNS = [
    # Patterns to detect step boundaries in raw text
    re.compile(r'^\d+[\.\、\)]\s*'),
    re.compile(r'^步骤\s*\d+'),
    re.compile(r'^第[一二三四五六七八九十\d]+步'),
    re.compile(r'^[②③④⑤⑦⑧⑨⑩]'),
]


# ═══════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════

def set_east_asian(run, font_name=FONT):
    run.font.name = font_name
    run.element.rPr.rFonts.set(qn('w:eastAsia'), font_name)


def add_note_box(doc, text):
    """添加黄色注释提示框"""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    cell.text = ''

    # 背景色
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), COLORS['note_bg'])
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)

    p = cell.paragraphs[0]
    run_icon = p.add_run('💡 ')
    run_icon.font.size = Pt(11)
    run_note = p.add_run(text)
    run_note.font.size = Pt(10)
    run_note.font.color.rgb = COLORS['note_text']
    set_east_asian(run_note)

    # 边框
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement('w:tblPr')
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        border = OxmlElement(f'w:{edge}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), COLORS['note_border'])
        borders.append(border)
    tblPr.append(borders)

    doc.add_paragraph()  # 间距


def setup_styles(doc):
    """配置全局样式"""
    style = doc.styles['Normal']
    style.font.name = FONT
    style.font.size = Pt(11)
    style.font.color.rgb = COLORS['body_gray']
    style.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.5

    for level in range(1, 4):
        hs = doc.styles[f'Heading {level}']
        hs.font.name = FONT
        hs.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
        hs.font.color.rgb = COLORS['title_blue']

    h1 = doc.styles['Heading 1']
    h1.font.size = Pt(20)
    h1.font.bold = True
    h1.paragraph_format.space_before = Pt(18)
    h1.paragraph_format.space_after = Pt(12)

    h2 = doc.styles['Heading 2']
    h2.font.size = Pt(15)
    h2.font.bold = True
    h2.paragraph_format.space_before = Pt(14)
    h2.paragraph_format.space_after = Pt(8)

    h3 = doc.styles['Heading 3']
    h3.font.size = Pt(13)
    h3.font.bold = True
    h3.paragraph_format.space_before = Pt(10)
    h3.paragraph_format.space_after = Pt(6)


def setup_page(doc):
    """A4 页面设置"""
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)


def add_centered_text(doc, text, size, bold=False, color=None, space_before=0, space_after=6):
    """添加居中文字"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    set_east_asian(run)
    return p


# ═══════════════════════════════════════════════
# Text parsing
# ═══════════════════════════════════════════════

def parse_text(text_path):
    """
    解析提取的纯文本，尝试按步骤分段。
    返回 list of dicts: [{'title': str, 'desc': str, 'note': str or None}, ...]
    """
    with open(text_path, 'r', encoding='utf-8') as f:
        raw = f.read()

    # 清理空行
    lines = [l.strip() for l in raw.splitlines() if l.strip()]

    if not lines:
        return []

    # 尝试检测是否为步骤结构
    steps = []
    current_step = None

    for line in lines:
        is_step_header = any(p.match(line) for p in STEP_PATTERNS)

        if is_step_header or (current_step is None):
            # 新步骤
            if current_step:
                steps.append(current_step)

            # 尝试从行首提取标题
            title = line
            for p in STEP_PATTERNS:
                title = p.sub('', title).strip()

            current_step = {
                'title': title if title else f'步骤 {len(steps) + 1}',
                'desc': '',
                'note': None,
            }
        else:
            # 继续当前步骤的描述
            if current_step:
                if current_step['desc']:
                    current_step['desc'] += '\n' + line
                else:
                    current_step['desc'] = line

    if current_step:
        steps.append(current_step)

    # 如果只解析到一个步骤但有多段文字，尝试按空行分割
    if len(steps) == 1 and len(lines) > 2:
        # 按段落数均分
        n = len(lines)
        chunk_size = max(1, n // min(n, 6))  # 最多6步
        steps = []
        for i in range(0, n, chunk_size):
            chunk = lines[i:i + chunk_size]
            desc = '\n'.join(chunk)
            steps.append({
                'title': f'步骤 {len(steps) + 1}',
                'desc': desc,
                'note': None,
            })

    return steps


# ═══════════════════════════════════════════════
# Image discovery
# ═══════════════════════════════════════════════

def discover_images(images_dir):
    """
    扫描图片目录，返回按编号排序的图片路径列表。
    支持 image_png_N.png, image_N.jpg, image_N.png 等命名。
    """
    if not os.path.isdir(images_dir):
        return []

    images = []
    for fname in os.listdir(images_dir):
        if fname.lower().endswith(('.png', '.jpg', '.jpeg')):
            # 提取编号
            m = re.search(r'(\d+)', fname)
            num = int(m.group(1)) if m else 0
            images.append((num, os.path.join(images_dir, fname)))

    images.sort(key=lambda x: x[0])
    return [path for _, path in images]


# ═══════════════════════════════════════════════
# Document generation
# ═══════════════════════════════════════════════

def generate_docx(steps, images, output_path, title, subtitle='', author='运维组'):
    """生成排版规范的 .docx 文档"""
    doc = Document()
    setup_page(doc)
    setup_styles(doc)

    today = datetime.now().strftime('%Y-%m-%d')

    # ── 封面 ──
    add_centered_text(doc, title, 28, bold=True,
                      color=COLORS['title_blue'], space_before=120, space_after=12)

    if subtitle:
        add_centered_text(doc, subtitle, 14, color=COLORS['light_gray'], space_after=6)

    add_centered_text(doc, '', 10, space_before=6, space_after=6)
    add_centered_text(doc, f'版本 1.0  |  {today}  |  编制：{author}', 12,
                      color=COLORS['light_gray'], space_after=12)

    doc.add_page_break()

    # ── 目录 ──
    doc.add_heading('目录', level=1)
    toc_table = doc.add_table(rows=len(steps) + 1, cols=2)
    toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    row0c0 = toc_table.rows[0].cells[0]
    row0c0.text = '序号'
    for run in row0c0.paragraphs[0].runs:
        run.font.bold = True
        run.font.size = Pt(10)
        set_east_asian(run)

    row0c1 = toc_table.rows[0].cells[1]
    row0c1.text = '标题'
    for run in row0c1.paragraphs[0].runs:
        run.font.bold = True
        run.font.size = Pt(10)
        set_east_asian(run)

    for i, step in enumerate(steps, 1):
        row = toc_table.rows[i]
        row.cells[0].text = str(i)
        row.cells[1].text = step['title']
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(11)
                set_east_asian(run)

    doc.add_page_break()

    # ── 概述 ──
    doc.add_heading('1. 操作概述', level=1)
    overview_text = (
        f'本文档为「{title}」的操作说明，'
        f'涵盖 {len(steps)} 项核心操作步骤。'
        f'通过图文对照的方式，帮助操作人员快速完成各项配置任务。'
    )
    p = doc.add_paragraph(overview_text)
    p.paragraph_format.space_after = Pt(16)
    for run in p.runs:
        set_east_asian(run)

    # 速查表
    doc.add_heading('1.1 操作速查表', level=2)
    ref_table = doc.add_table(rows=len(steps) + 1, cols=2)
    ref_table.style = 'Light Grid Accent 1'
    ref_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, h in enumerate(['序号', '操作项']):
        cell = ref_table.rows[0].cells[i]
        cell.text = h
        for run in cell.paragraphs[0].runs:
            run.font.bold = True
            run.font.size = Pt(10)
            set_east_asian(run)

    for i, step in enumerate(steps, 1):
        ref_table.rows[i].cells[0].text = str(i)
        ref_table.rows[i].cells[1].text = step['title']
        for cell in ref_table.rows[i].cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)
                set_east_asian(run)

    doc.add_page_break()

    # ── 步骤正文 ──
    doc.add_heading('2. 操作步骤', level=1)

    for idx, step in enumerate(steps, 1):
        doc.add_heading(f'步骤 {idx}：{step["title"]}', level=2)

        # 操作说明
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(10)
        run_label = p.add_run('操作说明：')
        run_label.font.bold = True
        run_label.font.size = Pt(11)
        set_east_asian(run_label)

        run_desc = p.add_run(step['desc'])
        run_desc.font.size = Pt(11)
        set_east_asian(run_desc)

        # 注释
        if step.get('note'):
            add_note_box(doc, step['note'])

        # 截图
        img_path = images[idx - 1] if idx <= len(images) else None
        if img_path and os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_img = p_img.add_run()
            run_img.add_picture(img_path, width=Cm(15))

            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_cap = p_cap.add_run(f'图 {idx}：{step["title"]}')
            run_cap.font.size = Pt(9)
            run_cap.font.color.rgb = COLORS['caption']
            run_cap.font.italic = True
            set_east_asian(run_cap)
            p_cap.paragraph_format.space_after = Pt(12)
        else:
            p_warn = doc.add_paragraph()
            run_warn = p_warn.add_run(f'[截图 {idx} 未找到，请补充]')
            run_warn.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)
            run_warn.font.size = Pt(10)

        doc.add_paragraph()  # 步骤间距

    # ── 附录 ──
    doc.add_page_break()
    doc.add_heading('附录', level=1)

    appendix = doc.add_paragraph()
    run_app = appendix.add_run(
        '如需补充模板路径、配置项说明等信息，请编辑本文档的附录部分。'
    )
    set_east_asian(run_app)
    run_app.font.color.rgb = COLORS['light_gray']

    # ── 保存 ─
    doc.save(output_path)
    return output_path


# ═══════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description='美化操作说明文档')
    parser.add_argument('--images', required=True, help='截图目录路径')
    parser.add_argument('--text', required=True, help='提取的纯文本文件路径')
    parser.add_argument('--output', required=True, help='输出 .docx 文件路径')
    parser.add_argument('--title', required=True, help='文档主标题')
    parser.add_argument('--subtitle', default='', help='文档副标题')
    parser.add_argument('--author', default='运维组', help='编制人')

    args = parser.parse_args()

    steps = parse_text(args.text)
    images = discover_images(args.images)

    print(f'解析到 {len(steps)} 个步骤')
    print(f'发现 {len(images)} 张图片')

    if not steps:
        print('⚠ 未解析到任何步骤，请检查文本文件内容')
        return 1

    output = generate_docx(steps, images, args.output, args.title, args.subtitle, args.author)
    size_kb = os.path.getsize(output) / 1024
    print(f'✅ 文档已生成: {output} ({size_kb:.0f} KB)')
    return 0


if __name__ == '__main__':
    exit(main())
