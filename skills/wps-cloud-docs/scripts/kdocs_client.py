#!/usr/bin/env python3
"""Small WPS/KDocs Open Platform HTTP client."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from typing import Any


DEFAULT_API_BASE = "https://openapi.kdocs.cn"


class KDocsError(RuntimeError):
    pass


@dataclass
class KDocsClient:
    access_token: str | None = None
    api_base: str = DEFAULT_API_BASE
    timeout: int = 20

    @classmethod
    def from_env(cls) -> "KDocsClient":
        return cls(
            access_token=os.environ.get("WPS_ACCESS_TOKEN"),
            api_base=os.environ.get("WPS_API_BASE", DEFAULT_API_BASE).rstrip("/"),
        )

    def require_token(self) -> str:
        if not self.access_token:
            raise KDocsError("Missing WPS_ACCESS_TOKEN; API write/read cannot run without credentials.")
        return self.access_token

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        token = self.require_token()
        url = path if path.startswith("http") else f"{self.api_base}/{path.lstrip('/')}"
        url = self._with_access_token(url, token)
        payload = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=payload, method=method.upper())
        req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", "codex-wps-cloud-docs/0.1")

        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                    if not raw:
                        return {"status": resp.status, "body": None}
                    try:
                        return json.loads(raw)
                    except json.JSONDecodeError:
                        return {"status": resp.status, "body": raw}
            except urllib.error.HTTPError as exc:
                raw = exc.read().decode("utf-8", errors="replace")
                raise KDocsError(f"HTTP {exc.code} for {url}: {raw}") from exc
            except urllib.error.URLError as exc:
                if attempt == 2:
                    raise KDocsError(f"Request failed for {url}: {exc}") from exc
                time.sleep(0.5 * (attempt + 1))

        raise KDocsError(f"Request failed for {url}")

    def probe(self) -> dict[str, Any]:
        return {
            "api_base": self.api_base,
            "has_access_token": bool(self.access_token),
            "auth_transport": "access_token query parameter",
        }

    @staticmethod
    def _with_access_token(url: str, token: str) -> str:
        parts = urlsplit(url)
        query = dict(parse_qsl(parts.query, keep_blank_values=True))
        query.setdefault("access_token", token)
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))
