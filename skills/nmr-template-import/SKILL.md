---
name: nmr-template-import
description: 从 Excel/DOC/DOCX 生成卫宁 NIS 护士站可导入的文档式病历模板 XML 文件。当用户提到护理文书、文档式病历、模板生成、Excel 转护理模板、DOC 转护理模板、生成导入 XML、NmrDocTemplet、护理记录导入 NIS、文档式病历导入时触发。生成的 XML 可直接在 NIS「护理病历维护 → 文档式病历 → 导入」中使用。
---

# 护理文书文档式病历生成

## 什么时候用这个技能

- "把这个 Excel 做成 NIS 能导入的模板"
- "从这个 Word 文档生成护理模板 XML"
- "护理文书导入 NIS"

## 工具位置

```
D:\agent-hub\skills\nmr-template-import\
├── SKILL.md          # skill 声明文件
├── README.md         # 入口文档
├── template/         # 31 个参考模板 XML
└── tool/
    ├── dotnet/       # C# 工具（XML 生成/预览）
    └── python/       # Python 工具（DOC 转换/段落型文档生成）
```

## 前置环境

### .NET 工具链（Excel → XML 生成/预览）
- .NET 10.0 SDK（`dotnet build` / `dotnet run`）
- NuGet 包：ExcelDataReader（csproj 已包含）

### Python 工具链（DOC 转换）
- Python 3.14（路径：`C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe`）
- python-docx：`pip install python-docx`
- pywin32：`pip install pywin32`（用于调用 WPS COM 将 .doc 转为 .docx）

安装依赖：
```bash
"C:/Users/Admin/AppData/Local/Python/pythoncore-3.14-64/python.exe" -m pip install python-docx pywin32
```

## 文档类型与处理方式

### 表格型文档（Excel 数据源）

典型文档：健康教育计划、护理评估单、护理记录单等。

```bash
"C:/Program Files/dotnet/dotnet.exe" run --project "D:/agent-hub/skills/nmr-template-import/tool/dotnet/NmrTemplateImport.csproj" -c Release -- template "<Excel文件路径>" "<输出XML路径>"
```

**示例：**

```bash
"C:/Program Files/dotnet/dotnet.exe" run --project "D:/agent-hub/skills/nmr-template-import/tool/dotnet/NmrTemplateImport.csproj" -c Release -- template "骨科健康教育计划.xls" "骨科健康教育计划_template.xml"
```

支持二进制 `.xls`/`.xlsx`。自动跳过空工作表，取第一个有数据的表。

### 表格型文档（DOC/DOCX 数据源）

与 Excel 类似但数据来自 Word 文档中的表格。处理流程：
1. 如果源文件是 `.doc`，先用 WPS COM 转为 `.docx`
2. 用 Python 的 `doc_parser.py` 提取表格结构
3. 通过 pipeline 的 `generate` 命令生成 XML

```bash
cd D:\agent-hub\skills\nmr-template-import\tool\python
"C:/Users/Admin/AppData/Local/Python/pythoncore-3.14-64/python.exe" nmr_pipeline.py generate \
  --source "<DOC/DOCX文件路径>" --output "<输出XML路径>"
```

### 段落型文档（知情同意书/告知书）

典型文档：风险告知书、知情同意书、家属须知等。这类文档没有表格，由标题+段落+签名区组成。

处理方式：参考 `template/` 中已有的段落型参考模板（如风险告知书.xml），用 Python 脚本直接构建 XML。

**关键结构**：
- Header：医院名称（TextElement STATIC.0001）+ 文档标题（StringElement）
- Body：StringElement 段落 + ParagraphFlagElement 换行 + 签名控件（Signature/DateTime）
- Footer：页码
- ContentStyles：5 种样式（SI=0~4）
- PageSettings：A4 页面，边距 100

参考 `template/3d0b381e-1465-4981-b47c-3bc79ef4f079_风险告知书.xml` 格式。

## DOC → DOCX 转换

当源文件为 `.doc`（旧格式）时，需要先转为 `.docx`。系统使用 WPS COM 接口：

