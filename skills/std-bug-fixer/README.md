# Std Bug Fixer - Bug修复分析技能（增强版）

TFS Bug 分析和修复工具，提供智能代码定位、详细修复建议和 AI 自动修复功能。

## 功能特性

| 功能类别 | 检测项 |
|----------|--------|
| **TFS集成** | 从查询列表获取Bug、单个Bug分析 |
| **代码定位** | 自动映射到本地代码仓库、ripgrep搜索 |
| **修复建议** | 基于Bug类型生成详细修复方案（含代码示例） |
| **AI自动修复** | 自动创建分支、应用修复、提交推送 |
| **报告生成** | Markdown/Excel格式、优先级建议、工作量估算 |
| **Git工作流** | 分支管理（bugfix/#<BugID>）、提交、推送 |

## 环境要求

- Node.js >= 14
- TFS 2018 或 Azure DevOps Server
- ripgrep（推荐）或系统 grep（代码搜索功能）

## 安装依赖

```bash
cd skills/std-bug-fixer
npm install
```

可选依赖（Excel报告）：
```bash
npm install xlsx
```

## 使用方式

### 作为 WinAi-Skills 技能使用

#### 1. 分析单个Bug

```
请分析Bug 12345
```

#### 2. 从查询URL获取Bug列表

```
分析这个查询列表里的Bug: http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0/Public%20Query/_workitems?id=xxx&_a=query
```

#### 3. AI自动修复Bug

```
AI修复Bug 12345
```

### 命令行方式

```bash
# 初始化配置模板（首次使用）
node tools/main.mjs init-config

# 分析单个Bug
node tools/main.mjs bug 12345

# 从查询URL获取Bug
node tools/main.mjs query "查询URL"

# 启用代码定位
node tools/main.mjs query "查询URL" --enable-code-location

# AI自动修复
node tools/main.mjs fix 12345

# 批量AI修复
node tools/main.mjs fix-batch "查询URL"
```

## 配置说明

### 代码仓库映射配置

编辑 `config/code-repositories.json`：

```json
{
  "repositories": [
    {
      "name": "HIS系统",
      "localPath": "D:/Coding/his-system",
      "tfsProject": "HIS",
      "areaMapping": {
        "患者管理": "patient-management",
        "药品管理": "medicine-management"
      },
      "moduleKeywords": ["患者", "药品", "医嘱"],
      "techStack": ["java", "vue"],
      "basePackage": "com.winning.his",
      "pathPatterns": ["com/winning/his"],
      "type": "java"
    }
  ]
}
```

### AI修复配置

编辑 `config/ai-fix-config.json`：

```json
{
  "ai": {
    "provider": "claude",
    "model": "claude-opus-4-6"
  },
  "git": {
    "autoCommit": true,
    "autoPush": false,
    "branchTemplate": "fix/bug-{bugId}",
    "commitTemplate": "fix: [Bug {bugId}] {title}\n\nAuto-generated fix for bug {bugId}"
  }
}
```

## Git工作流

AI 自动修复遵循完整的 Git 工作流：

| 步骤 | 操作 | 格式 |
|------|------|------|
| **1. 创建分支** | 修复前自动创建 | `fix/bug-12345` |
| **2. 提交代码** | 修复后提交 | `fix: [Bug 12345] 修复标题` |
| **3. 推送远程** | 可选自动推送 | `origin/fix/bug-12345` |

## 命令选项

### 基础选项

| 选项 | 说明 |
|------|------|
| `--max <数量>` | 最多获取的Bug数量 |
| `--output <路径>` | 输出报告路径 |
| `--format <格式>` | 报告格式 (markdown/excel) |
| `--batch <数量>` | 批量获取时的每批数量 |

### 增强选项

| 选项 | 说明 |
|------|------|
| `--enable-code-location` | 启用代码定位功能 |
| `--enable-fix-suggestions` | 启用详细修复建议 |
| `--use-tfs-git` | 使用TFS Git仓库映射（推荐） |
| `--repo-config <路径>` | 自定义仓库配置文件路径 |

### TFS集成选项（默认开启）

| 选项 | 说明 |
|------|------|
| `--add-tag` | 添加AI-BUG-FIX标记到TFS（默认：自动添加） |
| `--no-tag` | 禁止添加AI标记 |
| `--upload-to-tfs` | 上传分析报告到TFS（默认：自动上传） |
| `--no-upload-to-tfs` | 禁止上传报告 |

### AI修复选项

| 选项 | 说明 |
|------|------|
| `--dry-run` | 仅生成修复计划，不实际应用 |
| `--no-backup` | 不创建备份文件 |
| `--no-verify` | 跳过修复验证 |
| `--no-commit` | 不自动创建Git提交 |
| `--no-push` | 不自动推送到远程 |

## 输出示例

### 报告结构

```markdown
# Bug修复分析报告

## 📋 报告信息
- **Bug数量**: 250个
- **TFS集合**: WINNING-6.0

## 📊 统计概览
| 类别 | 数量 | 占比 |
|------|------|------|
| 代码质量 | 85 | 34.0% |
| 性能问题 | 62 | 24.8% |

## 🎯 修复优先级建议
### P0 - 8个
- [1001] SQL注入漏洞 (~8h)
```

## 项目结构

```
std-bug-fixer/
├── SKILL.md              # 技能定义文件
├── README.md             # 使用文档
├── config/               # 配置目录
│   ├── ai-fix-config.template.json
│   ├── bug-fixer-config.template.json
│   └── code-repositories.template.json
├── tools/               # 工具模块
│   ├── main.mjs                 # 主入口
│   ├── tfs-bug-client.mjs       # TFS客户端
│   ├── bug-analyzer.mjs          # Bug分析器
│   ├── code-repository-mapper.mjs # 代码仓库映射
│   ├── code-searcher.mjs          # 代码搜索
│   ├── fix-suggestion-generator.mjs # 修复建议生成
│   ├── ai-fix-engine.mjs          # AI修复引擎
│   ├── git-integration.mjs         # Git集成
│   ├── report-generator.mjs        # 报告生成器
│   └── ...更多工具模块
├── references/           # 参考资源
├── templates/            # 模板文件
├── reports/              # 报告输出
└── tests/                # 测试目录
```

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-03-03 | 新增Git工作流、默认上传和打标签 |
| 1.0.0 | 2026-02-27 | 初始版本 |

## 维护者

- 团队：平台团队
- 作者：z_tf <z_tf@winning.com.cn>
