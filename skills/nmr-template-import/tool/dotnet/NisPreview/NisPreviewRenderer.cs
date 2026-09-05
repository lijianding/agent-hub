using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Text;

namespace NmrTemplateImport.NisPreview;

// NIS 预览渲染器：按 NIS 真实渲染链路模拟（WinningEmrDocument → StyleIndex 样式 → DCSoft 布局）
// - 样式：元素 StyleIndex 查 ContentStyles（对应 StyleUtils.BuildInnerStyleOfElement）
// - 表格：Columns 列宽（空则等宽）、ColSpan/RowSpan 合并、WinHeaderRowsCount 表头跨页重复
// - 段落：段落格式取自段落标记 ParagraphFlag 样式；字符样式来自各元素
// - 换行：ParagraphFlag IsLineBreak=True 软换行、False 段落结束（对应 ParagraphFlagElementConverter）
// - 单位：XML 尺寸 0.1mm（PaperWidth=827 = A4 210mm）；字体 FontSize 单位 pt；测量按 96dpi 再乘 _scale

public sealed class NisPreviewRenderer
{
    private const float MmToPx = 96f / 25.4f;
    private readonly int _scale;
    private NmrDocument _doc = new();
    private float _mm2px;          // 0.1mm → px(× scale)，用于列宽/行高/字号等
    private float _inch2px;        // 1/100 inch → px(× scale)，用于 PageSettings 页面尺寸/边距

    public NisPreviewRenderer(int scale = 3) { _scale = scale; }

    public int RenderToPng(string xmlFile, string outputBase)
    {
        _doc = NisContentParser.ParseTemplateFile(xmlFile);
        _mm2px = 0.1f * MmToPx * _scale;
        _inch2px = 0.96f * _scale;      // PageSettings 单位 1/100 inch（827 = 8.27in = A4 宽）
        ResolveStyles(_doc);

        float pageW = _doc.Page.PaperWidth * _inch2px;
        float pageH = _doc.Page.PaperHeight * _inch2px;
        float marginL = _doc.Page.LeftMargin * _inch2px;
        float topMargin = _doc.Page.TopMargin * _inch2px;
        float bottomMargin = _doc.Page.BottomMargin * _inch2px;
        float availW = pageW - marginL - _doc.Page.RightMargin * _inch2px;

        var header = MeasureArea(_doc.Header, availW);
        var footer = MeasureArea(_doc.Footer, availW);
        float headerY = Math.Max(topMargin, _doc.Page.HeaderDistance * _inch2px);
        float bodyTop = headerY + (header?.Height ?? 0);
        float bodyBottom = pageH - bottomMargin - (footer != null ? footer.Height + Math.Max(0, _doc.Page.FooterDistance * _inch2px - bottomMargin) : 0);
        if (bodyBottom <= bodyTop) bodyBottom = bodyTop + 200f * _scale;

        var blocks = BuildBlocks(_doc.Body, availW);
        var pages = new List<Bitmap>();
        var bmp = NewPage(pageW, pageH);
        DrawPageDecor(bmp, header, footer, 1, pageW, pageH, topMargin, bottomMargin, headerY);
        float cursorY = bodyTop;
        int pageIndex = 1;

        foreach (var b in blocks)
        {
            if (b.Table != null)
            {
                cursorY = RenderTable(ref bmp, b.Table, availW, ref cursorY, ref pageIndex, bodyTop, bodyBottom,
                    header, footer, pageW, pageH, topMargin, bottomMargin, headerY, pages);
            }
            else
            {
                if (cursorY + b.Height > bodyBottom + 0.01f && cursorY > bodyTop)
                {
                    pages.Add(bmp);
                    bmp = NewPage(pageW, pageH);
                    pageIndex++;
                    DrawPageDecor(bmp, header, footer, pageIndex, pageW, pageH, topMargin, bottomMargin, headerY);
                    cursorY = bodyTop;
                }
                DrawRows(bmp, b.Rows, marginL, cursorY, availW, b.Align, b.LsStyle, b.LineSpacing, pageIndex);
                cursorY += b.Height;
            }
        }
        pages.Add(bmp);

        // v27: 无论单页多页，统一输出为单张 PNG（多页纵向拼接，页间加浅灰分隔线）
        if (pages.Count == 1)
        {
            pages[0].Save(outputBase, ImageFormat.Png);
        }
        else
        {
            using var merged = MergePagesVertically(pages);
            merged.Save(outputBase, ImageFormat.Png);
        }
        foreach (var p in pages) p.Dispose();
        return pages.Count;
    }

