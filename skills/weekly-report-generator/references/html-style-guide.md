# HTML Style Guide

Generate a standalone HTML5 file named `weekly_report.html`.

Required Tailwind CDN:

```html
<script src="https://cdn.tailwindcss.com"></script>
```

## Layout

- Center the page with `max-w-6xl mx-auto`.
- Use a light neutral page background, readable dark text, and generous spacing.
- Top area: title, period, project/team/person metadata, and source badges.
- Use statistic cards for total tasks, completed, in progress, next-week follow-up, and blocked/delayed.
- Use cards for key work, deliverables, risks, and next-week plans.
- Use tables or compact cards for task lists.
- Keep the page printable and screenshot-friendly.

## Visual Language

Suggested status badges:

- Completed: green background/text.
- In progress: blue background/text.
- Next-week follow-up: amber background/text.
- Blocked/delayed: red background/text.
- Unknown/other: gray background/text.

Suggested source badges:

- TFS MCP: indigo.
- Tencent Cloud Docs: sky.
- Kingsoft Docs: emerald.
- Other MCP: violet.
- Pasted/file content: slate.

## Content Requirements

The HTML must show:

- report title and period
- data source overview
- weekly statistics
- project summary grouped by project or hospital/customer
- weekly work completion/progress
- key work
- accomplishments and deliverables
- issues and risks
- next-week plans
- weekly summary

Do not rely on local CSS, JavaScript frameworks, images, or build tools.
