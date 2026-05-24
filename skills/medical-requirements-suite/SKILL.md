---
name: medical-requirements-suite
description: 医疗需求工程一体化分析专家，整合需求采集、分析、决策、生成全流程。支持多模态输入，自动进行合理性判定、合规性检查、功能差距分析，并生成符合GB/T 8567-2020标准的标准化输出文档。业务流程图、界面原型、系统架构图由Trae在每次收到新需求时动态生成，脚本负责基础分析和文档组装。
version: 3.2
---

# Medical Requirements Suite

医疗需求工程一体化套件，实现从原始需求到标准化文档的端到端自动化处理。

**核心原则**: 
1. **Trae动态生成**: 业务流程图、界面原型、系统架构图由Trae在每次收到新需求时动态生成
2. **脚本基础分析**: 脚本负责需求解析、合理性判定、差距分析等基础分析
3. **严禁预制数据**: 所有内容必须基于实际输入的需求实时生成，无任何预制数据或规则

## 核心能力

1. **需求采集 (Intake)** - 支持音频、文本、文档、Excel多模态输入，提取结构化需求
2. **需求分析 (Analysis)** - 合理性判定、合规性检查、差距分析、影响分析
3. **决策处理 (Decision)** - 根据分析结果自动决策处理策略
4. **文档生成 (Generation)** - 生成汇总报告（含业务流程图、界面原型、系统架构图）

## 使用场景

1. 处理医疗信息化项目需求（语音访谈、会议纪要、需求文档、Excel接口清单）
2. 需求合理性判定与合规性检查
3. 功能复用性分析与差距评估
4. 自动生成需求分析汇总报告（含业务流程图、界面原型、系统架构图）

## 触发条件

- 用户上传音频/文本/文档/Excel形式的需求
- 用户要求分析Excel中的需求
- 需要分析需求合理性
- 需要评估功能复用性
- 需要生成需求分析汇总报告

## 自动执行模式

- 当用户提出需求时，自动完成全流程分析并生成所有文档
- **无需询问用户，直接生成并输出文档**
- 生成完整的需求分析汇总报告（含业务流程图、界面原型、系统架构图）
- **文档生成路径：output/目录下（所有报告统一存放）**

## 生成策略

### Trae生成内容（每次收到新需求时动态生成）

以下内容**必须由Trae在每次收到新需求时动态生成**，脚本只负责占位：

| 内容类型 | 生成方式 | 说明 |
|---------|---------|------|
| **业务流程图** | Trae动态生成 | 基于需求描述生成HTML流程图 |
| **桌面端界面原型** | Trae动态生成 | 基于需求描述生成HTML界面 |
| **移动端界面原型** | Trae动态生成 | 基于需求描述生成HTML界面 |
| **弹窗/详情界面** | Trae动态生成 | 基于需求描述生成HTML界面 |
| **系统架构图** | Trae动态生成 | 基于需求描述生成HTML架构图 |

### 脚本生成内容

以下内容**由脚本自动生成**：

| 内容类型 | 生成方式 | 说明 |
|---------|---------|------|
| **需求解析** | 脚本生成 | 从输入文件提取结构化需求 |
| **合理性判定** | 脚本生成 | 基于算法动态计算得分 |
| **差距分析** | 脚本生成 | 基于语义匹配计算匹配度 |
| **汇总报告框架** | 脚本生成 | 生成报告框架和基础信息 |

## 快速分析模式

### 触发关键词

当用户输入中包含以下关键词时，自动进入**快速分析模式**：
- "快速分析"
- "简要说明"
- "需求概述"
- "简单分析"
- "快速评估"
- "简要分析"

### 快速分析模式输出

快速分析模式下，**仅生成1份文档**：

| 序号 | 文档类型 | 文件名格式 | 说明 |
|------|---------|-----------|------|
| 1 | **汇总报告（HTML版）** | `{需求ID}_需求分析汇总报告.html` | 仅输出HTML格式报告 |

### 标准模式 vs 快速分析模式

