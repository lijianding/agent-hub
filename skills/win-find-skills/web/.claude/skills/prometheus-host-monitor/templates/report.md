# 主机诊断报告模板

## 基本信息

- **主机**: `{{ host }}`
- **时间**: `{{ timestamp }}`
- **状态**: `{{ status_icon }}` `{{ status|upper }}`

## 摘要

- 🔴 严重问题: `{{ critical_count }}`
- ⚠️ 警告问题: `{{ warning_count }}`
- 📋 建议数量: `{{ recommendations_count }}`

## 发现的问题

{% for finding in findings %}
### `{{ finding.severity_icon }}` `{{ finding.category|upper }}` - `{{ finding.metric.title() }}` (`{{ finding.value }}`)

- **阈值**: `{{ finding.threshold }}`
- **说明**: `{{ finding.message }}`

{% endfor %}

## 修复建议

{% for rec in recommendations %}
### `[{{ rec.priority|upper }}]` `{{ rec.action }}`

`{{ rec.details }}`

{% endfor %}

---

**报告生成时间**: `{{ generated_at }}`
**技能版本**: prometheus-host-monitor v1.0.0
