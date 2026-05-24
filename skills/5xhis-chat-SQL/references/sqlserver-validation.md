# SQL Server Validation

Use `scripts/validate_sqlserver.py` when the user provides SQL Server connectivity or asks to verify generated SQL against a database.

## Configuration

Supported environment variables:

```bash
SQLSERVER_CONN_STR="DRIVER={ODBC Driver 18 for SQL Server};SERVER=host,1433;DATABASE=HIS;UID=user;PWD=password;TrustServerCertificate=yes"
SQLSERVER_DSN="his_dsn"

SQLSERVER_HOST="host"
SQLSERVER_PORT="1433"
SQLSERVER_DATABASE="HIS"
SQLSERVER_USER="user"
SQLSERVER_PASSWORD="password"
SQLSERVER_DRIVER="ODBC Driver 18 for SQL Server"
SQLSERVER_TRUST_CERT="yes"
```

Precedence: `SQLSERVER_CONN_STR`, then `SQLSERVER_DSN`, then host/database/user/password.

## Commands

```bash
python3 /Users/mac/skills/5xhis-chat-SQL/scripts/validate_sqlserver.py --sql query.sql --mode parse
python3 /Users/mac/skills/5xhis-chat-SQL/scripts/validate_sqlserver.py --sql query.sql --mode noexec
python3 /Users/mac/skills/5xhis-chat-SQL/scripts/validate_sqlserver.py --sql query.sql --mode sample --max-rows 20
```

## Modes

| Mode | Purpose | Notes |
|---|---|---|
| `parse` | SQL Server syntax parse | Uses `SET PARSEONLY ON`; may not fully validate object names. |
| `noexec` | Compile without execution | Uses `SET NOEXEC ON`; good default for generated SQL. |
| `sample` | Run read-only query with row limit | Rejects obvious write statements; use for final spot check. |

## Safety

`sample` mode rejects SQL containing common write/DDL keywords. This is a guardrail, not a full SQL firewall. For production databases, prefer `parse` or `noexec` first.

## Common Fixes

- `Invalid object name`: table/view name differs in the target database; search `references/raw/HIS视图信息.txt` and `references/raw/数据字典.txt`, or ask the user for the target schema.
- `Invalid column name`: check aliases and view columns; raw table and view may expose different field names.
- `Conversion failed`: date or numeric field is stored as dirty text; use `TRY_CONVERT`.
- `Ambiguous column name`: qualify all fields with table aliases.
- Timeout: add narrower date range, prefilter cohort in a CTE/temp table, or verify indexes.
