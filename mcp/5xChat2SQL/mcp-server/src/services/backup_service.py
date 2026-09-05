"""
数据库对象自动备份服务

在 DDL（ALTER / DROP / CREATE OR ALTER）改动存储过程、视图、触发器、自定义函数等对象前，
自动读取原对象定义，在数据库中创建同名 _bak_YYYYMMDDHHMM 备份对象，实现执行前自动留底。

备份失败不阻断原 DDL 执行（对象不存在、已加密、备份对象同名冲突等场景仅记录提示）。
备份对象与原对象同 schema，永久保留，用于回滚和审计。
"""

import re
from datetime import datetime
from typing import List, Optional, Tuple

# 备份对象名时间戳：到分钟，避免同日多次修改重名
_BACKUP_TS_FORMAT = "%Y%m%d%H%M"
_BACKUP_TAG = "_bak_"
_MAX_IDENTIFIER_LEN = 128

# 用户提交 SQL 中的 DDL 识别：ALTER / DROP / CREATE [OR ALTER] + 对象类型 + 对象名
_DDL_RE = re.compile(
    r"(?is)\b(ALTER|DROP|CREATE(?:\s+OR\s+ALTER)?)\s+"
    r"(PROCEDURE|PROC|VIEW|TRIGGER|FUNCTION)\s+"
    r"(\[[^\]]+\](?:\s*\.\s*\[[^\]]+\])?|[\w]+\.[\w]+|[\w]+)"
)

# 对象定义文本中的 CREATE 头（定义可能带前导注释，CREATE 不一定在行首）
_CREATE_HEADER_RE = re.compile(
    r"(?is)\b(CREATE\s+(?:OR\s+ALTER\s+)?(?:PROCEDURE|PROC|VIEW|TRIGGER|FUNCTION)\s+)"
    r"(\[[^\]]+\](?:\s*\.\s*\[[^\]]+\])?|[\w]+\.[\w]+|[\w]+)"
)


def _strip_brackets(part: str) -> str:
    return part[1:-1] if part.startswith("[") and part.endswith("]") else part


def _quote(part: str) -> str:
    return f"[{part}]"


def parse_ddl_objects(sql: str) -> List[dict]:
    """识别 SQL 中所有涉及存储过程/视图/触发器/函数的 DDL，返回对象清单。

    每项: {keyword, type, schema, name}。schema 缺省为 None（由查询时兜底 dbo）。
    """
    objects = []
    for m in _DDL_RE.finditer(sql):
        keyword = m.group(1).strip().upper()
        obj_type = m.group(2).upper()
        raw_name = m.group(3)
        parts = [p.strip() for p in raw_name.split(".")]
        schema = _strip_brackets(parts[0]) if len(parts) == 2 else None
        name = _strip_brackets(parts[-1])
        objects.append({
            "keyword": keyword,
            "type": obj_type,
            "schema": schema,
            "name": name,
        })
    return objects


def _build_backup_name(schema: Optional[str], name: str, ts: str) -> str:
    """构造备份对象名 name_bak_YYYYMMDDHHMM，限定名总长超 128 时截断原名。"""
    tag = f"{_BACKUP_TAG}{ts}"
    base = f"{name}{tag}"
    if schema:
        qualified = f"{schema}.{base}"
        if len(qualified) > _MAX_IDENTIFIER_LEN:
            keep = max(1, len(name) - (len(qualified) - _MAX_IDENTIFIER_LEN))
            base = f"{name[:keep]}{tag}"
    elif len(base) > _MAX_IDENTIFIER_LEN:
        keep = max(1, len(name) - (len(base) - _MAX_IDENTIFIER_LEN))
        base = f"{name[:keep]}{tag}"
    return base


