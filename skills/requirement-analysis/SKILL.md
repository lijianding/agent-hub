---
name: requirement-analysis
version: 2.0.0
description: 医疗信息化项目历史需求系统性分析工具，用于从实施工作底稿提取需求、进行合理性评估、与向量库需求配置手册对比分析、生成需求分析报告及配置文档。适用于HIS系统需求分析、合规性检查和实施规划场景。
author: winning-health
tags:
  - 医疗信息化
  - 需求分析
  - HIS系统
  - 合规检查
  - 实施规划
inputs:
  - name: excel_file
    type: file
    description: 实施工作底稿Excel文件路径
    required: true
    example: "实施工作底稿.xlsx"
  - name: output_dir
    type: string
    description: 输出目录路径
    required: false
    default: "./output"
    example: "./output"
outputs:
  - name: 需求清单.json
    type: file
    description: 提取的所有需求结构化数据
  - name: 整体需求分析报告.md
    type: file
    description: 汇总统计和详细分析报告（含不合理需求）
  - name: 合理需求明细.md
    type: file
    description: 合理需求的完整信息
  - name: 合理需求匹配结果.json
    type: file
    description: 向量库匹配结果
  - name: 合理需求分析报告.md
    type: file
    description: 最终报告，包含配置清单、需求清单及管理建议
---

# 需求分析业务流程

## 概述

本 skill 提供医疗信息化项目（HIS系统）历史需求的系统性分析能力，支持从实施工作底稿 Excel 中提取需求、进行合理性评估、与向量库中的需求配置手册进行匹配对比，最终生成标准化的需求分析报告和配置文档。

## 触发条件

当用户需要对医疗软件项目需求进行以下操作时触发此 skill：
- 分析实施工作底稿中的需求
- 评估需求合理性
- 匹配向量库配置手册
- 生成标准化需求文档

## 工作流程

### 主流程

```mermaid
flowchart TD
    Start([开始]) --> Step1[步骤1：提取需求清单]
    Step1 --> Step2[步骤2：合理性评估]
    Step2 --> Step3{步骤3：向量库匹配}
    Step3 -->|匹配成功| Step3A[步骤3-1：获取操作步骤]
    Step3 -->|匹配失败| Step3B[步骤3-2：生成标准需求明细]
    Step3A --> Step4[步骤4：分类汇总生成报告]
    Step3B --> Step4
    Step4 --> End([结束])

    style Start fill:#e1f5fe
    style End fill:#e1f5fe
    style Step1 fill:#fff3e0
    style Step2 fill:#fff3e0
    style Step3 fill:#f3e5f5
    style Step3A fill:#e8f5e9
    style Step3B fill:#e8f5e9
    style Step4 fill:#fff3e0
```

### 详细流程

```mermaid
flowchart TD
    Start([开始]) --> Extract[步骤1：提取实施工作底稿Excel]
    Extract --> Filter{过滤条件检查}
    Filter -->|要求类型=需求| Filter2{TFS集合=HIS}
    Filter2 -->|是| Filter3{不含报表/接口}
    Filter3 -->|通过| GenerateList[生成需求清单]
    Filter3 -->|不通过| Skip1[跳过该记录]
    Filter2 -->|否| Skip1
    Filter -->|否| Skip1
    Skip1 --> Extract
    
    GenerateList --> Evaluate[步骤2：合理性评估]
    Evaluate --> CheckA{A类检查：法规违规}
    CheckA -->|违反| MarkA[标记A类-法规违规]
    CheckA -->|通过| CheckB{B类检查：标准不符}
    CheckB -->|不符| MarkB[标记B类-标准不符]
    CheckB -->|通过| CheckC{C类检查：技术不可行}
    CheckC -->|不可行| MarkC[标记C类-技术不可行]
    CheckC -->|通过| CheckD{D类检查：描述不清}
    CheckD -->|不清| MarkD[标记D类-描述不清]
    CheckD -->|清晰| MarkValid[标记为合理需求]
    
    MarkA --> GenerateReport1[生成整体需求分析报告]
    MarkB --> GenerateReport1
    MarkC --> GenerateReport1
    MarkD --> GenerateReport1
    MarkValid --> GenerateValidList[生成合理需求明细]
    GenerateReport1 --> GenerateValidList
    
    GenerateValidList --> Match{步骤3：向量库匹配}
    Match -->|匹配成功| GetSteps[获取配置手册操作步骤]
    Match -->|匹配失败| GenerateStd[生成标准需求明细]
    
    GetSteps --> Summary[步骤4：分类汇总]
    GenerateStd --> Summary
    Summary --> FinalReport[生成合理需求分析报告]
    FinalReport --> End([结束])

    style Start fill:#e1f5fe
    style End fill:#e1f5fe
    style Extract fill:#fff3e0
    style Evaluate fill:#fff3e0
    style Match fill:#f3e5f5
    style Summary fill:#fff3e0
    style MarkA fill:#ffcdd2
    style MarkB fill:#ffecb3
    style MarkC fill:#ffecb3
    style MarkD fill:#ffecb3
    style MarkValid fill:#c8e6c9
    style GetSteps fill:#e8f5e9
    style GenerateStd fill:#e8f5e9
```

