# Data Normalization

Normalize all incoming content into task records before writing the report.

## Standard Task Record

```json
{
  "source": "TFS MCP | Tencent Cloud Docs | Kingsoft Docs | Other MCP | Manual Input",
  "source_status": "read | unavailable | not_provided | partial",
  "title": "任务名称",
  "description": "任务描述",
  "status": "completed | in_progress | pending_followup | blocked | delayed | not_started | unknown",
  "owner": "负责人",
  "collaborators": ["协作人"],
  "project": "所属项目",
  "priority": "high | medium | low | unknown",
  "start_date": "YYYY-MM-DD",
  "due_date": "YYYY-MM-DD",
  "updated_at": "YYYY-MM-DD HH:mm:ss",
  "today_progress": "今日进展",
  "result": "产出结果",
  "risk": "问题或风险",
  "next_step": "下一步计划",
  "ref": "TFS ID / MCP ID / 链接 / 编号",
  "url": "相关链接",
  "notes": "备注"
}
```

## Source Extraction

- Tencent Cloud Docs and Kingsoft Docs: extract rows, checklist items, project-progress records, meeting action items, owner fields, dates, status words, comments, and links.
- TFS MCP: extract work item ID, title, state, assigned user, priority, tags, iteration, project, updated time, comments, status transitions, blockers, close reason, and next action.
- Other MCP data: map returned fields into the standard model and preserve the original source name and ID.
- Manual pasted content: infer rows and bullets conservatively; keep uncertain fields blank or `unknown`.

## Project Name Inference

When a task row does not explicitly provide `project`, infer it conservatively from the following fields, in order:

1. Config fields: `project`, `hospital`, `customer`.
2. Document title, such as `桓台县中医院问题底稿`.
3. Sheet name or tab name.
4. MCP returned fields such as project name, hospital name, customer name, tenant name, or organization name.
5. Task text only when it clearly contains a hospital/customer/project name.

Clean common suffixes such as `问题底稿`, `工作底稿`, `日报`, `周报`, `项目`, `实施`, `上线`, `问题清单`. Preserve the original document title in source notes when useful for traceability.

## Deduplication

Merge records when one or more strong identifiers match:

- Same TFS/work item/MCP ID
- Same canonical URL
- Same task name plus same owner/project
- Highly similar title plus close update time and matching context

When merging:

- Prefer authoritative system status over document status.
- Prefer newer `updated_at` values.
- Preserve manual notes as `today_progress`, `risk`, `next_step`, or `notes`.
- Preserve all useful IDs and links when they aid traceability.
- If conflict matters, add a short note such as `文档记录与系统状态存在差异，已按 TFS 状态统计。`

## Statistics

Count unique normalized tasks:

- Total: all unique tasks used in the report.
- Completed: `completed`.
- In progress: `in_progress`.
- Pending follow-up: `pending_followup`, `not_started`, or `unknown` when action is still needed.
- Blocked/delayed: `blocked` or `delayed`.
