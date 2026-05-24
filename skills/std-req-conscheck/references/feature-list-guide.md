# 功能清单使用指引

本文档说明如何使用和维护项目功能清单。

## 一、功能清单目录

功能清单按产品名称组织，支持以下两个查找位置：

### 1.1 技能包共享目录（默认）

位于 `../std-req-eval/projects/` 目录下（与 std-req-eval 共享）：

```
~/.claude/skills/std-req-eval/projects/
├── WiNEX-门诊.md           # 门诊产品功能清单
├── WiNEX-住院.md           # 住院产品功能清单
├── WiNEX-急诊.md           # 急诊产品功能清单
├── WiNEX-门诊护士站.md     # 门诊护士站功能清单
├── WiNEX-病案.md           # 病案产品功能清单
├── WiNEX-集成组.md         # 集成组功能清单
├── WiNEX-MiddlePlatform.md # 中台产品功能清单
└── WiNEX-Management.md     # 智慧管理功能清单
```

### 1.2 本地项目仓库（备选）

支持在当前工作区或指定项目仓库中查找功能清单：

```
{项目根目录}/docs/功能清单/
├── WiNEX-门诊.md
├── WiNEX-住院.md
└── ...
```

**查找优先级**：
1. 本地项目仓库（如果存在 `{项目根目录}/docs/功能清单/` 目录）
2. 技能包共享目录（`../std-req-eval/projects/`）

## 二、功能清单匹配规则

### 2.1 匹配优先级

1. **本地项目仓库优先**
   - 检查 `{项目根目录}/docs/功能清单/{产品名称}.md`
   - 如果存在则使用本地版本

2. **通过 `Winning.Product.Name` 匹配**
   - 在技能包共享目录中查找
   - 匹配 `../std-req-eval/projects/{产品名称}.md`

3. **通过 `System.TeamProject` 匹配**
   - 备选方案
   - 匹配 `../std-req-eval/projects/{项目名}.md`

4. **未匹配时**
   - 提示用户手动指定功能清单
   - 或创建新的功能清单文件

### 2.2 产品名称映射

| TFS产品名称 | 功能清单文件 |
|-------------|--------------|
| WiNEX-门诊 | WiNEX-门诊.md |
| WiNEX-住院 | WiNEX-住院.md |
| WiNEX-急诊 | WiNEX-急诊.md |
| WiNEX-门诊护士站 | WiNEX-门诊护士站.md |
| WiNEX-病案 | WiNEX-病案.md |
| WiNEX-集成组 | WiNEX-集成组.md |
| WiNEX-MiddlePlatform | WiNEX-MiddlePlatform.md |
| WiNEX-Management | WiNEX-Management.md |

## 三、跨条线识别

### 3.1 识别方法

从需求描述中识别以下关键词，判断是否跨条线：

| 关键词 | 对应条线 | 功能清单文件 |
|--------|----------|--------------|
| 门诊、接诊、医生站 | WiNEX-门诊 | WiNEX-门诊.md |
| 住院、入院、出院 | WiNEX-住院 | WiNEX-住院.md |
| 急诊、抢救 | WiNEX-急诊 | WiNEX-急诊.md |
| 分诊、叫号、护士站 | WiNEX-门诊护士站 | WiNEX-门诊护士站.md |
| 病案、首页 | WiNEX-病案 | WiNEX-病案.md |
| 检查、检验、报告 | WiNEX-集成组 | WiNEX-集成组.md |
| 中台、主数据 | WiNEX-MiddlePlatform | WiNEX-MiddlePlatform.md |
| 管理、报表、绩效 | WiNEX-Management | WiNEX-Management.md |

### 3.2 跨条线评估

当识别为跨条线需求时：
1. 列出所有涉及的条线
2. 逐条线检查功能覆盖情况
3. 明确牵头条线和配合条线
4. 评估协调难度和接口依赖
