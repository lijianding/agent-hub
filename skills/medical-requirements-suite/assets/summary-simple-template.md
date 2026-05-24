# 需求分析汇总报告（精简版）

**项目名称**: {{project_name}}  
**需求ID**: {{requirement_id}}  
**编制日期**: {{generation_date}}  
**编制人**: 医疗需求工程一体化专家

---

## 1. 需求描述明细

### 1.1 主需求概述

| 项目 | 内容 |
|------|------|
| **需求名称** | {{requirement_name}} |
| **需求描述** | {{requirement_description}} |
| **所属模块** | {{module}} |
| **优先级** | {{priority}} |
| **功能匹配度** | {{match_score}}（{{match_level}}） |
| **决策结果** | {{decision_result}} |

### 1.2 子需求清单

| 需求ID | 需求名称 | 需求描述 | 优先级 | 关联规范 |
|--------|---------|---------|--------|---------|
{{#each sub_requirements}}
| {{id}} | {{name}} | {{description}} | {{priority}} | {{related_norm}} |
{{/each}}

### 1.3 业务规则

{{business_rules}}

---

## 2. 合理流程

### 2.1 合理性判定结果

| 维度 | 权重 | 得分 | 说明 |
|------|------|------|------|
| **合规性** | {{compliance_weight}} | {{compliance_score}} | {{compliance_comment}} |
| **技术可行性** | {{technical_weight}} | {{technical_score}} | {{technical_comment}} |
| **业务价值** | {{business_weight}} | {{business_score}} | {{business_comment}} |
| **架构一致性** | {{architecture_weight}} | {{architecture_score}} | {{architecture_comment}} |
| **综合得分** | - | **{{total_score}}** | **判定结果: {{rationality_result}}** |

*注：权重根据需求特性和行业标准动态计算得出*

### 2.2 合规性检查

| 规范名称 | 条款 | 具体内容 | 符合情况 |
|---------|------|---------|---------|
{{#each compliance_items}}
| {{norm_name}} | {{clause}} | {{content}} | {{status}} |
{{/each}}

### 2.3 业务流程图

```
{{business_flow_chart}}
```

### 2.4 处方状态流转

```
{{status_flow_chart}}
```

---

## 3. 设计原型图

### 3.1 医生工作站 - 处方开具界面

```
{{doctor_ui_prototype}}
```

### 3.2 药师审核界面

```
{{pharmacist_ui_prototype}}
```

### 3.3 患者手机端 - 处方查询界面

```
{{patient_ui_prototype}}
```

### 3.4 处方详情弹窗

```
{{detail_modal_prototype}}
```

### 3.5 系统架构图

```
{{system_architecture_chart}}
```

---

**文档编制**: 医疗需求工程一体化专家  
**日期**: {{generation_date}}
