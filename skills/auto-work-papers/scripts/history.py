"""
Historical context providers for content optimization.

The optimizer uses local, deterministic context first. If a TFS cache/export is
available it can also read it, but workbook writing never depends on network.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List

from diagnostics import warn_exc
from workbook_format import read_existing_records


def load_standard_text(skill_dir: str) -> str:
    candidates = [
        Path(skill_dir) / "assets" / "需求说明规范.md",
        Path("/Users/mac/WinCode/doc/需求登记规范范式.md"),
    ]
    chunks: List[str] = []
    for path in candidates:
        if path.exists():
            chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
    return "\n\n".join(chunks)


def load_history_records(excel_path: str, limit: int = 300) -> List[Dict[str, Any]]:
    try:
        return read_existing_records(excel_path, limit=limit)
    except Exception as exc:
        warn_exc(f"历史记录读取（{excel_path}）", exc, "按无历史记录处理")
        return []


def load_tfs_history_export(paths: Iterable[str]) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for raw_path in paths:
        if not raw_path:
            continue
        path = Path(raw_path).expanduser()
        if not path.exists():
            continue
        if path.suffix.lower() in {".json", ".jsonl"}:
            records.extend(_read_json_records(path))
        elif path.suffix.lower() in {".txt", ".md"}:
            records.extend(_read_text_examples(path))
    return records


def _read_json_records(path: Path) -> List[Dict[str, Any]]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".jsonl":
        items = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        data = json.loads(text)
        items = data if isinstance(data, list) else data.get("value") or data.get("items") or []

    records: List[Dict[str, Any]] = []
    for item in items:
        fields = item.get("fields", item) if isinstance(item, dict) else {}
        if not isinstance(fields, dict):
            continue
        records.append(
            {
                "tfs需求号": item.get("id", fields.get("System.Id", "")) if isinstance(item, dict) else "",
                "系统/模块": fields.get("Winning.Product.Name", fields.get("System.TeamProject", "")),
                "问题描述": fields.get("System.Title", fields.get("title", "")),
                "底稿类型": fields.get("Winning.Demand.Classify", fields.get("底稿类型", "")),
            }
        )
    return records


def _read_text_examples(path: Path) -> List[Dict[str, Any]]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    records: List[Dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or len(line) < 8:
            continue
        if any(keyword in line for keyword in ("需求", "问题", "新增", "无法", "不显示", "优化")):
            records.append({"问题描述": re.sub(r"^\s*[-*\d.、)）]+", "", line)})
    return records[:200]


def build_keyword_profile(records: List[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    profile: Dict[str, Dict[str, int]] = {}
    for record in records:
        desc = str(record.get("问题描述") or "")
        module = str(record.get("系统/模块") or "")
        draft_type = str(record.get("底稿类型") or "")
        for token in _tokens(desc):
            if module:
                profile.setdefault("module:" + token, {})
                profile["module:" + token][module] = profile["module:" + token].get(module, 0) + 1
            if draft_type:
                profile.setdefault("type:" + token, {})
                profile["type:" + token][draft_type] = profile["type:" + token].get(draft_type, 0) + 1
    return profile


def _tokens(text: str) -> List[str]:
    tokens: List[str] = []
    for length in (2, 3, 4):
        for i in range(0, max(0, len(text) - length + 1)):
            chunk = text[i : i + length]
            if re.search(r"[\u4e00-\u9fffA-Za-z0-9]", chunk):
                tokens.append(chunk)
    return tokens

