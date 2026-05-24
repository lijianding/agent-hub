# Requirement Coverage Analyzer - 需求覆盖率分析技能

TFS 需求覆盖率分析工具，自动评估需求与代码的实现匹配度、业务逻辑匹配度和质量风险。

## 功能特性

| 功能类别 | 检测项 |
|----------|--------|
| **TFS集成** | 获取需求详情、子工作项、关联提交 |
| **代码发现** | 自动匹配本地仓库、智能路径解析 |
| **内容提取** | 代码变更、业务逻辑、函数调用、数据模型 |
| **语义分析** | LLM驱动的需求-代码语义匹配 |
| **质量扫描** | 集成 win-code-scanner 代码质量检查 |
| **报告生成** | Markdown/Excel 格式、多维评分 |
| **自动上传** | 报告自动上传到TFS需求附件 |
| **智能模式** | 快速模式（节省token）/深度模式（完整分析） |

## 环境要求

- Node.js >= 14
- TFS 2018 或 Azure DevOps Server
- Git（本地代码仓库访问）

## 安装依赖

```bash
cd skills/requirement-coverage-analyzer
npm install
```

可选依赖（Excel报告）：
```bash
npm install xlsx
```

## 使用方式

### 作为 WinAi-Skills 技能使用

#### 1. 分析单个需求

```
请分析需求 123456 的覆盖率
```

#### 2. 快速模式分析

```
快速分析需求 123456
```

#### 3. 指定仓库目录

```
分析需求 123456，仓库目录是 /data/git-repos
```

### 命令行方式

```bash
# 分析单个需求（深度模式，默认）
node tools/main.mjs analyze 123456

# 快速模式（节省token，跳过LLM质量评审）
node tools/main.mjs analyze 123456 --mode quick

# 指定仓库目录
node tools/main.mjs analyze 123456 --repos-dir /data/git-repos

# 生成 Excel 报告
node tools/main.mjs analyze 123456 --format excel

# 禁用自动上传报告
node tools/main.mjs analyze 123456 --no-upload
```

## 配置说明

### 首次配置

编辑 `config/default.json`：

```json
{
  "repos_root_dir": "/path/to/your/repos",
  "analysis": {
    "mode": "deep",
    "enable_llm_review": true
  },
  "report": {
    "auto_upload": true,
    "add_tag": true,
    "tag_format": "REQ-COVERAGE-{date}"
  }
}
```

### 仓库映射配置

编辑 `config/project-repo-mapping.json`：

```json
{
  "mappings": [
    {
      "project": "HIS",
      "repoPattern": "his-system",
      "branch": "master"
    }
  ]
}
```

## 分析模式

### 深度模式（默认）

完整的分析流程，包括：
- 完整代码内容提取
- LLM 质量评审
- 详细业务逻辑匹配
- Token 消耗：5,000-20,000

### 快速模式

节省 token 的轻量分析：
- 限制提取文件数量（最大20个）
- 限制提取数据量（每个文件最大500行）
- 跳过 LLM 质量评审
- Token 消耗：<1,000

## 评分维度

| 维度 | 权重 | 说明 |
|------|------|------|
| **业务逻辑匹配度** | 35% | 业务规则、流程、约束、映射、边界情况匹配 |
| **功能覆盖度** | 20% | 动词、实体、字段关键词匹配 |
| **代码质量** | 20% | 基于扫描规则的代码质量评分 |
| **测试完整性** | 15% | 测试文件、覆盖率 |
| **代码规模** | 10% | 代码规模合理性 |

## 命令选项

| 选项 | 说明 |
|------|------|
| `--mode <模式>` | 分析模式：quick（快速）/deep（深度） |
| `--repos-dir <路径>` | 仓库根目录 |
| `--format <格式>` | 报告格式：markdown/excel |
| `--output <路径>` | 输出报告路径 |
| `--no-upload` | 禁止自动上传报告到TFS |
| `--no-tag` | 禁止添加分析标记 |

