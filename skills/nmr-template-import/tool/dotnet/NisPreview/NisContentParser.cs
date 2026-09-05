using System.Globalization;
using System.Xml;

namespace NmrTemplateImport.NisPreview;

// XML 解析：与 NIS 相同契约
// - NmrDocTemplet 头 + "/**************************************************/" 分隔线 + <WinningEmrDocument>
// - 元素按 WinElementType 属性区分；StyleIndex 映射 ContentStyles（对应 StyleUtils.BuildInnerStyleOfElement）

public static class NisContentParser
{
    public static NmrDocument ParseTemplateFile(string xmlFile)
    {
        string content = File.ReadAllText(xmlFile);
        int sep = content.IndexOf("/**************************************************/", StringComparison.Ordinal);
        string emrXml = sep >= 0 ? content.Substring(sep + "/**************************************************/".Length) : content;
        return Parse(emrXml);
    }

    public static NmrDocument Parse(string emrXml)
    {
        var doc = new NmrDocument();
        var xml = new XmlDocument();
        xml.LoadXml(emrXml);
        var root = xml.DocumentElement ?? throw new Exception("WinningEmrDocument 根节点缺失");

        var styles = new Dictionary<int, NmrStyle>();
        foreach (XmlNode node in root.ChildNodes)
        {
            switch (node.Name)
            {
                case "Header": doc.Header = ParseElements(node); break;
                case "Body": doc.Body = ParseElements(node); break;
                case "Footer": doc.Footer = ParseElements(node); break;
                case "ContentStyles": ParseContentStyles(node, doc, styles); break;
                case "PageSettings": ParsePageSettings(node, doc.Page); break;
            }
        }
        return doc;
    }

    private static void ParseContentStyles(XmlNode node, NmrDocument doc, Dictionary<int, NmrStyle> styles)
    {
        foreach (XmlNode child in node.ChildNodes)
        {
            if (child.Name == "DefaultStyle")
            {
                doc.DefaultStyle = ParseStyle(child);
            }
            else if (child.Name == "Styles")
            {
                foreach (XmlNode s in child.ChildNodes)
                {
                    if (s.Name != "Style") continue;
                    var style = ParseStyle(s);
                    styles[style.StyleIndex] = style;
                }
            }
        }
        doc.Styles = styles;
    }

    private static NmrStyle ParseStyle(XmlNode node)
    {
        var s = new NmrStyle();
        s.StyleIndex = GetInt(node, "StyleIndex", -1);
        s.FontName = GetAttr(node, "FontName", "宋体");
        s.FontSize = GetFloat(node, "FontSize", 12f);
        s.Bold = GetBool(node, "Bold");
        s.Italic = GetBool(node, "Italic");
        s.Underline = GetBool(node, "Underline");
        s.Strikeout = GetBool(node, "Strikeout");
        s.Align = ParseAlign(GetAttr(node, "Align", "Left"));
        s.LineSpacingStyle = ParseLineSpacing(GetAttr(node, "LineSpacingStyle", "SpaceSingle"));
        s.LineSpacing = GetFloat(node, "LineSpacing", 0f);
        s.VerticalAlign = ParseVerticalAlign(GetAttr(node, "VerticalAlign", "Top"));
        s.FirstLineIndent = GetFloat(node, "FirstLineIndent", 0f);
        s.LeftIndent = GetFloat(node, "LeftIndent", 0f);
        s.BorderLeft = GetBool(node, "BorderLeft");
        s.BorderTop = GetBool(node, "BorderTop");
        s.BorderRight = GetBool(node, "BorderRight");
        s.BorderBottom = GetBool(node, "BorderBottom");
        s.BorderWidth = GetFloat(node, "BorderWidth", 1f);
        s.PaddingLeft = GetFloat(node, "PaddingLeft", 0f);
        s.PaddingTop = GetFloat(node, "PaddingTop", 0f);
        s.PaddingRight = GetFloat(node, "PaddingRight", 0f);
        s.PaddingBottom = GetFloat(node, "PaddingBottom", 0f);
        s.ColorHtml = GetAttr(node, "ColorHtml", "Black");
        return s;
    }

    private static void ParsePageSettings(XmlNode node, NmrPageSettings page)
    {
        page.Landscape = GetBool(node, "Landscape");
        page.PaperWidth = GetFloat(node, "PaperWidth", page.PaperWidth);
        page.PaperHeight = GetFloat(node, "PaperHeight", page.PaperHeight);
        page.LeftMargin = GetFloat(node, "LeftMargin", page.LeftMargin);
        page.TopMargin = GetFloat(node, "TopMargin", page.TopMargin);
        page.RightMargin = GetFloat(node, "RightMargin", page.RightMargin);
        page.BottomMargin = GetFloat(node, "BottomMargin", page.BottomMargin);
        page.HeaderDistance = GetFloat(node, "HeaderDistance", page.HeaderDistance);
        page.FooterDistance = GetFloat(node, "FooterDistance", page.FooterDistance);
        page.EnableHeaderFooter = GetBool(node, "EnableHeaderFooter", true);
        if (page.Landscape)
        {
            (page.PaperWidth, page.PaperHeight) = (page.PaperHeight, page.PaperWidth);
        }
    }

