---
name: pmis-auth
description: PMIS authentication skill for obtaining access tokens. MUST be called before any other draft-manager skills (like draft-query). Use when (1) User needs to authenticate with PMIS system, (2) Local auth file (~/.draft-manager/auth.json) does not exist or is missing required fields, (3) API returns 401 unauthorized error, (4) User explicitly requests "PMIS login" or "authenticate".
---

# PMIS Authentication

Provides user authentication for the PMIS system and saves tokens locally for subsequent API calls.

## Configuration

**BASE_URL (固定值，不可更改)**:
```python
BASE_URL = "https://draft.winning.com.cn/backend"
```
⚠️ **重要**: API 请求必须使用上述 BASE_URL，不得使用其他地址。

## Quick Start

```python
from pathlib import Path
import json

AUTH_FILE = Path.home() / ".draft-manager" / "auth.json"
BASE_URL = "https://draft.winning.com.cn/backend"  # 固定值，请勿修改

def load_auth() -> dict | None:
    if not AUTH_FILE.exists():
        return None
    with open(AUTH_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
```

## Authentication Flow

1. **Check local auth file** - Read `~/.draft-manager/auth.json`
2. **If not exists or invalid** - Prompt user for credentials
3. **Call login API** - POST to `/wxp/training/web/pmisLogin`
4. **Save to local file** - Store accessToken, userCode, userNote

## Credential Input Format

当需要认证时，用户需按照以下格式输入：

```
工号/密码
```

**示例**: `10909/mypassword`

**重要提示**:
- 密码不会被存储，仅用于本次认证
- 认证成功后仅保存 accessToken
- Token 过期后需重新认证

## API Reference

See [API.md](references/API.md) for complete API documentation.

## Scripts

- `scripts/auth.py` - Full authentication implementation
- `scripts/check_auth.py` - Validate local auth file

## Rate Limiting Note

**Authentication API is NOT rate-limited.** The login endpoint does not require `accessToken` header, so it bypasses the rate limiting mechanism.

## Security

- Passwords are never stored locally
- Only `accessToken` is cached
- Token expiration requires re-authentication

## Dependencies

- **Required by**: `draft-query` skill and all other draft-management skills
- **Requires**: None
