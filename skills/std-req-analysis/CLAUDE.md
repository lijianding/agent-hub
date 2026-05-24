# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is **std-req-analysis**, a Claude Code skill for product requirement analysis and design. It provides a six-stage workflow for requirement evaluation, PRD creation, prototype design, and TFS integration for 卫宁健康.

**Key Characteristics**:
- This is a **skill package**, not a typical application
- All content is in Chinese (documentation, templates, file names)
- Primary trigger: keywords like "产品经理", "需求分析", "PRD", "原型设计", "TFS 工作项", "需求号"

**Recent Updates (2026-03-04)**:
- Stage 1 now calls `/std-req-eval` skill (五维评估框架, 5分制)
- TFS integration supports multiple collections (WINNING-6.0, WN_HIS, WN_TJ, WN_Data_Platform)
- Added审慎评估 (cautious evaluation) feature for personalized requirements

## Architecture

### Six-Stage Workflow

| Stage | Name | Output File | Dependency |
|-------|------|-------------|------------|
| 0 | TFS 需求获取 | - | TFS 2018 |
| 1 | 需求评估 | `[需求号]_需求设计_01_需求合理性评估报告.md` | **/std-req-eval skill** |
| 2 | 需求补充 | Updated evaluation report | - |
| 3 | 需求PRD设计 | `[需求号]_需求设计_02_功能需求.md` | Feature list, templates |
| 4 | 原型设计 | Vue components + `[需求号]_需求设计_03_原型说明.md` | Pencil MCP, Vue templates |
| 5 | TFS分析 | `[需求号]_需求设计_04_TFS需求分析.md` | Templates |
| 6 | TFS上传 | Updated TFS work item + attachments | **mcp-tfs-query MCP** |

### Cross-Skill Dependencies

```
std-req-analysis (this skill)
├── calls /std-req-eval          (Stage 1: requirement evaluation, 五维5分制)
├── requires mcp-tfs-query MCP   (All TFS operations)
├── requires Pencil MCP server   (Stage 4: prototype design)
└── uses prototype-viewer        (Prototype preview)
```

### File Output Convention

**CRITICAL**: All output files must use `./` prefix to indicate current working directory:

```
./过程文件/[需求号]/[需求号]_需求设计_XX_阶段名称.md
```

- `过程文件/` directory is created in the current working directory
- **NEVER** use absolute paths (e.g., `C:/Users/...`)
- **NEVER** use `~/.claude/skills/...` for output files
- Current working directory = where the skill is invoked (`process.cwd()`)

## Tool Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `tools/find-feature-list.mjs` | Find feature list files by product name | `node tools/find-feature-list.mjs <产品名称> [项目名称]` |
| `tools/setup-viewer-path.mjs` | Configure prototype-viewer path | `node tools/setup-viewer-path.mjs get\|set\|search` |
| `scripts/check-pencil-mcp.js` | Check Pencil MCP environment | `node scripts/check-pencil-mcp.js` |

**Multi-Client Config Support** (`setup-viewer-path.mjs`):
- Searches for config in: `~/.claude/skills/`, `~/.codebuddy/skills/`, `~/.trae/skills/`, `技能目录/.claude/`
- Saves to first available location (prioritizes user home directory)

## Reference Documentation Structure

```
references/
├── workflow-guide.md         # Six-stage detailed workflow
├── templates.md              # Output document templates + TFS upload warnings
├── vue-component-templates.md # Vue component templates (Stage 4 required)
├── technical-specs.md        # WinDesign technical specs
├── win-design-next-docs.md   # WinDesign component docs
├── faq.md                    # Troubleshooting
├── exception-handling.md     # Exception handling
└── templates/
    └── prototype-template.html
```

**TFS Analysis Document Warnings** (`templates.md`):
- ❌ PROHIBITED: h1 headers, `---` separators, signatures, "三、实施建议" chapter
- ✅ REQUIRED: Start with `## 一、需求概述` (h2 header)

## MCP Server: mcp-tfs-query

本技能通过 MCP 服务 `mcp-tfs-query` 进行 TFS 操作。

**必需的 MCP 权限**：
- `mcp__mcp-tfs-query__get_work_item` - 获取单个工作项
- `mcp__mcp-tfs-query__get_work_items` - 批量获取工作项
- `mcp__mcp-tfs-query__list_attachments` - 列出工作项附件
- `mcp__mcp-tfs-query__download_attachments` - 下载附件
- `mcp__mcp-tfs-query__update_work_item` - 更新工作项字段（标签、状态）
- `mcp__mcp-tfs-query__upload_attachment` - 上传附件
- `mcp__mcp-tfs-query__upload_attachments` - 批量上传附件

**集合自动识别**：

| 项目关键词 | 自动切换到集合 |
|-----------|---------------|
| 6.0项目、60项目 | WINNING-6.0 |
| 卫数项目、卫数 | WN_DataHis |
| 5.x项目、5x项目、HIS集合 | WN_HIS |
| 天津项目 | WN_TJ |
| VTE项目 | WN_Data_Platform |

**跨集合查询示例**：

```javascript
// 查询工作项
await mcp__mcp-tfs-query__get_work_item({
  id: workItemId,
  collectionHint: "60项目"  // 可选
});

// 上传附件
await mcp__mcp-tfs-query__upload_attachments({
  id: workItemId,
  filePaths: ["文件1", "文件2"],
  comment: "注释"
});
```

**ID 冲突处理**：