    // v27: 多页纵向拼接为单张长图，每份文书只输出一个预览图片
    private static Bitmap MergePagesVertically(List<Bitmap> pages)
    {
        const int sepHeight = 4;
        int maxW = pages.Max(p => p.Width);
        int totalH = pages.Sum(p => p.Height) + sepHeight * (pages.Count - 1);

        var merged = new Bitmap(maxW, totalH, PixelFormat.Format32bppArgb);
        using var g = Graphics.FromImage(merged);
        g.Clear(Color.White);
        using var sepPen = new Pen(Color.FromArgb(200, 200, 200), sepHeight);

        int y = 0;
        for (int i = 0; i < pages.Count; i++)
        {
            g.DrawImage(pages[i], 0, y);
            y += pages[i].Height;
            if (i < pages.Count - 1)
            {
                g.DrawLine(sepPen, 0, y + sepHeight / 2f, maxW, y + sepHeight / 2f);
                y += sepHeight;
            }
        }
        return merged;
    }

    // ---------------- 样式 ----------------

    private void ResolveStyles(NmrDocument doc)
    {
        foreach (var el in AllElements(doc))
        {
            el.Style = el.Style.StyleIndex >= 0 && doc.Styles.TryGetValue(el.Style.StyleIndex, out var s)
                ? CloneStyle(s) : CloneStyle(doc.DefaultStyle);
        }
        // v28: 单元格样式（边框/Padding 依赖完整 Style 解析）
        foreach (var t in doc.Body.Where(b => b.Table != null).Select(b => b.Table!))
            foreach (var r in t.Rows)
                foreach (var c in r.Cells)
                    c.Style = c.Style.StyleIndex >= 0 && doc.Styles.TryGetValue(c.Style.StyleIndex, out var s)
                        ? CloneStyle(s) : CloneStyle(doc.DefaultStyle);
    }

    private static IEnumerable<NmrElement> AllElements(NmrDocument doc)
    {
        foreach (var e in doc.Header.Concat(doc.Body).Concat(doc.Footer))
            foreach (var el in Flatten(e)) yield return el;
        foreach (var t in doc.Body.Where(b => b.Table != null).Select(b => b.Table!))
            foreach (var r in t.Rows)
                foreach (var c in r.Cells)
                    foreach (var e in c.Elements)
                        foreach (var el in Flatten(e)) yield return el;
    }

    private static IEnumerable<NmrElement> Flatten(NmrElement e)
    {
        yield return e;
        foreach (var c in e.Elements)
            foreach (var f in Flatten(c)) yield return f;
    }

    private static NmrStyle CloneStyle(NmrStyle s) => new()
    {
        StyleIndex = s.StyleIndex, FontName = s.FontName, FontSize = s.FontSize,
        Bold = s.Bold, Italic = s.Italic, Underline = s.Underline, Strikeout = s.Strikeout,
        Align = s.Align, LineSpacingStyle = s.LineSpacingStyle, LineSpacing = s.LineSpacing,
        VerticalAlign = s.VerticalAlign, FirstLineIndent = s.FirstLineIndent, LeftIndent = s.LeftIndent,
        BorderLeft = s.BorderLeft, BorderTop = s.BorderTop, BorderRight = s.BorderRight, BorderBottom = s.BorderBottom,
        BorderWidth = s.BorderWidth, PaddingLeft = s.PaddingLeft, PaddingTop = s.PaddingTop,
        PaddingRight = s.PaddingRight, PaddingBottom = s.PaddingBottom, ColorHtml = s.ColorHtml,
    };

