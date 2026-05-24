# GitHub / API Fetching Notes

This skill packages the practical fetching strategy below so agents can try configured document sources before asking the user for an export.

## Tencent Docs

- Reference implementation: `easy-wx/qq-doc` on GitHub.
- Repository: https://github.com/easy-wx/qq-doc
- Frontend parsing reference: `jobyrao/qq-sheet` on GitHub.
- Repository: https://github.com/jobyrao/qq-sheet
- The project describes a Python SDK for Tencent Docs OpenAPI, including file operations, import/export, permissions, and document metadata.
- Direct page requests for `docs.qq.com/sheet/...` return a frontend shell. The visible sheet data is loaded through `dop-api/opendoc` JSONP; workbook payloads are compressed binary blocks, commonly base64 + zlib. Anonymous requests may expose initial readable chunks but not a clean CSV/JSON table API.
- For this work-paper table, date filtering must use the header semantics. The default query field is `实际解决日期` (`actual_date`), not `提出日期`, because daily reports should reflect tasks actually handled/closed on the report date.
- Packaged approach in this skill:
  1. If `local_path` or `export_path` is configured, parse JSON/CSV/TSV/XLSX directly.
  2. Otherwise fetch the public Tencent Docs page and extract safe metadata from `window.basicClientVars`.
  3. Then request the page's `opendoc-jsonp` URL, decode JSONP, and try to decompress initial workbook/block data.
  4. Extract `globalPadId`, `padSubId`, `rev`, and `maxRow` from `clientVars.collab_client_vars`; do not use the short URL `padId` for row reads, otherwise `/dop-api/get/sheet` can return `ProPadMeta is empty`.
  5. Call `/dop-api/get/sheet` with `tab/subId`, `globalPadId`, `startrow`, `endrow=maxRow`, `nowb=1`, and `rev` to fetch the same sheet blocks the frontend uses.
  6. When the binary workbook cannot be mapped into exact cells, extract readable UTF-8 text chunks, keep pure date chunks, understand the table headers, segment by the configured date field, and create traceable tasks.
  7. For exact row/column fidelity, prefer Tencent Docs OpenAPI/MCP export based on the `qq-doc` style solution.

### Known Tencent Docs failure mode

If the browser view shows more rows than this skill reads, first compare the configured `tab` and the current sheet page name, then check whether those rows are hidden, filtered, not anonymously readable, or stored as formulas/serial date values that are not exposed as visible text in the public compressed payload. The skill only reads the configured URL and does not use cookies or data outside configuration.

## Kingsoft / WPS / KDocs

- Official API reference: https://developer.kdocs.cn/server/ksheet/workbook-sheets-info.html
- The official platform documents sheet metadata and range-reading APIs.
- Packaged approach in this skill:
  1. If `local_path` or `export_path` is configured, parse JSON/CSV/TSV/XLSX directly.
  2. If `file_id` and `sheet_id` are configured, call `kdocs-cli sheet get-range-data`.
  3. If credentials or IDs are missing, report the missing fields without exposing secrets.

## Ticket MCP

- MCP tools are normally available inside the agent session, not inside a standalone Python process.
- Packaged approach in this skill:
  1. Parse `ticket_mcp.local_path` when an MCP export exists.
  2. Otherwise record the configured `server/tool` as `待 MCP 调用`.
  3. Agents should call the configured MCP tool, normalize results, then pass them to `generate_daily_report.py`.
