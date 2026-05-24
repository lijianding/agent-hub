# 需求拒绝说明书

## 基本信息

| 项目 | 内容 |
|------|------|
| **需求ID** | {{requirement_id}} |
| **需求描述** | {{requirement_description}} |
| **提交人** | {{requester}} |
| **提交时间** | {{request_time}} |
| **拒绝日期** | {{rejection_date}} |
| **审核人** | {{reviewer}} |

---

## 拒绝决定

**拒绝结果**: ❌ **不通过**

**判定类型**: {{rationality_type}}

**综合得分**: {{score}}/1.0

---

## 拒绝理由

### 主要违规依据

{{#each violation_norms}}
**{{name}}**:
> {{clause}}

{{/each}}

### 详细分析

{{rejection_reason}}

---

## 风险评估

| 风险类型 | 风险等级 | 说明 |
|---------|---------|------|
{{#each risks}}
| {{type}} | {{level}} | {{description}} |
{{/each}}

---

## 改进建议

{{#each suggestions}}
{{@index}}. {{this}}
{{/each}}

---

## 替代方案

{{#each alternatives}}
### 方案{{@index}}: {{title}}

**描述**: {{description}}

**优势**:
{{#each advantages}}
- {{this}}
{{/each}}

**实施建议**: {{recommendation}}

---
{{/each}}

## 后续流程

1. 需求提交人根据上述建议修改需求
2. 重新提交需求进行合规性审核
3. 如确有特殊原因需要突破规范限制，可申请特批流程（需医务科/院长审批）

---

**审核意见**: {{review_comment}}

**审核人签字**: _______________

**日期**: {{review_date}}