    private static List<NmrElement> ParseElements(XmlNode container)
    {
        var list = new List<NmrElement>();
        XmlNode? elementsNode = null;
        foreach (XmlNode c in container.ChildNodes)
        {
            if (c.Name == "Elements") { elementsNode = c; break; }
        }
        if (elementsNode == null) return list;
        foreach (XmlNode node in elementsNode.ChildNodes)
        {
            var el = ParseElement(node);
            if (el != null) list.Add(el);
        }
        return list;
    }

    private static NmrElement? ParseElement(XmlNode node)
    {
        switch (node.Name)
        {
            case "TableElement":
                return new NmrElement { ElementType = "Table", Table = ParseTable(node) };
            case "StringElement":
                return new NmrElement { ElementType = "String", Style = ParseStyleRef(node), Text = GetAttr(node, "Text", "") };
            case "ParagraphFlagElement":
                return new NmrElement { ElementType = "ParagraphFlag", Style = ParseStyleRef(node), IsLineBreak = GetBool(node, "IsLineBreak", false) };
            case "PageNumberElement":
                return new NmrElement { ElementType = "PageNumber", Style = ParseStyleRef(node), FormatString = GetAttr(node, "FormatString", "第[%PageIndex%]页") };
            case "TextElement":
            case "DropdownElement":
            case "CheckElement":
            case "CheckGroupElement":
            case "SignatureElement":
            case "ImageElement":
            case "BarcodeElement":
            case "HorizontalLineElement":
            case "SectionElement":
                var el = new NmrElement
                {
                    ElementType = node.Name.Replace("Element", ""),
                    Style = ParseStyleRef(node),
                    Name = GetAttr(node, "Name", ""),
                    BackgroundText = GetAttr(node, "BackgroundText", ""),
                    Key = GetAttr(node, "Key", ""),
                    Text = GetAttr(node, "Text", ""),
                };
                var inner = ParseElements(node);
                if (inner.Count > 0) el.Elements = inner;
                return el;
            default:
                return null; // 未知元素跳过（与 NIS 反序列化一致：无对应序列化器则忽略）
        }
    }

    private static NmrTable ParseTable(XmlNode node)
    {
        var table = new NmrTable
        {
            Style = ParseStyleRef(node),
            ColumnCount = GetInt(node, "ColumnCount", 0),
            WinHeaderRowsCount = GetInt(node, "WinHeaderRowsCount", 0),
            Id = GetAttr(node, "Id", ""),
        };
        foreach (XmlNode child in node.ChildNodes)
        {
            if (child.Name == "Rows")
            {
                foreach (XmlNode r in child.ChildNodes)
                {
                    if (r.Name != "ElementTableRow") continue;
                    var row = new NmrTableRow { Height = GetFloat(r, "Height", 0f) };
                    foreach (XmlNode cellNode in r.ChildNodes)
                    {
                        if (cellNode.Name != "Cells") continue;
                        foreach (XmlNode c in cellNode.ChildNodes)
                        {
                            if (c.Name != "ElementTableCell") continue;
                            var cell = new NmrTableCell
                            {
                                Style = ParseStyleRef(c),
                                RowSpan = GetInt(c, "RowSpan", 1),
                                ColSpan = GetInt(c, "ColSpan", 1),
                            };
                            cell.Elements = ParseElements(c);
                            row.Cells.Add(cell);
                        }
                    }
                    table.Rows.Add(row);
                }
            }
            else if (child.Name == "Columns")
            {
                foreach (XmlNode col in child.ChildNodes)
                {
                    if (col.Name == "ElementTableColumn")
                        table.ColumnWidths.Add(GetFloat(col, "Width", 0f));
                }
            }
        }
        return table;
    }

    private static NmrStyle ParseStyleRef(XmlNode node)
    {
        return new NmrStyle { StyleIndex = GetInt(node, "StyleIndex", -1) };
    }

    private static string GetAttr(XmlNode node, string name, string def = "")
    {
        return node.Attributes?[name]?.Value ?? def;
    }

    private static int GetInt(XmlNode node, string name, int def)
    {
        var a = node.Attributes?[name];
        return a != null && int.TryParse(a.Value, out var v) ? v : def;
    }

    private static float GetFloat(XmlNode node, string name, float def)
    {
        var a = node.Attributes?[name];
        return a != null && float.TryParse(a.Value, NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : def;
    }

    private static bool GetBool(XmlNode node, string name, bool def = false)
    {
        var a = node.Attributes?[name];
        if (a == null) return def;
        return bool.TryParse(a.Value, out var v) ? v : def;
    }

    private static AlignStyle ParseAlign(string s) => s switch
    {
        "Center" => AlignStyle.Center,
        "Right" => AlignStyle.Right,
        "Justify" => AlignStyle.Justify,
        _ => AlignStyle.Left,
    };

    private static LineSpacingStyle ParseLineSpacing(string s) => s switch
    {
        "Space1pt5" => LineSpacingStyle.Space1pt5,
        "SpaceDouble" => LineSpacingStyle.SpaceDouble,
        "SpaceExactly" => LineSpacingStyle.SpaceExactly,
        "SpaceSpecify" => LineSpacingStyle.SpaceSpecify,
        "SpaceMultiple" => LineSpacingStyle.SpaceMultiple,
        _ => LineSpacingStyle.SpaceSingle,
    };

    private static VerticalAlign ParseVerticalAlign(string s) => s switch
    {
        "Middle" => VerticalAlign.Middle,
        "Bottom" => VerticalAlign.Bottom,
        _ => VerticalAlign.Top,
    };
}
