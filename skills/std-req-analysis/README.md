# std-req-analysis

**产品经理专家技能** - 为卫宁健康提供完整的需求分析、PRD设计和原型设计工作流。

## 简介

`std-req-analysis` 是一个 Claude Code 技能包，专门用于产品需求分析和设计。它提供六阶段渐进式工作流，从需求评估到TFS上传，完整覆盖产品经理的日常工作流程。

**核心特性**：
- 集成 TFS 2018 工作项管理，支持跨集合查询
- 内置五维需求评估框架（5分制），与 std-req-eval 评估标准保持同步
- 自动匹配功能清单，判断重复需求
- 支持 Vue 组件原型和高保真前端原型
- 完整的文档输出模板和规范
- 强制人工确认原则（功能清单未找到时必须用户确认）

## 触发关键词

当您提到以下关键词时，本技能会自动触发：

- 产品经理、需求分析、需求评估
- 功能需求、PRD、原型设计
- 客户需求、TFS 工作项、工作项 ID、需求号

## 快速开始

### 前置要求

1. **配置 MCP 服务**（首次使用）：
   - 在 `.mcp.json` 文件中添加 `mcp-tfs-query` 服务配置：

   ```json
   {
     "mcpServers": {
       "mcp-tfs-query": {
         "type": "stdio",
         "command": "node",
         "args": [
           "D:\\winning\\mcp\\mcp-tfs-query\\index.js"
         ],
         "cwd": "D:\\winning\\mcp\\mcp-tfs-query",
         "env": {}
       }
     }
   }
   ```

2. **配置 TFS 认证**：
   - 在 `mcp-tfs-query/config.json` 中配置 PAT 令牌：

   ```json
   {
     "serverUrl": "http://tfs2018-web.winning.com.cn:8080/tfs/",
     "pat": "你的PAT令牌"
   }
   ```

3. **获取 PAT 令牌**：
   - 登录 TFS: http://tfs2018-web.winning.com.cn:8080/tfs/
   - 用户头像 → 安全 → +添加 → 个人访问令牌
   - 选择权限：工作项(读取、管理)、代码(读取)

### 基本使用

```
用户：帮我分析一下需求 1445554

技能将自动执行：
1. 从 TFS 获取工作项内容
2. 执行五维需求评估
3. 生成评估报告
4. 询问下一步操作...
```

## 六阶段工作流

| 阶段 | 名称 | 输出文件 | 说明 |
|------|------|----------|------|
| 0 | TFS 需求获取 | - | 从 TFS 获取工作项（可选） |
| 1 | 需求评估 | `01_需求合理性评估报告.md` | 使用内置五维评估框架 |
| 2 | 需求补充 | 更新评估报告 | 确认待澄清问题 |
| 3 | 需求PRD设计 | `02_功能需求.md` | 完整功能需求文档 |
| 4 | 原型设计 | `03_原型说明.md` + Vue组件 | 三种原型风格可选 |
| 5 | TFS分析 | `04_TFS需求分析.md` | TFS格式需求分析 |
| 6 | TFS上传 | 更新工作项+附件 | 可选步骤 |

**输出路径**：所有文件生成在当前工作目录下的 `过程文件/[需求号]/` 目录

详细流程说明：[references/workflow-guide.md](references/workflow-guide.md)

## 原型设计选项

阶段 4 支持三种原型设计风格：

| 选项 | 风格 | 输出 | 适用场景 |
|------|------|------|----------|
| WinDesign 风格 | 企业规范 | Vue 组件 | 产品开发、技术评审 |
| 高保真前端 | 独特视觉 | HTML 文件 | 售前演示、客户汇报 |
| Pencil 绘制 | 快速草图 | .pen 文件 | 快速确认、设计讨论 |

## 功能清单匹配

本技能支持自动匹配已有功能清单，用于：
- **阶段1（需求评估）**：判断需求是否为重复需求或已实现功能
- **阶段3（需求PRD设计）**：参考现有功能设计，保持一致性

### 查找优先级

| 优先级 | 查找位置 | 说明 |
|--------|----------|------|
| 1 | 当前工作目录 `./功能清单/` | 项目本地功能清单（优先） |
| 2 | 当前工作目录 `./docs/` | 项目文档目录 |
| 3 | 当前工作目录根目录 | 项目根目录 |
| 4 | 技能包内置 `projects/` | 技能包内置清单（备用） |
| 5 | 用户手动指定 | 兜底方案 |

### 强制人工确认

功能清单未找到时，必须使用 `AskUserQuestion` 让用户明确选择：
- 选项1：指定功能清单文件路径
- 选项2：确认无功能清单，继续后续操作

**禁止**：不得自动跳过或由 AI 自行决定继续

## TFS 集成

### 支持的 TFS 集合