    // ---------------- 文本行模型 ----------------

    private sealed class LineRun
    {
        public string Text = "";
        public NmrStyle Style = new();
        public float WidthPx;
        public bool IsControl;
        public AlignStyle? ParaAlign;
        public LineSpacingStyle ParaLsStyle;
        public float ParaLs;
    }

    private sealed class AreaBlock
    {
        public List<List<LineRun>> Rows = new();
        public float Height;
        public AlignStyle Align = AlignStyle.Left;
        public LineSpacingStyle LsStyle = LineSpacingStyle.SpaceSingle;
        public float LineSpacing;
        public NmrTable? Table;
    }

    // 收集元素为文本行：ParagraphFlag 结束当前行；段落格式取段落标记样式
    // 流式收集：同一父级元素同行排列，仅 ParagraphFlag 分段（对齐 NIS 反编译 BuildDuchangElementCycle）
    private static (List<List<LineRun>> Rows, AlignStyle Align, LineSpacingStyle LsStyle, float Ls) CollectStream(List<NmrElement> els)
    {
        var rows = new List<List<LineRun>>();
        var cur = new List<LineRun>();
        var paraStyle = (NmrStyle?)null;
        var stack = new Stack<NmrElement>();
        for (int i = els.Count - 1; i >= 0; i--) stack.Push(els[i]);
        while (stack.Count > 0)
        {
            var el = stack.Pop();
            for (int i = el.Elements.Count - 1; i >= 0; i--) stack.Push(el.Elements[i]);
            if (el.ElementType == "ParagraphFlag")
            {
                paraStyle = el.Style;
                if (cur.Count > 0)
                {
                    ApplyPara(cur, paraStyle);
                    rows.Add(cur);
                    cur = new List<LineRun>();
                }
                continue;
            }
            switch (el.ElementType)
            {
                case "Check":
                    cur.Add(new LineRun { Text = "□", Style = el.Style, IsControl = true });
                    break;
                case "String":
                case "Text":
                case "Dropdown":
                case "CheckGroup":
                    if (!string.IsNullOrEmpty(el.Text))
                        cur.Add(new LineRun { Text = el.Text, Style = el.Style });
                    break;
                case "PageNumber":
                    if (!string.IsNullOrEmpty(el.FormatString))
                        cur.Add(new LineRun { Text = el.FormatString, Style = el.Style });
                    break;
                default:
                    if (!string.IsNullOrEmpty(el.Text))
                        cur.Add(new LineRun { Text = el.Text, Style = el.Style });
                    break;
            }
        }
        if (cur.Count > 0) ApplyPara(cur, paraStyle);
        if (cur.Count > 0 || rows.Count == 0) rows.Add(cur);
        var head = rows[0];
        return (rows,
            head.Count > 0 && head[0].ParaAlign.HasValue ? head[0].ParaAlign.Value : (paraStyle ?? els[0].Style).Align,
            head.Count > 0 ? head[0].ParaLsStyle : LineSpacingStyle.SpaceSingle,
            head.Count > 0 ? head[0].ParaLs : 0);
    }

    private static void ApplyPara(List<LineRun> line, NmrStyle? paraStyle)
    {
        if (line.Count == 0) return;
        var s = paraStyle ?? line[0].Style;
        line[0].ParaAlign = s.Align;
        line[0].ParaLsStyle = s.LineSpacingStyle;
        line[0].ParaLs = s.LineSpacing;
    }

    private AreaBlock? MeasureArea(List<NmrElement> elements, float width)
    {
        if (elements.Count == 0) return null;
        var (rows, align, lss, ls) = CollectStream(elements);
        var block = new AreaBlock { Rows = rows, Align = align, LsStyle = lss, LineSpacing = ls };
        block.Height = LayoutRows(block.Rows, width, block.LsStyle, block.LineSpacing);
        return block;
    }