def _replace_definition_name(definition: str, backup_qualified: str) -> Optional[str]:
    """把对象定义文本 CREATE 头中的原对象名替换为备份对象名，其余原样保留。"""
    m = _CREATE_HEADER_RE.search(definition)
    if not m:
        return None
    return (
        definition[: m.start(1)]
        + m.group(1)
        + backup_qualified
        + definition[m.end(2):]
    )


def _fetch_helptext(cursor, qualified_name: str) -> Optional[str]:
    """sp_helptext 兜底获取定义（触发器、个别模块 definition 为空时用）。"""
    try:
        cursor.execute("EXEC sp_helptext @objname = ?", (qualified_name,))
        cols = [c[0] for c in cursor.description] or []
        rows = cursor.fetchall()
        text = "".join(dict(zip(cols, r)).get("Text", "") for r in rows)
        return text or None
    except Exception:
        return None


def _fetch_definition(cursor, schema: Optional[str], name: str) -> Optional[Tuple[str, Optional[str]]]:
    """返回 (真实schema, 定义文本)；对象不存在返回 None，定义为空（加密）返回 (schema, None)。"""
    row = None
    if schema:
        cursor.execute(
            """SELECT s.name AS schema_name, o.name AS obj_name, m.definition
               FROM sys.objects o
               JOIN sys.schemas s ON o.schema_id = s.schema_id
               LEFT JOIN sys.sql_modules m ON o.object_id = m.object_id
               WHERE s.name = ? AND o.name = ?""",
            (schema, name),
        )
        row = cursor.fetchone()
    if not row:
        cursor.execute(
            """SELECT TOP 1 s.name AS schema_name, o.name AS obj_name, m.definition
               FROM sys.objects o
               JOIN sys.schemas s ON o.schema_id = s.schema_id
               LEFT JOIN sys.sql_modules m ON o.object_id = m.object_id
               WHERE o.name = ?
               ORDER BY CASE WHEN s.name = 'dbo' THEN 0 ELSE 1 END""",
            (name,),
        )
        row = cursor.fetchone()
    if not row:
        return None
    if row.definition:
        return row.schema_name, row.definition
    text = _fetch_helptext(cursor, f"{row.schema_name}.{row.obj_name}")
    return (row.schema_name, text) if text else (row.schema_name, None)


def backup_objects(cursor, sql: str) -> List[dict]:
    """识别 sql 中的 DDL，为每个已存在的对象创建 _bak_ 备份。

    备份用传入的同一 cursor 执行，不做 commit（由调用方决定提交时机）。
    备份失败（对象不存在/加密/重名等）只记录，不抛出、不阻断原 DDL。
    """
    ts = datetime.now().strftime(_BACKUP_TS_FORMAT)
    results = []
    seen = set()
    for obj in parse_ddl_objects(sql):
        schema, name = obj["schema"], obj["name"]
        key = (schema or "", name.upper())
        if key in seen:
            continue
        seen.add(key)
        item = {
            "keyword": obj["keyword"],
            "type": obj["type"],
            "schema": schema or "",
            "name": name,
            "backup_name": "",
            "status": "skipped",
            "message": "",
        }
        try:
            found = _fetch_definition(cursor, schema, name)
            if not found:
                item["message"] = "对象不存在，跳过备份"
                results.append(item)
                continue
            real_schema, definition = found
            item["schema"] = real_schema
            if not definition:
                item["message"] = "对象已加密或无法获取定义，跳过备份"
                results.append(item)
                continue

            base = _build_backup_name(real_schema, name, ts)
            backup_qualified = f"{_quote(real_schema)}.{_quote(base)}"
            new_def = _replace_definition_name(definition, backup_qualified)
            if not new_def:
                item["message"] = "定义文本不含 CREATE 头，跳过备份"
                results.append(item)
                continue

            cursor.execute(new_def)
            item["backup_name"] = f"{real_schema}.{base}"
            item["status"] = "success"
            item["message"] = "备份成功"
        except Exception as e:
            item["status"] = "failed"
            item["message"] = f"备份失败: {e}"
        results.append(item)
    return results
