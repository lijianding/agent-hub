#!/usr/bin/env python3
"""Export SQL metadata and programmable-object definitions into a portable archive.

The exporter reads connection settings from environment variables or the local
project .env at runtime. Credentials are never written to the archive.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pyodbc
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "knowledge" / "customer-current"
SAFE_NAME = re.compile(r"[^A-Za-z0-9_.-]+")


def qident(value: str) -> str:
    return "[" + value.replace("]", "]]" ) + "]"


def safe_name(value: str) -> str:
    return SAFE_NAME.sub("_", value).strip("._") or "unnamed"


def connection() -> pyodbc.Connection:
    load_dotenv(ROOT / ".env", override=False)
    server = os.getenv("DB_SERVER")
    port = os.getenv("DB_PORT", "1433")
    database = os.getenv("DB_NAME")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    if not all([server, database, user, password]):
        raise SystemExit("DB_SERVER/DB_NAME/DB_USER/DB_PASSWORD must be set at runtime")
    driver = next((d for d in pyodbc.drivers() if "SQL Server" in d), None)
    if not driver:
        raise SystemExit("No SQL Server ODBC driver is installed")
    conn_str = (
        f"DRIVER={{{driver}}};SERVER={server},{port};DATABASE={database};"
        f"UID={user};PWD={password};Encrypt=no;TrustServerCertificate=yes;"
        "Connection Timeout=30"
    )
    return pyodbc.connect(conn_str)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text or "", encoding="utf-8")


def export_objects(cur: pyodbc.Cursor, out: Path) -> dict[str, int]:
    cur.execute(
        """
        SELECT s.name AS schema_name, o.name AS object_name, o.type, o.type_desc,
               o.create_date, o.modify_date, m.definition
        FROM sys.objects o
        JOIN sys.schemas s ON s.schema_id=o.schema_id
        JOIN sys.sql_modules m ON m.object_id=o.object_id
        WHERE m.definition IS NOT NULL
          AND o.type IN ('P','V','FN','IF','TF','TR')
        ORDER BY o.type_desc, s.name, o.name
        """
    )
    counts: dict[str, int] = {}
    index: list[dict] = []
    for row in cur.fetchall():
        schema, name, obj_type, type_desc, created, modified, definition = row
        category = {
            "P ": "procedures", "V ": "views", "FN": "functions",
            "IF": "functions", "TF": "functions", "TR": "triggers",
        }.get(obj_type, "other")
        filename = f"{safe_name(schema)}.{safe_name(name)}.sql"
        write_text(out / "objects" / category / filename, definition)
        counts[type_desc] = counts.get(type_desc, 0) + 1
        index.append({
            "schema": schema,
            "name": name,
            "type": type_desc,
            "file": f"objects/{category}/{filename}",
            "create_date": created.isoformat() if created else None,
            "modify_date": modified.isoformat() if modified else None,
        })
    write_text(out / "objects" / "index.json", json.dumps(index, ensure_ascii=False, indent=2))
    return counts


def export_dictionary(cur: pyodbc.Cursor, out: Path) -> dict[str, int]:
    tables = {
        "dict_tables": "SELECT * FROM dbo.dict_tables ORDER BY id",
        "dict_columns": "SELECT * FROM dbo.dict_columns ORDER BY id",
        "dict_relationships": "SELECT * FROM dbo.dict_relationships ORDER BY id",
        "dict_field_rules": "SELECT * FROM dbo.dict_field_rules ORDER BY id",
        "dict_query_templates": "SELECT * FROM dbo.dict_query_templates ORDER BY id",
    }
    counts: dict[str, int] = {}
    for name, sql in tables.items():
        cur.execute(sql)
        columns = [d[0] for d in cur.description]
        rows = [dict(zip(columns, row)) for row in cur.fetchall()]
        write_text(out / "metadata" / f"{name}.json", json.dumps(rows, ensure_ascii=False, indent=2, default=str))
        counts[name] = len(rows)
    return counts


def copy_common_docs(out: Path) -> list[str]:
    target = out / "common" / "data-dictionary"
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    for src in (ROOT / "docs").glob("*.md"):
        dst = target / src.name
        shutil.copy2(src, dst)
        copied.append(str(dst.relative_to(out)))
    return copied


def copy_query_assets(out: Path) -> list[str]:
    target = out / "query-assets"
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    for src in (ROOT / "uploads").glob("*.sql"):
        dst = target / src.name
        shutil.copy2(src, dst)
        copied.append(str(dst.relative_to(out)))
    return copied


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    out: Path = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with connection() as conn:
        cur = conn.cursor()
        object_counts = export_objects(cur, out)
        dictionary_counts = export_dictionary(cur, out)
    copied = copy_common_docs(out)
    query_assets = copy_query_assets(out)
    manifest = {
        "archive_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_database": "configured-at-runtime",
        "credentials_included": False,
        "contains_business_rows": False,
        "object_counts": object_counts,
        "dictionary_counts": dictionary_counts,
        "common_documents": copied,
        "query_assets": query_assets,
        "notes": [
            "SQL definitions and metadata only; no patient/business result rows exported.",
            "Object definitions may contain historical comments or sample literals; review before external sharing.",
            "Database connection belongs in a separate deployment secret/config file.",
            "Objects named *_bak_* and dated historical versions are retained for audit and rollback.",
        ],
    }
    write_text(out / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    print(json.dumps({"output": str(out), "object_counts": object_counts, "dictionary_counts": dictionary_counts}, ensure_ascii=False))


if __name__ == "__main__":
    main()
