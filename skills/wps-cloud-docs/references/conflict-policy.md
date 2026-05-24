# Conflict Policy

Use the lowest-risk write strategy that fits the task.

## Before Writing

- Record URL, title, file token or short-link id.
- Read current content through API.
- Capture version, modified time, ETag, or content hash when available.

## Write Strategies

| Strategy | Use When | Behavior |
| --- | --- | --- |
| Append-only | Adding a test row/message | Safe default; avoids overwriting existing content. |
| Patch | Updating known cells/fields | Re-read target range, update exact cells. |
| Overwrite | Replacing file content | Only with explicit user approval and version check. |

## Conflict Handling

If the remote version changes between read and write:

1. Stop the write unless the operation is append-only and the append target can be recalculated.
2. Re-read the relevant range.
3. Recompute the patch.
4. Report the detected conflict in the final response.

Never resolve conflicts by opening the document in a local browser or local WPS plugin. Ask for API metadata or a refreshed token when the API cannot determine the current state.
