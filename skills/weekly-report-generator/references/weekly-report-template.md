# Weekly Report Template

Use this structure for `weekly_report.md`.

```markdown
# 工作周报

**周报周期：** {period}  
**汇报对象：** {person/team/project if available}  
**数据来源：** {sources}

## 一、数据来源概览

| 数据来源 | 状态 | 说明 |
| --- | --- | --- |
| TFS MCP | 成功读取 | 读取本周更新工作项 |
| 金山在线文档 | 未提供 | 本次未使用 |

## 二、本周概览

- 总任务数：{total}
- 本周完成任务数：{done}
- 本周推进中任务数：{in_progress}
- 下周待跟进任务数：{next}
- 阻塞或延期任务数：{blocked}

{overview_summary}

## 三、按项目汇总

| 项目/医院客户 | 总任务 | 已完成 | 推进中 | 下周待跟进 | 阻塞/延期 | 本周重点 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| {project_name} | {total} | {done} | {in_progress} | {next} | {blocked} | {summary} |

## 四、本周工作完成情况

| 任务 | 状态 | 来源 | 本周进展 | 产出/结果 | 编号/链接 |
| --- | --- | --- | --- | --- | --- |
| {task_name} | {status} | {source} | {progress} | {result} | {ref/link} |

## 五、本周重点工作

### 1. {key_task_name}

- 重要性：{why_important}
- 本周进展：{progress}
- 关键产出：{result}
- 当前状态：{status}
- 风险或依赖：{risk_or_dependency}
- 下周动作：{next_action}

## 六、本周成果与产出

- {deliverable}

## 七、问题与风险

- {risk_item}: {suggested_action}

如无明显风险，写：暂无明显风险。

## 八、下周计划

### 高优先级计划

- {plan}

### 持续推进事项

- {plan}

### 风险跟进事项

- {plan}

## 九、周总结

{2_to_4_sentence_summary}
```

Guidelines:

- Keep the report weekly and synthesized; avoid daily-log style.
- Derive project names from task project fields, hospital/customer names, authoritative MCP fields, or document context.
- Preserve TFS IDs, MCP task IDs, document links, and other traceable references.
- If source access failed, include it in "数据来源概览".
- If information is missing, omit the field or write "未明确"; do not fabricate facts.