```python
import win32com.client
wps = win32com.client.Dispatch('KWps.Application')
wps.Visible = False
doc = wps.Documents.Open(doc_path)
doc.SaveAs(docx_path, FileFormat=16)  # 16 = docx
doc.Close()
wps.Quit()
```

要求系统已安装 WPS Office。

## 生成 PNG 预览

按 NIS 真实渲染链路（WinningEmrDocument → StyleIndex 样式 → DCSoft 布局语义）将模板 XML 渲染为 PNG，用于导入前效果检查：

```bash
"C:/Program Files/dotnet/dotnet.exe" run --project "D:/agent-hub/skills/nmr-template-import/tool/dotnet/NmrTemplateImport.csproj" -c Release -- preview "<XML文件路径>" "[输出PNG路径]"
```

- 输出 PNG 为 3 倍缩放（A4 ≈ 2382×3366，按 PageSettings 1/100 inch 换算）
- **每份文书只输出一张预览图**：多页时纵向拼接为单张长图（页间浅灰分隔线），不再输出 `_p1/_p2` 系列
- 渲染支持：页头/页脚每页重复、页码、流式段落（ParagraphFlag 分段）、表格（ColSpan/RowSpan 合并、边框、跨页重复表头）、控件占位
- 实现位于 `tool\dotnet\NisPreview\`（模型/解析/渲染三件套，依赖 System.Drawing.Common）

## 输出交付物

正式生成流程最终只保留两个文件（写入会话产出目录）：

| 文件 | 说明 |
|------|------|
| `<名称>_template.xml` | 导入 NIS「护理病历维护 → 文档式病历 → 导入」使用 |
| `<名称>_preview.png` | 预览图（多页时纵向合并为单张） |

不在交付目录保留中间文件（`check_*.py`、`dump/`、`dbg_*.png`、`preview.html` 等调试产物）。`dump` 命令仅用于排查 Excel 解析问题。

## 在 NIS 中导入

NIS 护士站 → 护理病历维护 → 文档式病历 → 导入 → 选择生成的 XML → 选分类 → 确定。

## Excel 格式要求

支持二进制 `.xls`/`.xlsx`（ExcelDataReader 解析）。自动遍历所有工作表，取第一个 ≥4 行的表。

表格结构（以 9 列为例）：

| 列 | 内容 |
|----|------|
| Col0 | 分类名（如"入院宣教""住院指导"） |
| Col1 | 主内容（如"1.介绍病区环境..."） |
| Col2 | 子内容（可选，作为主内容单元格内的换行文本） |
| Col3 | （可为空） |
| Col4 | 教育对象复选框（如"□患者\n□家属"） |
| Col5 | 效果评价复选框（如"□了解\n□掌握"） |
| Col6 | 评价日期 |
| Col7 | 护士签名 |

行结构：

| 行 | 内容 |
|----|------|
| 第 1 行 | 文书标题（支持"医院名\n文档名"格式） |
| 第 2 行 | 患者信息（床号/姓名/性别/年龄/病案号，自动识别） |
| 第 3 行 | 表头（可含列名，自动跳过） |
| 第 4 行起 | 内容行（分类 + 主内容 + 子内容 + 复选框） |
| 最后 1 行 | 页脚签名文本 |

**关键解析规则：**
- 序号按分类重新计数（每个分类从 1 开始）
- Col1 为空但 Col2 有内容的行，作为上一个条目的子内容（换行显示）
- Col4/Col5 中的"□选项\n□选项"格式自动生成 CheckElement 控件
- 主内容中的内部换行符（如"安\n全\n指\n导"）自动清理

## 输出 XML 结构

```xml
<?xml version="1.0" encoding="utf-8"?>
<NmrDocTemplet xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">
  <Bldm>模板 GUID</Bldm>
  <Name>模板名称</Name>
  <MXHS>明细行数</MXHS>
  ...