    private List<AreaBlock> BuildBlocks(List<NmrElement> elements, float width)
    {
        var blocks = new List<AreaBlock>();
        var pending = new List<NmrElement>();
        void Flush()
        {
            if (pending.Count == 0) return;
            var (rows, align, lss, ls) = CollectStream(pending);
            if (rows.Count > 0 && rows[0].Count == 0 && rows.Count == 1) { pending.Clear(); return; }
            var b = new AreaBlock { Rows = rows, Align = align, LsStyle = lss, LineSpacing = ls };
            b.Height = LayoutRows(rows, width, lss, ls);
            blocks.Add(b);
            pending.Clear();
        }
        foreach (var el in elements)
        {
            if (el.Table != null) { Flush(); blocks.Add(new AreaBlock { Table = el.Table }); continue; }
            pending.Add(el);
        }
        Flush();
        return blocks;
    }

    // 按宽度断行（逐字符），返回总高度（页面单位）
    private float LayoutRows(List<List<LineRun>> rows, float width, LineSpacingStyle defLsStyle, float defLs)
    {
        float total = 0;
        foreach (var runs in rows)
        {
            if (runs.Count == 0)
            {
                total += EmptyLineHeight;
                continue;
            }
            var lss = runs[0].ParaAlign.HasValue ? runs[0].ParaLsStyle : defLsStyle;
            var ls = runs[0].ParaAlign.HasValue ? runs[0].ParaLs : defLs;
            var cur = new List<LineRun>();
            float curW = 0;
            foreach (var run in runs)
            {
                foreach (char c in run.Text)
                {
                    float w = MeasureChar(c, run.Style);
                    if (curW + w > width - 0.5f && cur.Count > 0)
                    {
                        total += LineHeight(cur, lss, ls);
                        cur = new List<LineRun>();
                        curW = 0;
                    }
                    cur.Add(new LineRun { Text = c.ToString(), Style = run.Style, WidthPx = w, IsControl = run.IsControl });
                    curW += w;
                }
            }
            if (cur.Count > 0) total += LineHeight(cur, lss, ls);
        }
        return total;
    }

    private float EmptyLineHeight => 16f * _scale;

    private float LineHeight(List<LineRun> line, LineSpacingStyle lsStyle, float lineSpacing)
    {
        float h = 0;
        foreach (var r in line)
        {
            using var f = MakeFont(r.Style);
            h = Math.Max(h, f.GetHeight() * LineSpacingFactor(lsStyle, lineSpacing, r.Style));
        }
        return h > 0 ? h * _scale : EmptyLineHeight;
    }

    private static float LineSpacingFactor(LineSpacingStyle lsStyle, float lineSpacing, NmrStyle style) => lsStyle switch
    {
        LineSpacingStyle.Space1pt5 => 1.5f,
        LineSpacingStyle.SpaceDouble => 2f,
        LineSpacingStyle.SpaceMultiple => lineSpacing > 0 ? lineSpacing : 1f,
        LineSpacingStyle.SpaceExactly or LineSpacingStyle.SpaceSpecify => lineSpacing > 0 ? lineSpacing / style.FontSize : 1f,
        _ => 1f,
    };

    private float MeasureChar(char c, NmrStyle style)
    {
        using var f = MakeFont(style);
        using var g = Graphics.FromHwnd(IntPtr.Zero);
        return g.MeasureString(c.ToString(), f, PointF.Empty, StringFormat.GenericTypographic).Width * _scale;
    }

    private void DrawRows(Bitmap bmp, List<List<LineRun>> rows, float x, float y, float contentW,
        AlignStyle align, LineSpacingStyle lsStyle, float lineSpacing, int pageIndex)
    {
        using var g = Graphics.FromImage(bmp);
        g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
        DrawRows(g, rows, x, y, contentW, align, lsStyle, lineSpacing, pageIndex);
    }

