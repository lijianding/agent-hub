---
name: tfswps-query-person
description: 查询当前日期、指定日期、本周或本月各业务条线最新负责人信息时使用。优先读取金山文档/WPS 云文档/腾讯文档值班表，支持下钻嵌套文档链接、解析不同表格结构和多种日期格式，输出产品负责人、开发负责人、测试负责人；当共享文档缺失或不可读时，按本周、本月、近三个月逐步扩大范围查询 TFS 需求系统补齐负责人。
---

# Tfswps Query Person

## Goal

Find the latest owner information for each relevant line on the target date: 产品负责人, 开发负责人, 测试负责人. Prefer the shared duty/rotation documents, drill into nested document links, and use TFS only as a fallback for missing or low-confidence fields.

Default target date: current date in `Asia/Shanghai`. Always show the exact date used.

## Local KDocs Bridge

This skill is wired to the local KDocs capability shipped in:

- `/Users/mac/Downloads/kdocs`
- `/Users/mac/.local/bin/kdocs-cli`

Always prefer the bridge script below instead of manually stitching KDocs commands:

```bash
cd /Users/mac/.codex/skills/tfswps-query-person
python3 scripts/query_kdocs.py doctor
python3 scripts/query_kdocs.py read-share --url "https://www.kdocs.cn/l/xxxxx"
python3 scripts/query_kdocs.py read-source-set --source-json references/source-documents.json --output-dir /tmp/current-line-kdocs
```

If `kdocs-cli` is missing from `PATH`, the bridge script must first try `/Users/mac/.local/bin/kdocs-cli`. If the binary is absent, it must install from `/Users/mac/Downloads/kdocs/scripts/setup.sh`.

## Local TFS MCP Bridge

TFS fallback is wired to WinCode's built-in TFS 2018 MCP server:

- MCP config: `/Users/mac/WinCode/.claude/settings.json`, server name `tfs2018`
- MCP server: `/Applications/WinCode.app/Contents/Resources/claude-config/mcp-plugins/tfs-mcp-builtin/mcp-server.js`
- Mapping file: `references/tfs-mapping.json`

Always prefer the bridge script below for TFS reads. It loads WinCode's existing MCP environment and must not print or persist credentials.

```bash
cd /Users/mac/.codex/skills/tfswps-query-person
python3 scripts/query_tfs.py doctor
python3 scripts/query_tfs.py call --collection WN_HIS --tool tfs_search_work_items --args '{"keyword":"院感"}'
python3 scripts/query_tfs.py owner-fallback --line "院感" --target-date YYYY-MM-DD
```

If the exact user-provided path `/Users/mac/WinCode/mcp-tfs2018` is absent, use the WinCode built-in server above. It is the active TFS MCP implementation referenced by `/Users/mac/WinCode/scripts/call_tfs_mcp.js`.

## Source Priority

Load `references/source-documents.json` first. Process sources in the listed order because these are the authoritative shared schedules:

1. 门急诊现场值班表
2. 60HIS值班表, including the linked 腾讯文档 sheet
3. WiNEX集成研发日常值班表
4. 住院医生站值班表
5. 值班表-长沙测试部
6. 病历&病案值班表
7. 病历模板组值班表2026
8. 业务中台研发部值班表

## Workflow

1. Resolve the target date and week/month boundaries.
2. Read every source in `references/source-documents.json` through `scripts/query_kdocs.py` first:
   - Shared links: `drive get-share-info` to resolve `link_id`, then `drive get-file-info`.
   - KDocs/WPS tables: `sheet get-sheets-info` then `sheet get-range-data`.
   - KDocs/WPS doc/text/PDF: dispatch by file type to `otl block-query` or `drive read-file-content`.
   - The local bridge script is responsible for converting sparse cell payloads into dense 2D arrays for downstream parsing.
   - Tencent docs: use browser/API/export capability if available; otherwise search online or use the `find-skills` skill to locate a current online-doc integration before giving up.
3. Save each normalized bridge result as a temporary `.json`, `.csv`, `.tsv`, or `.txt` file, then run:

