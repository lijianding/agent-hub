# Status Rules

Use explicit system status first. If there is no explicit status, infer from text conservatively.

## Completed

Classify as "已完成" or "本周完成" when text includes:

- 已完成、已提交、已上线、已验证、已关闭、已交付、已解决
- 评审通过、测试通过、联调完成、文档已提交

Completed items belong in weekly accomplishments and deliverables.

## In Progress

Classify as "推进中" when text includes:

- 开发中、处理中、联调中、测试中、评审中、持续推进
- 待确认但已有明确进展

In-progress items belong in weekly progress and next-week plans when still unfinished.

## Pending Next Week

Classify as "下周待跟进" when text includes:

- 下周处理、待排期、待确认、待评审、待上线、待验证
- this week has discovery, communication, or preparation, but delivery is pending

## Blocked Or Delayed

Classify as "阻塞/延期" when text includes:

- 延期、阻塞、依赖、无法推进、风险、未确认、资源不足
- cross-team dependency, unavailable environment, missing requirement confirmation, failed test blocking release

Blocked or delayed items must appear in the risk section with a suggested follow-up.

## Key Work Selection

Select 3 to 6 key tasks. Prefer tasks with:

- high priority or high business/project impact
- visible delivery result
- cross-team coordination
- risk removal or blocker resolution
- important TFS/customer/project milestone
- significant progress from uncertainty to closure

For each key task, explain:

- why it matters
- what was completed this week
- key output
- current status
- risk or dependency
- next-week action

## Missing Data

- If there are no obvious risks, write "暂无明显风险".
- If next-week plans are missing, derive them from unfinished, in-progress, blocked, or pending tasks.
- Do not invent exact dates, owners, IDs, or delivery results.
