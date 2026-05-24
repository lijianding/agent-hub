# WPS/KDocs API Matrix

Official API surfaces change. Verify endpoint details against https://developer.kdocs.cn before production use. This skill is API-only and must not use local browser editing, local WPS plugins, or manual UI automation.

## Access Modes

| Mode | Best For | Requirements |
| --- | --- | --- |
| Open Platform API | Repeatable automation | App credentials or access token |
| AirScript cloud script | Online WPS-hosted automation | User accepts AirScript and enables the cloud-document service |
| WebOffice embedding | In-app collaborative editing | WebOffice integration setup; not a headless write path |

## Common Document Operations

| Operation | Preferred Path | Notes |
| --- | --- | --- |
| Resolve shared link | API metadata if token known | Short links may not expose file token directly; ask for file token when API cannot resolve it. |
| Read spreadsheet cells | KSheet / online spreadsheet API | Use precise ranges; return JSON/CSV. |
| Append spreadsheet row | KSheet cell update API | Read used range first, then update next row. |
| Update app-space file content | App document content update API | Use version or hash checks before overwrite. |
| Watch changes | Webhook if supported, polling otherwise | Poll version, modified time, or content hash. |
| Lightweight table events | Webhook where available | Treat as preferred near-real-time path. |

## Endpoint Configuration

The bundled CLI intentionally uses endpoint templates via `WPS_API_BASE` and conservative path defaults. If an organization uses a tenant-specific gateway, set:

```text
WPS_API_BASE=https://...
WPS_ACCESS_TOKEN=...
```

For undocumented or tenant-specific routes, add endpoint overrides in a wrapper rather than hard-coding secrets into the skill.

## Confirmed Official Endpoint Patterns

| Surface | Method + Path | Use |
| --- | --- | --- |
| WPS 表格 | `GET /api/v1/openapi/et/:file_token/sheets` | Get WPS spreadsheet sheet metadata. |
| WPS 表格 | `GET /api/v1/openapi/et/:file_token/sheets/:sheet_idx/cells` | Read WPS spreadsheet cells. |
| KSheet worksheet | `GET /api/v1/openapi/ksheet/:file_token/sheets` | Get online worksheet metadata. |
| KSheet worksheet | `GET /api/v1/openapi/ksheet/:file_token/sheets/:sheet_idx/cells` | Read worksheet cells. |
| KSheet worksheet | `POST /api/v1/openapi/ksheet/:file_token/sheets/:sheet_idx/cells` | Update worksheet cells. |
| KSheet data table | `GET /api/v1/openapi/ksheet/:file_token/schemas` | Get data table schema. |
| KSheet data table | `POST /api/v1/openapi/ksheet/:file_token/sheets/:sheet_id/records` | Create records. |
| DBT lightweight table | `POST /api/v1/openapi/dbt/:file_token/sheets/:sheet_id/records` | Create lightweight-table records. |

For KSheet cell updates, body uses `ranges[]` with `op_type`, `row_from`, `row_to`, `col_from`, `col_to`, and `formula`. Coordinates are zero-based.

For KSheet record creation, body uses `records[]`, where each record has `fields`.
