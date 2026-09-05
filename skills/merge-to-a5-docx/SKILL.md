---
name: merge-to-a5-docx
description: >
  将目录下的 PDF/图片文件(发票、行程单、报销单、账单截图等)合并为一个可直接打印的
  Word/PDF 文档。当用户要求"把一堆票据/发票/截图合并成一个可以打印的 Word"、
  "多个 PDF 合并到文档"、"生成打印文档"、"票据合并打印"、"行程单合并成 docx"、
  "把图片插入 Word 以便打印"时,必须使用此 skill。
  核心特征: PDF 渲染为高清图片后插入(非文本复制,保留原排版);默认所有内容统一 A5
  尺寸(横向 210×148mm / 纵向 148×210mm);支持多种图片格式(jpg/png/bmp/tiff/webp/
  gif/heic 等);空白面积 ≥ A5 面积(31080mm²)的页面自动跳过;每个文件独占一页。
  触发关键词: 合并打印、A5文档、发票合并、票据打印、PDF转图片插Word、行程单合并、
  报销单合并、截图合并、merge to docx、print bundle、票据归档。
---

# 文件合并为打印 Word/PDF 文档

## 概述

把指定目录下的所有 PDF / 图片文件,逐个渲染/处理成图片后插入到一个 Word 文档中,
保证打印即用。每个文件独占一页,图片等比缩放居中,**不复制文本**而是把原版面"截图"
进去,因此发票二维码、印章、表格样式等全部原样保留。

**页面尺寸策略**:
- **默认(统一 A5)**: 所有内容(PDF + 图片)统一用 A5 尺寸,按内容方向选横向(210×148mm)
  或纵向(148×210mm)。PDF 等比缩放适配 A5 页面,不变形。
- **`--native-size`**: PDF 用其原始页面尺寸(MediaBox,如发票 210×140mm、行程单 A4
  210×297mm),保留 PDF 原始版面与比例;图片仍走 A5。

**空白跳过**:
- 渲染后检测每页空白面积(灰度 > 245 的像素视为白色),**空白面积 ≥ A5 面积(31080mm²)
  则自动跳过**,不插入文档。
- `--no-skip-blank` 可禁用此行为,强制包含所有文件。
- 注意: A4 页面(62370mm²)只要有 50% 留白就会触发跳过,对行程单/报销单等表单类
  PDF 可能过于激进,实际使用时可按需加 `--no-skip-blank`。

**支持格式**: PDF + JPG/JPEG/PNG/BMP/TIFF/TIF/WEBP/GIF/HEIC/HEIF

适用场景: 报销前把一堆电子发票/行程单合并成一本可打印册子;把微信账单截图和 PDF 发票
混排进同一份文档归档。

## 前置条件

依赖三个 Python 库,推荐装在本机 managed venv(隔离、不污染用户环境):

```
PY=/Users/mac/.workbuddy/binaries/python/envs/default/bin/python3
$PY -m venv /Users/mac/.workbuddy/binaries/python/envs/default   # 如已存在可跳过
$PY -m pip install pymupdf pillow python-docx
```

macOS 自带无 poppler/imagemagick 也不要紧 —— 全部用 PyMuPDF + Pillow 完成渲染与处理。
HEIC/HEIF 格式需额外安装 `pip install pillow-heif`(不装则该格式会报错跳过,不影响其他文件)。

## 工具脚本

核心逻辑已封装在 `scripts/merge_to_a5_docx.py`,参数化、可重复执行:

```bash
PY=/Users/mac/.workbuddy/binaries/python/envs/default/bin/python3
$PY <skill>/scripts/merge_to_a5_docx.py \
    --src "/path/to/目录" \
    --format docx \                    # 或 pdf(默认 docx)
    --output "/path/to/输出.docx" \    # 省略则默认 <src>/合并打印文档.{docx|pdf}
    --margin 25.4 \                    # (docx 用)页边距 mm,默认 25.4 = Word 默认 2.54cm
    --dpi 300 \                        # PDF 渲染分辨率 / 图片页面 DPI
    --label \                          # (docx 用)可选:图片上方加文件名标注
    --native-size \                    # (docx 用)可选:PDF 用原始页面尺寸(默认统一 A5)
    --no-skip-blank                    # 可选:禁用空白跳过(默认检测)
```

## PDF 直出模式(`--format pdf`)

当用户要求"合并成一个 PDF"且"用原文件页边距"时,用此模式:

- **PDF 源**: 用 `fitz.insert_pdf()` 直接整页插入到输出 PDF。原始页面尺寸、内容、左/右
  页边距**完全保留**(矢量不栅格化),天然满足"左右页边距 = 原文件页边距"。
- **图片源**: 按 `--dpi`(默认 300)将像素尺寸换算为页面 pt 尺寸(`pt = px/dpi*72`),
  图片铺满整页、不加任何额外白边 —— 左/右边距即原图内容边缘(图片无标称页边距概念)。
- 输出为单一 PDF,所有源按文件名顺序顺序排列。
- **多页 PDF 全保留**: `insert_pdf` 会插入每个源 PDF 的全部页面(如报销单可能 4 页),
  因此"源文件数"可能少于"PDF 总页数",属正常。
- **自动排除输出文件**: 同目录重复运行时,脚本会跳过与输出文件同名的所有文件
  (如 `合并打印文档.docx` 和 `合并打印文档.pdf`),避免把上次产物当源文件递归合并。

