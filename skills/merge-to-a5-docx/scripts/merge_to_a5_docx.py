#!/usr/bin/env python3
"""
merge_to_a5_docx.py — 将目录下的 PDF/图片文件合并为一个可直接打印的 Word/PDF 文档。

特性:
  - PDF 渲染为高清图片后插入(非文本复制),保留原始排版
  - 默认所有内容统一 A5 尺寸(横向 210×148mm / 纵向 148×210mm);
    --native-size 可让 PDF 用其原始页面尺寸(MediaBox)
  - 支持多种图片格式: jpg/jpeg/png/bmp/tiff/tif/webp/gif/heic/heif
  - 图片文件自动修正 EXIF 方向标记
  - 空白面积 ≥ A5 面积(31080mm²)的页面自动跳过,不插入文档
  - 不裁剪页内空白,仅等比缩放适配各自页面可用区(不变形)
  - 每个文件独占一页,可选是否加文件名标注
  - 页边距可配置(默认 Word 默认 2.54cm)
  - --format pdf: 直接合并,PDF 源保留原始页面与页边距(不栅格化)

依赖: PyMuPDF(pymupdf) + Pillow + python-docx
  macOS managed venv: /Users/mac/.workbuddy/binaries/python/envs/default/bin/python3
  pip install pymupdf pillow python-docx

用法:
  python3 merge_to_a5_docx.py --src <目录> [--output <输出>]
                               [--format docx|pdf] [--margin 25.4] [--dpi 300]
                               [--label] [--native-size]
  # docx 默认: 所有内容统一 A5, 空白面积≥A5 自动跳过
  # --native-size: PDF 用原始页面尺寸(旧模式)
  # pdf : 直接合并, PDF 源保留原始页面与页边距(不栅格化), 图片按原生像素铺满整页
"""

import argparse
import os
import sys
import tempfile
import traceback

import fitz  # PyMuPDF
from PIL import Image, ImageOps
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH

# A5 尺寸 (mm)
A5_SHORT = 148.0  # 短边
A5_LONG = 210.0   # 长边
A5_AREA = A5_SHORT * A5_LONG  # A5 面积 31080 mm²,空白面积 ≥ 此值则跳过
DEFAULT_MARGIN = 25.4  # Word 默认 2.54cm = 1 英寸
DEFAULT_DPI = 300
BLANK_THRESHOLD = 245  # 灰度值 > 此值视为白色像素

# 支持的文件格式
SUPPORTED_IMG_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif",
                      ".webp", ".gif", ".heic", ".heif")
SUPPORTED_EXTS = (".pdf",) + SUPPORTED_IMG_EXTS


def collect_files(src_dir):
    """收集目录下所有 PDF/图片文件,按文件名排序(排除隐藏文件)"""
    return sorted(
        f for f in os.listdir(src_dir)
        if not f.startswith(".") and f.lower().endswith(SUPPORTED_EXTS)
    )


def render_pdf_to_png(pdf_path, out_path, dpi=DEFAULT_DPI):
    """用 PyMuPDF 将 PDF 第一页渲染为 PNG(无透明通道)。

    返回 (px_w, px_h, mm_w, mm_h): 像素尺寸 + PDF 原始页面尺寸(mm)。
    PDF 页面尺寸取自 page.rect(pt),按 25.4/72 转 mm,用于 Word 页面尺寸,
    保留 PDF 原始版面而非强制 A5。
    """
    doc = fitz.open(pdf_path)
    page = doc[0]
    zoom = dpi / 72.0  # PDF 默认 72 DPI
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    pix.save(out_path)
    w, h = pix.width, pix.height
    # PDF 原始页面尺寸: pt → mm
    pt_w, pt_h = page.rect.width, page.rect.height
    mm_w = pt_w * 25.4 / 72.0
    mm_h = pt_h * 25.4 / 72.0
    doc.close()
    return w, h, mm_w, mm_h


def process_image_file(img_path, out_path):
    """处理图片:EXIF 方向修正 + 统一 RGB + 存 PNG"""
    img = Image.open(img_path)
    img = ImageOps.exif_transpose(img)  # 修正手机拍照方向(尤其 orientation=6)
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.save(out_path, "PNG")
    return img.width, img.height


def measure_blank_area_mm2(img_path, mm_per_px_w, mm_per_px_h,
                           threshold=BLANK_THRESHOLD):
    """检测图片中空白(接近白色)区域的面积(mm²)。

    用灰度直方图统计白色像素数,乘以每像素物理面积得到空白面积。
    mm_per_px_w / mm_per_px_h: 每像素对应的物理尺寸(mm)。
    threshold: 灰度值 > threshold 视为白色(默认 245)。
    """
    img = Image.open(img_path).convert("L")
    hist = img.histogram()  # 256 bins,高效
    white_pixels = sum(hist[threshold + 1:])
    px_area_mm2 = mm_per_px_w * mm_per_px_h
    return white_pixels * px_area_mm2


