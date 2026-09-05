"""
Validation against the runtime workbook specification.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any, Dict, List, Optional

from field_mapper import coerce_dropdown_value, infer_priority
from schema import (
    DATE_INPUT_FORMAT,
    FALLBACK_DROP_DOWN_VALUES,
    REQUIRED_FIELDS,
    WorkbookSpec,
    normalize_record_keys,
)


@dataclass
class ValidationResult:
    is_valid: bool = True
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    record: Dict[str, Any] = field(default_factory=dict)


def validate_record(record: Dict[str, Any], spec: Optional[WorkbookSpec] = None) -> ValidationResult:
    record = normalize_record_keys(record)
    result = ValidationResult(record=record)
    _check_required_fields(record, result, spec)
    _check_unknown_fields(record, result, spec)
    _check_enum_values(record, result, spec)
    _check_description_quality(record, result)
    _check_logic_consistency(record, result)
    result.is_valid = len(result.errors) == 0
    return result


def validate_batch(records: List[Dict[str, Any]], spec: Optional[WorkbookSpec] = None) -> List[ValidationResult]:
    results: List[ValidationResult] = []
    seen = set()
    for i, record in enumerate(records):
        result = validate_record(record, spec)
        desc = str(record.get("问题描述") or "").strip()
        if desc and desc in seen:
            result.warnings.append(f"记录{i + 1}: 问题描述与前面记录重复")
        if desc:
            seen.add(desc)
        results.append(result)
    return results


def auto_fix_record(record: Dict[str, Any], spec: Optional[WorkbookSpec] = None) -> Dict[str, Any]:
    fixed = normalize_record_keys(dict(record))
    dropdowns = spec.dropdowns if spec else FALLBACK_DROP_DOWN_VALUES

    for field in ("系统/模块", "影响度", "紧急度", "优先级别", "底稿类型", "底稿状态"):
        if field in fixed and fixed[field]:
            fixed[field] = coerce_dropdown_value(field, fixed[field], spec)

    if not fixed.get("底稿状态"):
        options = dropdowns.get("底稿状态", [])
        fixed["底稿状态"] = "1.新收集" if "1.新收集" in options else (options[0] if options else "")

    if not fixed.get("提出日期"):
        fixed["提出日期"] = date.today().strftime(DATE_INPUT_FORMAT)

    if not fixed.get("优先级别"):
        fixed["优先级别"] = infer_priority(fixed.get("影响度", ""), fixed.get("紧急度", ""),
                                           spec, fixed.get("底稿类型", ""))

    return fixed


def _check_required_fields(record: Dict[str, Any], result: ValidationResult, spec: Optional[WorkbookSpec]):
    fields = spec.required_fields if spec else REQUIRED_FIELDS
    for field in fields:
        value = record.get(field)
        if value is None or (isinstance(value, str) and value.strip() == ""):
            result.errors.append(f"必填字段 '{field}' 为空")


def _check_unknown_fields(record: Dict[str, Any], result: ValidationResult, spec: Optional[WorkbookSpec]):
    if not spec:
        return
    unknown = sorted(field for field in record if field and field not in spec.headers)
    if unknown:
        result.warnings.append(f"以下字段不在实施底稿表头中，将不会写入: {', '.join(unknown)}")


def _check_enum_values(record: Dict[str, Any], result: ValidationResult, spec: Optional[WorkbookSpec]):
    dropdowns = spec.dropdowns if spec else FALLBACK_DROP_DOWN_VALUES
    for field, valid_values in dropdowns.items():
        value = record.get(field)
        if value and value not in valid_values:
            result.errors.append(f"'{field}'值'{value}'不在实施底稿下拉选项内。有效值: {', '.join(valid_values)}")


def _check_description_quality(record: Dict[str, Any], result: ValidationResult):
    desc = str(record.get("问题描述") or "").strip()
    if not desc:
        return
    if len(desc) < 8:
        result.warnings.append(f"问题描述过短(仅{len(desc)}字)，建议补充模块、现象和期望结果")
    if len(desc) > 500:
        result.warnings.append(f"问题描述过长({len(desc)}字)，建议精简至500字以内")
    if desc in {"问题", "新增", "优化", "不显示"}:
        result.errors.append("问题描述过于笼统，无法登记为有效底稿")


def _check_logic_consistency(record: Dict[str, Any], result: ValidationResult):
    impact = record.get("影响度", "")
    urgency = record.get("紧急度", "")
    if impact == "高" and urgency == "一般":
        result.warnings.append("影响度为'高'但紧急度为'一般'，请确认紧急度")
    if impact == "低" and urgency == "危急":
        result.warnings.append("影响度为'低'但紧急度为'危急'，请确认影响度")

