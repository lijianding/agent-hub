using System.Drawing;

namespace NmrTemplateImport.NisPreview;

// 渲染模型：按 NIS (Winning.Emr.Core.EditorCore.DocumentTree) 契约精简
// 依据：WinningEmrDocument / Element / Style / PageSettings 反编译源码

public enum AlignStyle
{
    Left = 0,
    Center = 1,
    Right = 2,
    Justify = 3,
}

public enum LineSpacingStyle
{
    SpaceSingle = 0,
    Space1pt5 = 1,
    SpaceDouble = 2,
    SpaceExactly = 3,
    SpaceSpecify = 4,
    SpaceMultiple = 5,
}

public enum VerticalAlign
{
    Top = 0,
    Middle = 1,
    Bottom = 2,
}

public sealed class NmrStyle
{
    public int StyleIndex = -1;
    public string FontName = "宋体";
    public float FontSize = 12f;          // pt
    public bool Bold, Italic, Underline, Strikeout;
    public AlignStyle Align = AlignStyle.Left;
    public LineSpacingStyle LineSpacingStyle = LineSpacingStyle.SpaceSingle;
    public float LineSpacing;             // Exactly/Specify: 固定值(pt); Multiple: 倍数
    public VerticalAlign VerticalAlign = VerticalAlign.Top;
    public float FirstLineIndent, LeftIndent;
    public bool BorderLeft, BorderTop, BorderRight, BorderBottom;
    public float BorderWidth = 1f;        // pt
    public float PaddingLeft, PaddingTop, PaddingRight, PaddingBottom; // 0.1mm
    public string ColorHtml = "Black";
}

public sealed class NmrTableCell
{
    public NmrStyle Style = new();
    public int RowSpan = 1, ColSpan = 1;
    public List<NmrElement> Elements = new();
}

public sealed class NmrTableRow
{
    public float Height;                   // 0.1mm，0=自动
    public List<NmrTableCell> Cells = new();
}

public sealed class NmrTable
{
    public NmrStyle Style = new();
    public int ColumnCount;
    public List<float> ColumnWidths = new();   // 0.1mm，空=等宽
    public List<NmrTableRow> Rows = new();
    public int WinHeaderRowsCount;
    public string Id = "";
}

public sealed class NmrElement
{
    public string ElementType = "";        // WinElementType 名称
    public NmrStyle Style = new();
    public List<NmrElement> Elements = new();
    public string Text = "";               // StringElement
    public bool IsLineBreak;               // ParagraphFlag
    public string Name = "", BackgroundText = "", Key = "", FormatString = ""; // 控件
    public NmrTable? Table;
}

public sealed class NmrPageSettings
{
    public bool Landscape;
    public float PaperWidth = 827, PaperHeight = 1169; // 0.1mm (A4 纵向)
    public float LeftMargin = 39, TopMargin = 78, RightMargin = 39, BottomMargin = 59;
    public float HeaderDistance = 50, FooterDistance = 50;
    public bool EnableHeaderFooter = true;
}

public sealed class NmrDocument
{
    public List<NmrElement> Header = new();
    public List<NmrElement> Body = new();
    public List<NmrElement> Footer = new();
    public NmrStyle DefaultStyle = new();
    public Dictionary<int, NmrStyle> Styles = new();
    public NmrPageSettings Page = new();
}