| 模式 | 触发条件 | 生成文档数量 | 适用场景 |
|------|---------|-------------|---------|
| **标准模式** | 常规需求输入 | 1份（HTML版汇总报告） | 正式需求分析、项目立项 |
| **快速分析模式** | 含快速分析/简要说明/需求概述等关键词 | 1份（仅HTML版） | 快速评估、初步沟通、非正式评审 |

## 版本更新

- V3.2: 【性能优化】新增HTML同步写入模式，优化文件生成性能和完整性验证机制
- V3.1: 【重大调整】业务流程图、界面原型、系统架构图由Trae在每次收到新需求时动态生成，脚本负责基础分析
- V3.0: 彻底去除所有预制数据、预制规则和固定模板
- V2.5: 精简版标题改为标准版，去除"精简版"字样
- V2.4: 新增快速分析模式
- V2.3: 优化文档生成流程，增加文档完整性检查机制
- V2.2: 新增HTML格式汇总报告
- V2.1: 新增精简版汇总报告生成功能

## 文档生成检查清单

### 输出路径

**所有生成的报告统一存放于：`output/` 目录下**

### 标准模式文档清单

标准模式下，每次需求分析完成后，**必须**生成以下1份文档：

| 序号 | 文档类型 | 文件名格式 | 输出路径 | 优先级 | 检查点 |
|------|---------|-----------|---------|--------|--------|
| 1 | **汇总报告（HTML版）** | `{需求ID}_需求分析汇总报告.html` | `output/` | **P0 - 必须** | **包含业务流程图、界面原型、系统架构图** |

### 快速分析模式文档清单

快速分析模式下，**仅需**生成以下1份文档：

| 序号 | 文档类型 | 文件名格式 | 输出路径 | 优先级 | 检查点 |
|------|---------|-----------|---------|--------|--------|
| 1 | **汇总报告（HTML版）** | `{需求ID}_需求分析汇总报告.html` | `output/` | **P0 - 必须** | **唯一输出** |

### 防遗漏机制

1. **模式识别**：首先识别用户输入，判断是否触发快速分析模式
2. **标准模式**：生成HTML版汇总报告（含业务流程图、界面原型、系统架构图）
3. **快速分析模式**：直接生成HTML版汇总报告
4. **即时验证**：生成文档后立即验证文件是否存在
5. **最终检查**：生成后执行完整性检查
6. **错误处理**：如有遗漏立即补全，不得遗留到下一步

### HTML文件写入验证机制【同步写入】

为确保HTML报告完整生成，采用**同步写入+即时验证**机制：

#### 写入验证流程

```
生成HTML内容
    ↓
【同步写入】调用 writeFileSync() / open() + write()
    ↓
【即时验证】检查文件存在性 + 文件大小 > 0
    ↓
✅ 验证通过 → 继续生成下一个文档
❌ 验证失败 → 重试写入（最多3次）
    ↓
记录生成日志（成功/失败状态）
```

#### 验证检查点

| 检查项 | 验证方法 | 失败处理 |
|--------|---------|---------|
| 文件存在性 | `os.path.exists()` / `fs.existsSync()` | 重试写入 |
| 文件大小 | `os.path.getsize() > 0` / `fs.statSync().size` | 重试写入 |
| 编码正确性 | 读取前100字符验证无乱码 | 重新编码写入 |
| 内容完整性 | 验证HTML标签闭合 | 补全后重写 |

#### 重试机制

```python
def write_html_with_retry(output_path: str, html_content: str, max_retries: int = 3) -> bool:
    """
    【带重试机制的同步写入】
    """
    for attempt in range(1, max_retries + 1):
        try:
            # 同步写入
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # 验证写入成功
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return True
                
        except Exception as e:
            print(f"写入尝试 {attempt}/{max_retries} 失败: {e}")
            if attempt == max_retries:
                raise
            time.sleep(0.5)  # 短暂延迟后重试
    
    return False
```

## 工作流程

```
用户输入（音频/文本/文档/Excel）
    ↓
【阶段1: 需求采集】→ 脚本执行
    ├── 音频/文本/文档 → 标准化需求格式
    └── Excel文件 → 解析表格结构 → 提取接口需求 → 标准化需求格式
    ↓
【阶段2: 需求分析】→ 脚本执行
    ├── 合理性判定（基于算法动态计算）
    ├── 合规性检查（基于规则动态分析）
    ├── 功能差距分析（基于语义匹配）
    └── 影响面分析（基于需求内容）
    ↓
【阶段3: 文档生成】→ Trae生成
    └── Trae生成：需求分析汇总报告（含业务流程图、界面原型、系统架构图）
```