```bash
cd /Users/mac/.codex/skills/tfswps-query-person
python3 scripts/extract_owners.py --target-date YYYY-MM-DD --input /absolute/path/raw_doc.json --source-json references/source-documents.json
```

4. Extract nested links from each raw result. For any `kdocs.cn`, `wps.cn`, or `docs.qq.com` link found inside a source, open it and repeat the same read/parse flow. If content or nested links cannot be read with the installed KDocs/Tencent capabilities, immediately look up a relevant online-document skill/integration and use it if available. Limit normal recursion to depth 3 unless the user explicitly asks for deeper traversal.
5. Merge candidates by line. Prefer rows whose date/range contains the target date, then rows from a current-week sheet, then current-month evidence. Prefer explicit role columns over inferred free text.
6. Use TFS fallback only for missing roles, missing lines, stale rows, or inaccessible shared docs. Call `scripts/query_tfs.py owner-fallback --line "<条线>" --target-date YYYY-MM-DD` for each missing line.

## Table Interpretation Rules

Handle document variation by meaning, not fixed columns.

- Date fields: `日期`, `值班日期`, `时间`, `周`, `星期`, `月份`, `开始日期`, `结束日期`, `有效期`.
- Line fields: `条线`, `系统`, `产品线`, `模块`, `项目`, `团队`, `组别`, `部门`.
- Product owner fields: `产品负责人`, `产品经理`, `需求负责人`, `需求接口人`, `产品`.
- Development owner fields: `开发负责人`, `研发负责人`, `技术负责人`, `开发接口人`, `开发`.
- Test owner fields: `测试负责人`, `测试接口人`, `质量负责人`, `QA`, `测试`.

Support formats such as `2026-05-20`, `2026/5/20`, `5月20日`, `05.20`, `5/20-5/26`, `本周`, `本月`, `周三`, Excel serial dates, and date values split across start/end columns.

When a sheet uses merged cells or blank repeated cells, carry forward the nearest non-empty date or line value from previous rows only within the same visible table block.

## TFS Fallback

When shared docs cannot provide a complete answer, query TFS with the smallest useful time window first:

1. 本周: `scripts/query_tfs.py owner-fallback` calls `tfs_get_recent_resolved(days=7)` for the mapped collection/projects and filters by line keywords.
2. 本月: if 本周 has no useful evidence, the script expands to days since the first day of the current month.
3. 近三个月: if 本月 still has no useful evidence, the script expands to `90` days.
4. 标题搜索: if no recent resolved evidence exists, the script uses `tfs_search_work_items` with mapped keywords as the last automatic fallback.
5. Wider history only when the user asks or the line has no recent demand evidence.

For each candidate TFS work item, inspect the requirement and its children:

- 产品负责人: prefer explicit custom fields or requirement owner/assigned person when the title/description indicates the target line.
- 开发负责人: prefer child task owner with development keywords, then implementation owner, then recent commit owner as weak evidence.
- 测试负责人: prefer child task/Bug owner with test/QA/验证 keywords.

Never let a weak TFS inference overwrite a direct current-date row from a shared schedule. Mark TFS-derived values as inferred unless the work item explicitly states the role.

The bridge currently extracts explicit owner fields from returned `fields` by field-name meaning. If no explicit development owner is present, it may use `System.AssignedTo` as a weak development-owner inference and must label that inference in the final evidence.

## Output Contract

Return a concise table with:

- 查询日期
- 条线
- 产品负责人
- 开发负责人
- 测试负责人
- 来源
- 证据, such as sheet name, row text, nested link, or TFS work item ID
- 置信度: 高/中/低
- 缺口或备注

If a source or nested link cannot be read, state the exact URL/title and the fallback used. Do not fabricate owner names.

## Helper Script

- `scripts/query_kdocs.py`: installs/checks the local KDocs CLI when needed, resolves share links, queries KDocs sheets/docs, and exports normalized JSON.
- `scripts/query_tfs.py`: starts WinCode's built-in TFS MCP, lists tools, calls MCP tools, and performs owner fallback by line/date.
- `scripts/extract_owners.py`: normalizes table/text exports into candidate owner records and extracts nested links.
