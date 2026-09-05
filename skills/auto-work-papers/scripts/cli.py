#!/usr/bin/env python3
"""
auto-work-papers command line entry.

Default target: output/实施底稿.xlsx.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

_script_dir = os.path.dirname(os.path.abspath(__file__))
_skill_dir = os.path.dirname(_script_dir)
_output_dir = os.path.join(_skill_dir, "output")
_input_dir = os.path.join(_skill_dir, "input")
DEFAULT_EXCEL = os.path.join(_output_dir, "实施底稿.xlsx")
DEFAULT_TEMPLATE = DEFAULT_EXCEL

if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)

from dependency_manager import check_dependencies, ensure_dependencies, format_status
from excel_handler import init_output_file, write_records_to_excel
from field_mapper import build_complete_record
from history import load_history_records, load_standard_text, load_tfs_history_export
from memo_parser import parse_memo_to_records
from multimedia import AUDIO_EXTENSIONS, IMAGE_EXTENSIONS, extract_issues_from_audio, extract_issues_from_image
from optimizer import optimize_records
from project_config import ProjectConfigError, load_project_config, require_cloud_target, resolve_project_target
from schema import normalize_record_keys
from validator import auto_fix_record, validate_batch, validate_record
from workbook_format import get_worksheet, load_workbook_safe, read_header_map, read_workbook_spec, find_actual_last_row
from wx_work_paper import WxWorkPaperError, build_memo_text, diagnose_wx, extract_work_paper_records
from kdocs_bridge import KdocsBridgeError, append_records as append_kdocs_records, read_cloud_workbook_spec


def _resolve_input(filename: str) -> str:
    path = Path(filename).expanduser()
    if path.is_absolute() and path.exists():
        return str(path)
    if path.exists():
        return str(path.resolve())
    candidate = Path(_input_dir) / filename
    return str(candidate)


def _resolve_excel(args, must_exist: bool = True) -> str:
    if _cloud_target(args):
        must_exist = False
    path = getattr(args, "excel", None) or DEFAULT_EXCEL
    path = os.path.expanduser(path)
    if must_exist and not os.path.exists(path):
        print(f"错误: 实施底稿文件不存在: {path}")
        print("请指定 --excel，或执行 init 从模板初始化。")
        sys.exit(1)
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    return path


def _load_context(excel_path: str, args) -> Tuple[Any, List[Dict[str, Any]], str]:
    target = _cloud_target(args)
    if target and target.get("provider") == "kdocs":
        config = _kdocs_config(args, target)
        try:
            spec = read_cloud_workbook_spec(config)
        except KdocsBridgeError as exc:
            print(f"金山文档读取失败: {exc}")
            sys.exit(1)
        history_records = []
    elif target and target.get("provider") == "tencent":
        spec = read_workbook_spec(excel_path)
        history_records = load_history_records(excel_path)
    else:
        spec = read_workbook_spec(excel_path)
        history_records = load_history_records(excel_path)
    for export_path in getattr(args, "tfs_history", []) or []:
        history_records.extend(load_tfs_history_export([export_path]))
    standard_text = load_standard_text(_skill_dir)
    return spec, history_records, standard_text


def cmd_init(args):
    output = args.excel or DEFAULT_EXCEL
    template = args.template or DEFAULT_TEMPLATE
    init_output_file(output, template)


def cmd_deps(args):
    if args.install:
        statuses = ensure_dependencies(
            args.kind,
            auto_install=True,
            install_system=args.system,
            include_heavy=args.heavy,
        )
    else:
        statuses = check_dependencies(args.kind)
    print(format_status(statuses))


def cmd_memo(args):
    excel_path = _resolve_excel(args)
    spec, history_records, standard_text = _load_context(excel_path, args)
    text = _read_text_args(args)
    assignee = _default_assignee(args)
    records = parse_memo_to_records(
        text,
        source_type=args.source,
        module_override=args.module or "",
        assignee=assignee,
        department=args.department or "",
        proposer=args.proposer or "",
        spec=spec,
        history_records=history_records,
    )
    print(f"解析出 {len(records)} 条记录")
    _process_records(excel_path, args, records, spec, history_records, standard_text)


def cmd_ingest(args):
    excel_path = _resolve_excel(args)
    spec, history_records, standard_text = _load_context(excel_path, args)
    records: List[Dict[str, Any]] = []
    assignee = _default_assignee(args)

    if args.text:
        records.extend(
            parse_memo_to_records(
                args.text,
                source_type="text",
                module_override=args.module or "",
                assignee=assignee,
                department=args.department or "",
                proposer=args.proposer or "",
                spec=spec,
                history_records=history_records,
            )
        )

    for input_file in args.input or []:
        path = _resolve_input(input_file)
        records.extend(_records_from_file(path, args, spec, history_records))

    if not records:
        print("未能从输入中解析出有效记录")
        sys.exit(1)

    print(f"共识别 {len(records)} 条记录")
    _process_records(excel_path, args, records, spec, history_records, standard_text)


def cmd_add(args):
    excel_path = _resolve_excel(args)
    spec, history_records, standard_text = _load_context(excel_path, args)
    try:
        data = json.loads(args.data)
    except json.JSONDecodeError as exc:
        print(f"错误: JSON解析失败: {exc}")
        sys.exit(1)
    items = data if isinstance(data, list) else [data]

    records: List[Dict[str, Any]] = []
    default_assignee = _default_assignee(args)
    for item in items:
        item = normalize_record_keys(item)
        records.append(
            build_complete_record(
                title=item.get("问题描述", item.get("title", "")),
                module=item.get("系统/模块", item.get("module", "")),
                tfs_id=item.get("tfs需求号", item.get("tfs_id", "")),
                impact=item.get("影响度", item.get("impact", "")),
                urgency=item.get("紧急度", item.get("urgency", "")),
                priority=item.get("优先级别", item.get("priority", "")),
                draft_type=item.get("底稿类型", item.get("draft_type", "")),
                draft_status=item.get("底稿状态", item.get("draft_status", "1.新收集")),
                department=item.get("提出科室", item.get("department", "")),
                proposer=item.get("提出人", item.get("proposer", "")),
                assignee=item.get("处理责任人", item.get("assignee", default_assignee)),
                proposed_date=item.get("提出日期", item.get("proposed_date", "")),
                plan_date=item.get("计划解决日期", item.get("plan_date", "")),
                change_date=item.get("变更计划日期(变更后日期)", item.get("change_date", "")),
                actual_date=item.get("实际解决日期", item.get("actual_date", "")),
                solution=item.get("解决办法", item.get("solution", "")),
                ai_suggestion=item.get("AI建议", item.get("ai_suggestion", "")),
                screenshot=item.get("错误截图", item.get("screenshot", "")),
                spec=spec,
                history_records=history_records,
            )
        )

    print(f"共 {len(records)} 条记录")
    _process_records(excel_path, args, records, spec, history_records, standard_text)


def cmd_image(args):
    excel_path = _resolve_excel(args)
    spec, history_records, standard_text = _load_context(excel_path, args)
    image_path = _resolve_input(args.image)
    records = extract_issues_from_image(
        image_path,
        spec=spec,
        history_records=history_records,
        auto_install=args.install_deps,
        install_system=args.install_system_deps,
        include_heavy=args.heavy_deps,
    )
    _stop_if_manual(records)
    _apply_default_assignee(records, args)
    print(f"提取出 {len(records)} 条记录")
    _process_records(excel_path, args, records, spec, history_records, standard_text)


def cmd_audio(args):
    excel_path = _resolve_excel(args)
    spec, history_records, standard_text = _load_context(excel_path, args)
    audio_path = _resolve_input(args.audio)
    records = extract_issues_from_audio(
        audio_path,
        spec=spec,
        history_records=history_records,
        auto_install=args.install_deps,
        install_system=args.install_system_deps,
        include_heavy=args.heavy_deps,
    )
    _stop_if_manual(records)
    _apply_default_assignee(records, args)
    print(f"提取出 {len(records)} 条记录")
    _process_records(excel_path, args, records, spec, history_records, standard_text)


def cmd_validate(args):
    excel_path = _resolve_excel(args)
    spec = read_workbook_spec(excel_path)
    wb = load_workbook_safe(excel_path)
    ws = get_worksheet(wb, spec.sheet_name)
    actual_last = find_actual_last_row(ws, spec.headers)

    print("工作底稿验证报告")
    print(f"文件: {excel_path}")
    print(f"工作表: {ws.title}")
    print(f"实际数据行数: {actual_last - 1}")
    print()

    total_errors = 0
    total_warnings = 0
    rows_with_issues = 0
    for row in range(2, actual_last + 1):
        record = {field: ws.cell(row=row, column=col).value for field, col in spec.headers.items()}
        result = validate_record(record, spec)
        if not result.is_valid or result.warnings:
            rows_with_issues += 1
            print(f"  行{row} (序号{record.get('序号', '?')}):")
            for error in result.errors:
                print(f"    错误: {error}")
                total_errors += 1
            for warning in result.warnings:
                print(f"    警告: {warning}")
                total_warnings += 1

    print()
    print(f"验证完成 - 错误: {total_errors}, 警告: {total_warnings}, 有问题行数: {rows_with_issues}")
    wb.close()


def cmd_wx(args):
    if args.check:
        print(json.dumps(diagnose_wx(args.wx_path), ensure_ascii=False, indent=2))
        return

    excel_path = _resolve_excel(args)
    spec, history_records, standard_text = _load_context(excel_path, args)
    try:
        result = extract_work_paper_records(
            wx_path=args.wx_path,
            chat_names=args.chat or [],
            session_limit=args.session_limit,
            history_limit=args.history_limit,
            since=args.since or "",
            until=args.until or "",
            min_message_score=args.min_message_score,
        )
    except WxWorkPaperError as exc:
        print(f"错误: {exc}")
        sys.exit(1)

    memo_text = build_memo_text(result["items"])
    if not memo_text.strip():
        print("未从微信聊天记录中筛选出疑似工作底稿项。")
        sys.exit(1)

    if args.preview_sources:
        print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
        print()

    records = parse_memo_to_records(
        memo_text,
        source_type="chat",
        module_override=args.module or "",
        assignee=_default_assignee(args),
        department=args.department or "",
        proposer=args.proposer or "",
        spec=spec,
        history_records=history_records,
    )
    print(f"从微信聊天记录中筛选出 {len(result['items'])} 条候选消息，解析为 {len(records)} 条底稿记录")
    _process_records(excel_path, args, records, spec, history_records, standard_text)


def _read_text_args(args) -> str:
    if args.input:
        path = _resolve_input(args.input)
        if not os.path.exists(path):
            print(f"错误: 文件不存在: {path}")
            sys.exit(1)
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    if args.text:
        return args.text
    print("错误: 请提供 --input 或 --text 参数")
    sys.exit(1)


def _records_from_file(path: str, args, spec, history_records) -> List[Dict[str, Any]]:
    if not os.path.exists(path):
        print(f"错误: 文件不存在: {path}")
        sys.exit(1)
    ext = Path(path).suffix.lower()
    if ext in IMAGE_EXTENSIONS:
        records = extract_issues_from_image(
            path,
            spec=spec,
            history_records=history_records,
            auto_install=args.install_deps,
            install_system=args.install_system_deps,
            include_heavy=args.heavy_deps,
        )
        _stop_if_manual(records)
        _apply_default_assignee(records, args)
        return records
    if ext in AUDIO_EXTENSIONS:
        records = extract_issues_from_audio(
            path,
            spec=spec,
            history_records=history_records,
            auto_install=args.install_deps,
            install_system=args.install_system_deps,
            include_heavy=args.heavy_deps,
        )
        _stop_if_manual(records)
        _apply_default_assignee(records, args)
        return records

    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    return parse_memo_to_records(
        text,
        source_type="table" if ext in {".csv", ".tsv"} else "text",
        module_override=args.module or "",
        assignee=_default_assignee(args),
        department=args.department or "",
        proposer=args.proposer or "",
        spec=spec,
        history_records=history_records,
    )


def _process_records(excel_path: str, args, records: List[Dict[str, Any]], spec, history_records, standard_text: str):
    if not records:
        print("没有可写入记录")
        sys.exit(1)

    if not getattr(args, "no_optimize", False):
        records = optimize_records(records, spec=spec, history_records=history_records, standard_text=standard_text)
    fixed_records = [auto_fix_record(record, spec) for record in records]

    results = validate_batch(fixed_records, spec)
    has_errors = False
    for index, result in enumerate(results, start=1):
        if result.errors:
            has_errors = True
            print(f"记录{index} 验证失败:")
            for error in result.errors:
                print(f"  错误: {error}")
        if result.warnings:
            print(f"记录{index} 警告:")
            for warning in result.warnings:
                print(f"  警告: {warning}")

    if has_errors:
        print("存在验证错误，已拒绝写入。")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  数据预览")
    print("=" * 60)
    target = _cloud_target(args)
    if target:
        print(f"  项目: {target.get('project') or '未命名项目'}")
        print(f"  云文档: {target.get('document_url') or target.get('file_id')}")
    else:
        print(f"  目标文件: {excel_path}")
    for index, record in enumerate(fixed_records, start=1):
        print(f"\n记录{index}:")
        for field in ["问题描述", "系统/模块", "影响度", "紧急度", "优先级别", "底稿类型", "底稿状态", "处理责任人", "提出科室"]:
            value = record.get(field)
            if value:
                print(f"  {field}: {value}")
    print()

    if not args.yes and not args.dry_run:
        confirm = input(f"确认写入 {len(fixed_records)} 条记录? (y/n): ").strip().lower()
        if confirm != "y":
            print("已取消")
            return

    if target:
        if args.dry_run:
            print("--- 预览模式 ---")
            print(f"将写入{_provider_label(target)} {len(fixed_records)} 条记录")
            return
        if target.get("provider") == "tencent":
            print("腾讯文档写入需要腾讯文档连接器执行；CLI 已完成项目与地址识别，但未直接写入。")
            sys.exit(1)
        try:
            result = append_kdocs_records(fixed_records, spec, _kdocs_config(args, target))
        except KdocsBridgeError as exc:
            print(f"金山文档写入失败: {exc}")
            sys.exit(1)
        print(
            f"已成功写入金山文档 {len(fixed_records)} 条记录 "
            f"(工作表: {result['sheet'].get('sheetName')}, 行 {result['start_row'] + 1} - {result['end_row'] + 1})"
        )
        # Report screenshot embedding status
        screenshot_results = result.get("screenshots") or []
        if screenshot_results:
            success = [s for s in screenshot_results if "error" not in s]
            failed = [s for s in screenshot_results if "error" in s]
            if success:
                print(f"✅ {len(success)} 张截图已嵌入工作表（浮动图片）")
            if failed:
                failed_rows = [str(s["row"]) for s in failed]
                print(f"⚠️ {len(failed)} 张截图嵌入失败（行 {', '.join(failed_rows)}），"
                      f"已将文件路径写入「错误截图」列，请手动补充")
        return

    write_records_to_excel(excel_path, fixed_records, dry_run=args.dry_run, spec=spec)


def _cloud_target(args) -> Dict[str, Any]:
    if getattr(args, "local_excel", False):
        return {}
    try:
        target = resolve_project_target(_skill_dir, args)
        return require_cloud_target(target)
    except ProjectConfigError as exc:
        print(f"项目配置错误: {exc}")
        sys.exit(1)


def _provider_label(target: Dict[str, Any]) -> str:
    return "金山文档" if target.get("provider") == "kdocs" else "腾讯文档"


def _default_assignee(args) -> str:
    if getattr(args, "assignee", None):
        return args.assignee
    target = _cloud_target(args)
    if target.get("default_assignee"):
        return str(target["default_assignee"]).strip()
    cfg = load_project_config(_skill_dir)
    return str(cfg.get("default_assignee") or "").strip()


def _apply_default_assignee(records: List[Dict[str, Any]], args) -> None:
    assignee = _default_assignee(args)
    if not assignee:
        return
    for record in records:
        if not record.get("处理责任人") and not record.get("责任人"):
            record["处理责任人"] = assignee


def _kdocs_config(args, target: Dict[str, Any] | None = None) -> Dict[str, Any]:
    target = target or _cloud_target(args)
    # 命令行显式指定的工作表名优先级最高，其次项目配置，最后回退默认值。
    # 注意：--kdocs-sheet-name 的 argparse default 必须保持 None，否则会永远盖掉项目配置。
    sheet_name = (
        getattr(args, "sheet_name", None)
        or getattr(args, "kdocs_sheet_name", None)
        or target.get("sheet_name")
        or "工作底稿"
    )
    return {
        "url": target.get("document_url") or getattr(args, "kdocs_url", "") or "",
        "file_id": target.get("file_id") or getattr(args, "kdocs_file_id", "") or "",
        "sheet_id": getattr(args, "kdocs_sheet_id", None),
        "sheet_idx": getattr(args, "kdocs_sheet_idx", None),
        "sheet_name": sheet_name,
        "cli_path": getattr(args, "kdocs_cli_path", None) or "",
    }


def _stop_if_manual(records: List[Dict[str, Any]]):
    if records and str(records[0].get("问题描述", "")).startswith("[需要手动处理]"):
        print(records[0]["问题描述"])
        sys.exit(0)


def _add_common_record_args(parser):
    parser.add_argument("--excel", default=None, help=f"实施底稿Excel路径（默认: {DEFAULT_EXCEL}）")
    parser.add_argument("--local-excel", action="store_true", help="写入本地 Excel；默认写入项目配置中的云文档")
    parser.add_argument("--project", help="项目名称；默认使用 config/projects.json 的 default_project")
    parser.add_argument("--document-key", help="项目内文档键名，例如 kdocs 或 tencent")
    parser.add_argument("--doc-url", help="云文档地址，自动识别金山文档或腾讯文档")
    parser.add_argument("--sheet-name", help="云表格工作表名称，默认 工作底稿")
    parser.add_argument("--module", help="覆盖系统/模块")
    parser.add_argument("--assignee", help="处理责任人")
    parser.add_argument("--department", help="提出科室")
    parser.add_argument("--proposer", help="提出人")
    parser.add_argument("--tfs-history", action="append", default=[], help="TFS历史需求导出文件(JSON/JSONL/MD/TXT)，可重复")
    parser.add_argument("--no-optimize", action="store_true", help="跳过内容优化，仅做字段校验和写入")
    parser.add_argument("--dry-run", action="store_true", help="预览模式，不实际写入")
    parser.add_argument("--yes", action="store_true", help="跳过确认")
    parser.add_argument("--kdocs-url", help=argparse.SUPPRESS)
    parser.add_argument("--kdocs-file-id", help=argparse.SUPPRESS)
    parser.add_argument("--kdocs-sheet-name", default=None, help="金山工作表名称（默认取项目配置，最后回退 工作底稿）")
    parser.add_argument("--kdocs-sheet-id", type=int, help="金山工作表 sheetId")
    parser.add_argument("--kdocs-sheet-idx", type=int, help="金山工作表索引")
    parser.add_argument("--kdocs-cli-path", help="kdocs-cli 路径，默认自动发现")


def _add_media_args(parser):
    parser.add_argument("--install-deps", action="store_true", help="缺少Python依赖时自动pip安装")
    parser.add_argument("--install-system-deps", action="store_true", help="缺少tesseract/ffmpeg时尝试通过Homebrew安装")
    parser.add_argument("--heavy-deps", action="store_true", help="安装/启用PaddleOCR、faster-whisper等更重的生产级依赖")


def main():
    parser = argparse.ArgumentParser(description="auto-work-papers 工作底稿录入工具")
    subparsers = parser.add_subparsers(dest="command", help="操作模式")

    init_parser = subparsers.add_parser("init", help="从实施底稿模板初始化文件")
    init_parser.add_argument("--excel", default=None, help=f"输出路径（默认: {DEFAULT_EXCEL}）")
    init_parser.add_argument("--template", default=None, help="模板路径（默认: output/实施底稿.xlsx）")

    deps_parser = subparsers.add_parser("deps", help="检查或安装图片/音频识别依赖")
    deps_parser.add_argument("--kind", choices=["all", "image", "audio"], default="all")
    deps_parser.add_argument("--install", action="store_true", help="自动安装缺失的Python依赖")
    deps_parser.add_argument("--system", action="store_true", help="尝试安装缺失系统依赖")
    deps_parser.add_argument("--heavy", action="store_true", help="包含PaddleOCR/faster-whisper等重依赖")

    memo_parser = subparsers.add_parser("memo", help="从文字段落或文本文档新增")
    _add_common_record_args(memo_parser)
    memo_parser.add_argument("--input", help=f"文本文件（文件名默认从 {_input_dir}/ 查找）")
    memo_parser.add_argument("--text", help="直接输入文字段落")
    memo_parser.add_argument("--source", choices=["text", "memo", "chat", "table"], default="text")

    ingest_parser = subparsers.add_parser("ingest", help="自动识别文本/图片/录音并新增")
    _add_common_record_args(ingest_parser)
    _add_media_args(ingest_parser)
    ingest_parser.add_argument("--input", action="append", help="输入文件，可重复；支持txt/md/csv/图片/音频")
    ingest_parser.add_argument("--text", help="直接输入文字段落")

    add_parser = subparsers.add_parser("add", help="从结构化JSON新增")
    _add_common_record_args(add_parser)
    add_parser.add_argument("--data", required=True, help="JSON对象或数组")

    image_parser = subparsers.add_parser("image", help="从图片OCR新增")
    _add_common_record_args(image_parser)
    _add_media_args(image_parser)
    image_parser.add_argument("--image", required=True, help=f"图片文件（文件名默认从 {_input_dir}/ 查找）")

    audio_parser = subparsers.add_parser("audio", help="从录音转写新增")
    _add_common_record_args(audio_parser)
    _add_media_args(audio_parser)
    audio_parser.add_argument("--audio", required=True, help=f"音频文件（文件名默认从 {_input_dir}/ 查找）")

    wx_parser = subparsers.add_parser("wx", help="从本地微信聊天记录识别并新增工作底稿")
    _add_common_record_args(wx_parser)
    wx_parser.add_argument("--wx-path", help="wx 可执行文件路径，默认自动发现")
    wx_parser.add_argument("--chat", action="append", help="指定群聊或联系人名称，可重复")
    wx_parser.add_argument("--since", help="起始日期，例如 2026-05-01")
    wx_parser.add_argument("--until", help="结束日期，例如 2026-05-20")
    wx_parser.add_argument("--session-limit", type=int, default=20, help="最多扫描多少个候选会话")
    wx_parser.add_argument("--history-limit", type=int, default=200, help="每个会话最多读取多少条消息")
    wx_parser.add_argument("--min-message-score", type=int, default=2, help="聊天消息降噪阈值，越高越严格")
    wx_parser.add_argument("--preview-sources", action="store_true", help="输出候选会话和筛选摘要")
    wx_parser.add_argument("--check", action="store_true", help="仅检查 wx-cli 安装与初始化状态")

    validate_parser = subparsers.add_parser("validate", help="验证实施底稿")
    validate_parser.add_argument("--excel", default=None, help=f"实施底稿Excel路径（默认: {DEFAULT_EXCEL}）")

    args = parser.parse_args()
    handlers = {
        "init": cmd_init,
        "deps": cmd_deps,
        "memo": cmd_memo,
        "ingest": cmd_ingest,
        "add": cmd_add,
        "image": cmd_image,
        "audio": cmd_audio,
        "wx": cmd_wx,
        "validate": cmd_validate,
    }
    if not args.command:
        parser.print_help()
        sys.exit(1)
    handlers[args.command](args)


if __name__ == "__main__":
    main()