## 输出决策流程

```
需求分析
    ├── 合理性判定【脚本生成】
    │       ├── ❌ 不合理
    │       │       └── 记录：不合理原因
    │       └── ✅ 合理（通过/有条件通过）
    │               ├── 功能差距分析【脚本生成】
    │               │       ├── 匹配度 ≥ 0.70（可复用）
    │               │       │       └── 记录：可复用功能点
    │               │       └── 匹配度 < 0.70（新增开发）
    │               │               └── 记录：新增功能点
    │
    └── 【必须】生成：需求分析汇总报告
            └── Trae生成：业务流程图、界面原型、系统架构图
```

### 汇总报告要求

**每次分析完成后，必须生成《需求分析汇总报告》，内容包括：**

1. **总体概要** - 基于实际分析结果动态生成的统计信息
2. **需求明细分析** - 每个需求的详细分析结果
3. **业务流程图** - **由Trae动态生成**，基于需求描述
4. **设计原型** - **由Trae动态生成**，包括桌面端、移动端、弹窗界面
5. **系统架构图** - **由Trae动态生成**，基于需求描述
6. **对比分析** - 基于实际需求的对比分析
7. **风险汇总** - 基于实际分析的风险识别
8. **建议与行动计划** - 基于实际分析的建议
9. **附录** - 动态生成的文档清单和术语表

## 分析维度

### 1. 合理性判定 (Rationality Analysis)【脚本生成】

| 维度 | 权重 | 评估内容 | 阈值 |
|------|------|---------|------|
| 合规性 | 0.30 | 是否符合强制性医疗规范 | 一票否决 |
| 技术可行性 | 0.25 | 技术实现难度、数据可得性 | ≥0.6通过 |
| 业务价值 | 0.30 | 投入产出比、战略价值 | ≥0.6通过 |
| 架构一致性 | 0.15 | 与现有系统架构是否冲突 | ≥0.6通过 |

#### 判定逻辑【脚本生成】

```python
def _analyze_rationality(requirement: Dict) -> Dict:
    """
    【脚本生成】合理性判定 - 基于算法动态计算
    
    实现方式：
    1. 基于需求名称和描述提取关键词
    2. 使用算法动态计算各维度得分
    3. 每次分析都需重新计算，不得缓存结果
    """
    
    # 基于需求内容提取关键词
    name = requirement.get('name', '')
    desc = requirement.get('description', '')
    
    # 使用算法动态计算各维度得分
    compliance_score = calculate_compliance_score(name, desc)
    technical_score = calculate_technical_score(name, desc)
    business_score = calculate_business_score(name, desc)
    architecture_score = calculate_architecture_score(name, desc)
    
    # 动态判定结果
    if compliance_score < 0.3:
        result = "不合理"
        type = "合规性违规"
    elif total_score >= 0.6:
        result = "合理"
        type = "通过"
    elif total_score >= 0.4:
        result = "合理"
        type = "有条件通过"
    else:
        result = "不合理"
        type = "不通过"
    
    # 动态生成判定原因
    reasons = generate_reasons_dynamically(name, desc, dimension_scores)
    
    return {
        'is_rational': is_rational,
        'type': result_type,
        'score': total_score,
        'dimension_scores': dimension_scores,
        'reasons': reasons,
        'dynamic_generated': True
    }
```

### 2. 合规性检查 (Compliance Check)【脚本生成】

**检查方式**: 【脚本生成】基于规则引擎动态生成合规性检查结果

**实现方式**: 
- 基于需求内容提取关键信息
- 使用规则引擎动态匹配相关法规
- 动态生成合规性评分和建议

#### 脚本生成逻辑

