"""
Project document target configuration for auto-work-papers.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


class ProjectConfigError(RuntimeError):
    """Raised when project document configuration is missing or invalid."""


def config_path(skill_dir: str) -> Path:
    return Path(skill_dir) / "config" / "projects.json"


def load_project_config(skill_dir: str) -> Dict[str, Any]:
    path = config_path(skill_dir)
    if not path.exists():
        return {"default_project": "", "projects": {}}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ProjectConfigError(f"项目配置 JSON 无法解析: {path}") from exc


def detect_provider(url: str) -> str:
    text = (url or "").strip().lower()
    if not text:
        return ""
    if "kdocs.cn" in text or "wps.cn" in text or "wps365.cn" in text:
        return "kdocs"
    if "docs.qq.com" in text or "doc.weixin.qq.com" in text:
        return "tencent"
    return ""


def resolve_project_target(skill_dir: str, args: Any) -> Dict[str, Any]:
    cfg = load_project_config(skill_dir)
    projects = cfg.get("projects") or {}
    project_name = str(getattr(args, "project", "") or cfg.get("default_project") or "").strip()
    target: Dict[str, Any] = {}
    if project_name:
        raw = projects.get(project_name)
        if raw is None:
            known = "、".join(sorted(projects)) or "无"
            raise ProjectConfigError(f"未找到项目配置: {project_name}。已配置项目: {known}")
        target.update(_select_project_document(raw, args))
        target["project"] = project_name

    doc_url = str(getattr(args, "doc_url", "") or "").strip()
    if doc_url:
        target["document_url"] = doc_url
        target.pop("provider", None)
    if getattr(args, "kdocs_url", None):
        target["document_url"] = getattr(args, "kdocs_url")
    if getattr(args, "kdocs_file_id", None):
        target["file_id"] = getattr(args, "kdocs_file_id")
        target["provider"] = "kdocs"

    provider = str(target.get("provider") or "").strip().lower()
    provider = provider or detect_provider(str(target.get("document_url") or ""))
    if provider:
        target["provider"] = provider
    if not target.get("sheet_name"):
        target["sheet_name"] = getattr(args, "sheet_name", None) or getattr(args, "kdocs_sheet_name", None) or "工作底稿"
    if getattr(args, "sheet_name", None):
        target["sheet_name"] = getattr(args, "sheet_name")
    return target


def _select_project_document(project: Dict[str, Any], args: Any) -> Dict[str, Any]:
    documents = project.get("documents")
    if not isinstance(documents, dict) or not documents:
        return dict(project)

    key = str(getattr(args, "document_key", "") or project.get("default_document") or "").strip()
    if not key:
        key = next(iter(documents))
    if key not in documents:
        known = "、".join(sorted(documents)) or "无"
        raise ProjectConfigError(f"项目文档配置不存在: {key}。可选文档: {known}")

    selected = dict(project)
    selected.pop("documents", None)
    project_default_assignee = selected.get("default_assignee")
    selected.update(documents[key] or {})
    if project_default_assignee and not selected.get("default_assignee"):
        selected["default_assignee"] = project_default_assignee
    selected["document_key"] = key
    return selected


def require_cloud_target(target: Dict[str, Any]) -> Dict[str, Any]:
    if not target:
        raise ProjectConfigError(
            "未配置默认云文档目标。请在 config/projects.json 设置 default_project，"
            "或命令中传入 --project/--doc-url。"
        )
    provider = target.get("provider")
    if provider not in {"kdocs", "tencent"}:
        raise ProjectConfigError("无法识别文档类型，请使用金山文档或腾讯文档链接。")
    return target