def build_docx(processed, output_path, margin_mm, add_label, native_size=False):
    """构建 Word 文档。

    页面尺寸策略:
      - native_size=False(默认): 所有内容统一 A5(横向 210×148 / 纵向 148×210),
        PDF 等比缩放适配 A5 页面。
      - native_size=True: PDF 用其原始页面尺寸(MediaBox),图片走 A5。
    图片均在各自页面可用区内等比缩放居中,不变形。
    """
    doc = Document()
    style = doc.styles["Normal"]
    style.font.size = Pt(1)  # 最小字号,减少空段落影响

    for i, p in enumerate(processed):
        # section: 首节用默认,其余新建节(实现混合方向/尺寸)
        section = doc.sections[0] if i == 0 else doc.add_section(WD_SECTION.NEW_PAGE)

        # 确定本页尺寸(mm)
        native = p.get("native_mm") if native_size else None
        if native:
            # PDF 原始尺寸模式: 用 MediaBox 尺寸
            pw, ph = native
        else:
            # 默认: 统一 A5,按内容方向选横向/纵向
            if p["is_landscape"]:
                pw, ph = A5_LONG, A5_SHORT
            else:
                pw, ph = A5_SHORT, A5_LONG

        section.orientation = WD_ORIENT.LANDSCAPE if pw >= ph else WD_ORIENT.PORTRAIT
        section.page_width = Mm(pw)
        section.page_height = Mm(ph)

        section.top_margin = Mm(margin_mm)
        section.bottom_margin = Mm(margin_mm)
        section.left_margin = Mm(margin_mm)
        section.right_margin = Mm(margin_mm)

        usable_w = pw - 2 * margin_mm
        usable_h = ph - 2 * margin_mm

        # 等比缩放适配页面可用区,不变形
        img_ratio = p["width_px"] / p["height_px"]
        page_ratio = usable_w / usable_h
        if img_ratio > page_ratio:
            img_w_mm = usable_w
            img_h_mm = usable_w / img_ratio
        else:
            img_h_mm = usable_h
            img_w_mm = usable_h * img_ratio

        # 可选文件名标注(顶部小字)
        if add_label:
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.space_after = Pt(4)
            run = cap.add_run(p["fname"])
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = paragraph.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.0
        paragraph.add_run().add_picture(p["img_path"], width=Mm(img_w_mm))

        src_tag = (f"PDF原始 {pw:.0f}×{ph:.0f}mm" if native else
                   ("横向 A5" if p["is_landscape"] else "纵向 A5"))
        print(f"  [{i+1:02d}/{len(processed)}] {p['fname'][:36]:<36s} "
              f"→ {img_w_mm:.1f}×{img_h_mm:.1f}mm ({src_tag})")

    doc.save(output_path)


def build_pdf(processed, output_path, dpi=DEFAULT_DPI):
    """合并为单一 PDF,保留各文件原始页面尺寸与页边距。

    - PDF 源: 用 insert_pdf 直接整页插入,原始尺寸/内容/页边距完全保留,不栅格化。
      因此"左右页边距 = 原文件页边距"天然成立。
    - 图片源: 按 'dpi' 将像素尺寸换算为页面 pt 尺寸(pt = px/dpi*72),图片铺满整页,
      不加任何额外白边,即左/右边距均为原图内容边缘(图片无标称页边距概念)。
    """
    out = fitz.open()
    for p in processed:
        if p["ext"] == ".pdf":
            src = fitz.open(p["src_path"])
            out.insert_pdf(src)  # 保留原始页面尺寸与页边距
            src.close()
        else:
            w_pt = p["width_px"] / dpi * 72.0
            h_pt = p["height_px"] / dpi * 72.0
            page = out.new_page(width=w_pt, height=h_pt)
            rect = fitz.Rect(0, 0, w_pt, h_pt)
            page.insert_image(rect, filename=p["img_path"])  # 铺满整页
    out.save(output_path)
    out.close()


