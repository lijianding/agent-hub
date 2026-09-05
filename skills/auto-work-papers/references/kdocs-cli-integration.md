# KDocs CLI Integration

Use this note when `auto-work-papers` writes reviewed records into 金山云文档.

## Preferred Path

1. Install `kdocs-cli`.
2. Authenticate with `kdocs-cli auth login` or `kdocs-cli auth set-token`.
3. Add the project document URL to `config/projects.json`.
4. Run `scripts/cli.py memo/add/ingest` with `--project` or rely on `default_project`.

## Config Mapping

- `document_url`: KDocs shared link, such as `https://www.kdocs.cn/l/xxxx`.
- `file_id`: optional direct KDocs file id.
- `sheet_name`: worksheet name, default `工作底稿`.
- `sheet_id`: optional exact worksheet id, highest priority when provided through CLI.
- `sheet_idx`: optional zero-based worksheet index fallback.

## What the Bridge Does

- Runs `kdocs-cli auth status` and requires authenticated keychain state.
- Resolves `file_id` from the shared link when needed.
- Reads worksheet headers, dropdown rules, date columns and existing records.
- Writes rows one by one with values and data-row formatting.
- Calls `sheet get-range-data` after each row to verify the result.

## Notes

Do not write tokens into configs or docs. Credentials should stay in the system keychain managed by `kdocs-cli`.