当同一个工作项ID在多个集合中都存在时：
- 返回第一个匹配的工作项
- 在 `_conflicts` 字段中列出所有存在该ID的集合
- 提示用户使用 `collectionHint` 参数指定集合

## Important Constraints

### Mandatory Feature List Selection (强制人工确认原则)

When feature list is NOT found, **MUST** use `AskUserQuestion` with:
- 选项1: Specify feature list file path
- 选项2: Confirm no feature list, continue

**Prohibited**:
- ❌ Automatically skip when not found
- ❌ AI decides "无法判断" independently
- ❌ Continue without explicit user selection

### Stage 1 Skill Call Failure Handling

If `/std-req-eval` skill call fails:
1. **TERMINATE** the workflow immediately
2. Output error message asking user to install the skill
3. **DO NOT** attempt alternative evaluation methods
4. **DO NOT** continue to subsequent stages

**Error Message Format**:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❌ 技能调用失败
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

阶段1需求评估依赖 /std-req-eval 技能，但该技能未能成功调用。

【解决方案】
方式1：通过技能市场安装
方式2：手动安装到 ~/.claude/skills/std-req-eval/

【流程已终止，请解决技能安装问题后重试】
```

### Stage 4 Vue Component Generation

**MUST**:
1. Read `references/vue-component-templates.md` first
2. Generate code based on templates (never free-form)
3. Output to `prototype-viewer/src/prototypes/[需求号]/`

### Prototype File Handling (.pen files)

Pencil-generated `.pen` files are in-memory state:
- **MUST** prompt user to manually save
- **DO NOT** attempt automatic save
- **DO NOT** assume file location

### Configuration File Safety Warning

**⚠️ CRITICAL WARNING** - Modifying `C:\Users\51768\.claude.json`:

Before making ANY changes to the Claude Code configuration file, **MUST**:

1. **Backup the file first**: Always create a copy before editing
2. **Preserve `mcpServers` section**: **NEVER** delete the entire `mcpServers` configuration node
   - Deleting `mcpServers` will break MCP server integrations (pencil, mcp-tfs-query, etc.)
   - This skill depends on: `pencil`, `mcp-tfs-query`, `mcp-tfs-upload`, `web-reader`
3. **Valid edits only**:
   - ✅ Adding a new MCP server (append to `mcpServers` object)
   - ✅ Modifying an existing MCP server's `command` or `args`
   - ❌ **PROHIBITED**: Deleting entire `mcpServers` node
   - ❌ **PROHIBITED**: Removing required MCP servers that this skill depends on

**Example safe edit** (adding a new server):
```json
{
  "mcpServers": {
    "existing-server": { ... },
    "new-server": {
      "command": "node",
      "args": ["path/to/server.js"]
    }
  }
}
```

**If `mcpServers` is accidentally deleted**:
- MCP tools will become unavailable
- Skill will fail at Stage 4 (prototype design requires Pencil MCP)
- Skill will fail at Stage 6 (TFS upload requires mcp-tfs-query)

## TFS Integration

本技能通过 **MCP 服务 `mcp-tfs-query`** 进行 TFS 操作：
- 所有 TFS 操作通过 MCP 服务完成
- 配置位置：MCP 服务配置文件
- **支持跨集合查询和上传**（5个 TFS 集合）

**Multi-Collection Support** (2026-03-04新增):

| Collection | Projects | Description |
|------------|----------|-------------|
| WINNING-6.0 | 30 | 6.0 产品线 |
| WN_HIS | 60 | 5.x HIS 产品线 |
| WN_TJ | 10 | 天津研发团队 |
| WN_Data_Platform | - | 数据中台 (仅VTE) |
| WN_DataHis | 51 | 卫数项目集合 |

**集合自动识别**：

| 项目关键词 | 自动切换到集合 |
|-----------|---------------|
| 6.0项目、60项目 | WINNING-6.0 |
| 卫数项目、卫数 | WN_DataHis |
| 5.x项目、5x项目、HIS集合 | WN_HIS |
| 天津项目 | WN_TJ |
| VTE项目 | WN_Data_Platform |

**Switch Collection**: Use `collectionHint` parameter in MCP calls:
```javascript
mcp__mcp-tfs-query__get_work_item({
  id: workItemId,
  collectionHint: "60项目"  // 或 "5x项目"、"卫数项目"等
})
```

## /std-req-eval Skill Integration

Stage 1 calls `/std-req-eval` for requirement evaluation:

**Evaluation Framework**:
- 五维评估 (5 dimensions): 需求合理性, 需求必要性, 现有功能兼容性, 新功能完整性, 业务相关性
- 5分制 scoring (each dimension 1-5 points)
- 需求分级 (S/A/B/C classification)

**审慎评估 (Cautious Evaluation)** - Optional feature:
- Triggers when: 个性化需求, 工作流改造大, 功能重复, 性价比低
- Provides: 支撑依据, 风险提示, 替代方案, 沟通话术
- **S级需求保护**: Does NOT trigger for compliance/safety requirements

**S-Level Keywords** (auto-identified):
- 患者身份识别, 双人核对, CA签名
- 病历完整性, 用药安全, 手术安全
- 输血安全, 检查检验危急值
- 电子病历评级, 互联互通测评, 三甲复审

## Path Resolution Priority

本地工具脚本搜索顺序：
1. `./` (current working directory)
2. `~/.claude/skills/...` (Claude Code)
3. `~/.codebuddy/skills/...` (CodeBuddy)
4. `~/.trae/skills/...` (Trae)
