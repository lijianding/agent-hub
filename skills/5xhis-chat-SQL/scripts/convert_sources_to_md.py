#!/usr/bin/env python3
"""Create compact Markdown indexes from raw CSV/TXT/XLSX files."""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "references" / "raw"
DEFAULT_OUTPUT = ROOT / "references" / "generated"


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def read_text_sample(path: Path, limit: int = 12000) -> str:
    raw = path.read_bytes()[:limit]
    for enc in ("utf-8-sig", "gb18030", "gbk", "big5", "latin1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def csv_summary(path: Path, output: Path, rows: int) -> None:
    sample = read_text_sample(path, 1024 * 1024)
    try:
        dialect = csv.Sniffer().sniff(sample[:4096]) if "," in sample[:4096] else csv.excel
    except csv.Error:
        dialect = csv.excel
    records = []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.reader(f, dialect)
        for idx, row in enumerate(reader):
            if idx >= rows:
                break
            records.append(row)

    width = max((len(r) for r in records), default=0)
    name = path.stem
    lines = [
        f"# {name}",
        "",
        f"- Source: `{path.name}`",
        f"- Size: {path.stat().st_size:,} bytes",
        f"- SHA256: `{file_digest(path)}`",
        f"- Sample rows: {len(records)}",
        f"- Detected columns in widest sampled row: {width}",
        "",
        "## Sample",
        "",
    ]
    if records:
        col_count = min(width, 12)
        headers = [f"col_{i + 1}" for i in range(col_count)]
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * col_count) + " |")
        for row in records:
            cells = [(row[i] if i < len(row) else "") for i in range(col_count)]
            cells = [c.replace("|", "\\|").replace("\n", " ")[:120] for c in cells]
            lines.append("| " + " | ".join(cells) + " |")
        if width > col_count:
            lines.append("")
            lines.append(f"> Only first {col_count} columns are shown because this CSV is wide.")
    else:
        lines.append("_No rows sampled._")
    output.joinpath(f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def txt_summary(path: Path, output: Path) -> None:
    text = read_text_sample(path, 24000)
    name = path.stem
    lines = [
        f"# {name}",
        "",
        f"- Source: `{path.name}`",
        f"- Size: {path.stat().st_size:,} bytes",
        f"- SHA256: `{file_digest(path)}`",
        "",
        "## Search Hints",
        "",
        "Use `rg -n \"表名|视图名|字段名\"` on the source file and load only nearby sections.",
        "",
        "## Opening Sample",
        "",
        "```text",
        text[:12000].rstrip(),
        "```",
    ]
    output.joinpath(f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def xlsx_summary(path: Path, output: Path, rows: int) -> None:
    name = path.stem
    lines = [
        f"# {name}",
        "",
        f"- Source: `{path.name}`",
        f"- Size: {path.stat().st_size:,} bytes",
        f"- SHA256: `{file_digest(path)}`",
    ]
    try:
        from openpyxl import load_workbook  # type: ignore

        wb = load_workbook(path, read_only=True, data_only=True)
        lines.extend(["", "## Sheets", ""])
        for ws in wb.worksheets:
            lines.append(f"### {ws.title}")
            lines.append("")
            sampled = []
            for i, row in enumerate(ws.iter_rows(values_only=True)):
                if i >= rows:
                    break
                sampled.append(["" if v is None else str(v) for v in row[:12]])
            if sampled:
                width = max(len(r) for r in sampled)
                headers = [f"col_{i + 1}" for i in range(width)]
                lines.append("| " + " | ".join(headers) + " |")
                lines.append("| " + " | ".join(["---"] * width) + " |")
                for row in sampled:
                    row = row + [""] * (width - len(row))
                    row = [c.replace("|", "\\|").replace("\n", " ")[:120] for c in row]
                    lines.append("| " + " | ".join(row) + " |")
            else:
                lines.append("_No rows sampled._")
            lines.append("")
    except Exception as exc:  # noqa: BLE001
        lines.extend(["", f"_Unable to inspect workbook: {exc}_", ""])
    output.joinpath(f"{name}.md").write_text("\n".join(lines), encoding="utf-8")


def build_index(output: Path) -> None:
    files = sorted(p for p in output.glob("*.md") if p.name != "index.md")
    lines = ["# Generated Reference Index", ""]
    for path in files:
        lines.append(f"- [{path.stem}]({path.name})")
    output.joinpath("index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert raw 5xHIS sources to Markdown indexes.")
    parser.add_argument("--input", default=str(RAW_DIR))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--rows", type=int, default=12)
    args = parser.parse_args()

    input_dir = Path(args.input)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)

    for path in sorted(input_dir.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        suffix = path.suffix.lower()
        if suffix == ".csv":
            csv_summary(path, output, args.rows)
        elif suffix == ".txt":
            txt_summary(path, output)
        elif suffix == ".xlsx":
            xlsx_summary(path, output, args.rows)

    build_index(output)
    print(f"Wrote Markdown indexes to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
