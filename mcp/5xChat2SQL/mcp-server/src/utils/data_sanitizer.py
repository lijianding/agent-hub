"""Remove direct identifiers and credentials before sending text to external AI."""

from __future__ import annotations

import re


_ASSIGNMENT_SECRET = re.compile(
    r"(?i)(\b(?:password|passwd|pwd|token|api[_-]?key|secret|access[_-]?key)\s*[:=]\s*)([^;\s,\r\n]+)"
)
_CONNECTION_SECRET = re.compile(r"(?i)(\b(?:PWD|Password|Uid|User ID|DB_PASSWORD)\s*=\s*)([^;\s]+)")
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE = re.compile(r"(?<!\d)(?:1[3-9]\d{9}|0\d{2,3}[- ]?\d{7,8})(?!\d)")
_ID_CARD = re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)")
_IP = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?(?![\d.])")

_LABELED_VALUE = re.compile(
    r"(?i)(姓名|患者姓名|联系人|联系人姓名|住址|地址|家庭住址|现住址|工作地址|户籍地址|"
    r"身份证(?:号|号码)?|手机号|手机号码|联系电话|电话|微信|QQ|邮箱|住院号|病历号|密码|口令|令牌|Token|API[_ -]?Key)"
    r"(\s*[:：=]\s*)([^,，;；\r\n]+)"
)


def sanitize_for_ai(text: str) -> str:
    """Sanitize prompt content while preserving schema names and SQL structure."""
    if not text:
        return text

    value = _ASSIGNMENT_SECRET.sub(r"\1[REDACTED_SECRET]", text)
    value = _CONNECTION_SECRET.sub(r"\1[REDACTED_SECRET]", value)
    value = _LABELED_VALUE.sub(lambda m: f"{m.group(1)}{m.group(2)}[REDACTED_PERSONAL_DATA]", value)
    value = _EMAIL.sub("邮箱A", value)
    value = _PHONE.sub("联系方式A", value)
    value = _ID_CARD.sub("身份证前6位****", value)
    value = _IP.sub("10.x.x.x", value)
    return value


def assert_safe_for_ai(text: str) -> None:
    """Fail closed if common credential/identifier patterns remain."""
    checks = (_EMAIL, _PHONE, _ID_CARD, _IP)
    if any(pattern.search(text or "") for pattern in checks):
        raise ValueError("prompt contains unredacted personal or network identifiers")
    assignment = _ASSIGNMENT_SECRET.search(text or "")
    connection = _CONNECTION_SECRET.search(text or "")
    if (assignment and assignment.group(2) != "[REDACTED_SECRET]") or (
        connection and connection.group(2) != "[REDACTED_SECRET]"
    ):
        raise ValueError("prompt contains an unredacted credential")