```python
def _check_compliance(requirement: Dict) -> Dict:
    """
    合规性检查 - 【脚本生成】基于规则引擎动态生成
    
    实现方式：
    1. 基于需求内容提取关键信息
    2. 使用规则引擎动态匹配
    3. 动态生成检查结果
    """
    
    # 基于需求内容提取信息
    name = requirement.get('name', '')
    desc = requirement.get('description', '')
    module = requirement.get('module', '')
    
    # 使用规则引擎动态分析
    check_result = analyze_compliance_with_rules(name, desc, module)
    
    return {
        'is_compliant': check_result['is_compliant'],
        'score': check_result['score'],
        'check_dimensions': check_result['dimensions'],
        'violations': check_result['violations'],
        'supporting_norms': check_result['norms'],
        'suggestions': check_result['suggestions'],
        'dynamic_generated': True
    }
```

### 3. 差距分析 (Gap Analysis)【脚本生成】

#### 匹配算法【脚本生成】

```python
def calculate_match_score(requirement: Dict) -> Dict:
    """
    【脚本生成】计算功能匹配度
    
    基于语义匹配算法动态计算
    """
    # 向量化语义匹配
    similarity = calculate_vector_similarity(
        requirement_vector,
        function_vector
    )
    
    # 匹配度分级
    if similarity >= 0.85:
        match_level = "完全匹配"
    elif similarity >= 0.70:
        match_level = "部分匹配"
    elif similarity >= 0.50:
        match_level = "低度匹配"
    else:
        match_level = "新增功能"
    
    return {
        'match_score': similarity,
        'match_level': match_level,
        'dynamic_generated': True
    }
```

#### 差距评估维度

| 维度 | 评估内容 | 权重 |
|------|---------|------|
| 功能覆盖度 | 功能点匹配程度 | 0.4 |
| 数据支持度 | 数据模型支持程度 | 0.3 |
| 接口支持度 | 接口支持程度 | 0.2 |
| 配置复杂度 | 配置实现难度 | 0.1 |

### 3.1 复用配置分析（匹配度 ≥ 0.70）【脚本生成】

当功能匹配度 ≥ 0.70 时，系统在汇总报告中记录可复用功能点分析。

#### 3.1.1 复用配置分析内容【脚本生成】

| 要素 | 说明 |
|------|------|
| **可复用功能点** | 基于需求分析动态识别的可复用功能 |
| **复用建议** | 基于系统架构动态推导的复用建议 |
| **配置说明** | 基于需求内容动态建议的配置方式 |
| **合理性分析** | 基于需求分析动态生成的合理性说明 |
| **风险提示** | 基于配置分析动态识别的风险 |

## 业务流程图生成【Trae生成】

### 生成要求

1. **Trae动态生成**: 业务流程图必须由Trae在每次收到新需求时动态生成
2. **基于需求描述**: 流程图必须基于需求的实际描述内容生成
3. **HTML格式**: 生成可直接嵌入HTML报告的业务流程图
4. **明亮色系风格**: 使用明亮、清新的配色方案（白色/浅灰背景，蓝色/绿色主色调）

### Trae生成方式

当Trae收到新需求时：

1. **分析需求**: 理解需求名称、描述、所属模块
2. **提取流程**: 识别需求涉及的业务环节和流程步骤
3. **生成HTML**: 使用HTML+CSS绘制业务流程图（明亮色系）
4. **嵌入报告**: 将生成的HTML嵌入到汇总报告中

### 生成内容要求

