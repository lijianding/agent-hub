#!/usr/bin/env python3
"""
End-to-end checks for the auto-work-papers web system.

Start the web server first:
    python3 web/server.py

Then run:
    python3 web/test_system.py
"""
from __future__ import annotations

import json
import mimetypes
import shutil
import tempfile
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = "http://127.0.0.1:8765"
SKILL_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = SKILL_DIR / "output" / "实施底稿.xlsx"


def main() -> None:
    results = [
        check_meta(),
        check_empty_preview_error(),
        check_dependency_status(),
        check_text_preview_and_validate(),
        check_file_upload_preview(),
        check_cloud_write_preview(),
        check_cloud_read_preview(),
        check_local_import_to_temp_workbook(),
    ]
    print("\n系统整体测试结果")
    for name, ok, detail in results:
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {name}: {detail}")
    if not all(ok for _name, ok, _detail in results):
        raise SystemExit(1)


def check_meta():
    data = get_json("/api/meta")
    assert data["ok"]
    assert "问题描述" in data["fields"]
    assert len(data["supported_formats"]) >= 6
    return "元数据/模板读取", True, f"{len(data['fields'])} 个字段，{len(data['supported_formats'])} 组格式"


def check_empty_preview_error():
    try:
        post_multipart("/api/preview", {"excel_path": str(EXCEL_PATH)}, [])
    except HTTPError as exc:
        data = json.loads(exc.read().decode("utf-8"))
        assert exc.code == 400
        assert "未能从输入中解析出有效记录" in data["error"]
        return "空输入错误提示", True, data["error"]
    raise AssertionError("空输入未返回 400")


def check_dependency_status():
    data = get_json("/api/dependencies?kind=image")
    assert data["ok"]
    assert "image" in data["statuses"]
    return "依赖状态接口", True, "image 状态可读取"


def check_text_preview_and_validate():
    preview = post_multipart(
        "/api/preview",
        {
            "excel_path": str(EXCEL_PATH),
            "module": "手麻系统",
            "text": "手麻系统：麻醉记录主刀医师无法录入多条，需要补录院外指导专家",
        },
        [],
    )
    assert preview["ok"]
    assert preview["records"]
    validate = post_json(
        "/api/validate",
        {"excel_path": str(EXCEL_PATH), "records": preview["records"]},
    )
    errors = sum(len(item["errors"]) for item in validate["validations"])
    assert errors == 0
    return "文本解析与校验", True, f"{len(preview['records'])} 条记录，0 个错误"


def check_file_upload_preview():
    preview = post_multipart(
        "/api/preview",
        {"excel_path": str(EXCEL_PATH), "module": "手麻系统"},
        [("files", SKILL_DIR / "input" / "工作底稿收集.txt")],
    )
    assert preview["ok"]
    assert preview["records"]
    assert preview["sources"][0]["records_count"] == len(preview["records"])
    return "文件上传解析", True, f"{len(preview['records'])} 条记录"


def check_cloud_write_preview():
    preview = post_multipart(
        "/api/preview",
        {
            "excel_path": str(EXCEL_PATH),
            "module": "手麻系统",
            "text": "手术物品清点签名缩小",
        },
        [],
    )
    data = post_json(
        "/api/import",
        {
            "session_id": preview["session_id"],
            "confirmed": True,
            "records": preview["records"],
            "excel_path": str(EXCEL_PATH),
            "target": "cloud",
            "cloud": {
                "provider": "tencent",
                "config": {
                    "preview_only": True,
                    "access_token": "token-12345678",
                    "client_id": "client-id",
                    "open_id": "open-id",
                    "file_id": "file-id",
                    "sheet_id": "sheet-id",
                },
            },
        },
    )
    assert data["ok"]
    assert data["cloud"]["sent"] is False
    return "云端写入请求预览", True, data["message"]


def check_cloud_read_preview():
    data = post_json(
        "/api/cloud-read",
        {
            "cloud": {
                "provider": "kingsoft",
                "config": {
                    "preview_only": True,
                    "access_token": "token-12345678",
                    "file_token": "file-token",
                    "sheet_idx": "0",
                    "read_endpoint_template": "https://example.test/{file_token}/{sheet_idx}/range",
                },
            }
        },
    )
    assert data["ok"]
    assert data["cloud"]["request"]["method"] == "GET"
    return "云端读取请求预览", True, data["message"]


def check_local_import_to_temp_workbook():
    temp_path = Path(tempfile.gettempdir()) / "auto-work-papers-system-test.xlsx"
    shutil.copy2(EXCEL_PATH, temp_path)
    preview = post_multipart(
        "/api/preview",
        {
            "excel_path": str(temp_path),
            "module": "手麻系统",
            "text": "血气分析仪联机结果无法自动回写，需要接口处理",
        },
        [],
    )
    data = post_json(
        "/api/import",
        {
            "session_id": preview["session_id"],
            "confirmed": True,
            "records": preview["records"],
            "excel_path": str(temp_path),
            "target": "local",
        },
    )
    assert data["ok"]
    return "本地 Excel 临时副本导入", True, data["message"]


def get_json(path: str):
    with urlopen(BASE_URL + path, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_json(path: str, payload: dict):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = Request(BASE_URL + path, data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def post_multipart(path: str, fields: dict[str, str], files: list[tuple[str, Path]]):
    boundary = "----auto-work-papers-" + uuid.uuid4().hex
    chunks: list[bytes] = []
    for name, value in fields.items():
        chunks.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode("utf-8")
        )
    for name, file_path in files:
        content_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        chunks.append(
            (
                f"--{boundary}\r\n"
                f"Content-Disposition: form-data; name=\"{name}\"; filename=\"{file_path.name}\"\r\n"
                f"Content-Type: {content_type}\r\n\r\n"
            ).encode("utf-8")
        )
        chunks.append(file_path.read_bytes())
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(chunks)
    req = Request(BASE_URL + path, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8"))


if __name__ == "__main__":
    main()
