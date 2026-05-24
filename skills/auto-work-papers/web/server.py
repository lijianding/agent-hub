#!/usr/bin/env python3
"""
Local web UI for auto-work-papers.

Run:
    python3 web/server.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import uuid
from email.parser import BytesParser
from email.policy import default
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Tuple
from urllib.parse import parse_qs, urlparse

WEB_DIR = Path(__file__).resolve().parent
SKILL_DIR = WEB_DIR.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
STATIC_DIR = WEB_DIR / "static"
DEFAULT_EXCEL = SKILL_DIR / "output" / "实施底稿.xlsx"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

from cloud_docs import CloudWriteError, read_cloud_document, write_cloud_document
from dependency_manager import check_dependencies, ensure_dependencies, format_status
from document_parser import parse_document, supported_format_groups
from excel_handler import write_records_to_excel
from history import load_history_records, load_standard_text, load_tfs_history_export
from memo_parser import parse_memo_to_records
from multimedia import AUDIO_EXTENSIONS, IMAGE_EXTENSIONS, ocr_image, transcribe_audio
from optimizer import optimize_records
from schema import normalize_record_keys
from validator import auto_fix_record, validate_batch
from workbook_format import read_workbook_spec


SESSIONS: Dict[str, Dict[str, Any]] = {}


def main() -> None:
    port = int(os.environ.get("AUTO_WORK_PAPERS_PORT", "8765"))
    host = os.environ.get("AUTO_WORK_PAPERS_HOST", "127.0.0.1")
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"auto-work-papers web UI: http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


class Handler(BaseHTTPRequestHandler):
    server_version = "AutoWorkPapersWeb/1.0"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if parsed.path == "/api/meta":
            self._handle_meta(parsed)
            return
        if parsed.path == "/api/dependencies":
            self._handle_dependencies_status(parsed)
            return
        if parsed.path.startswith("/static/"):
            rel = parsed.path.removeprefix("/static/")
            self._serve_static(rel)
            return
        self._json({"ok": False, "error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/preview":
            self._handle_preview()
            return
        if parsed.path == "/api/import":
            self._handle_import()
            return
        if parsed.path == "/api/validate":
            self._handle_validate()
            return
        if parsed.path == "/api/cloud-read":
            self._handle_cloud_read()
            return
        if parsed.path == "/api/dependencies/install":
            self._handle_dependencies_install()
            return
        self._json({"ok": False, "error": "Not found"}, HTTPStatus.NOT_FOUND)

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"{self.address_string()} - {fmt % args}")

    def _handle_meta(self, parsed) -> None:
        params = parse_qs(parsed.query)
        excel_path = params.get("excel", [str(DEFAULT_EXCEL)])[0] or str(DEFAULT_EXCEL)
        try:
            spec = read_workbook_spec(excel_path)
            data = {
                "ok": True,
                "excel_path": excel_path,
                "sheet_name": spec.sheet_name,
                "fields": spec.ordered_fields(),
                "dropdowns": spec.dropdowns,
                "date_fields": spec.date_fields,
                "supported_formats": supported_format_groups(),
                "cloud_sources": CLOUD_SOURCES,
            }
        except Exception as exc:
            data = {
                "ok": False,
                "error": str(exc),
                "excel_path": excel_path,
                "fields": [],
                "dropdowns": {},
                "supported_formats": supported_format_groups(),
                "cloud_sources": CLOUD_SOURCES,
            }
        self._json(data)

    def _handle_preview(self) -> None:
        try:
            fields, files = self._read_multipart()
            excel_path = fields.get("excel_path") or str(DEFAULT_EXCEL)
            spec, history_records, standard_text = _load_context(excel_path, fields)
            args = _args_from_fields(fields)
            records: List[Dict[str, Any]] = []
            sources: List[Dict[str, Any]] = []
            source_errors: List[str] = []

            text = fields.get("text", "").strip()
            if text:
                text_records = _records_from_text(
                    text,
                    fields.get("source") or "text",
                    args,
                    spec,
                    history_records,
                )
                records.extend(text_records)
                sources.append(_source_to_dict("手工粘贴", "text", text, len(text_records), "plain-text"))

            for file_info in files:
                try:
                    upload_records, source = _records_from_upload(file_info, args, spec, history_records)
                    records.extend(upload_records)
                    sources.append(source)
                except Exception as exc:
                    message = f"{file_info['name']}: {exc}"
                    source_errors.append(message)
                    sources.append(_source_to_dict(file_info["name"], "error", message, 0, "failed"))

            if not records:
                detail = "；".join(source_errors)
                error = "未能从输入中解析出有效记录" + (f"：{detail}" if detail else "")
                self._json({"ok": False, "error": error, "source_errors": source_errors}, HTTPStatus.BAD_REQUEST)
                return

            if not args.no_optimize:
                records = optimize_records(records, spec=spec, history_records=history_records, standard_text=standard_text)

            fixed_records = [auto_fix_record(record, spec) for record in records]
            validations = [_validation_to_dict(result) for result in validate_batch(fixed_records, spec)]
            session_id = uuid.uuid4().hex
            SESSIONS[session_id] = {
                "excel_path": excel_path,
                "records": fixed_records,
                "fields": spec.ordered_fields(),
            }
            self._json(
                {
                    "ok": True,
                    "session_id": session_id,
                    "excel_path": excel_path,
                    "sheet_name": spec.sheet_name,
                    "fields": spec.ordered_fields(),
                    "dropdowns": spec.dropdowns,
                    "date_fields": spec.date_fields,
                    "records": fixed_records,
                    "validations": validations,
                    "sources": sources,
                    "source_errors": source_errors,
                    "summary": _summarize_records(fixed_records, validations),
                }
            )
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _handle_validate(self) -> None:
        try:
            payload = self._read_json()
            excel_path = str(payload.get("excel_path") or DEFAULT_EXCEL)
            spec = read_workbook_spec(excel_path)
            records = [normalize_record_keys(record) for record in payload.get("records") or []]
            fixed_records = [auto_fix_record(record, spec) for record in records] if payload.get("auto_fix") else records
            validations = [_validation_to_dict(result) for result in validate_batch(fixed_records, spec)]
            self._json({"ok": True, "records": fixed_records, "validations": validations})
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _handle_cloud_read(self) -> None:
        try:
            payload = self._read_json()
            cloud = payload.get("cloud") or {}
            result = read_cloud_document(cloud.get("provider"), cloud.get("config") or {})
            self._json({"ok": True, "message": result.message, "cloud": result.as_dict()})
        except CloudWriteError as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _handle_dependencies_status(self, parsed) -> None:
        params = parse_qs(parsed.query)
        kind = params.get("kind", ["all"])[0] or "all"
        try:
            statuses = check_dependencies(kind=kind)
            self._json({
                "ok": True,
                "kind": kind,
                "statuses": _dependency_statuses_to_dict(statuses),
                "summary": format_status(statuses),
            })
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _handle_dependencies_install(self) -> None:
        try:
            payload = self._read_json()
            kind = str(payload.get("kind") or "image").strip()
            include_system = _truthy(payload.get("install_system", True))
            include_heavy = _truthy(payload.get("heavy", False))
            statuses = ensure_dependencies(
                kind,
                auto_install=True,
                install_system=include_system,
                include_heavy=include_heavy,
            )
            self._json({
                "ok": True,
                "kind": kind,
                "statuses": _dependency_statuses_to_dict(statuses),
                "summary": format_status(statuses),
                "message": _dependency_install_message(kind, statuses),
            })
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _handle_import(self) -> None:
        try:
            payload = self._read_json()
            session_id = str(payload.get("session_id") or "").strip()
            session = SESSIONS.get(session_id)
            if not session:
                self._json({"ok": False, "error": "预览会话不存在或已过期，请重新生成。"}, HTTPStatus.BAD_REQUEST)
                return
            if not payload.get("confirmed"):
                self._json({"ok": False, "error": "请先完成人工确认。"}, HTTPStatus.BAD_REQUEST)
                return

            records = [normalize_record_keys(record) for record in payload.get("records") or session["records"]]
            excel_path = str(payload.get("excel_path") or session["excel_path"] or DEFAULT_EXCEL)
            spec = read_workbook_spec(excel_path)
            fixed_records = [auto_fix_record(record, spec) for record in records]
            validations = validate_batch(fixed_records, spec)
            errors = [error for item in validations for error in item.errors]
            if errors:
                self._json({"ok": False, "error": "确认记录仍有校验错误。", "errors": errors}, HTTPStatus.BAD_REQUEST)
                return

            target = (payload.get("target") or "local").strip()
            if target == "local":
                start_row = write_records_to_excel(excel_path, fixed_records, dry_run=False, spec=spec)
                message = f"已写入本地实施底稿，从第 {start_row} 行开始。"
                self._json({"ok": True, "target": "local", "message": message, "excel_path": excel_path})
                return

            if target == "cloud":
                cloud = payload.get("cloud") or {}
                provider = cloud.get("provider")
                result = write_cloud_document(provider, fixed_records, spec.ordered_fields(), cloud.get("config") or {})
                self._json({"ok": True, "target": "cloud", "message": result.message, "cloud": result.as_dict()})
                return

            self._json({"ok": False, "error": f"不支持的导入目标: {target}"}, HTTPStatus.BAD_REQUEST)
        except CloudWriteError as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8") or "{}")

    def _read_multipart(self) -> Tuple[Dict[str, str], List[Dict[str, Any]]]:
        content_type = self.headers.get("Content-Type", "")
        if not content_type.startswith("multipart/form-data"):
            raise ValueError("请使用 multipart/form-data 上传。")
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length)
        raw = (
            f"Content-Type: {content_type}\r\n"
            "MIME-Version: 1.0\r\n\r\n"
        ).encode("utf-8") + body
        message = BytesParser(policy=default).parsebytes(raw)
        fields: Dict[str, str] = {}
        files: List[Dict[str, Any]] = []
        for part in message.iter_parts():
            disposition = part.get("Content-Disposition", "")
            if "form-data" not in disposition:
                continue
            name = part.get_param("name", header="content-disposition")
            filename = part.get_param("filename", header="content-disposition")
            if not name:
                continue
            payload = part.get_payload(decode=True) or b""
            if filename:
                suffix = Path(filename).suffix
                fd, temp_path = tempfile.mkstemp(prefix="auto-work-papers-", suffix=suffix)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(payload)
                files.append({"name": filename, "path": temp_path, "size": len(payload)})
            else:
                fields[name] = payload.decode("utf-8", errors="ignore")
        return fields, files

    def _serve_static(self, rel: str) -> None:
        path = (STATIC_DIR / rel).resolve()
        if not str(path).startswith(str(STATIC_DIR.resolve())) or not path.exists():
            self._json({"ok": False, "error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        if path.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        elif path.suffix == ".js":
            content_type = "application/javascript; charset=utf-8"
        else:
            content_type = "application/octet-stream"
        self._send_file(path, content_type)

    def _send_file(self, path: Path, content_type: str) -> None:
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, data: Dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _load_context(excel_path: str, fields: Dict[str, str]):
    spec = read_workbook_spec(excel_path)
    history_records = load_history_records(excel_path)
    for export_path in fields.get("tfs_history", "").splitlines():
        export_path = export_path.strip()
        if export_path:
            history_records.extend(load_tfs_history_export([export_path]))
    standard_text = load_standard_text(str(SKILL_DIR))
    return spec, history_records, standard_text


def _args_from_fields(fields: Dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(
        module=fields.get("module") or "",
        assignee=fields.get("assignee") or "",
        department=fields.get("department") or "",
        proposer=fields.get("proposer") or "",
        no_optimize=_truthy(fields.get("no_optimize")),
        install_deps=_truthy(fields.get("install_deps")),
        install_system_deps=False,
        heavy_deps=False,
    )


def _records_from_text(text: str, source_type: str, args: SimpleNamespace, spec, history_records) -> List[Dict[str, Any]]:
    return parse_memo_to_records(
        text,
        source_type=source_type,
        module_override=args.module,
        assignee=args.assignee,
        department=args.department,
        proposer=args.proposer,
        spec=spec,
        history_records=history_records,
    )


def _records_from_upload(file_info: Dict[str, Any], args: SimpleNamespace, spec, history_records) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    path = file_info["path"]
    ext = Path(path).suffix.lower()
    try:
        if ext in IMAGE_EXTENSIONS:
            text = ocr_image(
                path,
                auto_install=args.install_deps,
                install_system=args.install_system_deps,
                include_heavy=args.heavy_deps,
            )
            _guard_manual_text(text)
            records = _records_from_text(text, "text", args, spec, history_records)
            return records, _source_to_dict(file_info["name"], "image-ocr", text, len(records), "ocr")
        if ext in AUDIO_EXTENSIONS:
            text = transcribe_audio(
                path,
                auto_install=args.install_deps,
                install_system=args.install_system_deps,
                include_heavy=args.heavy_deps,
            )
            _guard_manual_text(text)
            records = _records_from_text(text, "text", args, spec, history_records)
            return records, _source_to_dict(file_info["name"], "audio-transcript", text, len(records), "speech-to-text")

        parsed = parse_document(path, file_info["name"])
        records = _records_from_text(parsed.text, parsed.source_type, args, spec, history_records)
        source = _source_to_dict(file_info["name"], parsed.source_type, parsed.text, len(records), parsed.parser)
        source["warnings"] = parsed.warnings
        return records, source
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def _guard_manual_text(text: str) -> None:
    if str(text or "").startswith("[需要手动处理]"):
        raise ValueError(text)


def _source_to_dict(name: str, source_type: str, text: str, records_count: int, parser: str) -> Dict[str, Any]:
    return {
        "name": name,
        "type": source_type,
        "parser": parser,
        "records_count": records_count,
        "chars": len(text or ""),
        "text": _clip_text(text or ""),
    }


def _clip_text(text: str, limit: int = 12000) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... 已截断，原文共 {len(text)} 字"


def _validation_to_dict(result) -> Dict[str, Any]:
    return {
        "is_valid": result.is_valid,
        "errors": result.errors,
        "warnings": result.warnings,
    }


def _summarize_records(records: List[Dict[str, Any]], validations: List[Dict[str, Any]]) -> Dict[str, Any]:
    modules = sorted({str(record.get("系统/模块") or "未填") for record in records})
    types = sorted({str(record.get("底稿类型") or "未填") for record in records})
    return {
        "count": len(records),
        "modules": modules,
        "types": types,
        "errors": sum(len(item["errors"]) for item in validations),
        "warnings": sum(len(item["warnings"]) for item in validations),
    }


def _truthy(value: Any) -> bool:
    return str(value or "").strip().lower() in {"1", "true", "yes", "on", "y"}


def _dependency_statuses_to_dict(statuses) -> Dict[str, Any]:
    return {
        kind: {
            "ready": status.ready,
            "python_packages": status.python_packages,
            "binaries": status.binaries,
            "notes": status.notes,
        }
        for kind, status in statuses.items()
    }


def _dependency_install_message(kind: str, statuses) -> str:
    ready = all(status.ready for status in statuses.values())
    if ready:
        return "依赖安装完成，可以重新生成待确认底稿。"
    if kind == "image":
        return "已尝试安装图片 OCR 依赖，但仍有缺失项；请查看详情并确认 Homebrew/tesseract 是否可用。"
    if kind == "audio":
        return "已尝试安装音频转写依赖，但仍有缺失项；请查看详情并确认 ffmpeg 是否可用。"
    return "已尝试安装依赖，但仍有缺失项，请查看详情。"


CLOUD_SOURCES = {
    "kingsoft": {
        "docs": [
            {
                "label": "KDocs CLI Skill 使用指南",
                "url": "https://www.kdocs.cn/latest",
            },
            {
                "label": "金山文档开放平台：服务端 API 说明",
                "url": "https://developer.kdocs.cn/server/guide/api.html",
            },
            {
                "label": "金山文档 KSheet：获取单元格选区数据",
                "url": "https://developer.kdocs.cn/server/ksheet/workbook-get-cells.html",
            },
            {
                "label": "金山文档 KSheet：更新单元格选区数据",
                "url": "https://developer.kdocs.cn/server/ksheet/workbook-update-cells.html",
            },
            {
                "label": "金山文档 KSheet：创建记录",
                "url": "https://developer.kdocs.cn/server/ksheet/create-records.html",
            },
        ],
        "notes": [
            "推荐优先使用 kdocs-cli 方式：在本机完成 auth login 后，只需 file_id 和工作表定位信息即可写入，不需要在页面里手填 access_token。",
            "kdocs-cli 写入使用 sheet.get-sheets-info 自动定位工作表，再调用 sheet.update-range-data，写完会立即回读目标范围校验结果。",
            "普通工作表写入使用 access_token、file_token、sheet_idx，并提交 ranges[]；坐标从 0 开始，formula 写入单元格内容。",
            "KSheet 记录写入使用 access_token、file_token、sheet_id，并提交 records[].fields。",
            "写入权限通常需要 edit_personal_files；读取普通表格至少需要 access_personal_files。",
        ],
    },
    "tencent": {
        "docs": [
            {
                "label": "腾讯文档 Open API 介绍",
                "url": "https://docs.qq.com/open/document/app/openapi/v2/",
            },
            {
                "label": "腾讯文档在线表格批量更新接口",
                "url": "https://docs.qq.com/open/document/app/openapi/v3/sheet/batchupdate.html",
            },
            {
                "label": "腾讯文档在线表格 Request / UpdateRangeRequest",
                "url": "https://docs.qq.com/open/document/app/openapi/v3/sheet/batchupdate/request.html",
            },
        ],
        "notes": [
            "请求头需要 Access-Token、Client-Id、Open-Id。",
            "在线表格批量更新接口为 POST /openapi/spreadsheet/v3/files/{fileId}/batchUpdate。",
            "写入单元格范围使用 requests[].updateRangeRequest.gridData，权限需要 scope.sheet 或 scope.sheet.editable。",
        ],
    },
}


if __name__ == "__main__":
    main()