## 核心能力

### 1. 需求提取与过滤

从实施工作底稿 Excel 中提取需求数据，应用以下过滤条件：
- **要求类型** = 需求
- **TFS集合** = HIS
- **问题描述字段** 不包含"报表"、"接口"

### 2. 需求合理性评估

对照【需求合理规范】（references/需求合理规范.md），逐条分析需求清单：

| 类别 | 级别 | 说明 | 处理方式 |
|------|------|------|----------|
| A类 | 严重 | 违反国家医疗法律法规 | 必须拒绝 |
| B类 | 重要 | 不符合医疗行业标准和评级要求 | 建议拒绝或修改 |
| C类 | 一般 | 超出技术能力或项目范围 | 建议协商调整 |
| D类 | 提示 | 需求描述不清晰、不完整 | 需要补充明确 |

### 3. 向量库匹配查询

**必须使用以下本地脚本进行向量库匹配查询：**

```bash
# 搜索历史需求
python scripts/requirement_search.py "需求关键词" --limit 5

# 搜索Winex配置
python scripts/winex_setting_search.py "配置关键词" --limit 5
```

### 4. 标准需求生成与报告输出

分类汇总匹配结果，生成最终报告：
- **匹配成功的需求**：引用配置手册操作步骤
- **匹配失败的需求**：按【需求填写规范】生成标准需求明细，并包含管理建议与替代方案

## 执行步骤详解

### 步骤1：提取需求清单

1. 读取实施工作底稿 Excel 文件
2. 应用过滤条件筛选需求记录
3. 提取【问题描述】字段内容
4. 生成《实施工作底稿需求清单》

**输出**：`./output/需求清单.json`

### 步骤2：合理性评估

参考【需求合理规范】进行评估：

1. 读取需求清单文档
2. 逐条对照需求合理规范进行评估
3. 标记每条需求的合理性状态
4. 对不合理需求记录详细信息
5. 生成统计汇总

**输出**：
- `./output/整体需求分析报告.md`
- `./output/合理需求明细.md`

#### 评估规则

**A类-法规违规类关键词**（必须拒绝）：

| 违规类型 | 关键词示例 | 违反法规 |
|---------|-----------|---------|
| 处方审核绕过 | 绕过审核、无需审核、直接发药 | 《处方管理办法》第36条 |
| 自动开具处方 | 自动开处方、自动生成处方 | 《处方管理办法》第6条 |
| 病历删除 | 删除病历、清除病历 | 《病历书写基本规范》第3条 |
| 修改已归档病历 | 修改已归档、更改已归档 | 《病历书写基本规范》第7条 |
| 明文存储密码 | 明文存储、明文保存 | 《网络安全法》 |
| 删除操作日志 | 删除日志、清除日志 | 《网络安全法》 |

**B类-标准不符类关键词**（建议拒绝）：
- 无修改痕迹、不保留痕迹
- 无身份认证、无需登录
- 无操作日志、不记录日志

**C类-技术不可行类关键词**（协商调整）：
- 无法实现、无法做到、技术不可行
- 底层修改、架构修改
- 重大改造、大规模改造

**D类-描述不清类**（补充完善）：
- 描述少于10个字
- 缺少关键要素（目的、效果、场景）
- 范围不明确

### 步骤3：向量库匹配（全量匹配）

**重要：必须对《合理需求明细》中的所有合理需求进行全量向量库匹配，不允许抽样查询。**

对于《合理需求明细》中的**每条需求**：

1. 使用 `requirement_search.py` 搜索相似历史需求
2. 使用 `winex_setting_search.py` 搜索Winex配置
3. 判断匹配结果：
   - **匹配成功**：获取配置手册中的操作步骤
   - **匹配失败**：进入步骤3-2

**Python调用示例：**

