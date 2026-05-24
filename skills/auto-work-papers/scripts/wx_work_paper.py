#!/usr/bin/env python3
"""
Bridge local WeChat history into work-paper candidate records.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence


WORK_CHAT_KEYWORDS = [
    "项目", "实施", "上线", "需求", "问题", "缺陷", "bug", "测试", "验收", "接口", "联机",
    "报错", "异常", "优化", "修复", "统计", "单据", "打印", "病历", "门诊", "住院", "护士站",
    "医生站", "手麻", "重症", "收费", "药房", "医技", "his", "cis", "nis", "排查", "反馈",
]

WORK_MESSAGE_KEYWORDS = [
    "无法", "不能", "报错", "异常", "不显示", "不对", "不准确", "不及时", "失败", "卡住", "缺失",
    "新增", "增加", "优化", "调整", "支持", "修复", "排查", "确认", "处理", "联机", "对接",
    "测试", "验收", "上线", "需求", "问题", "bug", "统计", "打印", "单据", "接口", "补录",
    "录入", "同步", "权限", "显示", "数据", "流程", "按钮", "页面", "模块", "系统",
]

NOISE_MESSAGE_KEYWORDS = [
    "收到", "好的", "ok", "OK", "嗯", "哈哈", "辛苦", "谢谢", "已阅", "已收到", "安排", "表情",
    "[动画表情]", "[表情]", "[图片]", "[语音]", "[视频]", "红包", "转账", "拍一拍", "早上好",
]

SYSTEM_MESSAGE_PATTERNS = [
    r"撤回了一条消息",
    r"加入了群聊",
    r"修改群名",
    r"邀请.+加入了群聊",
    r"以上是打招呼的内容",
]


class WxWorkPaperError(RuntimeError):
    """Raised when wx-cli state or output is not usable."""


@dataclass
class WxChatCandidate:
    name: str
    chat_type: str
    score: int
    raw: Dict[str, Any]


def discover_wx_binary(path_override: str | None = None) -> str:
    candidates = []
    if path_override:
        candidates.append(path_override)
    env_path = os.environ.get("WX_CLI_PATH")
    if env_path:
        candidates.append(env_path)
    candidates.extend(
        [
            shutil.which("wx") or "",
            str(Path.home() / ".local" / "bin" / "wx"),
        ]
    )
    for candidate in candidates:
        if candidate and Path(candidate).expanduser().exists():
            return str(Path(candidate).expanduser())
    raise WxWorkPaperError(
        "未找到 wx 命令。请先安装 wx-cli，例如执行："
        "npm install -g @jackwener/wx-cli；如使用自定义安装目录，请设置 WX_CLI_PATH。"
    )


def diagnose_wx(path_override: str | None = None) -> Dict[str, Any]:
    wx_path = discover_wx_binary(path_override)
    diagnosis = {
        "wx_path": wx_path,
        "version": _run_plain([wx_path, "--version"]),
    }
    config_path = Path.home() / ".wx-cli" / "config.json"
    diagnosis["config_exists"] = config_path.exists()
    diagnosis["config_path"] = str(config_path)
    try:
        payload = get_sessions_payload(wx_path=wx_path)
        meta = payload.get("meta") if isinstance(payload, dict) else None
        sessions = [
            _normalize_session(item)
            for item in _unwrap_collection(payload, ["sessions", "results", "items", "data"])[:5]
            if isinstance(item, dict)
        ]
        diagnosis["ready"] = True
        diagnosis["session_count"] = len(sessions)
        diagnosis["sample_sessions"] = [item.get("name") for item in sessions[:5]]
        if isinstance(meta, dict):
            diagnosis["wx_meta_status"] = meta.get("status")
            diagnosis["unknown_shards"] = meta.get("unknown_shards") or []
            if meta.get("unknown_shards"):
                diagnosis["warning"] = "发现未识别的微信消息分片，建议执行 wx init --force 后重新读取。"
    except WxWorkPaperError as exc:
        diagnosis["ready"] = False
        diagnosis["error"] = str(exc)
    return diagnosis


def get_sessions_payload(wx_path: str | None = None) -> Dict[str, Any] | List[Any]:
    wx_path = discover_wx_binary(wx_path)
    return _run_json([wx_path, "sessions", "--json"])


def list_sessions(wx_path: str | None = None, limit: int = 50) -> List[Dict[str, Any]]:
    data = get_sessions_payload(wx_path=wx_path)
    sessions = _unwrap_collection(data, ["sessions", "results", "items", "data"])
    normalized = []
    for item in sessions[:limit]:
        if not isinstance(item, dict):
            continue
        normalized.append(_normalize_session(item))
    return normalized


def list_contacts(
    wx_path: str | None = None,
    queries: Sequence[str] | None = None,
) -> List[Dict[str, Any]]:
    wx_path = discover_wx_binary(wx_path)
    normalized: List[Dict[str, Any]] = []
    for query in [item.strip() for item in (queries or []) if item and item.strip()]:
        data = _run_json([wx_path, "contacts", "--query", query, "--json"])
        contacts = _unwrap_collection(data, ["contacts", "results", "items", "data"])
        for item in contacts:
            if not isinstance(item, dict):
                continue
            display = str(item.get("display") or item.get("name") or "").strip()
            username = str(item.get("username") or "").strip()
            if not display:
                continue
            normalized.append(
                {
                    "name": display,
                    "chat_type": "private",
                    "username": username,
                    "last_message": "",
                    "raw": item,
                }
            )
    return normalized


def extract_work_paper_records(
    wx_path: str | None = None,
    chat_names: Sequence[str] | None = None,
    session_limit: int = 30,
    history_limit: int = 200,
    since: str = "",
    until: str = "",
    min_message_score: int = 2,
) -> Dict[str, Any]:
    wx_path = discover_wx_binary(wx_path)
    sessions = list_sessions(wx_path=wx_path, limit=max(session_limit, 10))
    candidates = select_relevant_chats(sessions, chat_names=chat_names, limit=session_limit)
    if chat_names:
        contact_candidates = select_relevant_chats(
            list_contacts(wx_path=wx_path, queries=chat_names),
            chat_names=chat_names,
            limit=session_limit,
        )
        candidates = _dedupe_candidates([*candidates, *contact_candidates])[:session_limit]
    if not candidates:
        raise WxWorkPaperError("未找到疑似与工作底稿相关的微信会话，请指定 --chat 或先检查最近会话。")

    extracted: List[Dict[str, Any]] = []
    source_summary: List[Dict[str, Any]] = []
    for candidate in candidates:
        try:
            messages = get_history(
                candidate.name,
                wx_path=wx_path,
                limit=history_limit,
                since=since,
                until=until,
            )
        except WxWorkPaperError as exc:
            if "找不到" not in str(exc) and "not found" not in str(exc).lower():
                raise
            source_summary.append(
                {
                    "chat_name": candidate.name,
                    "chat_type": candidate.chat_type,
                    "chat_score": candidate.score,
                    "history_count": 0,
                    "kept_messages": 0,
                    "items": 0,
                    "error": str(exc),
                }
            )
            continue
        filtered = filter_work_messages(messages, chat_name=candidate.name, min_score=min_message_score)
        items = split_messages_to_items(filtered, candidate.name)
        extracted.extend(items)
        source_summary.append(
            {
                "chat_name": candidate.name,
                "chat_type": candidate.chat_type,
                "chat_score": candidate.score,
                "history_count": len(messages),
                "kept_messages": len(filtered),
                "items": len(items),
            }
        )

    return {
        "candidates": [candidate.__dict__ for candidate in candidates],
        "items": extracted,
        "summary": source_summary,
    }


def select_relevant_chats(
    sessions: Sequence[Dict[str, Any]],
    chat_names: Sequence[str] | None = None,
    limit: int = 10,
) -> List[WxChatCandidate]:
    specified = [item.strip() for item in (chat_names or []) if item and item.strip()]
    candidates: List[WxChatCandidate] = []
    for session in sessions:
        name = session.get("name") or ""
        chat_type = session.get("chat_type") or ""
        if chat_type not in {"group", "private"}:
            continue
        score = score_chat_name(name, chat_type=chat_type)
        if specified:
            if any(target.lower() in name.lower() for target in specified):
                score += 50
            else:
                continue
        if score <= 0:
            continue
        candidates.append(WxChatCandidate(name=name, chat_type=chat_type, score=score, raw=session))
    candidates.sort(key=lambda item: (-item.score, item.name))
    return candidates[:limit]


def _dedupe_candidates(candidates: Sequence[WxChatCandidate]) -> List[WxChatCandidate]:
    deduped: List[WxChatCandidate] = []
    seen = set()
    for candidate in candidates:
        username = str(candidate.raw.get("username") or "").strip()
        key = username or f"{candidate.chat_type}:{candidate.name}"
        if key in seen:
            continue
        seen.add(key)
        deduped.append(candidate)
    deduped.sort(key=lambda item: (-item.score, item.name))
    return deduped


def get_history(
    chat_name: str,
    wx_path: str | None = None,
    limit: int = 200,
    since: str = "",
    until: str = "",
) -> List[Dict[str, Any]]:
    wx_path = discover_wx_binary(wx_path)
    command = [wx_path, "history", chat_name, "--json", "-n", str(limit)]
    if since:
        command.extend(["--since", since])
    if until:
        command.extend(["--until", until])
    data = _run_json(command)
    messages = _unwrap_collection(data, ["messages", "results", "items", "data"])
    normalized = []
    for item in messages:
        if not isinstance(item, dict):
            continue
        normalized.append(_normalize_message(item))
    return normalized


def filter_work_messages(
    messages: Sequence[Dict[str, Any]],
    chat_name: str,
    min_score: int = 2,
) -> List[Dict[str, Any]]:
    kept = []
    for message in messages:
        score = score_message(message, chat_name=chat_name)
        if score >= min_score:
            cloned = dict(message)
            cloned["_work_score"] = score
            kept.append(cloned)
    return kept


def split_messages_to_items(messages: Sequence[Dict[str, Any]], chat_name: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for message in messages:
        sender = message.get("sender") or message.get("sender_group_nickname") or message.get("sender_contact_display") or ""
        content = str(message.get("content") or "").strip()
        if not content:
            continue
        for piece in split_work_message(content):
            items.append(
                {
                    "text": piece,
                    "chat_name": chat_name,
                    "sender": sender,
                    "time": message.get("time") or message.get("timestamp") or "",
                    "chat_type": message.get("chat_type") or "",
                    "score": message.get("_work_score", 0),
                }
            )
    return items


def build_memo_text(items: Sequence[Dict[str, Any]]) -> str:
    lines = []
    for index, item in enumerate(items, start=1):
        chat_name = str(item.get("chat_name") or "").strip()
        sender = str(item.get("sender") or "").strip()
        text = str(item.get("text") or "").strip()
        prefix = ""
        if chat_name:
            prefix += f"[{chat_name}] "
        if sender:
            prefix += f"{sender}: "
        lines.append(f"{index}. {prefix}{text}".strip())
    return "\n".join(lines)


def score_chat_name(name: str, chat_type: str = "") -> int:
    text = (name or "").lower()
    score = 0
    if chat_type == "group":
        score += 2
    for keyword in WORK_CHAT_KEYWORDS:
        if keyword.lower() in text:
            score += 3
    if any(noise in text for noise in ("订阅号", "公众号", "支付", "文件传输助手", "微信团队")):
        score -= 10
    return score


def score_message(message: Dict[str, Any], chat_name: str = "") -> int:
    content = str(message.get("content") or "").strip()
    if not content:
        return -10
    if len(content) <= 1:
        return -10
    score = score_chat_name(chat_name, chat_type=str(message.get("chat_type") or ""))
    lower = content.lower()
    for pattern in SYSTEM_MESSAGE_PATTERNS:
        if re.search(pattern, content):
            return -10
    for keyword in WORK_MESSAGE_KEYWORDS:
        if keyword.lower() in lower:
            score += 2
    for keyword in NOISE_MESSAGE_KEYWORDS:
        if keyword.lower() in lower:
            score -= 2
    if re.fullmatch(r"[\d\s:：/-]+", content):
        score -= 3
    if content.startswith("[") and content.endswith("]"):
        score -= 3
    if any(token in content for token in ("系统", "模块", "页面", "数据", "接口", "打印")):
        score += 1
    if any(token in content for token in ("请处理", "麻烦", "帮忙看下", "看一下", "排查一下", "需要确认")):
        score += 2
    return score


def split_work_message(content: str) -> List[str]:
    text = content.replace("\r\n", "\n").replace("\r", "\n").strip()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    parts: List[str] = []
    for line in lines or [text]:
        if len(line) <= 2:
            continue
        pieces = re.split(r"(?:^|\s)(?:\d+)[\.、．)）]\s*", line)
        if len([piece for piece in pieces if piece.strip()]) > 1:
            parts.extend(piece.strip() for piece in pieces if piece.strip())
            continue
        sub_parts = re.split(r"[；;]", line)
        if len(sub_parts) > 1:
            parts.extend(piece.strip() for piece in sub_parts if _looks_like_issue(piece))
            continue
        if _looks_like_issue(line):
            parts.append(line)
    deduped = []
    seen = set()
    for part in parts:
        normalized = re.sub(r"\s+", " ", part).strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            deduped.append(normalized)
    return deduped


def _looks_like_issue(text: str) -> bool:
    stripped = text.strip()
    if len(stripped) < 4:
        return False
    if any(keyword in stripped for keyword in WORK_MESSAGE_KEYWORDS):
        return True
    return False


def _normalize_session(item: Dict[str, Any]) -> Dict[str, Any]:
    name = (
        item.get("name")
        or item.get("chat")
        or item.get("display")
        or item.get("nickname")
        or item.get("contact_display")
        or item.get("username")
        or ""
    )
    return {
        "name": str(name).strip(),
        "chat_type": str(item.get("chat_type") or "").strip(),
        "username": str(item.get("username") or "").strip(),
        "last_message": str(item.get("last_message") or item.get("content") or "").strip(),
        "raw": item,
    }


def _normalize_message(item: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "content": str(item.get("content") or item.get("text") or item.get("message") or "").strip(),
        "sender": str(item.get("sender") or item.get("sender_group_nickname") or item.get("sender_contact_display") or "").strip(),
        "sender_username": str(item.get("sender_username") or "").strip(),
        "sender_contact_display": str(item.get("sender_contact_display") or "").strip(),
        "sender_group_nickname": str(item.get("sender_group_nickname") or "").strip(),
        "time": item.get("time") or "",
        "timestamp": item.get("timestamp") or "",
        "chat_type": str(item.get("chat_type") or "").strip(),
        "raw": item,
    }


def _unwrap_collection(data: Any, preferred_keys: Iterable[str]) -> List[Any]:
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        return []
    for key in preferred_keys:
        value = data.get(key)
        if isinstance(value, list):
            return value
    for value in data.values():
        if isinstance(value, list):
            return value
    return []


def _run_plain(command: Sequence[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        raise WxWorkPaperError(stderr or stdout or "wx 命令执行失败")
    return (result.stdout or "").strip()


def _run_json(command: Sequence[str]) -> Dict[str, Any] | List[Any]:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        message = stderr or stdout or "wx 命令执行失败"
        if "config.json" in message or "启动超时" in message:
            raise WxWorkPaperError(
                "wx-cli 尚未完成初始化。请先确保微信已登录并执行初始化；macOS/Linux 通常为 "
                "`sudo wx init`，Windows 请在管理员终端执行 `wx init`。如微信更新、重签名"
                "或提示未知分片，请执行 `wx init --force`。"
            )
        if "task_for_pid" in message:
            raise WxWorkPaperError(
                "wx-cli 扫描微信进程密钥失败。macOS 上通常需要先对 WeChat 重新签名、重启微信，"
                "再执行 `sudo wx init`；具体步骤见 README 的“微信聊天记录读取”与“问题处理”。"
            )
        raise WxWorkPaperError(message)
    raw = (result.stdout or "").strip()
    if not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise WxWorkPaperError(f"wx 返回了无法解析的 JSON: {raw[:300]}") from exc
