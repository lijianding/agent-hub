---
name: doc-beautifier
description: >
  美化、重写、优化操作说明文档（.doc / .docx）。当用户要求优化操作文档、文档美化、
  doc 重写、排版操作手册、整理步骤截图文档、生成带图文的操作指南时，必须使用此 skill。
  触发关键词：操作文档优化、文档美化、doc优化、beautify document、重写文档、文档排版、
  操作说明美化、操作手册美化、把文档重写成doc、整理操作说明、操作指南排版。
  即使用户只说"把这个doc美化一下"或"操作文档太乱了帮我整理"，也应触发此 skill。
---

# 操作文档美化器

## 概述

将粗糙的 .doc/.docx 操作说明文档转化为结构清晰、图文并茂的专业 .docx 文档。
核心思路：提取原始文档的文字和截图 → 按步骤重新组织 → 用 python-docx 生成排版规范的输出。

## 前置检查

执行前确认：
1. `python-docx` 已安装：`python3 -c "import docx"` — 未安装则 `pip3 install python-docx`
2. `olefile` 已安装：`python3 -c "import olefile"` — 未安装则 `pip3 install olefile`
3. macOS 自带 `textutil` 可用于文本提取

## 工作流程

### 第一步：提取原始文档内容

用 `textutil` 将 .doc 转为纯文本和 HTML：

```bash
textutil -convert txt "<源文件.doc>" -output /tmp/doc_extract.txt
textutil -convert html "<源文件.doc>" -output /tmp/doc_extract.html
```

从 HTML 中读取所有文字段落，保留原始顺序。

### 第二步：提取嵌入截图

从 .doc 的 OLE 复合文档结构中提取嵌入的 PNG/JPEG 图片：

```python
import olefile, os, re

ole = olefile.OleFileIO(source_path)
data = ole.openstream('Data').read()

# 查找 PNG 签名
png_positions = [m.start() for m in re.finditer(b'\x89PNG', data)]
jpeg_positions = [m.start() for m in re.finditer(b'\xff\xd8\xff', data)]

os.makedirs('/tmp/doc_images', exist_ok=True)
# 按位置提取每张图片，保存到 /tmp/doc_images/image_N.png
```

提取后逐一查看每张图片，理解图片与文字段落的对应关系。

### 第三步：分析内容结构

对照提取的文字和图片，识别以下信息：
- **文档主题**：这份操作说明是关于什么系统/功能的
- **操作步骤数**：每个步骤对应哪些文字和哪些图片
- **关键路径**：菜单路径、文件路径、配置项名称
- **注意事项**：需要特别提示的操作风险或前提条件

如果原始文档缺少标题/编号，根据内容自动生成合理的步骤标题。

### 第四步：生成美化文档

使用 bundled script 生成排版规范的 .docx：

```bash
python3 <skill-dir>/scripts/beautify_doc.py \
  --images /tmp/doc_images \
  --text /tmp/doc_extract.txt \
  --output "<输出路径>.docx" \
  --title "<文档标题>" \
  --subtitle "<副标题/系统版本>"
```

如果 bundled script 不适用（如文档结构特殊），则手动用 python-docx 构建，但必须包含以下要素：

#### 文档结构要求

1. **封面页**：大标题 + 副标题 + 版本/日期/编制人
2. **目录页**：手动目录表格（序号 + 标题 + 页码）
3. **操作概述**：100-200 字说明文档目的 + 操作速查表
4. **分步骤正文**：每个步骤包含
   - Heading 2 级别的步骤标题（带编号）
   - 操作说明文字（加粗「操作说明：」前缀）
   - 可选的黄色注释框（提示注意事项，使用单格表格 + 黄色背景实现）
   - 居中放置的截图（宽度 15cm）
   - 灰色斜体图注（「图 N：xxx」）
5. **附录**：模板路径说明、配置项速查表等

#### 样式规范

- 字体：微软雅黑（全篇统一）
- 正文字号：11pt，颜色 #333333
- 标题颜色：#1A56DB（蓝色）
- Heading 1：20pt Bold
- Heading 2：15pt Bold
- 行距：1.5 倍
- 页面：A4，上下 2cm，左右 2.5cm
- 表格样式：Light Grid Accent 1

#### 注释框实现方式

使用单格表格实现黄色提示框（python-docx 无法直接做彩色段落背景）：

```python
table = doc.add_table(rows=1, cols=1)
cell = table.cell(0, 0)
shading = OxmlElement('w:shd')
shading.set(qn('w:fill'), 'FFF3CD')
cell._tc.get_or_add_tcPr().append(shading)
# 设置表格边框颜色为 FFC107
```

### 第五步：验证输出

生成后检查：
1. 图片数量是否与提取的一致
2. 每个步骤都有对应的截图和说明
3. 表格渲染正常
4. 文件大小合理（通常 1-5 MB，取决于图片数量）

## 常见问题

**原始文档没有截图**：只生成结构化文字文档，省略图片步骤。

**截图与文字对应关系不明确**：按图片在文件中的出现顺序与文字段落顺序一一匹配，并在图注中标注"（请确认）"。

**文档包含表格数据**：保留原始表格内容，用 python-docx 的 Table 对象重建。

**输出格式要求 .doc 而非 .docx**：先生成 .docx，再用 LibreOffice 转换：
```bash
libreoffice --headless --convert-to doc "<输出.docx>"
```

## 参考文件

- `references/style-guide.md` — python-docx 样式配置速查
- `scripts/beautify_doc.py` — 文档生成脚本
