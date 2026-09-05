---
name: this-rag
description: >-
  THIS 医院信息系统分层混合 Graph-RAG 知识检索系统。包含 13 个业务域、838 个子项目、17,129 篇 Markdown 知识文档、1500+ 数据底座表及 14.4 万语义切块索引。
  当需要查询 HIS 业务规则、出入院/门诊挂号/收费/药房药库逻辑、数据表读写影响面、存储过程、Delphi 代码调用图谱或回归测试规约时调用。
---

# THIS_LLM_Wiki Graph-RAG 知识检索指南

## 1. 知识库概述
- **根路径**: `/Users/mac/agent-hub/rag/THIS_LLM_Wiki/THIS`
- **索引规模**: 17,129 篇核心 Markdown 文档，144,346 个语义切块，114,379 个 Term 倒排索引
- **核心能力**:
  1. **混合语义检索（BM25 + 向量）**：快速定位业务产品规则、系统配置、技术架构文档
  2. **数据底座实体穿透（Entity Engine）**：查询数据表的跨项目读写关联（如 `SF_BRJSK` 读/写项目）
  3. **代码图谱穿透（Graph Engine）**：查询 Delphi/SQL AST、符号声明、Callers/Callees 调用链
  4. **过程级 SQL 矩阵**：查询指定项目内各个函数/过程涉及的数据库表
  5. **AI 研发上下文合成（Context Synthesis）**：一键生成需求关联项目、核心文档、读写表、回归测试矩阵与工程规约

---

## 2. 调用方式

### 方式一：MCP Server 工具调用（推荐）
MCP Server 名称: `THIS_LLM_Wiki`（已在 `~/.gemini/config/mcp_config.json` 中配置）

| 工具名称 | 功能说明 | 核心参数 |
|---|---|---|
| `kb_search_docs` | 混合检索 HIS 业务与技术文档 | `query` (必填), `top_k` (默认5), `domain` (可选), `doc_type` (可选) |
| `kb_query_table_impact` | 查询数据库表的项目读写影响面 | `table_name` (必填) |
| `kb_query_code_graph` | 查询项目代码调用图谱与 AST 符号证据 | `project` (必填), `symbol` (必填) |
| `kb_query_routine_sql` | 查询过程级 SQL 读写矩阵 | `project` (必填), `table` (可选), `routine` (可选) |
| `kb_get_regression_plan` | 获取项目回归测试检查清单与影响规则 | `project` (必填) |
| `kb_synthesize_context` | 一键合成多层 AI 研发上下文 | `requirement` (必填) |

### 方式二：CLI 命令行直接调用
当 MCP 未连接或在终端操作时，直接执行 CLI：

```bash
# 1. 混合检索文档
python3 /Users/mac/agent-hub/rag/THIS_LLM_Wiki/cli/cli.py search "<关键词>" --top-k 5

# 2. 业务域精确过滤
python3 /Users/mac/agent-hub/rag/THIS_LLM_Wiki/cli/cli.py search "<关键词>" --domain "41 出入院管理" --top-k 5

# 3. 查询数据表读写影响面
python3 /Users/mac/agent-hub/rag/THIS_LLM_Wiki/cli/cli.py table "<表名>"

# 4. 查询代码调用图谱
python3 /Users/mac/agent-hub/rag/THIS_LLM_Wiki/cli/cli.py graph "<项目名>" "<符号名>"

# 5. 一键合成 AI 研发上下文
python3 /Users/mac/agent-hub/rag/THIS_LLM_Wiki/cli/cli.py synthesize "<需求描述>"
```

### 方式三：知识库直接读取
直接浏览或检索 `/Users/mac/agent-hub/rag/THIS_LLM_Wiki/THIS/` 下的 Markdown 文档：
- `11 门诊预约/`
- `21 门诊挂号/`
- `31 门诊收费/`
- `41 出入院管理/`
- `51 系统配置/`
- `61 公共模块/`
- `71 医技收费/`
- `81 药库系统/`
- `82 中心药房/`
- `83 门诊药房/`
- `数据实体/`
- `知识地图.md`
