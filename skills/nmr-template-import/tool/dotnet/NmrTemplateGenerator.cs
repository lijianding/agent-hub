using System;
using System.Collections.Generic;
using System.Data;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using ExcelDataReader;

namespace NmrTemplateImport;

/// <summary>
/// 护理文书文档式病历生成器 v26
/// v24 变更（严格对齐 /template 参考模板格式）：
/// - 页眉：医院名称+文档标题在 Header，TextElement 去掉 ElementVisibleCondition（对齐入院宣教单.xml）
/// - 表头行：文字居中 + 无边框（SI=9 无边界单元格 + Cell Alignment=1 居中）
/// - 表格宽度：列宽总和 1810 填满 A4 页面
/// - 日期控件：表格内 DateTime 去掉 ElementValueBinding、加 Code（对齐导尿管拔管评估表.xml）
/// - 签名控件：Signature 控件（对齐出院评估与指导(互联互通).xml）
/// - 复选框对齐：教育对象/效果评价列 VerticalAlign=Middle
/// v26 变更（健康教育计划系列第一列分类单元格上下左右居中）：
/// - 分类单元格（RowSpan 竖排/横排）Cell Alignment=0 -> 1（水平居中），
///   配合既有 SI=9 VerticalAlign=Middle（垂直居中），与骨科健康教育计划手工模板方案一致
/// </summary>
public static class NmrTemplateGenerator
{
    public static void GenerateTemplateFromExcel(string excelPath, string outputPath)
    {
        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);

        var doc = ParseExcel(excelPath);
        string templateId = Guid.NewGuid().ToString().ToUpper();
        string now = DateTime.Now.ToString("yyyyMMddHH:mm:ss");