| 项目关键词 | 集合名称 | 说明 |
|-----------|----------|------|
| 6.0项目、60项目 | WINNING-6.0 | 6.0 产品线（默认） |
| 5x项目、5.x项目 | WN_HIS | 5.x HIS 产品线 |
| 天津项目、TJ项目 | WN_TJ | 天津项目 |
| VTE项目、卫数项目、卫数 | WN_Data_Platform | 数据平台项目 |
| 数据his项目 | WN_DataHis | 数据HIS项目 |

### MCP 服务依赖

本技能通过 `mcp-tfs-query` MCP 服务进行 TFS 操作：

- 获取工作项：`mcp__mcp-tfs-query__get_work_item`
- 批量获取：`mcp__mcp-tfs-query__get_work_items`
- 列出附件：`mcp__mcp-tfs-query__list_attachments`
- 下载附件：`mcp__mcp-tfs-query__download_attachments`
- 上传附件：`mcp__mcp-tfs-query__upload_attachments`
- 更新字段：`mcp__mcp-tfs-query__update_work_item`
- 更新需求分析：`mcp__mcp-tfs-query__update_demand_analysis`

### 跨集合查询示例

```
指定集合查询：
WINNING-6.0:1477322
WN_HIS:1477322
```

## 输出文件结构

```
当前工作目录/
└── 过程文件/
    └── [需求号]/                    # 如：1445554 或 20260228
        ├── [需求号]_需求设计_01_需求合理性评估报告.md
        ├── [需求号]_需求设计_02_功能需求.md
        ├── [需求号]_需求设计_03_原型说明.md    # 可选
        └── [需求号]_需求设计_04_TFS需求分析.md
```

## 参考文档

| 文档 | 内容 |
|------|------|
| [workflow-guide.md](references/workflow-guide.md) | 六阶段详细流程、页面布局示例 |
| [templates.md](references/templates.md) | 输出文档模板 |
| [vue-component-templates.md](references/vue-component-templates.md) | Vue 组件模板库 |
| [technical-specs.md](references/technical-specs.md) | WinDesign 技术规范 |
| [faq.md](references/faq.md) | 常见问题与解决方法 |
| [exception-handling.md](references/exception-handling.md) | 异常处理指南 |

### 评估标准文档

本技能内置评估标准文档，与 `/std-req-eval` 技能保持同步：

| 文档 | 内容 |
|------|------|
| [evaluation-standard.md](references/evaluation-standard.md) | 五维评估详细评分标准 |
| [essence-analysis.md](references/essence-analysis.md) | 需求本质分析方法 |
| [s-level-process.md](references/s-level-process.md) | S级需求快速通道 |
| [cross-line-coordination.md](references/cross-line-coordination.md) | 跨条线协调机制 |
| [feature-list-guide.md](references/feature-list-guide.md) | 功能清单使用指引 |

## 工具脚本

| 工具 | 用途 | 调用方式 |
|------|------|----------|
| `find-feature-list.mjs` | 查找功能清单 | `node tools/find-feature-list.mjs <产品名称> [项目名称]` |
| `setup-viewer-path.mjs` | 配置原型查看器路径 | `node tools/setup-viewer-path.mjs get\|set\|search` |
| `check-pencil-mcp.js` | 检查 Pencil 环境 | `node scripts/check-pencil-mcp.js` |

## 常见问题

### Q: 评估标准文档在哪里？

A: 评估标准文档已内置到本技能 `references/` 目录，与 `/std-req-eval` 技能保持同步。

### Q: 功能清单未找到怎么办？

A: 技能会弹出 `AskUserQuestion` 让您选择：
1. 手动指定功能清单文件路径
2. 确认无功能清单，继续后续操作

### Q: TFS 上传失败怎么办？

A: 检查以下几点：
1. PAT 令牌是否有效
2. 文件路径是否正确（使用相对路径）
3. 网络连接是否正常

更多问题请参考：[references/faq.md](references/faq.md)

## TFS 字段引用

| 字段引用名 | 字段标识符 | 用途 |
|------------|------------|------|
| System.Title | 标题 | 需求标题 |
| System.Description | 说明 | **原始需求内容** |
| System.WorkItemType | 工作项类型 | 需求/任务/Bug |
| System.State | 状态 | 当前状态 |
| Winning.Product.Name | 产品名称 | 用于匹配功能清单 |
| Winning.Module.name | 模块名称 | 用于匹配功能清单 |
| Winning.Demand.Analysis | 需求分析 | **需求分析结果（阶段5更新）** |
| System.Tags | 标签 | 添加 `AI-ANALYSIS` 标签（阶段6） |

## 版本历史

详见 [CHANGELOG.md](CHANGELOG.md)

### 最新更新

- 评估标准文档已内置到 `references/` 目录
- 阶段1 使用内置五维评估框架，不再依赖 `/std-req-eval` 技能调用
- 评估标准与 `/std-req-eval` 技能保持同步
- 增加强制人工确认原则（功能清单未找到时）

## 许可证

内部技能，仅供卫宁健康内部使用。

---

**维护者**：AI 产品团队
**最后更新**：2026-03-13
