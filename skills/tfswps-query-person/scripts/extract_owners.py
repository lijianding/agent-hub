#!/usr/bin/env python3
"""Extract tfswps-query-person candidates from exported schedule content."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
from collections import defaultdict
from typing import Any, Iterable


LINK_RE = re.compile(r"https?://(?:www\.)?(?:kdocs\.cn|wps\.cn|docs\.qq\.com)/[^\s\"'<>，。；）)]+")

FIELD_ALIASES = {
    "date": ["日期", "值班日期", "时间", "值班时间", "周", "星期", "月份", "有效期"],
    "start_date": ["开始日期", "起始日期", "开始时间", "起始时间", "从"],
    "end_date": ["结束日期", "截止日期", "结束时间", "截止时间", "至"],
    "line": ["条线", "系统", "产品线", "模块", "项目", "团队", "组别", "部门"],
    "product_owner": ["产品负责人", "产品经理", "需求负责人", "需求接口人", "产品"],
    "dev_owner": ["开发负责人", "研发负责人", "技术负责人", "开发接口人", "开发", "研发"],
    "test_owner": ["测试负责人", "测试接口人", "质量负责人", "qa", "QA", "测试"],
}

ROLE_KEYS = ["product_owner", "dev_owner", "test_owner"]


def cell_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value).strip()


def iter_strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from iter_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from iter_strings(item)


def extract_links_from_value(value: Any) -> list[str]:
    seen: set[str] = set()
    links: list[str] = []
    for text in iter_strings(value):
        for match in LINK_RE.findall(text):
            cleaned = match.rstrip(".,;:，。；：")
            if cleaned not in seen:
                seen.add(cleaned)
                links.append(cleaned)
    return links


def looks_like_table(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) >= 2
        and all(isinstance(row, list) for row in value[: min(len(value), 5)])
        and max((len(row) for row in value[: min(len(value), 5)]), default=0) >= 2
    )


def collect_tables(value: Any, path: str = "root") -> list[tuple[str, list[list[str]]]]:
    tables: list[tuple[str, list[list[str]]]] = []
    if looks_like_table(value):
        rows = [[cell_text(cell) for cell in row] for row in value]
        tables.append((path, rows))
        return tables
    if isinstance(value, dict):
        for key, item in value.items():
            tables.extend(collect_tables(item, f"{path}.{key}"))
    elif isinstance(value, list):
        if value and all(isinstance(row, dict) for row in value):
            headers: list[str] = []
            for row in value:
                for key in row:
                    if key not in headers:
                        headers.append(str(key))
            if headers:
                rows = [headers]
                rows.extend([[cell_text(row.get(header, "")) for header in headers] for row in value])
                tables.append((path, rows))
        for idx, item in enumerate(value):
            tables.extend(collect_tables(item, f"{path}[{idx}]"))
    return tables


def read_input(path: str) -> tuple[Any, list[tuple[str, list[list[str]]]]]:
    suffix = os.path.splitext(path)[1].lower()
    with open(path, "r", encoding="utf-8-sig", errors="replace") as handle:
        text = handle.read()
    stripped = text.lstrip()
    if suffix == ".json" or stripped.startswith("{") or stripped.startswith("["):
        value = json.loads(text)
        return value, collect_tables(value)
    if suffix in {".csv", ".tsv"}:
        dialect = "excel-tab" if suffix == ".tsv" else "excel"
        rows = [[cell_text(cell) for cell in row] for row in csv.reader(text.splitlines(), dialect=dialect)]
        return text, [(os.path.basename(path), rows)]
    rows = text_to_rows(text)
    return text, [(os.path.basename(path), rows)] if rows else []


def text_to_rows(text: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if "\t" in stripped:
            rows.append([part.strip() for part in stripped.split("\t")])
        elif "|" in stripped:
            rows.append([part.strip() for part in stripped.strip("|").split("|")])
        elif "," in stripped and len(stripped.split(",")) >= 3:
            rows.append([part.strip() for part in stripped.split(",")])
        else:
            rows.append([stripped])
    return rows


def alias_score(text: str, aliases: list[str]) -> int:
    lower = text.lower()
    return max((len(alias) for alias in aliases if alias.lower() in lower), default=0)


def classify_header_cell(text: str) -> str | None:
    compact = re.sub(r"\s+", "", text)
    if not compact:
        return None
    best_key = None
    best_score = 0
    for key, aliases in FIELD_ALIASES.items():
        score = alias_score(compact, aliases)
        if score > best_score:
            best_key = key
            best_score = score
    return best_key


def detect_header(rows: list[list[str]]) -> tuple[int, dict[str, int]] | None:
    best: tuple[int, dict[str, int], int] | None = None
    for idx, row in enumerate(rows[:40]):
        mapping: dict[str, int] = {}
        for col, cell in enumerate(row):
            key = classify_header_cell(cell)
            if key and key not in mapping:
                mapping[key] = col
        score = sum(2 if key in ROLE_KEYS else 1 for key in mapping)
        if len(set(mapping) & set(ROLE_KEYS)) >= 1 and score >= 3:
            if best is None or score > best[2]:
                best = (idx, mapping, score)
    if not best:
        return None
    return best[0], best[1]


def parse_target_date(value: str | None) -> dt.date:
    if value:
        return dt.date.fromisoformat(value)
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()


def parse_month_day(text: str, year: int) -> dt.date | None:
    text = text.strip()
    patterns = [
        r"(?:(\d{4})[年/\-.])?\s*(\d{1,2})\s*[月/\-.]\s*(\d{1,2})\s*日?",
        r"(?:(\d{4})[年/\-.])?\s*(\d{1,2})\s*/\s*(\d{1,2})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if not match:
            continue
        parsed_year = int(match.group(1) or year)
        month = int(match.group(2))
        day = int(match.group(3))
        try:
            return dt.date(parsed_year, month, day)
        except ValueError:
            return None
    return None


def parse_excel_serial(text: str) -> dt.date | None:
    if not re.fullmatch(r"\d{5}(?:\.0)?", text.strip()):
        return None
    serial = int(float(text))
    if serial < 30000 or serial > 60000:
        return None
    return dt.date(1899, 12, 30) + dt.timedelta(days=serial)


def weekday_matches(text: str, target: dt.date) -> bool:
    weekdays = ["一", "二", "三", "四", "五", "六", "日"]
    weekday = weekdays[target.weekday()]
    return bool(re.search(rf"(星期|周)\s*{weekday}", text))


def cell_matches_date(text: str, target: dt.date) -> tuple[bool, str]:
    compact = re.sub(r"\s+", "", text)
    if not compact:
        return False, ""
    if "本周" in compact:
        return True, "本周"
    if "本月" in compact:
        return True, "本月"
    if weekday_matches(compact, target):
        return True, f"周{['一','二','三','四','五','六','日'][target.weekday()]}"
    serial = parse_excel_serial(compact)
    if serial:
        return serial == target, serial.isoformat()
    if any(sep in compact for sep in ["-", "~", "至", "到"]):
        parts = re.split(r"(?:-|~|至|到)", compact, maxsplit=1)
        if len(parts) == 2:
            start = parse_month_day(parts[0], target.year)
            end = parse_month_day(parts[1], target.year)
            if start and end:
                if end < start:
                    end = dt.date(start.year + 1, end.month, end.day)
                return start <= target <= end, f"{start.isoformat()}..{end.isoformat()}"
    parsed = parse_month_day(compact, target.year)
    if parsed:
        return parsed == target, parsed.isoformat()
    return False, ""


def clean_owner(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip(" ：:;；,，")
    value = re.sub(r"(电话|手机|tel|TEL)[:：]?\s*\d[-\d\s]+", "", value).strip()
    return value


def infer_role_from_text(text: str, role_key: str) -> str:
    labels = FIELD_ALIASES[role_key]
    label_pattern = "|".join(re.escape(label) for label in sorted(labels, key=len, reverse=True))
    match = re.search(rf"(?:{label_pattern})\s*[:：]\s*([^,，;；\n\r]+)", text, flags=re.I)
    return clean_owner(match.group(1)) if match else ""


def row_text(row: list[str]) -> str:
    return " | ".join(cell for cell in row if cell)


def parse_table(
    table_name: str,
    rows: list[list[str]],
    target: dt.date,
    source_name: str,
    line_hint: str,
) -> list[dict[str, Any]]:
    header = detect_header(rows)
    candidates: list[dict[str, Any]] = []
    carry: dict[str, str] = {"date": "", "start_date": "", "end_date": "", "line": ""}
    if header:
        header_idx, mapping = header
        data_rows = rows[header_idx + 1 :]
        for offset, row in enumerate(data_rows, start=header_idx + 2):
            if not any(cell.strip() for cell in row):
                carry = {"date": "", "start_date": "", "end_date": "", "line": ""}
                continue
            values: dict[str, str] = {}
            for key, col in mapping.items():
                values[key] = row[col].strip() if col < len(row) else ""
            for key in ["date", "start_date", "end_date", "line"]:
                if values.get(key):
                    carry[key] = values[key]
                elif carry.get(key):
                    values[key] = carry[key]
            matched_date, matched_label = True, ""
            date_text = values.get("date", "")
            if not date_text and (values.get("start_date") or values.get("end_date")):
                date_text = f"{values.get('start_date', '')}-{values.get('end_date', '')}"
            if date_text:
                matched_date, matched_label = cell_matches_date(date_text, target)
            roles = {role: clean_owner(values.get(role, "")) for role in ROLE_KEYS}
            if matched_date and any(roles.values()):
                line = values.get("line") or line_hint or source_name
                candidates.append(
                    {
                        "line": line,
                        "product_owner": roles["product_owner"],
                        "dev_owner": roles["dev_owner"],
                        "test_owner": roles["test_owner"],
                        "source": source_name,
                        "table": table_name,
                        "row_number": offset,
                        "matched_date": matched_label or date_text,
                        "evidence": row_text(row),
                        "confidence": "high" if date_text else "medium",
                    }
                )
        return candidates

    for idx, row in enumerate(rows, start=1):
        text = row_text(row)
        if not text:
            continue
        matched, label = cell_matches_date(text, target)
        if not matched and not any(alias in text for aliases in FIELD_ALIASES.values() for alias in aliases):
            continue
        roles = {role: infer_role_from_text(text, role) for role in ROLE_KEYS}
        if any(roles.values()):
            candidates.append(
                {
                    "line": line_hint or source_name,
                    "product_owner": roles["product_owner"],
                    "dev_owner": roles["dev_owner"],
                    "test_owner": roles["test_owner"],
                    "source": source_name,
                    "table": table_name,
                    "row_number": idx,
                    "matched_date": label,
                    "evidence": text,
                    "confidence": "medium" if matched else "low",
                }
            )
    return candidates


def load_sources(path: str | None) -> dict[str, dict[str, str]]:
    if not path:
        return {}
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    by_token: dict[str, dict[str, str]] = {}
    for source in data.get("sources", []):
        for url in source.get("urls", []):
            by_token[url] = source
        by_token[source.get("title", "")] = source
        if source.get("line_hint"):
            by_token[source["line_hint"]] = source
    return by_token


def guess_source(path: str, source_name: str | None, source_map: dict[str, dict[str, str]]) -> tuple[str, str]:
    if source_name:
        source = source_map.get(source_name, {})
        return source_name, source.get("line_hint", source_name)
    base = os.path.basename(path)
    for token, source in source_map.items():
        if token and token in base:
            return source.get("title", base), source.get("line_hint", source.get("title", base))
    return base, os.path.splitext(base)[0]


def merge_by_line(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rank = {"high": 3, "medium": 2, "low": 1}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in candidates:
        grouped[item["line"]].append(item)
    merged: list[dict[str, Any]] = []
    for line, items in grouped.items():
        items = sorted(items, key=lambda item: rank.get(item.get("confidence", "low"), 0), reverse=True)
        result = {
            "line": line,
            "product_owner": "",
            "dev_owner": "",
            "test_owner": "",
            "sources": [],
            "confidence": items[0].get("confidence", "low") if items else "low",
            "missing_roles": [],
        }
        for item in items:
            result["sources"].append(
                {
                    "source": item.get("source"),
                    "table": item.get("table"),
                    "row_number": item.get("row_number"),
                    "matched_date": item.get("matched_date"),
                    "evidence": item.get("evidence"),
                    "confidence": item.get("confidence"),
                }
            )
            for role in ROLE_KEYS:
                if not result[role] and item.get(role):
                    result[role] = item[role]
        result["missing_roles"] = [role for role in ROLE_KEYS if not result[role]]
        merged.append(result)
    return sorted(merged, key=lambda item: item["line"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", default=[], help="Raw exported JSON/CSV/TSV/text file. Repeatable.")
    parser.add_argument("--target-date", help="Target date as YYYY-MM-DD. Defaults to Asia/Shanghai today.")
    parser.add_argument("--source-name", help="Override source title for all inputs.")
    parser.add_argument("--source-json", help="Path to references/source-documents.json.")
    parser.add_argument("--links-only", action="store_true", help="Only print nested document links.")
    args = parser.parse_args()

    if not args.input:
        parser.error("--input is required")

    target = parse_target_date(args.target_date)
    source_map = load_sources(args.source_json)
    all_links: list[str] = []
    all_candidates: list[dict[str, Any]] = []

    for path in args.input:
        value, tables = read_input(path)
        source_name, line_hint = guess_source(path, args.source_name, source_map)
        for link in extract_links_from_value(value):
            if link not in all_links:
                all_links.append(link)
        for table_name, rows in tables:
            all_candidates.extend(parse_table(table_name, rows, target, source_name, line_hint))

    output = {
        "target_date": target.isoformat(),
        "nested_links": all_links,
        "candidates": all_candidates,
        "merged": merge_by_line(all_candidates),
    }
    if args.links_only:
        output = {"nested_links": all_links}
    json.dump(output, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
