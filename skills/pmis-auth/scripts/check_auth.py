"""
Check authentication status.

Usage:
    python check_auth.py
"""
import json
from pathlib import Path
from datetime import datetime, timezone

AUTH_FILE = Path.home() / ".draft-manager" / "auth.json"


def check_auth() -> dict:
    """
    Check local auth file status.
    
    Returns:
        Status dict with validity info
    """
    result = {
        "exists": False,
        "valid": False,
        "missing_fields": [],
        "auth": None
    }
    
    if not AUTH_FILE.exists():
        return result
    
    result["exists"] = True
    
    with open(AUTH_FILE, "r", encoding="utf-8") as f:
        auth = json.load(f)
    
    required_fields = ["accessToken", "userCode", "userNote"]
    missing = [f for f in required_fields if not auth.get(f)]
    
    if missing:
        result["missing_fields"] = missing
        return result
    
    result["valid"] = True
    result["auth"] = {
        "userCode": auth["userCode"],
        "userNote": auth["userNote"],
        "updatedAt": auth.get("updatedAt")
    }
    
    return result


if __name__ == "__main__":
    status = check_auth()
    
    print(f"Auth file: {AUTH_FILE}")
    print(f"Exists: {status['exists']}")
    print(f"Valid: {status['valid']}")
    
    if status["missing_fields"]:
        print(f"Missing fields: {status['missing_fields']}")
    
    if status["auth"]:
        print(f"User: {status['auth']['userNote']}")
        print(f"Updated: {status['auth']['updatedAt']}")