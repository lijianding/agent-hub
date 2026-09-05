#!/usr/bin/env python3
import base64
import json
import os
import subprocess
import sys
import time
from pathlib import Path


AUTH_FILE = Path.home() / ".draft-manager" / "auth.json"
REMOTE_URL = "https://weberp.winning.com.cn/mcp-http/mcp"
AUTH_SCRIPT = Path("/Users/mac/agent-hub/skills/pmis-auth/scripts/auth.py")
EXPIRY_SKEW_SECONDS = 300


def decode_jwt_exp(token: str) -> int | None:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        payload = parts[1]
        payload += "=" * (-len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload.encode("utf-8")))
        exp = data.get("exp")
        return int(exp) if exp is not None else None
    except Exception:
        return None


def load_cached_token() -> str | None:
    if not AUTH_FILE.exists():
        return None
    try:
        auth = json.loads(AUTH_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None
    token = str(auth.get("accessToken") or "").strip()
    if not token:
        return None
    exp = decode_jwt_exp(token)
    now = int(time.time())
    if exp is not None and exp - now <= EXPIRY_SKEW_SECONDS:
        return None
    return token


def refresh_token() -> str:
    if not AUTH_SCRIPT.exists():
        raise RuntimeError(f"Missing auth script: {AUTH_SCRIPT}")
    env = os.environ.copy()
    user_code = env.get("PMIS_USER_CODE", "").strip()
    password = env.get("PMIS_PASSWORD", "").strip()
    if not user_code or not password:
        raise RuntimeError(
            "PMIS token expired and PMIS_USER_CODE/PMIS_PASSWORD are not set."
        )
    subprocess.run([sys.executable, str(AUTH_SCRIPT)], check=True, env=env)
    token = load_cached_token()
    if not token:
        raise RuntimeError("PMIS authentication succeeded but no valid token was cached.")
    return token


def main() -> int:
    token = load_cached_token() or refresh_token()
    env = os.environ.copy()
    env["PMIS_MCP_AUTH_HEADER"] = f"Bearer {token}"
    cmd = [
        "npx",
        "-y",
        "mcp-remote@latest",
        REMOTE_URL,
        "--transport",
        "http-only",
        "--header",
        "Authorization:${PMIS_MCP_AUTH_HEADER}",
        "--silent",
    ]
    completed = subprocess.run(cmd, env=env)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
