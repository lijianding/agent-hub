# KDocs CLI Integration

Use this note when the user wants `auto-work-papers` to write reviewed records into 金山云文档.

## Preferred Path

1. Install `kdocs-cli` with `bash /Users/mac/Downloads/kdocs/scripts/setup.sh`.
2. Authenticate with `kdocs-cli auth login` or `kdocs-cli auth set-token "<token>"`.
3. In the web UI, choose `云端共享文档` -> `金山文档` -> `KDocs CLI（推荐）`.
4. Fill `file_id` and one of `sheet_id`, `sheet_name`, or `sheet_idx`.
5. Keep `preview_only` enabled for the first run, then send once the preview looks correct.

## Config Mapping

- `file_id`: KDocs file id used by `sheet.*` APIs.
- `sheet_id`: exact worksheet id, highest priority.
- `sheet_name`: human-friendly fallback when `sheet_id` is unknown.
- `sheet_idx`: zero-based worksheet index fallback.
- `start_row`: zero-based row offset in KDocs API terms. Default `1` means writing from the second row, which fits a sheet whose first row already contains headers.
- `start_col`: zero-based column offset. Default `0` means the first column.

## What the Bridge Does

- Runs `kdocs-cli auth status` and requires authenticated keychain state.
- Calls `sheet get-sheets-info` to resolve the target worksheet.
- Calls `sheet update-range-data` with `opType=formula` for each cell.
- Calls `sheet get-range-data` on the written range to verify the result.

## When To Fall Back

Use the legacy OpenAPI HTTP mode only when the user specifically wants to provide `access_token` and endpoint templates manually, or when `kdocs-cli` is unavailable in the environment.
