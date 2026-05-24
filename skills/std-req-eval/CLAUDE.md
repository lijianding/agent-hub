# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 技能概述

`std-req-eval` 是一个客户需求合理性评估技能，用于与现场实施需求沟通时分析医院提出的个性化需求是否合理。核心目的是为拒绝现场个性化需求提供有利支撑。

**核心特性**：
- 人机协同模式：评估完成后需要用户确认后才上传到 TFS
- 使用标签 `AI-EVAL` 标识已评估的需求
- 支持跨集合查询和上传
- 采用五维评估框架（需求合理性、必要性、兼容性、完整性、业务相关性）

## 与其他技能的标签区分

| 技能 | 标签 | 模式 |
|------|------|------|
| std-req-eval | AI-EVAL | 人机协同 |
| std-req-conscheck | AI-CHECK | 人机协同 |
| std-req-conscheck-WINMATRIX | AI-CHECK-WINMATRIX | 全自动化 |

**评估流程**：
1. 正向评估：先进行客观的五维评估，给出合理结论
2. 审慎评估（可选）：如评估发现属于个性化需求或工作流改造较大的情况，可提供审慎评估支撑

## 核心概念

### 五维评估框架

| 维度 | 核心问题 | 通过标准 |
|------|----------|----------|
| 1. 需求合理性 | 需求本质是什么？客户为什么提出？ | ≥3分 |
| 2. 需求必要性 | 是否需要开发？有无替代方案？ | ≥3分 |
| 3. 现有功能兼容性 | 能否在现有功能上迭代？ | ≥3分 |
| 4. 新功能完整性 | 功能描述是否完整明确？ | ≥3分 |
| 5. 业务相关性 | 涉及哪些业务条线？ | 明确界定 |

### 需求分级（S/A/B/C）

- **S级**：合规安全红线（患者安全、法规合规、评审硬指标）- 不可拒绝，1个工作日
- **A级**：战略性需求（公司战略、市场推广、核心业务阻断）- 3个工作日
- **B级**：核心业务需求（影响核心业务流程、用户高频使用）- 5个工作日
- **C级**：一般优化需求（效率提升、体验优化）- 可战略性放弃

### S级需求保护机制

对涉及以下内容的需求，系统提醒**不推荐拒绝**：患者身份识别、双人核对、CA签名、病历完整性、用药安全、手术安全、输血安全、检查检验危急值、电子病历评级、互联互通测评、三甲复审。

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
| Winning.Product.Name | 产品名称（匹配功能清单） |
| System.Tags | 添加 AI-EVAL 标签 |

## 输出目录规则

**所有输出文件必须生成在当前工作目录下**，禁止使用绝对路径或 `~/` 用户目录：

```
当前工作目录/
└── 过程文件/
    └── {需求号}/
        └── {需求号}_需求评估报告_{YYYY-MM-DD}.md
```

## 工具使用

### 上传需求评估报告到 TFS

**使用 MCP 服务直接上传**：

```javascript
// 1. 更新标签
await mcp__mcp-tfs-query__update_work_item({
  id: workItemId,
  updates: {
    "System.Tags": "AI-EVAL"
  },
  comment: "AI需求合理性评估完成"
});

// 2. 上传附件
await mcp__mcp-tfs-query__upload_attachment({
  id: workItemId,
  filePath: "过程文件/{需求号}/{需求号}_需求评估报告_{YYYY-MM-DD}.md",
  comment: "AI需求合理性评估报告"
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

## 工具脚本（备选方案）

### TFS数据获取

**注意**：以下脚本已弃用，推荐使用 MCP 服务。

```bash
# 获取单个工作项（备选）
node tools/get-tfs-workitem.mjs <需求号>

# 批量获取工作项（备选）
node tools/get-tfs-workitems.mjs <需求号1>,<需求号2>,<需求号3>
```

### 功能清单查找

```bash
# 通过产品名称查找功能清单
node tools/find-feature-list.mjs <产品名称> [项目名称]
```

**查找优先级**：项目本地-功能清单目录 → 项目本地-docs → 项目本地-根目录 → 技能包内置

### TFS数据上传（备选方案）

**注意**：推荐使用 MCP 服务 `mcp-tfs-query` 进行上传操作。以下脚本保留作为备选方案。

```bash
# 基本用法（备选）
node tools/upload-eval-to-tfs.mjs <工作项ID> <报告路径>

# 完整用法（备选）
node tools/upload-eval-to-tfs.mjs 1445554 "./report.md" --state "已评估" --tags "AI-EVAL,已确认"
```

## 参考文档结构

```
references/
├── evaluation-criteria.md     # 评估标准（S/A/B/C分级、五维5分制评估）
├── essence-analysis.md         # 需求本质分析指南（真实需求/伪需求/设计漏洞识别）
├── s-level-process.md          # S级需求快速通道流程
├── cross-line-coordination.md  # 跨条线协调机制
├── requirement-status.md       # 需求状态跟踪机制
├── policies-summary.md         # 医疗政策核心要点
└── feature-list-guide.md       # 功能清单使用指引
```

## 报告模板

- `templates/evaluation-report.md` - 完整报告模板（复杂需求，全五维评估）
- `templates/evaluation-report-simple.md` - 简化报告模板（简单需求，核心三维评估）

## 评估工作流程

```
需求获取 → 复杂度预判 → 正向评估（五维评估）
                    ↓
            判断是否触发审慎评估条件
                    ↓
        ┌───────────┴───────────┐
        ↓                       ↓
    S级需求              非S级需求
        ↓                       ↓
  提醒不推荐拒绝        询问产品经理
                  ┌──────────┴──────────┐
                  ↓                     ↓
              需要审慎评估           不需要
                  ↓                     ↓
          生成审慎评估报告         保持当前评估结论
      （依据+话术+替代方案）
                  ↓
            报告确认交互
                  ↓
        上传TFS / 本地保存
```

## 触发审慎评估的条件

- 个性化需求：需求合理性≤3分，且场景非通用
- 工作流改造大：涉及模块≥4个，或开发工时≥10人天
- 功能重复：与现有功能重叠度≥70%
- 性价比低：使用频率低，开发成本高
- 需求必要性低：需求必要性≤2分

## 文件保存规范

所有生成的文件必须保存到当前项目目录下：

| 文件类型 | 保存路径 |
|---------|---------|
| 评估报告 | `./过程文件/{需求号}/{需求号}_需求评估报告_{YYYY-MM-DD}.md` |
| 审慎评估支撑 | `./过程文件/{需求号}/{需求号}_审慎评估支撑_{YYYY-MM-DD}.md` |
| 临时文件 | `./过程文件/{需求号}/` |

**重要**：使用 `./` 开头表示当前项目根目录，禁止使用绝对路径。

## TFS 配置依赖

本技能通过 MCP 服务 `mcp-tfs-query` 直接访问 TFS：
- MCP 服务由 `mcp-tfs-query` 提供
- 配置文件：`tfs2018-integration/config/tfs-config.json`
- 首次使用需配置 PAT 令牌（通过 MCP 服务配置）

**注意**：以下脚本保留作为备选方案，依赖 `std-req-analysis` 技能的 MCP TFS 客户端进行 TFS 操作：

- 客户端路径：`std-req-analysis/mcp-tfs-upload/tfs-client.mjs`
- 支持的客户端：Claude Code (`~/.claude/skills/`)、CodeBuddy (`~/.codebuddy/skills/`)、Trae (`~/.trae/skills/`)
- 配置文件：客户端目录下的 `config.json`