```python
import subprocess
import json

def search_requirements(query, limit=5):
    """调用requirement_search.py搜索历史需求"""
    result = subprocess.run(
        ['python', 'scripts/requirement_search.py', query, '--limit', str(limit), '--json'],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        return json.loads(result.stdout)
    return []

def search_winex_settings(query, limit=5):
    """调用winex_setting_search.py搜索Winex配置"""
    result = subprocess.run(
        ['python', 'scripts/winex_setting_search.py', query, '--limit', str(limit), '--json'],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        return json.loads(result.stdout)
    return []
```

### 步骤4：汇总生成报告

生成《合理需求分析报告》：

1. 从《合理需求明细》中筛选评估结果为"合理"的需求
2. 对每一条合理需求进行向量库匹配
3. 整合匹配成功的操作步骤
4. 对匹配成功且能找到配置手册的需求：生成标准化配置清单
5. 对匹配失败的需求：按照【需求填写规范】生成标准需求清单，并包含管理建议与替代方案
6. 按模块分类汇总合理需求
7. 生成仅包含合理需求的《合理需求分析报告》

**输出**：`./output/合理需求分析报告.md`

## 使用示例

### 示例1：分析实施工作底稿

```bash
python scripts/analyze_requirements.py '实施工作底稿.xlsx'
```

### 示例2：自定义输出路径

```bash
python scripts/analyze_requirements.py '实施工作底稿.xlsx' './自定义输出目录'
```

### 示例3：批量匹配合理需求

```bash
python scripts/batch_match_requirements.py './output/需求评估结果.json' './output'
```

## 输出文件说明

执行完整流程后，将在项目目录的`output`文件夹中生成以下文档：

| 序号 | 文档名称 | 内容说明 | 包含需求类型 |
|------|----------|----------|-------------|
| 1 | **需求清单.json** | 提取的所有需求结构化数据 | 所有需求（过滤后） |
| 2 | **整体需求分析报告.md** | 汇总统计 + 不合理需求明细 | 所有需求（含合理和不合理） |
| 3 | **合理需求明细.md** | 合理需求的完整信息 | 仅合理需求 |
| 4 | **合理需求匹配结果.json** | 向量库匹配结果 | 仅合理需求 |
| 5 | **合理需求分析报告.md** | 配置清单 + 需求清单 + 管理建议与替代方案 | 仅合理需求 |

## 注意事项

1. **过滤条件必须严格执行**：确保只提取符合要求类型的需求
2. **法规优先原则**：A类法规违规需求必须坚决拒绝，不得实施
3. **评估依据**：严格按照【需求合理规范】中的4类标准进行评估
4. **全量匹配原则**：步骤3必须对《合理需求明细》中的**所有**合理需求逐条进行向量库匹配
5. **向量库查询**：必须使用 `requirement_search.py` 和 `winex_setting_search.py` 脚本进行需求匹配
6. **文档保存**：所有中间文档和最终报告默认保存到项目目录的`output`文件夹
7. **管理建议**：对于WiNEX系统中不存在的需求，必须提供管理制度优化、流程改进措施和参考依据

## 相关规范参考

- **需求合理规范**：`references/需求合理规范.md` - 包含A/B/C/D类不合理需求的详细判断标准
- **需求填写规范**：`references/需求填写规范.md` - 包含标准需求填写的模板
- **历史底稿分析报告模板**：`assets/历史底稿分析报告模板.md` - 包含专业报告的结构和格式要求

## 脚本说明

### 核心脚本

| 脚本名称 | 功能说明 | 使用示例 |
|---------|---------|---------|
| `analyze_requirements.py` | 提取和评估需求 | `python scripts/analyze_requirements.py '实施工作底稿.xlsx'` |
| `batch_match_requirements.py` | 批量向量库匹配 | `python scripts/batch_match_requirements.py '需求评估结果.json' './output'` |
| `requirement_search.py` | 搜索历史需求 | `python scripts/requirement_search.py "密码加密" --limit 5` |
| `winex_setting_search.py` | 搜索Winex配置 | `python scripts/winex_setting_search.py "密码强度" --limit 5` |

### 依赖要求

- Python 3.8+
- pandas
- openpyxl
- httpx

## 版本历史

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| 2.0.0 | 2026-02-11 | 增加管理建议与替代方案，优化需求填写规范 |
| 1.1.0 | 2026-02-11 | 优化需求填写规范，简化需求描述格式 |
| 1.0.0 | 2026-02-10 | 初始版本，支持完整的4步骤分析流程 |

---

**报告编制**：需求分析系统  
**最后更新**：2026-02-11  
**审核状态**：已审核  
**分发范围**：项目组、医院信息科、医务科