    private void DrawRows(Graphics g, List<List<LineRun>> rows, float x, float y, float contentW,
        AlignStyle defAlign, LineSpacingStyle defLsStyle, float defLs, int pageIndex)
    {
        foreach (var line in rows)
        {
            if (line.Count == 0) { y += EmptyLineHeight; continue; }
            var align = line[0].ParaAlign ?? defAlign;
            var lss = line[0].ParaAlign.HasValue ? line[0].ParaLsStyle : defLsStyle;
            var ls = line[0].ParaAlign.HasValue ? line[0].ParaLs : defLs;
            float lh = LineHeight(line, lss, ls);
            float totalW = 0;
            foreach (var r in line) totalW += r.WidthPx;
            float startX = x;
            if (align == AlignStyle.Center) startX = x + Math.Max(0, (contentW - totalW) / 2f);
            else if (align == AlignStyle.Right) startX = x + Math.Max(0, contentW - totalW);
            foreach (var r in line)
            {
                using var f = MakeFont(r.Style);
                var color = ColorFromHtml(r.Style.ColorHtml);
                using var brush = new SolidBrush(r.IsControl ? Color.FromArgb(170, color) : color);
                string t = r.Text.Replace("[%PageIndex%]", pageIndex.ToString());
                g.DrawString(t, f, brush, startX, y, StringFormat.GenericTypographic);
                startX += r.WidthPx;
            }
            y += lh;
        }
    }

    // ---------------- 表格 ----------------

    private float RenderTable(ref Bitmap bmp, NmrTable table, float availW, ref float cursorY, ref int pageIndex,
        float bodyTop, float bodyBottom, AreaBlock? header, AreaBlock? footer,
        float pageW, float pageH, float topMargin, float bottomMargin, float headerY, List<Bitmap> pages)
    {
        int cols = Math.Max(table.ColumnCount, table.ColumnWidths.Count);
        if (cols == 0) cols = 1;

        float[] colW = new float[cols];
        float totalSpec = table.ColumnWidths.Count > 0 ? table.ColumnWidths.Sum() : 0;
        if (totalSpec > 0)
        {
            float scale = availW / (totalSpec * _mm2px);
            for (int i = 0; i < cols; i++) colW[i] = table.ColumnWidths[i] * _mm2px * scale;
        }
        else
        {
            for (int i = 0; i < cols; i++) colW[i] = availW / cols;
        }

        int rowCount = table.Rows.Count;
        var grid = new int[rowCount][];   // 0=空 1=cell起始 2=合并占用
        for (int i = 0; i < rowCount; i++) grid[i] = new int[cols];
        float[] rowH = new float[rowCount];
        var mergeCells = new List<(int Row, int Span, float H)>();
        for (int r = 0; r < rowCount; r++)
        {
            int c = 0;
            foreach (var cell in table.Rows[r].Cells)
            {
                if (c >= cols) break;
                // 该列被上方 RowSpan 合并占用 → 当前 cell 是占位空 cell（v28：跳过而非错位前移）
                if (grid[r][c] == 2) { c++; continue; }
                int cs = Math.Min(Math.Max(cell.ColSpan, 1), cols - c);
                int rs = Math.Max(cell.RowSpan, 1);
                float w = 0;
                for (int k = 0; k < cs; k++) w += colW[c + k];
                float contentH = MeasureCellContent(cell, w);
                if (rs == 1)
                {
                    rowH[r] = Math.Max(rowH[r], contentH);
                }
                else
                {
                    mergeCells.Add((r, rs, contentH));
                }
                for (int rr = r; rr < Math.Min(r + rs, rowCount); rr++)
                    for (int cc = c; cc < Math.Min(c + cs, cols); cc++)
                        grid[rr][cc] = (rr == r && cc == c) ? 1 : 2;
                c += cs;
            }
            if (table.Rows[r].Height > 0)
                rowH[r] = Math.Max(rowH[r], table.Rows[r].Height * _mm2px);
        }
        // 合并单元格高度：覆盖行不足时差额补到最后一行（与 DCSoft 一致）
        for (int pass = 0; pass < 2; pass++)
        {
            foreach (var (r, rs, h) in mergeCells)
            {
                if (r + rs > rowCount) continue;
                float sum = 0;
                for (int k = r; k < r + rs; k++) sum += rowH[k];
                float deficit = h - sum;
                if (deficit > 0) rowH[r + rs - 1] += deficit;
            }
        }

        int headerRows = Math.Max(0, Math.Min(table.WinHeaderRowsCount, rowCount));
        int rowCursor = 0;
        bool firstPage = true;
        float originX = _doc.Page.LeftMargin * _inch2px;

        while (rowCursor < rowCount)
        {
            bool repeatHead = !firstPage && headerRows > 0;
            int start = rowCursor;                     // 内容行始终从剩余行起点累加（表头单独占位）
            float headH = repeatHead ? rowH.Take(headerRows).Sum() : 0;
            float contentH = 0;
            int end = start;
            for (int k = start; k < rowCount; k++)
            {
                if (contentH + rowH[k] > bodyBottom - cursorY - headH + 0.01f && contentH > 0) break;
                contentH += rowH[k];
                end = k + 1;
            }
            if (end <= start) { end = start + 1; contentH = rowH[start]; }
            float need = headH + contentH;

            if (need > 0 && cursorY + need > bodyBottom + 0.01f && cursorY > bodyTop)
            {
                pages.Add(bmp);
                bmp = NewPage(pageW, pageH);
                pageIndex++;
                DrawPageDecor(bmp, header, footer, pageIndex, pageW, pageH, topMargin, bottomMargin, headerY);
                cursorY = bodyTop;
                firstPage = false;
                continue;
            }

            // v28: 分页渲染——表头与内容行分开绘制，y 坐标基于本页内相对位置
            if (repeatHead)
            {
                DrawTableRows(bmp, table, grid, colW, rowH, 0, headerRows, originX, cursorY, pageIndex);
                DrawTableRows(bmp, table, grid, colW, rowH, rowCursor, end, originX, cursorY + headH, pageIndex);
            }
            else
            {
                DrawTableRows(bmp, table, grid, colW, rowH, rowCursor, end, originX, cursorY, pageIndex);
            }
            cursorY += need;
            rowCursor += end - start;
            firstPage = false;
        }
        return cursorY;
    }