        string templateXml = GenerateTemplateXml(doc, templateId, now);
        File.WriteAllText(outputPath, templateXml, new UTF8Encoding(false));
    }

    public static string GenerateTemplateXml(ExcelDocument doc, string templateId, string now)
    {
        var emrSb = new StringBuilder();
        BuildWinningEmrDocument(emrSb, doc);
        string emrXml = emrSb.ToString();

        var sb = new StringBuilder();

        // Part 1: NmrDocTemplet 元数据
        sb.AppendLine("<?xml version=\"1.0\" encoding=\"utf-8\"?>");
        sb.AppendLine("<NmrDocTemplet xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xmlns:xsd=\"http://www.w3.org/2001/XMLSchema\">");
        sb.AppendLine($"  <Bldm>{templateId}</Bldm>");
        sb.AppendLine("  <Bljhm />");
        sb.AppendLine("  <Sfyg>false</Sfyg>");
        sb.AppendLine("  <Sfxz>false</Sfxz>");
        sb.AppendLine("  <Sfsc>false</Sfsc>");
        sb.AppendLine($"  <Name>{Escape(doc.Name)}</Name>");
        sb.AppendLine("  <Fldm />");
        sb.AppendLine("  <Flmc />");
        sb.AppendLine("  <Jlzt>1</Jlzt>");
        sb.AppendLine("  <Pxxh>0</Pxxh>");
        sb.AppendLine($"  <Cjsj>{now}</Cjsj>");
        sb.AppendLine("  <Cjczyh>00</Cjczyh>");
        sb.AppendLine("  <Sxcs>1</Sxcs>");
        sb.AppendLine("  <Sfbzbm>false</Sfbzbm>");
        sb.AppendLine("  <BLLX>3</BLLX>");
        sb.AppendLine($"  <MXHS>{1 + doc.TotalContentRows + 1}</MXHS>");
        sb.AppendLine("</NmrDocTemplet>");

        // Part 2: 分隔行 + 原始 XML
        sb.AppendLine("/**************************************************/");
        sb.Append(emrXml);

        return sb.ToString();
    }

    private static void BuildWinningEmrDocument(StringBuilder sb, ExcelDocument doc)
    {
        sb.AppendLine("<WinningEmrDocument>");
        sb.AppendLine("  <DocumentInfo />");

        // v24: Header 严格对齐 /template 参考模板格式（医院名称 + 文档标题，无 ElementVisibleCondition）
        sb.AppendLine("  <Header>");
        sb.AppendLine("    <Elements>");

        // 医院名称 — 严格对齐 入院宣教单.xml 格式（无 ElementVisibleCondition）
        string hospitalName = "";
        string documentTitle = doc.Title;
        int nlIdx = doc.Title.IndexOf('\n');
        if (nlIdx > 0)
        {
            hospitalName = CleanText(doc.Title.Substring(0, nlIdx));
            documentTitle = CleanText(doc.Title.Substring(nlIdx + 1));
        }

        if (!string.IsNullOrEmpty(hospitalName))
        {
            // v25: 改为 StringElement + SI=0(Align=Center)，与文档标题同一渲染路径，确保居中
            sb.AppendLine($"      <StringElement ElementType=\"String\" StyleIndex=\"0\" Text=\"{Escape(hospitalName)}\" />");
            sb.AppendLine("      <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"1\" IsLineBreak=\"False\" />");
        }

        // 文档标题 — 与医院名称同一渲染路径（SI=0, Center）
        sb.AppendLine($"      <StringElement ElementType=\"String\" StyleIndex=\"0\" Text=\"{Escape(documentTitle)}\" />");
        sb.AppendLine("      <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"2\" IsLineBreak=\"False\" />");

        // 患者信息字段
        var patientFieldDefs = new (string Label, string Key, string Name)[]
        {
            ("床号：", "STATIC.0019", "床号"),
            ("姓名：", "STATIC.0026", "姓名"),
            ("性别：", "STATIC.0027", "性别"),
            ("年龄：", "STATIC.0028", "年龄"),
            ("病案号：", "STATIC.0023", "病案号"),
            ("诊断：", "STATIC.0086", "诊断"),
        };
        foreach (var (label, key, name) in patientFieldDefs)
        {
            string fieldId = Guid.NewGuid().ToString();
            sb.AppendLine($"      <StringElement ElementType=\"String\" StyleIndex=\"3\" Text=\"{Escape(label)}\" />");
            sb.AppendLine($"      <TextElement ElementType=\"InputText\" StyleIndex=\"3\" Id=\"{fieldId}\" Key=\"{key}\" Name=\"{Escape(name)}\" BackgroundText=\"{Escape(name)}\" PDADisplayName=\"{Escape(name)}\" Deleteable=\"True\" EnableHighlight=\"True\" VisibleExpressions=\"All\" EnableValueValidate=\"False\" Print=\"True\" ReadOnly=\"True\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"1\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" UserEditable=\"True\" ExpressionMode=\"0\" stringTyp=\"Single\" IsDefaultCurrentTime=\"False\">");
            sb.AppendLine($"        <ElementValueBinding BindDataName=\"{key}\" BindDataType=\"SystemData\" AutoUpdate=\"False\" Readonly=\"False\" Handle=\"False\" UpdateMode=\"First\" />");
            sb.AppendLine($"        <ElementDataValidateStyle Required=\"False\" ValueType=\"String\" MaxLength=\"0\" MinLength=\"0\" MaxValue=\"0\" MinValue=\"0\" DateTimeMaxValue=\"0001-01-01 0:00:00\" DateTimeMinValue=\"0001-01-01 0:00:00\" DataValidateStyleValueType=\"Text\" CheckMinValue=\"False\" ContentVersion=\"0\" MaxDecimalDigits=\"0\" CheckDecimalDigits=\"False\" CheckMaxValue=\"False\" BinaryLength=\"False\" />");
            sb.AppendLine("        <ElementDisplayFormat DataType=\"String\" />");
            sb.AppendLine("        <ElementPropertyExpressions />");
            sb.AppendLine("      </TextElement>");
        }

        sb.AppendLine("      <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"4\" IsLineBreak=\"False\" />");
        sb.AppendLine("    </Elements>");
        sb.AppendLine("  </Header>");

        // Body: 7 列表格
        sb.AppendLine("  <Body>");
        sb.AppendLine("    <Elements>");

        int colCount = 7;
        int contentRowCount = doc.TotalContentRows;
        int rowCount = 1 + contentRowCount + 1; // 表头1行 + 内容行 + Footer行

        sb.AppendLine($"      <TableElement ElementType=\"Table\" StyleIndex=\"5\" Name=\"表格\" Deleteable=\"False\" EnableHighlight=\"False\" EnableValueValidate=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowCount=\"{rowCount}\" ColumnCount=\"{colCount}\" AllowUserToResizeRows=\"True\" AllowUserToResizeColumns=\"True\" CompressOwnerLineSpacing=\"False\" IsTransverseTable=\"True\" IsEvaluateTable=\"False\" WinHeaderRowsCount=\"1\" Id=\"table1\" PrintVisibility=\"True\">");
        sb.AppendLine("        <Rows>");

        // 表头行
        WriteHeaderRow(sb);

        // 内容行
        foreach (var cat in doc.Categories)
        {
            // v25: 计算分类内最大子行数，统一行高使复选框垂直对齐
            int maxSubLines = cat.Items.Max(it => it.SubLines.Count);
            for (int i = 0; i < cat.Items.Count; i++)
                WriteContentRow(sb, cat, i, maxSubLines);
        }

        // Footer 行
        WriteFooterRow(sb, doc.FooterText);

        sb.AppendLine("        </Rows>");

        // 列宽定义 (7 列，总和 1810，填满 A4 页面)
        WriteColumnWidths(sb);

        sb.AppendLine("      </TableElement>");
        sb.AppendLine("    </Elements>");
        sb.AppendLine("  </Body>");

        // Footer
        sb.AppendLine("  <Footer>");
        sb.AppendLine("    <Elements>");
        sb.AppendLine("      <PageNumberElement ElementType=\"PageNumber\" StyleIndex=\"2\" FormatString=\"第 [%PageIndex%] 页\" AutoHeight=\"False\" />");
        sb.AppendLine("      <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"2\" IsLineBreak=\"False\" />");
        sb.AppendLine("    </Elements>");
        sb.AppendLine("  </Footer>");

        // ContentStyles
        WriteContentStyles(sb);

        // PageSettings — 边距 59（匹配参考模板标准值），可用宽度 ≈ 709pt
        sb.AppendLine("  <PageSettings Landscape=\"False\" PaperKind=\"A4\" LeftMargin=\"59\" TopMargin=\"60\" RightMargin=\"59\" BottomMargin=\"60\" HeaderDistance=\"50\" FooterDistance=\"50\" PaperHeight=\"1169\" PaperWidth=\"827\" EnableHeaderFooter=\"True\" HeaderFooterDifferentFirstPage=\"False\" />");

        // CheckAndApprove
        sb.AppendLine("  <CheckAndApprove>");
        sb.AppendLine("    <Comments />");
        sb.AppendLine("    <UserHistories />");
        sb.AppendLine("  </CheckAndApprove>");

        sb.Append("</WinningEmrDocument>");
    }

    private static void WriteContentStyles(StringBuilder sb)
    {
        sb.AppendLine("  <ContentStyles>");
        sb.AppendLine("    <DefaultStyle StyleIndex=\"-1\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        sb.AppendLine("    <Styles>");
        // SI=0: 医院名称（Center）
        sb.AppendLine("      <Style StyleIndex=\"0\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"20\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"True\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=1: 段落标记（Center, 1.5倍行距）— 用于表头/分类单元格内段落结束
        sb.AppendLine("      <Style StyleIndex=\"1\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"11\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"Space1pt5\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=2: 文档标题（Center）
        sb.AppendLine("      <Style StyleIndex=\"2\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"20\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"True\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=3: 段落换行（Center）
        sb.AppendLine("      <Style StyleIndex=\"3\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"11\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=4: 内容单元格段落标记（Left, 1.5倍行距）
        sb.AppendLine("      <Style StyleIndex=\"4\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"11\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"Space1pt5\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=5: 患者信息（Left）
        sb.AppendLine("      <Style StyleIndex=\"5\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=6: 单元格（带边框，Left）— 也用于表头（配合 Cell Alignment=1 居中）
        sb.AppendLine("      <Style StyleIndex=\"6\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"True\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"True\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"True\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"True\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"1\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"4\" PaddingTop=\"2\" PaddingRight=\"0\" PaddingBottom=\"2\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=7: 正文
        sb.AppendLine("      <Style StyleIndex=\"7\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=8: 复选框段落（1.5倍行距）
        sb.AppendLine("      <Style StyleIndex=\"8\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"11\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"Space1pt5\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=9: 表头/分类单元格（粗体，居中，有边框，垂直居中）
        sb.AppendLine("      <Style StyleIndex=\"9\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"True\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"True\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"True\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"True\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"True\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"1\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"4\" PaddingTop=\"2\" PaddingRight=\"0\" PaddingBottom=\"2\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Middle\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=10: 内容单元格（带边框，Left，垂直顶部）
        sb.AppendLine("      <Style StyleIndex=\"10\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"False\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"True\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"True\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"True\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"True\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"1\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"4\" PaddingTop=\"2\" PaddingRight=\"0\" PaddingBottom=\"2\" Align=\"Left\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Top\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=11: 分类列单元格（居中+垂直居中，带边框）
        sb.AppendLine("      <Style StyleIndex=\"11\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"True\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"True\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"True\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"True\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"True\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"1\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"4\" PaddingTop=\"2\" PaddingRight=\"0\" PaddingBottom=\"2\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Middle\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        // SI=12: 分类文本（粗体，居中）
        sb.AppendLine("      <Style StyleIndex=\"12\" BackgroundColorHtml=\"Transparent\" ColorHtml=\"Black\" FontName=\"宋体\" FontSize=\"12\" Italic=\"False\" Underline=\"False\" Strikeout=\"False\" Bold=\"True\" Superscript=\"False\" Subscript=\"False\" Spacing=\"0\" BorderLeft=\"False\" BorderLeftColor=\"Black\" BorderLeftColorHtml=\"Black\" BorderTop=\"False\" BorderTopColor=\"Black\" BorderTopColorHtml=\"Black\" BorderRight=\"False\" BorderRightColor=\"Black\" BorderRightColorHtml=\"Black\" BorderBottom=\"False\" BorderBottomColor=\"Black\" BorderBottomColorHtml=\"Black\" BorderWidth=\"0\" BorderStyle=\"Solid\" BorderSpacing=\"0\" PaddingLeft=\"0\" PaddingTop=\"0\" PaddingRight=\"0\" PaddingBottom=\"0\" Align=\"Center\" SpacingBeforeParagraph=\"0\" SpacingAfterParagraph=\"0\" LineSpacing=\"0\" LineSpacingStyle=\"SpaceSingle\" VerticalAlign=\"Middle\" FirstLineIndent=\"0\" LeftIndent=\"0\" GridLineType=\"None\" CommentIndex=\"-1\" CreatorIndex=\"-1\" DeleterIndex=\"-1\" CharacterCircleStylesEnum=\"None\" />");
        sb.AppendLine("    </Styles>");
        sb.AppendLine("  </ContentStyles>");
    }

    // 数据模型
    public class ExcelDocument
    {
        public string Title { get; set; } = "";
        public string Name { get; set; } = "";
        public List<FieldInfo> HeaderFields { get; set; } = new();
        public List<CategoryInfo> Categories { get; set; } = new();
        public string FooterText { get; set; } = "";
        public int TotalContentRows { get; set; }
    }

    public class FieldInfo
    {
        public string Label { get; set; } = "";
        public string Key { get; set; } = "";
    }

    public class CategoryInfo
    {
        public string Name { get; set; } = "";
        public List<EducationItem> Items { get; set; } = new();
    }

    public class EducationItem
    {
        public int Seq { get; set; }
        public string Content { get; set; } = "";
        public List<string> SubLines { get; set; } = new();
        public string CheckboxTarget { get; set; } = "";
        public string CheckboxEval { get; set; } = "";
    }

    // Excel 解析
    public static ExcelDocument ParseExcel(string path)
    {
        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);

        string content = File.ReadAllText(path, Encoding.UTF8);
        string trimmed = content.TrimStart();
        if (trimmed.StartsWith("<", StringComparison.OrdinalIgnoreCase) &&
            (trimmed.Contains("<table") || trimmed.Contains("<TABLE") || trimmed.Contains("<html") || trimmed.Contains("<HTML")))
        {
            throw new Exception("HTML 格式的 Excel 不支持，请使用二进制 .xls/.xlsx 格式");
        }
        else
        {
            return ParseBinaryExcel(path);
        }
    }

    private static ExcelDocument ParseBinaryExcel(string path)
    {
        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);
        var doc = new ExcelDocument();

        using var stream = File.Open(path, FileMode.Open, FileAccess.Read, FileShare.Read);
        var dataSet = ExcelReaderFactory.CreateReader(stream).AsDataSet();

        if (dataSet == null || dataSet.Tables.Count == 0)
            throw new Exception("Excel 文件中未找到工作表");

        DataTable table = null;
        foreach (DataTable t in dataSet.Tables)
        {
            if (t.Rows.Count >= 4) { table = t; break; }
        }
        if (table == null)
            throw new Exception("表格行数不足（所有工作表均无足够数据行）");

        doc.Title = (table.Rows[0][0]?.ToString() ?? "").Replace("\r", "").Trim();
        doc.Name = doc.Title;

        string patientInfoLine = table.Rows[1][0]?.ToString() ?? "";
        ParseHeaderFieldsFromText(patientInfoLine, doc);

        int lastRow = table.Rows.Count - 1;
        doc.FooterText = CleanText(table.Rows[lastRow][0]?.ToString() ?? "");

        ParseContentRows(table, 3, lastRow, doc);

        return doc;
    }

    private static void ParseHeaderFieldsFromText(string text, ExcelDocument doc)
    {
        var fieldMap = new (string Label, string Key)[]
        {
            ("病案号", "STATIC.0023"),
            ("床号", "STATIC.0019"),
            ("姓名", "STATIC.0026"),
            ("性别", "STATIC.0027"),
            ("年龄", "STATIC.0028"),
        };

        var found = new List<(int pos, string Label, string Key)>();
        foreach (var (label, key) in fieldMap)
        {
            int idx = text.IndexOf(label);
            if (idx >= 0)
                found.Add((idx, label, key));
        }

        foreach (var (_, label, key) in found.OrderBy(f => f.pos))
            doc.HeaderFields.Add(new FieldInfo { Label = label, Key = key });
    }

    private static void ParseContentRows(DataTable table, int startRow, int endRow, ExcelDocument doc)
    {
        string currentCategory = "";
        var items = new List<EducationItem>();
        int totalRows = 0;

        for (int i = startRow; i < endRow; i++)
        {
            string catText = (table.Columns.Count > 0) ? CleanChineseText(table.Rows[i][0]?.ToString() ?? "") : "";
            string mainText = GetCellContentText(table, i, 1);
            string subText = GetCellContentText(table, i, 2);
            string cbTarget = GetRawCellText(table, i, 4);
            string cbEval = GetRawCellText(table, i, 5);

            if (!string.IsNullOrWhiteSpace(catText) && !IsCheckboxOnly(catText))
            {
                if (!string.IsNullOrEmpty(currentCategory) && items.Count > 0)
                    doc.Categories.Add(new CategoryInfo { Name = currentCategory, Items = items });

                currentCategory = catText;
                items = new List<EducationItem>();
            }

            if (!string.IsNullOrWhiteSpace(mainText))
            {
                var match = Regex.Match(mainText, @"^(\d+)[.、．]\s*(.*)", RegexOptions.Singleline);
                string contentText;
                int seq;
                if (match.Success)
                {
                    seq = int.Parse(match.Groups[1].Value);
                    contentText = match.Groups[2].Value.Trim();
                }
                else
                {
                    seq = items.Count + 1;
                    contentText = mainText.Trim();
                }

                contentText = contentText.Replace("\n", "");

                var item = new EducationItem { Seq = seq, Content = contentText };

                if (!string.IsNullOrWhiteSpace(subText))
                    item.SubLines.Add(CleanText(subText));

                if (!string.IsNullOrWhiteSpace(cbTarget))
                    item.CheckboxTarget = cbTarget.Replace("\r", "").Trim();
                if (!string.IsNullOrWhiteSpace(cbEval))
                    item.CheckboxEval = cbEval.Replace("\r", "").Trim();

                items.Add(item);
                totalRows++;
            }
            else if (!string.IsNullOrWhiteSpace(subText))
            {
                if (items.Count > 0)
                {
                    items[items.Count - 1].SubLines.Add(CleanText(subText));
                    totalRows++;
                }
            }
            else
            {
                totalRows++;
            }
        }

        if (!string.IsNullOrEmpty(currentCategory) && items.Count > 0)
            doc.Categories.Add(new CategoryInfo { Name = currentCategory, Items = items });

        doc.TotalContentRows = totalRows;
    }

    private static string GetCellContentText(DataTable table, int row, int col)
    {
        if (col >= table.Columns.Count) return "";
        string raw = table.Rows[row][col]?.ToString() ?? "";
        return System.Net.WebUtility.HtmlDecode(raw).Replace("\r", "").Trim();
    }

    private static string GetRawCellText(DataTable table, int row, int col)
    {
        if (col >= table.Columns.Count) return "";
        return table.Rows[row][col]?.ToString() ?? "";
    }

    private static string GetCellText(DataTable table, int row, int col)
    {
        if (col >= table.Columns.Count) return "";
        return CleanText(table.Rows[row][col]?.ToString() ?? "");
    }

    private static bool IsCheckboxOnly(string text)
    {
        return text.All(c => c == '□' || c == '■' || c == '☐' || char.IsWhiteSpace(c));
    }

    private static string CleanText(string text)
    {
        return System.Net.WebUtility.HtmlDecode(text)
            .Replace("\r", "").Replace("\n", "").Replace("\t", " ")
            .Trim();
    }

    private static string CleanChineseText(string text)
    {
        return Regex.Replace(CleanText(text), @"(?<=[一-鿿])\s+(?=[一-鿿])", "");
    }

    // 表格行生成 - 7 列结构

    private static void WriteHeaderRow(StringBuilder sb, string indent = "          ")
    {
        sb.AppendLine($"{indent}<ElementTableRow Height=\"0\" HeaderRow=\"True\">");
        sb.AppendLine($"{indent}  <Cells>");

        // 7 列：分类 | 教育内容 | 指导日期 | 教育对象 | 效果评价 | 评价日期 | 护士签名
        string[] headers = { "分类", "教育内容", "指导日期", "教育对象", "效果评价", "评价日期", "护士签名" };
        foreach (string h in headers)
            WriteHeaderCell(sb, h, indent);

        sb.AppendLine($"{indent}  </Cells>");
        sb.AppendLine($"{indent}</ElementTableRow>");
    }

    private static void WriteContentRow(StringBuilder sb, CategoryInfo cat, int itemIndex, int maxSubLines, string indent = "          ")
    {
        var item = cat.Items[itemIndex];
        bool isFirstInCategory = (itemIndex == 0);

        // v25: 使用分类内最大子行数计算行高，确保同行内复选框垂直对齐
        string rowHeight = maxSubLines switch
        {
            0 => "18",
            1 => "28",
            2 => "38",
            _ => (18 + (maxSubLines + 1) * 14).ToString()
        };

        sb.AppendLine($"{indent}<ElementTableRow Height=\"{rowHeight}\" HeaderRow=\"False\">");
        sb.AppendLine($"{indent}  <Cells>");

        // Col 0: 分类名（RowSpan 合并跨行）
        if (isFirstInCategory)
        {
            int itemCount = cat.Items.Count;
            sb.AppendLine($"{indent}    <ElementTableCell ElementType=\"Cell\" StyleIndex=\"9\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"1\" DataType=\"0\" RowSpan=\"{itemCount}\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
            sb.AppendLine($"{indent}      <Elements>");
            sb.AppendLine($"{indent}        <StringElement ElementType=\"String\" StyleIndex=\"12\" Text=\"{Escape(cat.Name)}\" />");
            sb.AppendLine($"{indent}        <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"1\" IsLineBreak=\"False\" />");
            sb.AppendLine($"{indent}      </Elements>");
            sb.AppendLine($"{indent}    </ElementTableCell>");
        }
        else
        {
            WriteEmptyCell(sb, "10", "4", indent + "    ");
        }

        // Col 1: 教育内容
        WriteMultiLineContentCell(sb, item, indent + "    ");

        // Col 2: 指导日期 — v24: DateTime 控件（无 ElementValueBinding、有 Code）
        WriteDateTimeCell(sb, indent + "    ");

        // Col 3: 教育对象 — v24: VerticalAlign=Middle
        WriteCheckboxCellFromExcel(sb, item.CheckboxTarget, indent + "    ");

        // Col 4: 效果评价 — v24: VerticalAlign=Middle
        WriteCheckboxCellFromExcel(sb, item.CheckboxEval, indent + "    ");

        // Col 5: 评价日期 — v24: DateTime 控件（无 ElementValueBinding、有 Code）
        WriteDateTimeCell(sb, indent + "    ");

        // Col 6: 护士签名 — v24: Signature 控件
        WriteSignatureCell(sb, indent + "    ");

        sb.AppendLine($"{indent}  </Cells>");
        sb.AppendLine($"{indent}</ElementTableRow>");
    }

    private static void WriteFooterRow(StringBuilder sb, string label, string indent = "          ")
    {
        if (string.IsNullOrWhiteSpace(label))
            label = "患者家属签名：            联系电话：                   出院日期：    年   月   日";

        sb.AppendLine($"{indent}<ElementTableRow Height=\"0\" HeaderRow=\"False\">");
        sb.AppendLine($"{indent}  <Cells>");
        sb.AppendLine($"{indent}    <ElementTableCell ElementType=\"Cell\" StyleIndex=\"10\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"7\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
        sb.AppendLine($"{indent}      <Elements>");
        sb.AppendLine($"{indent}        <StringElement ElementType=\"String\" StyleIndex=\"7\" Text=\"{Escape(label)}\" />");
        sb.AppendLine($"{indent}        <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"4\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}      </Elements>");
        sb.AppendLine($"{indent}    </ElementTableCell>");
        sb.AppendLine($"{indent}  </Cells>");
        sb.AppendLine($"{indent}</ElementTableRow>");
    }

    private static void WriteColumnWidths(StringBuilder sb, string indent = "        ")
    {
        // 列宽总和 2130（对齐参考模板标准值）
        sb.AppendLine($"{indent}<Columns>");
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"95\" />");     // 分类
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"791\" />");    // 教育内容
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"279\" />");    // 指导日期
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"191\" />");    // 教育对象
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"191\" />");    // 效果评价
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"279\" />");    // 评价日期（与指导日期同宽）
        sb.AppendLine($"{indent}  <ElementTableColumn Width=\"304\" />");    // 护士签名
        sb.AppendLine($"{indent}</Columns>");
    }

    // 单元格辅助方法

    private static void WriteMultiLineContentCell(StringBuilder sb, EducationItem item, string indent)
    {
        sb.AppendLine($"{indent}<ElementTableCell ElementType=\"Cell\" StyleIndex=\"10\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
        sb.AppendLine($"{indent}  <Elements>");

        string mainLine = $"{item.Seq}.{item.Content}";
        sb.AppendLine($"{indent}    <StringElement ElementType=\"String\" StyleIndex=\"7\" Text=\"{Escape(mainLine)}\" />");

        foreach (string subLine in item.SubLines)
        {
            sb.AppendLine($"{indent}    <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"3\" IsLineBreak=\"True\" />");
            sb.AppendLine($"{indent}    <StringElement ElementType=\"String\" StyleIndex=\"7\" Text=\"{Escape(subLine)}\" />");
        }

        sb.AppendLine($"{indent}    <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"4\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}  </Elements>");
        sb.AppendLine($"{indent}</ElementTableCell>");
    }

    private static void WriteEmptyCell(StringBuilder sb, string cellStyle, string paraStyle, string indent)
    {
        sb.AppendLine($"{indent}<ElementTableCell ElementType=\"Cell\" StyleIndex=\"{cellStyle}\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
        sb.AppendLine($"{indent}  <Elements>");
        sb.AppendLine($"{indent}    <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"{paraStyle}\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}  </Elements>");
        sb.AppendLine($"{indent}</ElementTableCell>");
    }

    /// <summary>v24: 表头单元格 — Cell SI=9（表格网格边框）+ 文字 SI=12（粗体居中无边框）+ Cell Alignment=1</summary>
    private static void WriteHeaderCell(StringBuilder sb, string text, string indent)
    {
        sb.AppendLine($"{indent}    <ElementTableCell ElementType=\"Cell\" StyleIndex=\"9\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"1\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
        sb.AppendLine($"{indent}      <Elements>");
        sb.AppendLine($"{indent}        <StringElement ElementType=\"String\" StyleIndex=\"12\" Text=\"{Escape(text)}\" />");
        sb.AppendLine($"{indent}        <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"1\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}      </Elements>");
        sb.AppendLine($"{indent}    </ElementTableCell>");
    }

    /// <summary>v25: DateTime 控件单元格（SI=10 带边框，格式 yyyy-MM-dd HH:mm）</summary>
    private static void WriteDateTimeCell(StringBuilder sb, string indent)
    {
        string cellId = Guid.NewGuid().ToString();
        sb.AppendLine($"{indent}<ElementTableCell ElementType=\"Cell\" StyleIndex=\"10\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
        sb.AppendLine($"{indent}  <Elements>");
        sb.AppendLine($"{indent}    <TextElement ElementType=\"DateTime\" StyleIndex=\"7\" Id=\"{cellId}\" Key=\"SJY.1.1000.3\" Code=\"DE09.00.053.00\" Name=\"日期时间\" BackgroundText=\"日期时间\" PDADisplayName=\"日期时间\" Deleteable=\"True\" EnableHighlight=\"True\" VisibleExpressions=\"All\" EnableValueValidate=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"1\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" UserEditable=\"False\" ExpressionMode=\"0\" stringTyp=\"Single\" IsDefaultCurrentTime=\"False\">");
        sb.AppendLine($"{indent}      <ElementDisplayFormat DataType=\"String\" Format=\"yyyy-MM-dd HH:mm\" />");
        sb.AppendLine($"{indent}      <ElementPropertyExpressions />");
        sb.AppendLine($"{indent}    </TextElement>");
        sb.AppendLine($"{indent}    <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"4\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}  </Elements>");
        sb.AppendLine($"{indent}</ElementTableCell>");
    }

    /// <summary>v25: Signature 控件单元格（SI=10 带边框）</summary>
    private static void WriteSignatureCell(StringBuilder sb, string indent)
    {
        string sigId = Guid.NewGuid().ToString();
        sb.AppendLine($"{indent}<ElementTableCell ElementType=\"Cell\" StyleIndex=\"10\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\">");
        sb.AppendLine($"{indent}  <Elements>");
        sb.AppendLine($"{indent}    <SignatureElement ElementType=\"Signature\" StyleIndex=\"7\" Id=\"{sigId}\" Key=\"STATIC.6000.001\" Name=\"护士签名\" BackgroundText=\"护士签名\" PDADisplayName=\"护士签名\" Deleteable=\"True\" EnableHighlight=\"True\" EnableValueValidate=\"False\" Print=\"True\" ReadOnly=\"True\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"1\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" SignatureType=\"None\" IsHorizontal=\"False\" IsShowGrade=\"False\" IsShowPic=\"False\" PicWidth=\"0\" PicHeight=\"0\" IsHealthEduSign=\"False\">");
        sb.AppendLine($"{indent}      <ElementValueBinding BindDataName=\"STATIC.6000.001\" BindDataType=\"SystemData\" AutoUpdate=\"False\" Readonly=\"False\" Handle=\"False\" UpdateMode=\"First\" />");
        sb.AppendLine($"{indent}      <SignatureList />");
        sb.AppendLine($"{indent}    </SignatureElement>");
        sb.AppendLine($"{indent}    <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"4\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}  </Elements>");
        sb.AppendLine($"{indent}</ElementTableCell>");
    }

    /// <summary>v25: 复选框单元格（SI=10 带边框，VerticalAlign=Middle）</summary>
    private static void WriteCheckboxCellFromExcel(StringBuilder sb, string checkboxText, string indent)
    {
        sb.AppendLine($"{indent}<ElementTableCell ElementType=\"Cell\" StyleIndex=\"10\" Deleteable=\"False\" EnableHighlight=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"0\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" RowSpan=\"1\" ColSpan=\"1\" ContentReadonly=\"Inherit\" EnableValueValidate=\"False\" AcceptChildElementTypes2=\"All\" SlantSplitLineStyle=\"None\" AutoFixFontSizeMode=\"None\" VerticalAlign=\"Middle\">");
        sb.AppendLine($"{indent}  <Elements>");

        if (!string.IsNullOrWhiteSpace(checkboxText))
        {
            string[] lines = checkboxText.Replace("\\n", "\n").Split('\n', StringSplitOptions.RemoveEmptyEntries);
            for (int i = 0; i < lines.Length; i++)
            {
                string line = lines[i].Trim();
                string optionName = line.Replace("□", "").Replace("■", "").Replace("☐", "").Trim();
                if (string.IsNullOrEmpty(optionName)) continue;

                string cbId = Guid.NewGuid().ToString();
                string key = "STATIC.CHECKBOX";

                sb.AppendLine($"{indent}    <StringElement ElementType=\"String\" StyleIndex=\"7\" Text=\"{Escape(optionName)} \" />");
                sb.AppendLine($"{indent}    <CheckElement ElementType=\"CheckBox\" StyleIndex=\"7\" Id=\"{cbId}\" Key=\"{key}\" Name=\"{Escape(optionName)}\" BackgroundText=\"{Escape(optionName)}\" PDADisplayName=\"{Escape(optionName)}\" Deleteable=\"True\" EnableHighlight=\"False\" VisibleExpressions=\"All\" EnableValueValidate=\"False\" Print=\"True\" ReadOnly=\"False\" MustInput=\"False\" GroupType=\"0\" ParentGroupType=\"1\" GroupNonNull=\"False\" MinWidth=\"0\" Alignment=\"0\" DataType=\"0\" CheckDisplayStyle=\"CheckBox\" CheckAline=\"TextLeft\" Checked=\"False\">");
                sb.AppendLine($"{indent}      <ElementPropertyExpressions />");
                sb.AppendLine($"{indent}    </CheckElement>");
            }
        }

        sb.AppendLine($"{indent}    <ParagraphFlagElement ElementType=\"ParagraphFlag\" StyleIndex=\"8\" IsLineBreak=\"False\" />");
        sb.AppendLine($"{indent}  </Elements>");
        sb.AppendLine($"{indent}</ElementTableCell>");
    }

    private static string Escape(string text)
    {
        return text.Replace("&", "&amp;").Replace("<", "&lt;").Replace(">", "&gt;").Replace("\"", "&quot;");
    }
}