**视觉风格要求（明亮色系）**:
- 背景色：白色 (#ffffff) 或浅灰色 (#f5f7fa)
- 主色调：蓝色系 (#1890ff, #52c41a)
- 文字颜色：深灰色 (#333333, #666666)
- 边框颜色：浅灰色 (#e8e8e8, #d9d9d9)
- 使用阴影效果增加层次感

**内容结构**：
- 业务发起环节
- 关键处理步骤
- 判断/审核环节
- 涉及的功能模块
- 结束环节
- 角色分工（如涉及多角色）

## 界面原型生成【Trae生成】

### 生成要求

1. **Trae动态生成**: 界面原型必须由Trae在每次收到新需求时动态生成
2. **基于需求描述**: 界面必须基于需求的实际描述内容生成
3. **HTML格式**: 生成可直接嵌入HTML报告的界面原型
4. **真实数据**: 使用动态生成的真实业务数据填充界面
5. **明亮色系风格**: 使用明亮、清新的配色方案，符合医疗系统UI规范

### Trae生成方式

当Trae收到新需求时：

1. **分析需求**: 理解需求名称、描述、所属模块
2. **设计界面**: 根据需求功能设计界面布局
3. **生成数据**: 动态生成患者、医生、业务数据
4. **生成HTML**: 使用HTML+CSS绘制界面原型（明亮色系）
5. **嵌入报告**: 将生成的HTML嵌入到汇总报告中

### HTML生成性能优化【同步写入模式】

为确保大型HTML报告的高效生成和完整性，采用**同步写入模式**：

#### 写入策略

| 策略 | 说明 | 适用场景 |
|------|------|---------|
| **同步写入** | 使用`fs.writeFileSync()`立即写入磁盘 | 单文件生成，确保完整性 |
| **流式写入** | 使用`fs.createWriteStream()`分段写入 | 超大文件（>10MB） |
| **批量缓冲** | 内存缓冲后一次性写入 | 多文件批量生成 |

#### Python同步写入实现

```python
import os

def write_html_report_sync(output_path: str, html_content: str) -> bool:
    """
    【同步写入模式】生成HTML报告
    
    性能优化要点：
    1. 使用同步写入确保文件完整性
    2. 预先创建输出目录
    3. 使用UTF-8编码避免中文乱码
    4. 写入后立即验证文件存在性
    """
    try:
        # 1. 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        os.makedirs(output_dir, exist_ok=True)
        
        # 2. 同步写入文件（确保完整性）
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # 3. 立即验证文件写入成功
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return True
        else:
            raise IOError(f"文件写入验证失败: {output_path}")
            
    except Exception as e:
        print(f"HTML报告生成失败: {e}")
        return False


def write_html_report_chunked(output_path: str, html_parts: list) -> bool:
    """
    【分块同步写入】适用于大型HTML报告
    
    当HTML内容过大时，分块写入避免内存溢出
    """
    try:
        output_dir = os.path.dirname(output_path)
        os.makedirs(output_dir, exist_ok=True)
        
        # 分块同步写入
        with open(output_path, 'w', encoding='utf-8') as f:
            for part in html_parts:
                f.write(part)
                f.flush()  # 强制刷新缓冲区到磁盘
        
        return os.path.exists(output_path) and os.path.getsize(output_path) > 0
        
    except Exception as e:
        print(f"分块写入失败: {e}")
        return False
```

#### Node.js同步写入实现

```javascript
const fs = require('fs');
const path = require('path');

/**
 * 【同步写入模式】生成HTML报告
 */
function writeHtmlReportSync(outputPath, htmlContent) {
    try {
        // 1. 确保输出目录存在
        const outputDir = path.dirname(outputPath);
        if (!fs.existsSync(outputDir)) {
            fs.mkdirSync(outputDir, { recursive: true });
        }
        
        // 2. 同步写入文件
        fs.writeFileSync(outputPath, htmlContent, 'utf-8');
        
        // 3. 验证文件写入成功
        if (fs.existsSync(outputPath) && fs.statSync(outputPath).size > 0) {
            return { success: true, path: outputPath };
        } else {
            throw new Error(`文件写入验证失败: ${outputPath}`);
        }
        
    } catch (error) {
        console.error('HTML报告生成失败:', error);
        return { success: false, error: error.message };
    }
}

/**
 * 【流式写入】适用于超大型HTML报告
 */
function writeHtmlReportStream(outputPath, htmlGenerator) {
    return new Promise((resolve, reject) => {
        const outputDir = path.dirname(outputPath);
        if (!fs.existsSync(outputDir)) {
            fs.mkdirSync(outputDir, { recursive: true });
        }
        
        const stream = fs.createWriteStream(outputPath, { encoding: 'utf-8' });
        
        stream.on('error', (err) => {
            reject({ success: false, error: err.message });
        });
        
        stream.on('finish', () => {
            resolve({ success: true, path: outputPath });
        });
        
        // 流式写入HTML各部分内容
        htmlGenerator(stream);
        stream.end();
    });
}
```

#### 性能优化建议

| 优化项 | 建议 | 效果 |
|--------|------|------|
| **同步写入** | 单文件使用`writeFileSync` | 确保文件完整性，避免异步丢失 |
| **目录预创建** | 写入前调用`mkdirSync` | 避免目录不存在错误 |
| **立即验证** | 写入后检查文件存在性和大小 | 确保写入成功 |
| **编码指定** | 显式使用`utf-8`编码 | 避免中文乱码问题 |
| **异常捕获** | 完整的try-catch块 | 优雅处理写入错误 |
| **分块写入** | 大文件分块处理 | 降低内存占用 |

### 生成内容要求

**视觉风格要求（明亮色系）**:
- 背景色：白色 (#ffffff) 或浅灰色 (#f5f7fa, #fafafa)
- 主色调：蓝色系 (#1890ff, #096dd9) 或医疗绿 (#52c41a)
- 文字颜色：深灰色 (#262626, #595959)
- 边框颜色：浅灰色 (#e8e8e8, #d9d9d9)
- 卡片背景：白色带轻微阴影
- 按钮样式：圆角、渐变色或纯色
- 状态标签：使用彩色标签（成功-绿、警告-黄、错误-红）

**桌面端界面详细设计**：

1. **顶部导航栏（Header）**
   - 高度：56-64px
   - 背景：白色 (#ffffff) 或渐变蓝色 (#1890ff → #096dd9)
   - 左侧：系统Logo + 系统名称（如"智慧医疗云平台"）
   - 右侧：
     - 搜索框（带搜索图标）
     - 通知图标（带未读消息红点）
     - 用户头像 + 用户名 + 下拉箭头
     - 退出按钮

2. **左侧菜单栏（Sidebar）**
   - 宽度：200-240px
   - 背景：深蓝色 (#001529) 或白色 (#ffffff)
   - 菜单项：
     - 首页/工作台（图标+文字）
     - 患者管理（图标+文字+展开箭头）
     - 医嘱管理（图标+文字+展开箭头）
     - 护理管理（图标+文字）
     - 药品管理（图标+文字）
     - 系统设置（图标+文字）
   - 当前选中项高亮显示
   - 支持收起/展开

3. **主内容区（Main Content）**
   - 背景：浅灰色 (#f5f7fa)
   - 面包屑导航：首页 > 当前模块 > 当前页面
   - 页面标题区：
     - 标题文字（24px，粗体）
     - 副标题/描述（14px，灰色）
     - 操作按钮组（新增、导出、刷新等）
   
4. **数据展示区**
   - **统计卡片区**（顶部）：
     - 4-6个数据卡片横向排列
     - 每个卡片包含：图标、数值、标签、环比变化
     - 卡片样式：白色背景、圆角8px、阴影
   
   - **查询条件区**：
     - 多行表单布局
     - 输入框、下拉选择、日期范围选择器
     - 查询/重置按钮
   
   - **数据表格区**：
     - 表头：浅灰背景、深色文字、可排序
     - 表格行：斑马纹（白色/浅灰交替）
     - 操作列：编辑、删除、查看详情按钮
     - 分页器：页码、每页条数选择、跳转
   
   - **详情/表单区**（如有）：
     - 分组标题（带左侧蓝色竖线）
     - 表单项：标签 + 输入框/选择器
     - 表单验证提示
     - 保存/取消按钮

5. **弹窗/对话框**
   - 遮罩层：半透明黑色 (rgba(0,0,0,0.45))
   - 弹窗主体：白色背景、圆角8px
   - 头部：标题 + 关闭按钮
   - 内容区：表单或提示信息
   - 底部：确认/取消按钮

6. **真实的医疗业务数据示例**
   - 患者姓名、性别、年龄、病历号
   - 诊断信息、医嘱内容
   - 时间戳、操作人

---

**移动端界面详细设计**：

1. **状态栏（Status Bar）**
   - 高度：20-24px
   - 背景：白色或主题色
   - 左侧：时间（12:00）
   - 右侧：信号、WiFi、电量图标

2. **顶部导航栏（Header）**
   - 高度：44-48px
   - 背景：白色 (#ffffff)
   - 左侧：返回按钮（< 箭头）或菜单按钮
   - 中间：页面标题（18px，居中，深色文字）
   - 右侧：更多操作按钮（...）或功能图标

3. **搜索区（如有）**
   - 高度：48-56px
   - 搜索框：圆角、灰色背景、搜索图标、占位文字
   - 筛选按钮（右侧）

4. **主内容区（Main Content）**
   - 背景：浅灰色 (#f5f7fa)
   - 可滚动区域
   
   - **快捷入口区**（顶部）：
     - 2-4行网格布局
     - 每个入口：图标（圆形背景）+ 文字标签
     - 图标颜色：蓝、绿、橙、紫等
   
   - **数据卡片列表**：
     - 卡片样式：白色背景、圆角12px、阴影
     - 卡片内边距：16px
     - 卡片内容：
       - 头部：标题 + 状态标签（彩色pill样式）
       - 主体：2-4行关键信息（标签: 值）
       - 底部：时间 + 操作按钮
     - 卡片间距：12px
   
   - **列表项**（简单列表）：
     - 左侧：图标或头像
     - 中间：主标题 + 副标题
     - 右侧：时间或状态 + 右箭头
     - 分割线：浅灰色细线

5. **底部导航栏（Tab Bar）**
   - 高度：56-60px
   - 背景：白色 (#ffffff)
   - 顶部边框：浅灰色细线
   - 4-5个导航项：
     - 首页、患者、消息、我的
     - 每项：图标 + 文字标签
     - 选中项：主题色图标 + 文字
     - 未选中项：灰色图标 + 文字
   - 消息项显示未读红点

6. **操作按钮**
   - 悬浮按钮（FAB）：圆形、主题色、阴影
   - 底部固定按钮：全宽、主题色、圆角
   - 按钮状态：正常、禁用、加载中

7. **弹窗/提示**
   - Toast提示：居中、圆角、半透明背景
   - 底部弹窗：从底部滑出、圆角顶部
   - 确认对话框：居中、白色背景

8. **空状态/加载状态**
   - 空状态：插图 + 提示文字 + 操作按钮
   - 加载中：骨架屏或旋转loading图标
   - 网络错误：错误插图 + 重试按钮

## 系统架构图生成【Trae生成】

### 生成要求

1. **Trae动态生成**: 系统架构图必须由Trae在每次收到新需求时动态生成
2. **基于需求描述**: 架构图必须基于需求的实际描述内容生成
3. **HTML格式**: 生成可直接嵌入HTML报告的架构图
4. **明亮色系风格**: 使用明亮、清新的配色方案，层次清晰

### Trae生成方式

当Trae收到新需求时：

1. **分析需求**: 理解需求涉及的业务领域和技术组件
2. **设计架构**: 识别系统层次和组件关系
3. **生成HTML**: 使用HTML+CSS绘制架构图（明亮色系）
4. **嵌入报告**: 将生成的HTML嵌入到汇总报告中

### 生成内容要求

**视觉风格要求（明亮色系）**:
- 背景色：浅灰色 (#f5f7fa) 或白色 (#ffffff)
- 层次标题：深蓝色 (#1a3a5c) 或深灰色 (#262626)
- 组件配色：
  - 用户接入层：蓝色系 (#1890ff, #40a9ff)
  - 网关层：橙色系 (#fa8c16, #ffa940)
  - 业务服务层：绿色系 (#52c41a, #73d13d)
  - 数据层：紫色系 (#722ed1, #9254de)
  - 外部接口层：青色系 (#13c2c2, #36cfc9)
- 文字颜色：深灰色 (#262626, #595959)
- 连接箭头：灰色 (#8c8c8c) 或蓝色 (#1890ff)
- 组件卡片：白色背景+阴影+圆角

**架构层次**：
- 用户接入层（用户入口、终端设备）
- 网关层（API网关、负载均衡）
- 业务模块层（核心业务服务、功能模块）
- 数据层（数据库、缓存、文件存储）
- 外部接口层（第三方系统对接）

## 数据生成【脚本生成】

### 患者数据生成

```python
def generate_patient_data_dynamically(requirement: Dict) -> Dict:
    """
    【脚本生成】生成患者数据
    
    基于需求内容和当前时间动态生成
    """
    import random
    import hashlib
    from datetime import datetime
    
    # 使用需求内容和当前时间生成确定性随机种子
    seed_str = f"{requirement.get('name', '')}_{requirement.get('description', '')[:50]}_{datetime.now().strftime('%Y%m%d%H')}"
    seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 10000
    random.seed(seed)
    
    # 动态生成患者数据
    surnames = ['赵', '钱', '孙', '李', '周', '吴', '郑', '王', '冯', '陈', '褚', '卫', '蒋', '沈', '韩', '杨']
    names = ['伟', '芳', '娜', '敏', '静', '丽', '强', '磊', '军', '洋', '勇', '艳', '杰', '娟', '涛', '明']
    
    name = random.choice(surnames) + random.choice(names)
    age = random.randint(18, 85)
    gender = random.choice(['男', '女'])
    
    # 生成病历号
    year = datetime.now().year
    seq = random.randint(1, 9999)
    medical_no = f"{year}{seq:06d}"
    
    return {
        'name': name,
        'age': str(age),
        'gender': gender,
        'medical_no': medical_no,
        'dynamic_generated': True
    }
```

### 医生数据生成

```python
def generate_doctor_data_dynamically(requirement: Dict) -> Dict:
    """
    【脚本生成】生成医生数据
    
    基于需求内容和当前时间动态生成
    """
    import random
    import hashlib
    from datetime import datetime
    
    # 使用需求内容和当前时间生成确定性随机种子
    seed_str = f"{requirement.get('name', '')}_{requirement.get('module', '')}_{datetime.now().strftime('%Y%m%d%H')}"
    seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 10000
    random.seed(seed)
    
    # 动态生成医生数据
    surnames = ['张', '王', '李', '刘', '陈', '杨', '黄', '赵', '吴', '周']
    names = ['医生', '主任', '医师', '教授', '专家']
    
    name = random.choice(surnames) + random.choice(names)
    
    # 基于需求模块动态生成科室
    module = requirement.get('module', '科室')
    
    # 生成工号
    dept_code = hashlib.md5(module.encode()).hexdigest()[:2].upper()
    seq = random.randint(100, 999)
    employee_no = f"{dept_code}{seq}"
    
    return {
        'name': name,
        'department': module,
        'employee_no': employee_no,
        'dynamic_generated': True
    }
```

## 使用方式

### 完整流程处理

```python
from medical_requirements_suite import RequirementsSuite

suite = RequirementsSuite()

# 处理需求文件（文本格式）
result = suite.process(
    input_file="需求文档.txt",
    output_dir="./output",
    options={
        "auto_generate_outputs": True,
        "output_formats": ["markdown"],
        "include_summary_report": True,
        "trae_generation": True  # 标记需要Trae生成可视化内容
    }
)

# 查看生成的文档
for doc in result['generated_documents']:
    print(f"{doc['type']}: {doc['path']}")
```

## 核心原则重申

### ⚠️ 生成策略原则

1. **Trae生成可视化内容**: 业务流程图、界面原型、系统架构图由Trae在每次收到新需求时动态生成
2. **脚本生成基础分析**: 合理性判定、差距分析、追溯矩阵等由脚本自动生成
3. **严禁使用预制内容**: 所有内容必须基于实际需求实时生成，无任何预制数据或规则
4. **动态数据填充**: 患者数据、医生数据由脚本动态生成，供Trae使用

### 分工明确

| 组件 | 职责 |
|------|------|
| **脚本** | 需求解析、合理性判定、差距分析、追溯矩阵、报告框架、数据生成 |
| **Trae** | 业务流程图、桌面端界面、移动端界面、弹窗界面、系统架构图 |

### 动态生成标记

所有动态生成的内容必须包含 `dynamic_generated: True` 标记，以便识别和验证。

---

**版本**: V3.1  
**更新日期**: 2026-02-12  
**核心原则**: Trae生成可视化内容，脚本生成基础分析，所有内容基于实际需求实时生成