## 输出示例

### 报告结构

```markdown
# 需求覆盖率分析报告

## 基本信息
- **需求ID**: 123456
- **标题**: 实现患者基本信息查询功能
- **状态**: 进行中

## 需求实现情况
- 关联提交: 12 个
- 变更文件: 28 个
- 代码行数: +1,245 / -89

## 匹配度评分
**综合评分**: 78/100

| 维度 | 得分 | 说明 |
|------|------|------|
| 业务逻辑匹配度 | 80/100 | 核心业务流程已实现 |
| 功能覆盖度 | 75/100 | 主要功能点已覆盖 |
| 代码质量 | 65/100 | 存在性能和安全问题 |
| 测试完整性 | 60/100 | 测试覆盖率不足 |
| 代码规模 | 85/100 | 代码规模合理 |

## 语义匹配分析

### 已实现功能
1. ✓ 患者基本信息查询
   - 实现: `PatientService.getPatientInfo()`
   - 置信度: 高

2. ✓ 患者列表分页查询
   - 实现: `PatientController.listPatients()`
   - 置信度: 高

### 未实现功能
1. ✗ 患者信息导出
   - 建议: 需要添加导出功能

## 代码质量问题

扫描 28 个文件，发现 8 个问题

### 严重 (2)
- 🔴 PERF-S017  N+1查询问题
  - 文件: `PatientRepository.java:45`
  - 建议: 使用 JOIN FETCH 或批量查询

- 🔴 SEC-B003   SQL注入风险
  - 文件: `PatientController.java:78`
  - 建议: 使用参数化查询

### 中等 (3)
- 🟡 PERF-L004  缺少索引
- 🟡 CODE-S002  重复代码
- 🟡 TEST-M001  缺少单元测试
```

## Git工作流

分析报告会自动上传到TFS需求附件，并添加 `REQ-COVERAGE` 标记。

## 项目结构

```
requirement-coverage-analyzer/
├── SKILL.md              # 技能定义文件
├── README.md             # 使用文档
├── package.json          # 依赖配置
├── config/               # 配置目录
│   ├── default.json                # 默认配置
│   └── project-repo-mapping.json   # 项目映射
├── data/                 # 数据存储
│   ├── raw/              # 原始数据
│   ├── processed/        # 处理后数据
│   └── cache/            # 缓存数据
├── references/           # 参考资源
│   └── scoring-weights.json       # 评分权重
├── scripts/              # 自动化脚本
│   ├── automation/       # 批量处理脚本
│   ├── deployment/       # 部署脚本
│   └── maintenance/      # 维护脚本
├── templates/            # 模板文件
│   └── report-template.md          # 报告模板
├── tests/                # 测试目录
│   ├── unit-tests/       # 单元测试
│   └── integration-tests/ # 集成测试
├── lib/                  # 工具库
│   └── smart-repo-finder.mjs       # 智能仓库查找
└── tools/                # 工具模块
    ├── main.mjs                      # 主入口
    ├── requirement-analysis-fetcher.mjs  # 需求获取
    ├── code-fetcher.mjs              # 代码提取
    ├── business-logic-extractor.mjs  # 业务逻辑提取
    ├── code-context-analyzer.mjs     # 代码上下文分析
    ├── matching-scoring.mjs          # 匹配评分
    ├── requirement-quality-reviewer.mjs # 质量评审
    ├── report-generator.mjs          # 报告生成
    ├── repo-discovery.mjs            # 仓库发现
    ├── local-repo-indexer.mjs        # 本地仓库索引
    └── dependency-resolver.mjs       # 依赖解析
```

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-03-04 | 添加快速模式、优化token消耗 |
| 1.1.0 | 2026-02-27 | 默认开启报告上传和打标签 |
| 1.0.0 | 2026-02-20 | 初始版本 |

## 维护者

- 团队：平台团队
- 作者：z_tf <z_tf@winning.com.cn>