</NmrDocTemplet>
/**************************************************/
<WinningEmrDocument>
  <Header>患者信息字段（每页重复）</Header>
  <Body>
    标题区域（医院名称+文档名，居中，仅首页）
    表格（表头 + 分类内容 + 效果评价/签名）
  </Body>
  <Footer>页码</Footer>
  <ContentStyles>样式定义</ContentStyles>
  <PageSettings>A4 页面设置</PageSettings>
</WinningEmrDocument>
```

**注意**：`<NmrDocTemplet>` 中不包含 `<Content>` 元素。NIS 导入时从分隔行 `/**************************************************/` 后读取 `<WinningEmrDocument>` XML。

## 特殊控件

### 日期时间控件

列名含"日期"的列，使用 `TextElement ElementType="DateTime"` 控件。

```xml
<TextElement ElementType="DateTime" StyleIndex="7" Id="<UUID>" Key="SJY.1.1000.3" Code="DE09.00.053.00"
             Name="日期时间" BackgroundText="日期时间" PDADisplayName="日期时间"
             Deleteable="True" EnableHighlight="True" VisibleExpressions="All"
             EnableValueValidate="False" Print="True" ReadOnly="False" MustInput="False"
             GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0"
             Alignment="0" DataType="0" UserEditable="False" ExpressionMode="0"
             stringTyp="Single" IsDefaultCurrentTime="False">
  <ElementDisplayFormat DataType="String" Format="yyyy-MM-dd" />
  <ElementPropertyExpressions />
</TextElement>
```

### 签名控件

列名含"签名"的列，使用 `SignatureElement ElementType="Signature"` 控件。

```xml
<SignatureElement ElementType="Signature" StyleIndex="7" Id="<UUID>" Key="STATIC.6000.001"
                  Name="护士签名" BackgroundText="护士签名" PDADisplayName="护士签名"
                  Deleteable="True" EnableHighlight="True" EnableValueValidate="False"
                  Print="True" ReadOnly="True" MustInput="False"
                  GroupType="0" ParentGroupType="1" GroupNonNull="False" MinWidth="0"
                  Alignment="0" DataType="0" SignatureType="None" IsHorizontal="False"
                  IsShowGrade="False" IsShowPic="False" PicWidth="0" PicHeight="0"
                  IsHealthEduSign="False">
  <ElementValueBinding BindDataName="STATIC.6000.001" BindDataType="SystemData"
                       AutoUpdate="False" Readonly="False" Handle="False" UpdateMode="First" />
  <SignatureList />
</SignatureElement>
```

**⚠ 陷阱**：签名单元格的 `AcceptChildElementTypes2` 必须是 `"All"`（不是 `"Signature"`），否则 NIS 会抛 `ArgumentException`。

## 错误处理

| 错误 | 原因 | 解决 |
|------|------|------|
| Excel 文件中无工作表 | 文件格式不正确 | 确认 Excel 为二进制 .xls/.xlsx 格式 |
| 表格行数不足（所有工作表均无足够数据行） | 内容不完整 | 至少 4 行 |
| 文件不存在 | 路径错误 | 检查路径 |
| 未检测到表格 | DOC/DOCX 中无表格结构 | 段落型文档需手动构建 XML |

## 注意事项

- 输出文件按会话产出规范存放在 `D:\claude\YYYYMMDD_模块名-动作\` 下
- 每次生成创建新 GUID 作为模板 ID（`Bldm`）
- 患者信息字段自动识别：床号（STATIC.0019）、姓名（STATIC.0026）、性别（STATIC.0027）、年龄（STATIC.0028）、病案号（STATIC.0023）、诊断（STATIC.0086）
- 复选框使用 CheckElement 控件（非文本"□"），NIS 中可交互勾选
- 子内容使用 ParagraphFlagElement IsLineBreak="True" 实现单元格内换行

## 调试 Excel 内容

```bash
"C:/Program Files/dotnet/dotnet.exe" run --project "D:/agent-hub/skills/nmr-template-import/tool/dotnet/NmrTemplateImport.csproj" -c Release -- dump "<Excel文件路径>"
```

显示每个单元格的内容（含控制字符），用于排查解析问题。自动跳过空工作表。
