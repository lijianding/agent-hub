"""
PMIS Authentication Module

Provides authentication functionality for PMIS system.
"""
import httpx
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

AUTH_FILE = Path.home() / ".draft-manager" / "auth.json"

# API Base URL - 固定值，请勿修改
# 此 URL 为 PMIS 底稿管理系统专用地址，不可更改为其他地址。
BASE_URL = "https://draft.winning.com.cn/backend"


def load_auth() -> Optional[dict]:
    """
    Load authentication info from local file.
    
    Returns:
        Auth dict or None if file doesn't exist
    """
    if not AUTH_FILE.exists():
        return None
    with open(AUTH_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_auth(access_token: str, user_code: str, user_note: str) -> Path:
    """
    Save authentication info to local file.
    
    Args:
        access_token: JWT access token
        user_code: User's PMIS code
        user_note: User's display name
        
    Returns:
        Path to auth file
    """
    auth_dir = AUTH_FILE.parent
    auth_dir.mkdir(parents=True, exist_ok=True)
    
    auth_data = {
        "accessToken": access_token,
        "userCode": user_code,
        "userNote": user_note,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    with open(AUTH_FILE, "w", encoding="utf-8") as f:
        json.dump(auth_data, f, ensure_ascii=False, indent=2)
    
    return AUTH_FILE


def pmis_login(user_code: str, password: str) -> dict:
    """
    Authenticate with PMIS system.
    
    Args:
        user_code: PMIS user code
        password: User password
        
    Returns:
        Authentication data dict
        
    Raises:
        Exception: If login fails
    """
    resp = httpx.post(
        f"{BASE_URL}/wxp/training/web/pmisLogin",
        headers={
            "Content-Type": "application/json",
            "X-SOURCE": "AGENT"
        },
        json={
            "userCode": user_code,
            "password": password
        },
        timeout=30.0
    )
    
    result = resp.json()
    
    code = result.get("code")
    if code not in [200, 20000]:
        raise Exception(f"Login failed: {result.get('message', 'Unknown error')}")
    
    data = result["data"]
    
    save_auth(
        access_token=data["accessToken"],
        user_code=data["userCode"],
        user_note=data["userNote"]
    )
    
    return data


def ensure_authenticated() -> dict:
    """
    Ensure user is authenticated. Load from cache, env vars, or prompt for login.

    Priority:
    1. Cached auth file (~/.draft-manager/auth.json)
    2. Environment variables (PMIS_USER_CODE + PMIS_PASSWORD)
    3. Manual input (工号/密码)

    Returns:
        Authentication data dict

    Raises:
        Exception: If authentication fails
    """
    auth = load_auth()

    if auth and auth.get("accessToken"):
        return auth

    # Try environment variables
    env_user_code = os.environ.get("PMIS_USER_CODE", "").strip()
    env_password = os.environ.get("PMIS_PASSWORD", "").strip()

    if env_user_code and env_password:
        return pmis_login(env_user_code, env_password)

    # Fallback to manual input
    print("\n" + "=" * 60)
    print("PMIS 系统认证")
    print("=" * 60)
    print("请输入工号和密码（格式：工号/密码）")
    print("示例：10909/mypassword")
    print("")
    print("注意：密码不会被存储，仅用于本次认证。")
    print("提示：可设置环境变量 PMIS_USER_CODE / PMIS_PASSWORD 跳过手动输入。")
    print("=" * 60)

    try:
        user_input = input("请输入：").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n已取消")
        raise Exception("Authentication cancelled")

    if "/" not in user_input:
        raise Exception("格式错误，请使用 工号/密码 格式输入")

    parts = user_input.split("/", 1)
    if len(parts) != 2:
        raise Exception("格式错误，请使用 工号/密码 格式输入")

    user_code = parts[0].strip()
    password = parts[1].strip()

    if not user_code or not password:
        raise Exception("工号和密码不能为空")

    return pmis_login(user_code, password)


if __name__ == "__main__":
    try:
        auth = ensure_authenticated()
        print(f"Authenticated as: {auth['userNote']}")
        print(f"Auth file: {AUTH_FILE}")
    except Exception as e:
        print(f"Authentication failed: {e}")
        exit(1)