注意: PDF 模式忽略 `--margin`/`--label`/`--native-size`/`--no-skip-blank`;
它只把文件物理拼接,不做缩放适配或空白检测。

## 工作流程

1. **遍历目录**: 收集所有支持的格式(排除隐藏文件),按文件名排序。同时排除与输出文件
   同名的旧产物(防止递归合并)。
2. **逐文件渲染/处理**:
   - PDF → PyMuPDF 以 `--dpi`(默认 300)渲染第一页为 PNG;`alpha=False` 避免透明通道。
     同时读取 `page.rect` 得到 PDF 原始页面尺寸(pt),按 `25.4/72` 转 mm。
   - 图片 → `ImageOps.exif_transpose()` 修正手机拍照方向(尤其 `orientation=6` 需顺时针
     旋转 90°),转 RGB 后存 PNG。
3. **空白检测**(docx 模式,可用 `--no-skip-blank` 禁用):
   - 将渲染后的图片转灰度,用直方图统计灰度 > 245 的白色像素数。
   - 乘以每像素物理面积(mm²)得到空白面积。PDF 用 `页面mm/像素` 计算;图片用 `25.4/dpi`。
   - 空白面积 ≥ A5 面积(31080mm²)则跳过该文件,不插入文档。
4. **确定页面尺寸**:
   - 默认: 所有内容统一 A5,按方向 → 横向(210×148mm)或纵向(148×210mm)。
   - `--native-size`: PDF 用其原始页面尺寸(mm);图片仍走 A5。
5. **适配页面**: 在 `(页宽-2×边距)×(页高-2×边距)` 可用区内,按图片宽高比等比缩放,
   不变形;以宽或高中先触顶的维度为约束。
6. **插入 Word**: 用 `add_section(WD_SECTION.NEW_PAGE)` 为每个文件新建一节,独立设置
   `page_width/page_height/orientation`;图片水平居中插入,段落行距归一,去除多余空白。
7. **保存**: `doc.save(output)`。

## 关键设计决策(供改写时参考)

- **默认统一 A5,非 PDF 原始尺寸**: 用户要求默认 A5 输出。所有内容(PDF + 图片)统一
  缩放到 A5 页面,保证打印纸张统一。`--native-size` 可恢复旧行为(PDF 用 MediaBox 尺寸)。
- **空白面积阈值用 A5 面积(31080mm²)**: 用户要求"空白面积 ≥ A5 大小则不显示"。
  用灰度直方图(阈值 245)统计白色像素,乘以每像素物理面积得到空白面积。
  注意: A4 页面(62370mm²)50% 留白即触发,对表单类 PDF 较激进。
- **混合方向/尺寸用 section 实现**: python-docx 单文档支持每节独立方向与页面尺寸。首节
  用 `doc.sections[0]`,后续用 `doc.add_section(WD_SECTION.NEW_PAGE)`,各自设
  `orientation` + `page_width/page_height` + 四边 `margin`。
- **图片用 add_picture 只设一个维度**: 只传 `width` 或 `height`,python-docx 会自动按
  原图比例算另一维;**不要同时传宽高**,否则会被拉伸变形。
- **EXIF 方向必须修**: 手机拍的截图常带 orientation 标记却不旋转像素,直接插会横倒。
  用 `ImageOps.exif_transpose()` 一次性修正,否则微信图片会顺时针倒 90°。
- **不裁剪页内空白**: 用户通常要求保留原版面。若确实需要自动裁白边,用 `Image.getbbox()`
  求非白内容边界再 crop。
- **页边距**: 默认 Word 默认 2.54cm,兼顾打印不裁切与内容最大化。
- **标注可选**: `--label` 在每页顶部加 8pt 灰字文件名,方便打印后辨认哪张是哪张。
- **输出文件排除**: 按文件名 stem(不含扩展名)排除,同目录中 `合并打印文档.docx` 和
  `合并打印文档.pdf` 都会被跳过。

## 常见坑

- PyMuPDF 模块名是 `fitz`,导入 `import fitz`。
- `doc.add_picture(path, width=Mm(x))` 的 `Mm` 来自 `docx.shared`。
- 多节文档中,若某文件方向与上一节相同,仍需 `add_section(NEW_PAGE)` 才能换页,否则
  图片会续到上一页。
- 图片过大(如 4032×3024)不影响——文档内只存显示尺寸(mm),像素尺寸用于算比例。
- HEIC/HEIF 需要 `pillow-heif` 插件,否则 Pillow 无法打开,该文件会报错跳过。
- 空白检测对 A4 表单类 PDF 可能过于激进(50% 留白即跳过),用 `--no-skip-blank` 禁用。
- 灰度阈值 245 可调(代码中 `BLANK_THRESHOLD`),降低阈值可减少敏感度。

## 验收方式

生成后可用以下命令核对:

```bash
$PY -c "
from docx import Document
from docx.enum.section import WD_ORIENT
d = Document('<output.docx>')
print('页数', len(d.sections))
print('横向', sum(s.orientation==WD_ORIENT.LANDSCAPE for s in d.sections),
      '纵向', sum(s.orientation==WD_ORIENT.PORTRAIT for s in d.sections))
s = d.sections[0]
print('页边距 cm', round(s.top_margin.cm,2), '页面',
      round(s.page_width.cm,1),'x',round(s.page_height.cm,1))
"
```
