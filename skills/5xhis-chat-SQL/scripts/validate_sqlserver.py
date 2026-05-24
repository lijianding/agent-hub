#!/usr/bin/env python3
"""Validate generated SQL Server scripts for the 5xHIS Chat SQL skill."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path


WRITE_KEYWORDS = re.compile(
    r"\b(ALTER|CREATE|DELETE|DROP|EXEC|EXECUTE|INSERT|MERGE|TRUNCATE|UPDATE|"
    r"GRANT|REVOKE|BACKUP|RESTORE|DBCC)\b",
    re.IGNORECASE,
)


def load_sql(path: str | None, inline: str | None) -> str:
    if inline:
        return inline
    if path:
        return Path(path).read_text(encoding="utf-8-sig")
    return sys.stdin.read()


def build_connection_string() -> str:
    conn_str = os.getenv("SQLSERVER_CONN_STR")
    if conn_str:
        return conn_str

    dsn = os.getenv("SQLSERVER_DSN")
    if dsn:
        database = os.getenv("SQLSERVER_DATABASE", "")
        user = os.getenv("SQLSERVER_USER", "")
        password = os.getenv("SQLSERVER_PASSWORD", "")
        parts = [f"DSN={dsn}"]
        if database:
            parts.append(f"DATABASE={database}")
        if user:
            parts.append(f"UID={user}")
        if password:
            parts.append(f"PWD={password}")
        return ";".join(parts)

    host = os.getenv("SQLSERVER_HOST")
    database = os.getenv("SQLSERVER_DATABASE")
    user = os.getenv("SQLSERVER_USER")
    password = os.getenv("SQLSERVER_PASSWORD")
    if not all([host, database, user, password]):
        raise SystemExit(
            "Missing SQL Server config. Set SQLSERVER_CONN_STR, SQLSERVER_DSN, "
            "or SQLSERVER_HOST/SQLSERVER_DATABASE/SQLSERVER_USER/SQLSERVER_PASSWORD."
        )

    port = os.getenv("SQLSERVER_PORT", "1433")
    driver = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 18 for SQL Server")
    trust_cert = os.getenv("SQLSERVER_TRUST_CERT", "yes")
    encrypt = os.getenv("SQLSERVER_ENCRYPT", "yes")
    return (
        f"DRIVER={{{driver}}};SERVER={host},{port};DATABASE={database};"
        f"UID={user};PWD={password};Encrypt={encrypt};"
        f"TrustServerCertificate={trust_cert}"
    )


def connect():
    try:
        import pyodbc  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "pyodbc is required. Install it in the active Python environment "
            "and ensure a SQL Server ODBC driver is installed."
        ) from exc
    return pyodbc.connect(build_connection_string(), timeout=10)


def assert_sample_safe(sql: str) -> None:
    cleaned = re.sub(r"--.*?$|/\*.*?\*/", "", sql, flags=re.MULTILINE | re.DOTALL)
    if WRITE_KEYWORDS.search(cleaned):
        raise SystemExit(
            "Refusing to execute sample mode because the SQL appears to contain "
            "write/DDL/procedure keywords. Use parse/noexec or review manually."
        )


def wrap_sql(sql: str, mode: str, max_rows: int) -> str:
    if mode == "parse":
        return f"SET PARSEONLY ON;\n{sql}\nSET PARSEONLY OFF;"
    if mode == "noexec":
        return f"SET NOEXEC ON;\n{sql}\nSET NOEXEC OFF;"
    if mode == "sample":
        return f"SET ROWCOUNT {max_rows};\n{sql}\nSET ROWCOUNT 0;"
    raise ValueError(mode)


def run(sql: str, mode: str, max_rows: int) -> int:
    if mode == "sample":
        assert_sample_safe(sql)

    conn = connect()
    conn.timeout = 60
    cursor = conn.cursor()
    wrapped = wrap_sql(sql, mode, max_rows)
    cursor.execute(wrapped)

    result_sets = 0
    rows_preview = []
    while True:
        if cursor.description:
            result_sets += 1
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchmany(max_rows)
            if rows and not rows_preview:
                rows_preview.append((columns, rows))
        if not cursor.nextset():
            break

    conn.rollback()
    print(f"OK: mode={mode}, result_sets={result_sets}")
    if rows_preview:
        columns, rows = rows_preview[0]
        print("Columns:", "\t".join(str(c) for c in columns))
        for row in rows:
            print("Row:", "\t".join("" if v is None else str(v) for v in row))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate SQL Server/T-SQL scripts.")
    parser.add_argument("--sql", help="Path to SQL file. Reads stdin if omitted.")
    parser.add_argument("--query", help="Inline SQL string.")
    parser.add_argument("--mode", choices=["parse", "noexec", "sample"], default="noexec")
    parser.add_argument("--max-rows", type=int, default=20)
    args = parser.parse_args()

    sql = load_sql(args.sql, args.query).strip()
    if not sql:
        raise SystemExit("No SQL provided.")
    return run(sql, args.mode, args.max_rows)


if __name__ == "__main__":
    raise SystemExit(main())
