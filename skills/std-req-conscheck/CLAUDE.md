# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 技能概述

`std-req-conscheck` 是一个**人机协同**的需求一致性评估技能，对比 TFS 工作项中的原始需求（`System.Description`）与需求分析结果（`Winning.Demand.Analysis`），评估两者的一致性。

**核心功能**：
- 从 TFS 获取需求数据（支持跨集合搜索）
- 使用混合模式评估一致性（核心功能覆盖 + 逐条对比）
- 支持跨条线需求号识别和关联评估
- 生成 Markdown 一致性报告
- 上传评估结果到 TFS（添加 AI-CHECK 标签）

**与人机协同版本的区别**：
- 使用标签 `AI-CHECK` 区分于全自动化版本的 `AI-CHECK-WINMATRIX`
- 需要用户交互确认后才上传到 TFS

## 目录结构

```
std-req-conscheck/
├── SKILL.md                    # 技能主文档（完整工作流程说明）
├── CLAUDE.md                    # 本文件
├── tools/
│   └── upload-conscheck-to-tfs.mjs    # TFS 上传工具（备选方案，已弃用）
├── references/
│   ├── consistency-rules.md           # 一致性评估规则
│   └── feature-list-guide.md          # 功能清单使用指引
├── templates/
│   └── consistency-report.md          # 报告模板
└── .claude/
    └── settings.local.json            # MCP 权限配置
```

**注意**：TFS 上传已改用 MCP 服务 `mcp-tfs-query`，`tools/upload-conscheck-to-tfs.mjs` 脚本保留作为备选方案。

## MCP 服务依赖

本技能通过 MCP 服务 `mcp-tfs-query` 访问 TFS。

**必需的 MCP 权限**：
- `mcp__mcp-tfs-query__get_work_item` - 获取单个工作项
- `mcp__mcp-tfs-query__get_work_items` - 批量获取工作项
- `mcp__mcp-tfs-query__list_attachments` - 列出工作项附件
- `mcp__mcp-tfs-query__download_attachments` - 下载附件
- `mcp__mcp-tfs-query__update_work_item` - 更新工作项字段（标签、状态）
- `mcp__mcp-tfs-query__upload_attachment` - 上传附件

## TFS 字段引用

| 字段引用名 | 用途 |
|------------|------|
| System.Title | 需求标题 |
| System.Description | **原始需求内容** |
| Winning.Demand.Analysis | **需求分析结果** |
| System.AttachedFiles | 评估报告附件 |
| Winning.Product.Name | 产品名称（匹配功能清单） |
| System.Tags | 添加 AI-CHECK 标签 |

## 输出目录规则

**所有输出文件必须生成在当前工作目录下**，禁止使用绝对路径或 `~/` 用户目录：

```
当前工作目录/
└── 过程文件/
    └── {需求号}/
        └── {需求号}_需求一致性评估报告_{YYYY-MM-DD}.md
```

## 工具使用

### 上传一致性评估报告到 TFS

**使用 MCP 服务直接上传**：

```javascript
// 1. 更新标签
await mcp__mcp-tfs-query__update_work_item({
  id: workItemId,
  updates: {
    "System.Tags": "AI-CHECK"
  },
  comment: "AI需求一致性评估完成"
});

// 2. 上传附件
await mcp__mcp-tfs-query__upload_attachment({
  id: workItemId,
  filePath: "过程文件/{需求号}/{需求号}_需求一致性评估报告_{YYYY-MM-DD}.md",
  comment: "AI需求一致性评估报告"
});
```

**跨集合查询和上传**：

```javascript
// 指定项目关键词，优先匹配集合
await mcp__mcp-tfs-query__get_work_item({
  id: workItemId,
  collectionHint: "60项目"  // 或 "5x项目"、"卫数项目"等
});

// 上传时也支持关键词
await mcp__mcp-tfs-query__upload_attachment({
  id: workItemId,
  filePath: "过程文件/{需求号}/报告.md",
  collectionHint: "60项目"  // 可选
});
```

**集合自动识别**：

| 项目关键词 | 自动切换到集合 |
|-----------|---------------|
| 6.0项目、60项目 | WINNING-6.0 |
| 卫数项目、卫数 | WN_DataHis |
| 5.x项目、5x项目、HIS集合 | WN_HIS |
| 天津项目 | WN_TJ |
| VTE项目 | WN_Data_Platform |

## 评估方法：混合模式

1. **核心功能覆盖检查** - 从原始需求提取核心功能点，检查需求分析是否覆盖
2. **逐条对比分析** - 对比原始需求与需求分析的详细描述
3. **跨条线一致性检查** - 识别涉及的产品线，检查各条线功能是否覆盖
4. **跨条线需求关联评估** - 自动识别相关需求号，获取并对比相关需求

## 一致性分类

| 分类 | 符号 | 风险 |
|------|------|------|
| 一致 | ✅ | 无 |
| 偏离 | ⚠️ | 低/中/高 |
| 遗漏 | ❌ | 低/中/高 |
| 新增 | ➕ | 低/中/高 |
| 扩展 | 🔵 | 低 |

## TFS 字段引用

| 字段引用名 | 用途 |
|------------|------|
| System.Title | 需求标题 |
| System.Description | **原始需求内容** |
| Winning.Demand.Analysis | **需求分析结果** |
| System.AttachedFiles | 评估报告附件 |
| Winning.Product.Name | 产品名称（匹配功能清单） |
| System.Tags | 添加 AI-CHECK 标签 |