    private void DrawTableRows(Bitmap bmp, NmrTable table, int[][] grid, float[] colW, float[] rowH,
        int startRow, int endRow, float originX, float baseY, int pageIndex)
    {
        using var g = Graphics.FromImage(bmp);
        g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
        float bw = Math.Max(1f, 0.1f * MmToPx * _scale);
        using var pen = new Pen(Color.Black, bw);

        for (int r = startRow; r < endRow; r++)
        {
            int c = 0;
            while (c < colW.Length)
            {
                if (grid[r][c] != 1) { c++; continue; }
                int cs = 1;
                while (c + cs < colW.Length && grid[r][c + cs] == 2) cs++;
                int rs = 1;
                while (r + rs < grid.Length && grid[r + rs][c] == 2) rs++;
                int rowCellIdx = FindRowCellIndex(table.Rows[r], c);
                if (rowCellIdx >= 0)
                {
                    var cell = table.Rows[r].Cells[rowCellIdx];
                    float w = 0; for (int k = 0; k < cs; k++) w += colW[c + k];
                    float h = 0; for (int k = 0; k < rs && r + k < rowH.Length; k++) h += rowH[r + k];
                    float x = originX + colW.Take(c).Sum();
                    // v28: y 基于本段起始行相对累加（分页时表头/内容各自独立段）
                    float y = baseY + rowH.Skip(startRow).Take(r - startRow).Sum();
                    DrawCell(g, cell, w, h, x, y, pen, pageIndex);
                }
                c += cs;
            }
        }
    }

    private static int FindRowCellIndex(NmrTableRow row, int colIndex)
    {
        int pos = 0;
        for (int i = 0; i < row.Cells.Count; i++)
        {
            int eff = Math.Max(row.Cells[i].ColSpan, 1);
            if (colIndex >= pos && colIndex < pos + eff) return i;
            pos += eff;
        }
        return -1;
    }

