using System;
using System.IO;
using System.Text;
using ExcelDataReader;
using NmrTemplateImport;

// ============================================================
//  护理文书文档式病历生成工具
//  从 Excel 生成可导入 NIS 护士站的模板 XML 文件
// ============================================================

if (args.Length == 0)
{
    PrintUsage();
    return 0;
}

string command = args[0].ToLower();

try
{
    return command switch
    {
        "template" => CmdTemplate(args),
        "preview" => CmdPreview(args),
        "dump" => CmdDump(args),
        "help" or "-h" or "--help" => PrintUsage(),
        _ => ErrorExit($"未知命令: {command}\n运行 help 查看用法")
    };
}
catch (Exception ex)
{
    Console.Error.WriteLine(ex.ToString());
    return ErrorExit($"错误: {ex.Message}");
}

// ---- 命令实现 ----

int CmdTemplate(string[] args)
{
    if (args.Length < 3)
        return ErrorExit("用法: nmr-template-import template <Excel文件> <输出XML文件>\n  生成可直接导入 NIS「文档式病历 → 导入」的模板 XML 文件");

    string excelFile = args[1];
    string outputFile = args[2];

    if (!File.Exists(excelFile))
        return ErrorExit($"文件不存在: {excelFile}");

    Console.WriteLine($"源文件: {excelFile}");
    Console.WriteLine($"输出 XML: {outputFile}");

    NmrTemplateGenerator.GenerateTemplateFromExcel(excelFile, outputFile);
    var fi = new FileInfo(outputFile);
    Console.WriteLine($"\n✓ 模板 XML 生成成功: {fi.FullName} ({fi.Length} bytes)");

    // 验证 XML 格式
    Console.WriteLine("\n验证 XML 格式...");
    string content = File.ReadAllText(outputFile, Encoding.UTF8);
    bool hasNmrDocTemplet = content.Contains("<NmrDocTemplet");
    bool hasSeparator = content.Contains("/**************************************************/");
    bool hasEmrDocument = content.Contains("<WinningEmrDocument>");

    if (hasNmrDocTemplet && hasSeparator && hasEmrDocument)
    {
        Console.WriteLine("✓ 格式验证通过: NmrDocTemplet + 分隔行 + WinningEmrDocument");
    }
    else
    {
        Console.WriteLine("✗ 格式异常:");
        if (!hasNmrDocTemplet) Console.WriteLine("  - 缺少 NmrDocTemplet 节点");
        if (!hasSeparator) Console.WriteLine("  - 缺少分隔行");
        if (!hasEmrDocument) Console.WriteLine("  - 缺少 WinningEmrDocument 节点");
    }
    return 0;
}

int CmdPreview(string[] args)
{
    if (args.Length < 2)
        return ErrorExit("用法: nmr-template-import preview <XML文件> [输出PNG]\n  按 NIS 渲染逻辑将模板 XML 转为 PNG 预览（多页时纵向拼接为单张长图）");

    string xmlFile = args[1];
    string pngFile = args.Length >= 3 ? args[2] : Path.ChangeExtension(xmlFile, ".preview.png");

    if (!File.Exists(xmlFile))
        return ErrorExit($"文件不存在: {xmlFile}");

    Console.WriteLine($"源 XML: {xmlFile}");
    Console.WriteLine($"输出 PNG: {pngFile}");

    var renderer = new NmrTemplateImport.NisPreview.NisPreviewRenderer();
    int pages = renderer.RenderToPng(xmlFile, pngFile);
    Console.WriteLine(pages > 1
        ? $"✓ PNG 预览生成成功: {pages} 页纵向合并为单图 -> {Path.GetFullPath(pngFile)}"
        : $"✓ PNG 预览生成成功: 1 页 -> {Path.GetFullPath(pngFile)}");
    return 0;
}

int CmdDump(string[] args)
{
    if (args.Length < 2)
        return ErrorExit("用法: nmr-template-import dump <Excel文件>\n  转储 Excel 单元格内容（含控制字符）");

    string excelPath = args[1];
    if (!File.Exists(excelPath))
        return ErrorExit($"文件不存在: {excelPath}");

    System.Text.Encoding.RegisterProvider(System.Text.CodePagesEncodingProvider.Instance);
    using var stream = File.Open(excelPath, FileMode.Open, FileAccess.Read, FileShare.Read);
    var dataSet = ExcelReaderFactory.CreateReader(stream).AsDataSet();
    if (dataSet == null || dataSet.Tables.Count == 0)
        return ErrorExit("无工作表");

    var table = dataSet.Tables.Cast<System.Data.DataTable>().FirstOrDefault(t => t.Rows.Count > 0);
    if (table == null)
        return ErrorExit("所有工作表均为空");
    Console.WriteLine($"Sheet: {table.TableName}, Rows: {table.Rows.Count}, Cols: {table.Columns.Count}");

    for (int i = 0; i < table.Rows.Count; i++)
    {
        Console.WriteLine($"\n=== Row {i} ===");
        for (int j = 0; j < table.Columns.Count; j++)
        {
            string val = table.Rows[i][j]?.ToString() ?? "(null)";
            val = val.Replace("\r", "\\r").Replace("\n", "\\n").Replace("\t", "\\t");
            if (val.Length > 200) val = val.Substring(0, 200) + "...";
            Console.WriteLine($"  Col{j}: [{val}]");
        }
    }
    return 0;
}

int PrintUsage()
{
    Console.WriteLine("""
        护理文书文档式病历生成工具

        用法:
          template <Excel文件> <输出XML文件>    从 Excel 生成可导入 NIS 的模板 XML
          preview <XML文件> [输出PNG]           按 NIS 渲染逻辑生成 PNG 预览
          help                                   显示此帮助

        示例:
          template 骨科健康教育计划.xls 骨科健康教育计划_template.xml
          preview 骨科健康教育计划_template.xml preview.png
        """);
    return 0;
}

int ErrorExit(string message)
{
    Console.Error.WriteLine(message);
    return 1;
}
