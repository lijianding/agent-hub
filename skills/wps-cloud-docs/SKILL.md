---
name: wps-cloud-docs
description: Read, write, inspect, and monitor Kingsoft WPS/KDocs shared cloud documents through official online APIs or discovered online skill/API integrations. Use when the user provides a kdocs.cn/wps.cn document link, asks to connect 金山文档/WPS 云文档, update shared docs, append rows, test API write access, or build WPS document automation. Do not use local browser editing, local WPS plugins, or manual UI automation as an implementation path.
metadata:
  short-description: Read and write WPS/KDocs cloud documents
---

# WPS Cloud Docs

Use this skill to operate 金山文档 / WPS 云文档 safely from Codex using online APIs only.

## Workflow

1. Identify the document from a shared URL or file token.
2. Search or verify the current online API/skill integration before implementation when the endpoint is unclear.
3. Choose an API path:
   - WPS/KDocs Open Platform KSheet cells API for normal online worksheet cells.
   - WPS/KDocs Open Platform KSheet records API for KSheet data tables.
   - WPS/KDocs Open Platform DBT records API for lightweight tables.
   - AirScript cloud-document API only when the user accepts an online AirScript solution.
4. Read remote state before writing whenever credentials and an endpoint allow it.
5. Write the smallest possible API patch.
6. Re-read through API or inspect the API response.
7. Report whether the API write succeeded, failed due to permissions/token, or needs credentials.

## Scripts

Run scripts from this skill directory unless the user asks otherwise:

```bash
python3 scripts/resolve_link.py "https://www.kdocs.cn/l/..."
python3 scripts/kdocs_cli.py probe "https://www.kdocs.cn/l/..."
python3 scripts/kdocs_cli.py update-cells --file-token FILE --sheet-idx 0 --row 270 --col 0 --value "Codex write test"
python3 scripts/kdocs_cli.py create-records --file-token FILE --sheet-id SHEET --fields-json '{"名称":"Codex write test"}'
```

The API scripts read these environment variables:

```text
WPS_ACCESS_TOKEN
WPS_API_BASE
WPS_APP_ID
WPS_APP_SECRET
```

`WPS_API_BASE` defaults to `https://openapi.kdocs.cn`.

## Safety Rules

- Never invent credentials or persist tokens in the skill.
- Do not use local browser editing, local WPS plugins, OS-level UI automation, or manual copy/paste as a write path.
- If no access token, file token, sheet index/id, or endpoint is available, stop and ask for the missing API credential/configuration.
- Before writing, capture the file token, sheet index/id, target range or record fields, and any version/hash signal available from API responses.
- Only add the exact content requested by the user.
- If the API returns permission errors, stop and report the missing scope/token state instead of trying to bypass permissions.

## References

- Read `references/api-matrix.md` when choosing an API endpoint.
- Read `references/conflict-policy.md` before multi-step edits or overwrite operations.
- Read `references/online-sources.md` when explaining why API-only is required.