def main():
    ap = argparse.ArgumentParser(description="合并 PDF/图片为可打印 Word/PDF 文档")
    ap.add_argument("--src", required=True, help="源目录")
    ap.add_argument("--output", default=None, help="输出路径(默认 <src>/合并打印文档.docx 或 .pdf)")
    ap.add_argument("--format", choices=["docx", "pdf"], default="docx",
                    help="输出格式: docx(默认, A5/原始尺寸混合) 或 pdf(保留原文件页面与页边距)")
    ap.add_argument("--margin", type=float, default=DEFAULT_MARGIN,
                    help="(docx 用)页边距 mm(默认 25.4=Word默认);pdf 模式忽略,保留原文件页边距")
    ap.add_argument("--dpi", type=int, default=DEFAULT_DPI, help="PDF 渲染/图片页面 DPI(默认 300)")
    ap.add_argument("--label", action="store_true", help="(docx 用)图片上方加文件名标注")
    ap.add_argument("--native-size", action="store_true",
                    help="(docx 用)PDF 使用原始页面尺寸(默认 False,统一 A5)")
    ap.add_argument("--no-skip-blank", action="store_true",
                    help="禁用空白跳过(默认检测: 空白面积≥A5 则跳过)")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    if not os.path.isdir(src):
        print(f"错误: 源目录不存在 {src}", file=sys.stderr)
        sys.exit(1)
    ext_out = ".pdf" if args.format == "pdf" else ".docx"
    output = args.output or os.path.join(src, "合并打印文档" + ext_out)
    temp_dir = tempfile.mkdtemp(prefix="a5_merge_")

    print(f"源目录: {src}\n输出: {output}\n格式: {args.format.upper()}"
          f"{' | 页边距: '+str(args.margin)+'mm' if args.format=='docx' else ' | 保留原文件页边距'}"
          f" | DPI: {args.dpi}\n")
    files = collect_files(src)
    # 排除输出文件本身及同目录中同名不同扩展名的旧产物(如旧 .pdf/.docx)
    output_stem = os.path.splitext(os.path.basename(output))[0]
    files = [f for f in files if os.path.splitext(f)[0] != output_stem]
    print(f"找到 {len(files)} 个文件\n=== 渲染阶段 ===")

    processed = []
    for i, fname in enumerate(files):
        fpath = os.path.join(src, fname)
        ext = os.path.splitext(fname)[1].lower()
        out_path = os.path.join(temp_dir, f"page_{i:03d}.png")
        try:
            if ext == ".pdf":
                w, h, mm_w, mm_h = render_pdf_to_png(fpath, out_path, args.dpi)
                # 空白检测: 空白面积 ≥ A5 面积则跳过(可用 --no-skip-blank 禁用)
                if not args.no_skip_blank:
                    mm_per_px_w = mm_w / w
                    mm_per_px_h = mm_h / h
                    blank_mm2 = measure_blank_area_mm2(out_path, mm_per_px_w, mm_per_px_h)
                    if blank_mm2 >= A5_AREA:
                        print(f"  [{i+1:02d}/{len(files)}] ⏭ {fname[:50]:<50s} "
                              f"跳过(空白 {blank_mm2:.0f}mm² ≥ A5 {A5_AREA:.0f}mm²)")
                        continue
                processed.append({
                    "fname": fname, "img_path": out_path,
                    "src_path": fpath, "ext": ext,
                    "width_px": w, "height_px": h,
                    "is_landscape": w >= h,
                    "native_mm": (mm_w, mm_h),
                })
                print(f"  [{i+1:02d}/{len(files)}] {fname[:50]:<50s} → {w}×{h}px "
                      f"页面 {mm_w:.0f}×{mm_h:.0f}mm {'横向' if w >= h else '纵向'}")
            else:
                w, h = process_image_file(fpath, out_path)
                # 空白检测: 图片用 DPI 换算每像素物理尺寸
                if not args.no_skip_blank:
                    mm_per_px = 25.4 / args.dpi
                    blank_mm2 = measure_blank_area_mm2(out_path, mm_per_px, mm_per_px)
                    if blank_mm2 >= A5_AREA:
                        print(f"  [{i+1:02d}/{len(files)}] ⏭ {fname[:50]:<50s} "
                              f"跳过(空白 {blank_mm2:.0f}mm² ≥ A5 {A5_AREA:.0f}mm²)")
                        continue
                processed.append({
                    "fname": fname, "img_path": out_path,
                    "src_path": fpath, "ext": ext,
                    "width_px": w, "height_px": h,
                    "is_landscape": w >= h,
                    "native_mm": None,
                })
                print(f"  [{i+1:02d}/{len(files)}] {fname[:50]:<50s} → {w}×{h}px "
                      f"{'横向' if w >= h else '纵向'} (图片→A5)")
        except Exception as e:
            print(f"  [{i+1:02d}/{len(files)}] ✗ {fname} 失败: {e}")
            traceback.print_exc()

    fmt_name = "PDF" if args.format == "pdf" else "Word"
    print(f"\n成功 {len(processed)}/{len(files)}\n=== 生成 {fmt_name} ===")
    if args.format == "pdf":
        build_pdf(processed, output, args.dpi)
        real_pages = fitz.open(output).page_count
        print(f"\n✓ 完成: {output} ({os.path.getsize(output)/1024/1024:.1f} MB, "
              f"{len(processed)} 个源文件 → {real_pages} 页 PDF)")
    else:
        build_docx(processed, output, args.margin, args.label, args.native_size)
        print(f"\n✓ 完成: {output} ({os.path.getsize(output)/1024/1024:.1f} MB, {len(processed)} 页)")


if __name__ == "__main__":
    main()
