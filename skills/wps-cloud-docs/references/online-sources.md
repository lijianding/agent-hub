# Online Sources

Use these online surfaces before implementing or explaining a WPS/KDocs integration:

| Source | URL | Notes |
| --- | --- | --- |
| KSheet overview | https://developer.kdocs.cn/server/ksheet/overview.html | Online spreadsheet APIs require a user access token. |
| API overview | https://developer.kdocs.cn/server/guide/api-overview.html | Lists WPS 表格, KSheet, DBT, conversion, extraction, and webhook endpoints. |
| KSheet update cells | https://developer.kdocs.cn/server/ksheet/workbook-update-cells.html | `POST /api/v1/openapi/ksheet/:file_token/sheets/:sheet_idx/cells`; body uses `ranges[]`. |
| KSheet get cells | https://developer.kdocs.cn/server/ksheet/workbook-get-cells.html | `GET /api/v1/openapi/ksheet/:file_token/sheets/:sheet_idx/cells`. |
| KSheet create records | https://developer.kdocs.cn/server/ksheet/create-records.html | `POST /api/v1/openapi/ksheet/:file_token/sheets/:sheet_id/records`; body uses `records[].fields`. |
| AirScript KSDrive | https://airsheet.wps.cn/docs/api/advanced/KSDrive.html | Online AirScript cloud-document API; acceptable only as a WPS-hosted online automation path. |

If the user asks for "网上查找 skills", search current public/private skill libraries where available, but do not use local browser editing as a substitute for an API.
