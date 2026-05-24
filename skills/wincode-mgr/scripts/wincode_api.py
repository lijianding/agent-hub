#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WinCode 通用 API 调用脚本 v1.1.0"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests

DEFAULT_BASE_URL = "https://wincode.winning.com.cn"
DEFAULT_CONFIG_PATH = Path("~/.config/wincode/config.json").expanduser()


def load_config(path: Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        raise ValueError(f"配置文件解析失败: {path} -> {exc}") from exc


def parse_kv(items: List[str]) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for item in items or []:
        if '=' not in item:
            raise ValueError(f'参数格式错误，必须为 key=value: {item}')
        k, v = item.split('=', 1)
        result[k] = v
    return result


def parse_files(items: List[str]) -> Dict[str, Tuple[str, bytes]]:
    files = {}
    for item in items or []:
        if '=@' not in item:
            raise ValueError(f'文件参数格式错误，必须为 field=@/path/to/file: {item}')
        field, path = item.split('=@', 1)
        p = Path(path).expanduser()
        if not p.exists():
            raise FileNotFoundError(f'文件不存在: {p}')
        files[field] = (p.name, p.read_bytes())
    return files


def build_url(base_url: str, path: str) -> str:
    if path.startswith('http://') or path.startswith('https://'):
        return path
    return base_url.rstrip('/') + '/' + path.lstrip('/')


def resolve_settings(args: argparse.Namespace) -> Tuple[str, str, Optional[Path]]:
    config_path = Path(args.config).expanduser() if args.config else DEFAULT_CONFIG_PATH
    config = load_config(config_path)

    token = args.token or os.environ.get('WINCODE_TOKEN') or config.get('token')
    base_url = args.base_url or config.get('base_url') or DEFAULT_BASE_URL

    if not token:
        print(
            '错误：缺少令牌。请传 --token，或先设置 WINCODE_TOKEN，或写入 ~/.config/wincode/config.json',
            file=sys.stderr,
        )
        raise SystemExit(2)

    return base_url, token, (config_path if config_path.exists() else None)


def main() -> int:
    parser = argparse.ArgumentParser(description='WinCode 通用 API 调用脚本 v1.1.0')
    parser.add_argument('--base-url', help='WinCode 基础地址；未传时依次从配置文件、默认值读取')
    parser.add_argument('--config', help='私有配置文件路径，默认 ~/.config/wincode/config.json')
    parser.add_argument('--path', required=True, help='请求路径，例如 /open-api/skills?...')
    parser.add_argument('--method', default='GET', choices=['GET', 'POST', 'PUT', 'DELETE', 'PATCH'], help='HTTP 方法')
    parser.add_argument('--token', help='Bearer Token；未传时依次从 WINCODE_TOKEN、配置文件读取')
    parser.add_argument('--header', action='append', default=[], help='附加请求头，格式 key=value，可重复')
    parser.add_argument('--form', action='append', default=[], help='表单字段，格式 key=value，可重复')
    parser.add_argument('--file', action='append', default=[], help='上传文件，格式 field=@/path/to/file，可重复')
    parser.add_argument('--json', dest='json_text', help='JSON 请求体文本')
    parser.add_argument('--data', help='原始请求体文本')
    parser.add_argument('--download', help='将响应体保存到文件')
    parser.add_argument('--timeout', type=int, default=60, help='超时时间（秒）')
    parser.add_argument('--show-headers', action='store_true', help='输出响应头')
    parser.add_argument('--show-config', action='store_true', help='输出本次实际使用的基础配置来源（不显示令牌）')
    args = parser.parse_args()

    base_url, token, config_path = resolve_settings(args)
    url = build_url(base_url, args.path)
    headers = {'Authorization': f'Bearer {token}'}
    headers.update(parse_kv(args.header))

    json_body = None
    raw_data = None
    files = None
    form = None

    if args.json_text:
        json_body = json.loads(args.json_text)
    elif args.data is not None:
        raw_data = args.data.encode('utf-8')

    if args.file:
        files = parse_files(args.file)
        form = parse_kv(args.form)
    elif args.form:
        form = parse_kv(args.form)

    if args.show_config:
        print(f'BASE-URL: {base_url}')
        print(f'CONFIG: {config_path or "<none>"}')

    resp = requests.request(
        method=args.method,
        url=url,
        headers=headers,
        json=json_body,
        data=form if files else (form if form and not json_body and raw_data is None else raw_data),
        files=files,
        timeout=args.timeout,
    )

    print(f'STATUS: {resp.status_code}')
    print(f'URL: {resp.url}')
    ctype = resp.headers.get('content-type', '')
    print(f'CONTENT-TYPE: {ctype}')

    if args.show_headers:
        print('HEADERS:')
        for k, v in resp.headers.items():
            print(f'  {k}: {v}')

    if args.download:
        out = Path(args.download).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(resp.content)
        print(f'DOWNLOAD-SAVED: {out}')
        return 0 if resp.ok else 1

    text = resp.text
    if 'application/json' in ctype:
        try:
            print(json.dumps(resp.json(), ensure_ascii=False, indent=2))
        except Exception:
            print(text)
    else:
        print(text[:20000])

    return 0 if resp.ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
