# 复用配置方案

## 1. 基本信息

| 项目 | 内容 |
|------|------|
| **需求ID** | {{requirement_id}} |
| **需求名称** | {{requirement_name}} |
| **需求描述** | {{requirement_description}} |
| **所属模块** | {{module}} |
| **功能匹配度** | {{match_score}} |
| **匹配等级** | {{match_level}} |
| **配置方式** | 通过现有配置实现 |
| **生成日期** | {{generation_date}} |

---

## 2. 合理性分析

### 2.1 匹配度分析

| 指标 | 数值 | 说明 |
|------|------|------|
| **功能匹配度** | {{match_score}} | 基于语义相似度计算 |
| **匹配等级** | {{match_level}} | ≥0.70为可复用标准 |
| **判定结果** | ✅ 建议复用 | 满足复用阈值，可通过配置实现 |

### 2.2 功能覆盖分析

```
【功能覆盖度评估】
├── 可覆盖功能点: {{coverage_percentage}}%
├── 剩余Gap: {{gap_percentage}}%
├── Gap解决方案: {{gap_solution}}
└── 补充开发需求: {{additional_dev}}
```

### 2.3 实施可行性评估

| 评估维度 | 评估结果 | 说明 |
|----------|----------|------|
| **配置复杂度** | {{complexity_level}} | 基于配置项数量和关联度 |
| **实施难度** | {{implementation_difficulty}} | 低/中/高 |
| **预估工作量** | {{estimated_effort}} | 人天/人周 |
| **技术风险** | {{technical_risk}} | 配置风险等级 |

### 2.4 合理性分析说明

{{rationale_analysis}}

**分析结论**：
1. 当前系统配置与需求匹配度为 **{{match_score}}**，满足 ≥ 0.70 的复用标准
2. 通过配置可实现需求功能的 **{{coverage_percentage}}%**
3. 剩余 **{{gap_percentage}}%** 功能需通过 **{{gap_solution}}** 补充
4. 配置实施 **{{implementation_suggestion}}**
5. 预期效果：**{{expected_outcome}}**

---

## 3. 配置清单

### 3.1 数据库配置

{{#if database_configs}}
| 序号 | 配置项 | 配置路径 | 当前值 | 建议值 | 引用出处 | 合理性说明 |
|------|--------|----------|--------|--------|----------|------------|
{{#each database_configs}}
| {{@index}} | {{name}} | {{path}} | {{current_value}} | {{suggested_value}} | {{source}} | {{rationale}} |
{{/each}}
{{else}}
> 无数据库配置项
{{/if}}

### 3.2 系统参数配置

{{#if system_parameters}}
| 序号 | 参数名 | 参数路径 | 当前值 | 建议值 | 引用出处 | 合理性说明 |
|------|--------|----------|--------|--------|----------|------------|
{{#each system_parameters}}
| {{@index}} | {{name}} | {{path}} | {{current_value}} | {{suggested_value}} | {{source}} | {{rationale}} |
{{/each}}
{{else}}
> 无系统参数配置项
{{/if}}

### 3.3 业务规则配置

{{#if business_rules}}
| 序号 | 规则名称 | 规则路径 | 规则内容 | 引用出处 | 合理性说明 |
|------|----------|----------|----------|----------|------------|
{{#each business_rules}}
| {{@index}} | {{name}} | {{path}} | {{content}} | {{source}} | {{rationale}} |
{{/each}}
{{else}}
> 无业务规则配置项
{{/if}}

### 3.4 接口配置

{{#if interface_configs}}
| 序号 | 接口名称 | 配置路径 | 配置项 | 引用出处 | 合理性说明 |
|------|----------|----------|--------|----------|------------|
{{#each interface_configs}}
| {{@index}} | {{name}} | {{path}} | {{config}} | {{source}} | {{rationale}} |
{{/each}}
{{else}}
> 无接口配置项
{{/if}}

### 3.5 权限配置

{{#if permission_settings}}
| 序号 | 权限项 | 配置路径 | 建议设置 | 引用出处 | 合理性说明 |
|------|--------|----------|----------|----------|------------|
{{#each permission_settings}}
| {{@index}} | {{name}} | {{path}} | {{setting}} | {{source}} | {{rationale}} |
{{/each}}
{{else}}
> 无权限配置项
{{/if}}

---

## 4. 配置步骤

### 步骤1: 准备工作

{{step1_preparation}}

**前置条件**：
- [ ] 确认系统版本兼容性
- [ ] 备份现有配置
- [ ] 准备测试环境

### 步骤2: 配置实施

{{#each config_steps}}
#### 步骤 {{step_number}}: {{step_title}}

| 项目 | 内容 |
|------|------|
| **操作内容** | {{operation}} |
| **配置路径** | {{config_path}} |
| **配置值** | {{config_value}} |
| **注意事项** | {{notes}} |
| **预期结果** | {{expected_result}} |

{{/each}}

### 步骤3: 配置验证

{{verification_steps}}

---

## 5. 验证方法

### 5.1 功能验证

{{functional_verification}}

**验证 checklist**：
{{#each functional_checklist}}
- [ ] {{item}}
{{/each}}

### 5.2 数据验证

{{data_verification}}

**验证 SQL**：
```sql
{{verification_sql}}
```

### 5.3 性能验证

{{performance_verification}}

**性能指标**：
| 指标 | 预期值 | 实测值 | 结果 |
|------|--------|--------|------|
{{#each performance_metrics}}
| {{name}} | {{expected}} | {{actual}} | {{result}} |
{{/each}}

---

## 6. 风险提示

{{#each risks}}
### 风险 {{number}}: {{risk_title}}

| 项目 | 内容 |
|------|------|
| **风险等级** | {{severity}} |
| **风险描述** | {{description}} |
| **影响范围** | {{impact_scope}} |
| **应对措施** | {{mitigation}} |
| **责任人** | {{owner}} |

{{/each}}

---

## 7. 附录

### 7.1 MCP检索结果详情

```
检索查询: {{mcp_query}}
检索时间: {{search_time}}
匹配结果数: {{result_count}}
检索来源: ConfigurationSkill
```

{{#each mcp_results}}
#### 检索结果 {{number}}

| 项目 | 内容 |
|------|------|
| **来源** | {{source}} |
| **文档路径** | {{document_path}} |
| **配置项ID** | {{config_id}} |
| **匹配度** | {{relevance_score}} |
| **最后更新** | {{last_updated}} |
| **相关版本** | {{version}} |
| **摘要** | {{summary}} |

**引用出处**：
```
- 知识库来源: {{source}}
- 文档路径: {{document_path}}
- 配置项ID: {{config_id}}
- 最后更新时间: {{last_updated}}
- 相关版本: {{version}}
```

{{/each}}

### 7.2 参考文档

{{#each reference_documents}}
- [{{title}}]({{path}}) - {{description}}
{{/each}}

### 7.3 相关规范

{{#each related_norms}}
- 《{{norm_name}}》{{clause}} - {{content}}
{{/each}}

### 7.4 变更记录

| 版本 | 日期 | 变更内容 | 变更人 |
|------|------|----------|--------|
{{#each change_logs}}
| {{version}} | {{date}} | {{content}} | {{author}} |
{{/each}}

---

**文档生成时间**: {{generation_time}}  
**文档版本**: {{document_version}}  
**生成工具**: Medical Requirements Suite  
**MCP检索**: ConfigurationSkill