    private void DrawCell(Graphics g, NmrTableCell cell, float w, float h, float x, float y, Pen pen, int pageIndex)
    {
        var style = cell.Style;
        if (style.BorderLeft) g.DrawLine(pen, x, y, x, y + h);
        if (style.BorderTop) g.DrawLine(pen, x, y, x + w, y);
        if (style.BorderRight) g.DrawLine(pen, x + w, y, x + w, y + h);
        if (style.BorderBottom) g.DrawLine(pen, x, y + h, x + w, y + h);

        float padL = style.PaddingLeft * _mm2px, padT = style.PaddingTop * _mm2px;
        float padR = style.PaddingRight * _mm2px, padB = style.PaddingBottom * _mm2px;
        float cw = w - padL - padR;
        if (cw <= 1) return;

        var (rows, align, lss, ls) = CollectStream(cell.Elements);
        var block = new AreaBlock { Rows = rows, Align = align, LsStyle = lss, LineSpacing = ls };
        float contentH = LayoutRows(block.Rows, cw, block.LsStyle, block.LineSpacing);
        float cy = y + padT;
        float availH = h - padT - padB;
        if (style.VerticalAlign == VerticalAlign.Middle) cy = y + Math.Max(0, (availH - contentH) / 2f);
        else if (style.VerticalAlign == VerticalAlign.Bottom) cy = y + Math.Max(0, availH - contentH);
        DrawRows(g, block.Rows, x + padL, cy, cw, block.Align, block.LsStyle, block.LineSpacing, pageIndex);
    }

    private float MeasureCellContent(NmrTableCell cell, float width)
    {
        var (rows, align, lss, ls) = CollectStream(cell.Elements);
        var block = new AreaBlock { Rows = rows, Align = align, LsStyle = lss, LineSpacing = ls };
        float cw = width - (cell.Style.PaddingLeft + cell.Style.PaddingRight) * _mm2px;
        float contentH = LayoutRows(block.Rows, cw, block.LsStyle, block.LineSpacing);
        return contentH + (cell.Style.PaddingTop + cell.Style.PaddingBottom) * _mm2px;
    }

    // ---------------- 页面 ----------------

    private Bitmap NewPage(float w, float h)
    {
        try
        {
            var bmp = new Bitmap(Math.Max(1, (int)Math.Ceiling(w)), Math.Max(1, (int)Math.Ceiling(h)), PixelFormat.Format32bppArgb);
            using var g = Graphics.FromImage(bmp);
            g.Clear(Color.White);
            return bmp;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"NewPage 失败 w={w} h={h} scale={_scale} mm2px={_mm2px}: {ex.Message}");
            throw;
        }
    }

    private void DrawPageDecor(Bitmap bmp, AreaBlock? header, AreaBlock? footer, int pageIndex,
        float pageW, float pageH, float topMargin, float bottomMargin, float headerY)
    {
        using var g = Graphics.FromImage(bmp);
        g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
        float marginL = _doc.Page.LeftMargin * _inch2px;
        float availW = pageW - marginL - _doc.Page.RightMargin * _inch2px;
        if (header != null)
            DrawRows(g, header.Rows, marginL, headerY, availW, header.Align, header.LsStyle, header.LineSpacing, pageIndex);
        if (footer != null)
        {
            float y = pageH - bottomMargin - footer.Height;
            DrawRows(g, footer.Rows, marginL, y, availW, footer.Align, footer.LsStyle, footer.LineSpacing, pageIndex);
        }
    }

    // ---------------- 工具 ----------------

    private static Font MakeFont(NmrStyle style)
    {
        FontStyle fs = FontStyle.Regular;
        if (style.Bold) fs |= FontStyle.Bold;
        if (style.Italic) fs |= FontStyle.Italic;
        if (style.Underline) fs |= FontStyle.Underline;
        if (style.Strikeout) fs |= FontStyle.Strikeout;
        try { return new Font(style.FontName, Math.Max(1f, style.FontSize), fs, GraphicsUnit.Point); }
        catch { return new Font("宋体", Math.Max(1f, style.FontSize), fs, GraphicsUnit.Point); }
    }

    private static Color ColorFromHtml(string html)
    {
        if (string.IsNullOrEmpty(html) || html == "Transparent") return Color.Black;
        try { return ColorTranslator.FromHtml(html); }
        catch { return Color.Black; }
    }
}
