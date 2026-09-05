# python-docx 样式配置速查

## 页面设置

```python
section = doc.sections[0]
section.page_width = Cm(21)          # A4 宽
section.page_height = Cm(29.7)       # A4 高
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)
```

## 全局样式

```python
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn

style = doc.styles['Normal']
style.font.name = '微软雅黑'
style.font.size = Pt(11)
style.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.5
```

## 标题样式

```python
for level in range(1, 4):
    hs = doc.styles[f'Heading {level}']
    hs.font.name = '微软雅黑'
    hs.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    hs.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)

h1.font.size = Pt(20)
h2.font.size = Pt(15)
h3.font.size = Pt(13)
```

## 图片插入

```python
p_img = doc.add_paragraph()
p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
run_img = p_img.add_run()
run_img.add_picture(image_path, width=Cm(15))
```

## 表格样式

```python
table = doc.add_table(rows=N, cols=M)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER
```

## 注释框（黄色背景）

```python
from docx.oxml import OxmlElement

table = doc.add_table(rows=1, cols=1)
cell = table.cell(0, 0)
shading = OxmlElement('w:shd')
shading.set(qn('w:fill'), 'FFF3CD')
shading.set(qn('w:val'), 'clear')
cell._tc.get_or_add_tcPr().append(shading)
```

## 常用颜色

| 用途 | 色值 |
|------|------|
| 标题蓝 | `#1A56DB` |
| 正文灰 | `#333333` |
| 浅灰文字 | `#666666` |
| 注释框背景 | `#FFF3CD` |
| 注释框边框 | `#FFC107` |
| 注释文字 | `#856404` |
| 图注灰色 | `#999999` |
