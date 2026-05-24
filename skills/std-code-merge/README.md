# Std Code Merge - TFS 代码合并技能

TFS 代码合并工具，帮助研发人员智能合并需求代码到新任务分支。

## 功能特性

| 功能类别 | 检测项 |
|----------|--------|
| **需求查询** | 查询 TFS 需求详情、关联任务和 Bug |
| **代码查找** | 在指定分支查找任务和 Bug 关联的代码提交 |
| **分支管理** | 源分支和目标分支选择、功能分支创建 |
| **智能合并** | 代码变更提取、冲突处理、模块重定位 |
| **标记管理** | 自动添加 AI-MERGE 标记到 TFS 工作项 |
| **合并报告** | 生成详细的合并完成报告 |

## 环境要求

- Node.js >= 14
- TFS 2018 或 Azure DevOps Server
- Git（本地代码仓库访问）
- TFS 集成技能依赖

## 安装依赖

```bash
cd skills/std-code-merge
npm install
```

## 使用方式

### 作为 WinAi-Skills 技能使用

#### 1. 合并需求到新任务

```
合并需求 123456 到新任务 789012
```

#### 2. 代码合并

```
代码合并需求 123456，新任务 789012
```

### 命令行方式

#### 查询合并信息

```bash
# 查询需求详情和任务父级ID
node tools/query-merge-info.mjs <需求号> <新任务号> [项目名称]

# 示例
node tools/query-merge-info.mjs 1144995 1485439 WiNEX-Inpatient-2
```

#### 查找需求代码

```bash
# 在项目目录中执行（需要在 Git 仓库内）
node tools/find-demand-code.mjs <需求号> [分支]

# 示例
node tools/find-demand-code.mjs 1205924 origin/sr-rc
node tools/find-demand-code.mjs 1205924 HEAD
```

#### 添加工作项标记

```bash
# 添加 AI-MERGE 标记
node tools/add-work-item-tag.mjs <工作项ID> "AI-MERGE"

# 示例
node tools/add-work-item-tag.mjs 1485197 "AI-MERGE"
```

#### 批量添加标记

```bash
# 批量为多个工作项添加标记
node tools/batch-add-tag.mjs <标记名>

# 示例
node tools/batch-add-tag.mjs "AI-MERGE"
```

## 工作流程

### 完整合并流程

```
用户输入
    ↓
0. 解析参数（需求号 + 新任务号）
    ↓
1. 查询合并信息（需求详情 + 任务父级ID）
    ↓
2. 选择源分支和目标分支
    ↓
3. 查找源分支中的有效代码
    ↓
4. 分析并创建功能分支
    ↓
5. 合并代码（处理冲突）
    ↓
6. 处理模块移动和重构
    ↓
7. 提交代码（#[新任务号] 前缀）
    ↓
8. 推送分支到远程
    ↓
9. 添加 AI-MERGE 标记
    ↓
10. 生成合并报告
```

## 配置说明

### TFS 配置

编辑 `config/tfs-config.json`：

```json
{
  "url": "http://tfs2018-web.winning.com.cn:8080/tfs/",
  "collection": "WINNING-6.0",
  "project": "WiNEX-Inpatient-2",
  "pat": "your-pat-token"
}
```

## 工具说明

| 工具 | 功能 |
|------|------|
| `query-merge-info.mjs` | 查询需求详情和任务父级ID |
| `find-demand-code.mjs` | 查找需求下的代码提交 |
| `query-demand-parent-id.mjs` | 查询需求父级工作项ID |
| `add-work-item-tag.mjs` | 添加工作项标记 |
| `batch-add-tag.mjs` | 批量添加标记 |

## 输出示例

### 查询合并信息

```json
{
  "requirement": {
    "id": "1144995",
    "title": "实现患者基本信息查询功能",
    "status": "进行中",
    "project": "WiNEX-Inpatient-2"
  },
  "tagTargetId": "1485197",
  "newTaskId": "1485439"
}
```

### 查找代码提交

```json
{
  "requirement": {
    "id": "1205924",
    "title": "优化查询性能",
    "status": "已关闭"
  },
  "tasks": [
    {"id": "1009242", "title": "添加索引", "status": "已关闭"},
    {"id": "1113006", "title": "优化查询语句", "status": "已关闭"}
  ],
  "commits": [
    {
      "hash": "abc123",
      "message": "#1009242 添加索引",
      "author": "张三",
      "date": "2026-03-01",
      "files": ["PatientService.java", "PatientRepository.java"]
    }
  ]
}
```

## 成功经验

### 合并任务的正确方法

1. **只查询需求下的任务和 Bug 关联的 PR**
2. **提取 PR 中的核心代码变更**
3. **在 feature 分支上手动应用变更**
4. **遇到冲突时只应用任务需要的部分**

### 关键要点

- ✅ 只查询和合并任务|Bug 相关的 PR
- ✅ 提取 PR 中与任务|Bug 直接相关的文件变更
- ✅ 避免合并大范围的重构代码
- ✅ 手动应用具体的代码变更
- ✅ 保持代码简洁，只包含功能性变更

### 重要说明

- **只需要合并代码逻辑，不要调整格式**
- 不要修改空行、缩进、换行符等格式相关的改动
- 格式调整会影响代码对比，导致无法正确验证合并是否正确
- 只保留功能性的代码变更

## 命令选项

| 选项 | 说明 |
|------|------|
| `<需求号>` | 要合并的需求 ID |
| `<新任务号>` | 目标任务 ID（用于创建分支和提交前缀） |
| `[项目名称]` | 可选，指定 TFS 项目名称 |
| `[分支]` | 可选，指定要查询的 Git 分支 |

## 项目结构

```
std-code-merge/
├── SKILL.md              # 技能定义文件
├── README.md             # 使用文档
├── config/               # 配置目录
│   └── tfs-config.json   # TFS 配置
├── data/                 # 数据存储
│   ├── raw/              # 原始数据
│   ├── processed/        # 处理后数据
│   └── cache/            # 缓存数据
├── examples/             # 示例文件
│   └── optimized-merge-example.md
├── references/           # 引用目录
│   └── resources/        # 资源定义
├── scripts/              # 自动化脚本
│   ├── automation/       # 批量处理脚本
│   ├── deployment/       # 部署脚本
│   └── maintenance/      # 维护脚本
├── tests/                # 测试目录
│   ├── unit-tests/       # 单元测试
│   └── integration-tests/ # 集成测试
└── tools/                # 工具模块
    ├── query-merge-info.mjs          # 查询合并信息
    ├── find-demand-code.mjs          # 查找需求代码
    ├── query-demand-parent-id.mjs    # 查询需求父级ID
    ├── add-work-item-tag.mjs         # 添加工作项标记
    └── batch-add-tag.mjs             # 批量添加标记
```

## 依赖技能

- `tfs2018-integration` - TFS 工作项管理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-03-04 | 初始版本 |

## 维护者

- 作者：niuyy
- 团队：平台团队
