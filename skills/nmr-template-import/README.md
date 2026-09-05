# nmr-template-import

从 Excel/DOC/DOCX 生成卫宁 NIS 护士站可导入的文档式病历模板 XML 文件。

## 目录结构

```
nmr-template-import/
├── README.md           # 本文件
├── SKILL.md            # skill 声明（Claude Code 自动加载）
├── .gitignore
├── template/           # 31 个参考模板 XML（格式对齐参考）
└── tool/
    ├── .gitignore
    ├── dotnet/         # C# 工具链
    │   ├── NmrTemplateImport.csproj
    │   ├── Program.cs              # CLI 入口（template 生成 / preview PNG 预览）
    │   ├── NmrTemplateGenerator.cs # Excel→XML 生成器（v26：多工作表支持，去掉Content）
    │   └── NisPreview/             # NIS 渲染器（NmrDocModel/NisContentParser/NisPreviewRenderer）
    └── python/         # Python 工具链
        ├── nmr_pipeline.py      # Pipeline CLI（generate/preview）
        ├── doc_parser.py        # DOC/DOCX 解析器（WPS COM 转换）
        ├── xml_generator.py     # XML 生成（Python 版，参数化）
        ├── format_spec.py       # 格式规范定义
        ├── format_analyzer.py   # 格式分析
        ├── requirements.txt
        └── __init__.py
```

## 快速开始

### 从 Excel 生成（表格型文档，推荐）

```bash
"C:/Program Files/dotnet/dotnet.exe" run \
  --project "D:/agent-hub/skills/nmr-template-import/tool/dotnet/NmrTemplateImport.csproj" \
  -c Release -- template "输入.xls" "输出.xml"
```

支持二进制 `.xls`/`.xlsx`。自动遍历所有工作表，取第一个有数据的表。

### 从 DOC/DOCX 生成（表格型文档）

```bash
cd D:\agent-hub\skills\nmr-template-import\tool\python
"C:/Users/Admin/AppData/Local/Python/pythoncore-3.14-64/python.exe" nmr_pipeline.py generate \
  --source "输入.docx" --output "输出.xml"
```

`.doc` 文件需先通过 WPS COM 转为 `.docx`（`doc_parser.py` 自动处理）。

### 段落型文档（知情同意书/告知书）

无表格的纯段落文档，需参考 `template/` 中的段落型参考模板（如风险告知书.xml）手动构建 XML。

### 生成 PNG 预览

按 NIS 真实渲染链路（WinningEmrDocument → StyleIndex 样式 → DCSoft 布局语义）渲染 PNG，用于导入前效果检查：

```bash
"C:/Program Files/dotnet/dotnet.exe" run \
  --project "D:/agent-hub/skills/nmr-template-import/tool/dotnet/NmrTemplateImport.csproj" \
  -c Release -- preview "输入.xml" "输出.png"
```

- **每份文书输出单张预览图**（3 倍缩放，A4 ≈ 2382×3366），多页纵向拼接为长图，不再输出 `_p1/_p2` 系列
- 支持：页头/页脚每页重复、页码、流式段落、表格合并单元格/边框/跨页重复表头、控件占位
- **最终交付物只有两个文件**：`<名称>_template.xml` + `<名称>_preview.png`

## 前置环境

| 工具链 | 要求 |
|--------|------|
| .NET | 10.0 SDK |
| Python | 3.14 + python-docx + pywin32 |

NuGet 包（csproj 已包含）：ExcelDataReader、System.Drawing.Common

## 输出格式

生成的 XML 为 `NmrDocTemplet` 格式，可直接在 NIS「护理病历维护 → 文档式病历 → 导入」中使用。

关键结构：
- `<NmrDocTemplet>` 元数据（不含 `<Content>` 元素）
- 分隔行 `/**************************************************/` 分隔元数据与内容
- `<WinningEmrDocument>` 文档内容（在分隔行后）
- `ContentStyles` 定义样式（表格型 SI=0~12，段落型 SI=0~4）
- `PageSettings` A4 页面设置

## 参考模板

`template/` 目录包含 31 个已验证可导入的参考模板，用于：
- 格式对齐（边距、列宽、字号、控件属性）
- 结构参考（Header/Body/Footer 布局）
- 特殊控件配置（DateTime、Signature、CheckElement）

## 版本记录

| 版本 | 关键变更 |
|------|----------|
| v28 | 预览渲染器修复：PageSettings 按 1/100 inch 换算（修正 A4 尺寸）；单元格样式完整解析（表格边框/Padding）；RowSpan 合并后续行占位 cell 跳过（修内容错位）；分页表头重复 + 内容行分段绘制（修重复渲染）；页码渲染；多页纵向合并为单张预览图 |
| v26 | 多工作表支持（自动跳过空表）；去掉 `<Content>` 元素（对齐参考模板）；DOC 用 WPS COM 转换；第一列分类单元格（RowSpan）Alignment=1 水平居中（配合 SI=9 VerticalAlign=Middle 实现上下左右居中，对齐健康教育计划系列手工模板） |
| v25 | 医院名称改为 StringElement（确保居中）；复选框按分类统一行高 |
| v24 | 严格对齐参考模板；DateTime/Signature 控件格式修正 |
| v22 | 医院名称+标题移至 Body（仅首页）；表头加边框；列宽填满页面 |
| v20 | 行高改为 Height=0（自适应），消除空白行 |
| v17 | 特殊控件（DateTime、Signature）自动规则 |
