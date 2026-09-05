"""
SQL Server 存储过程/视图标准说明头注释生成工具

在生成的 CREATE/ALTER PROCEDURE 或 VIEW 语句的 AS 关键字之后，
自动插入卫宁健康规范的标准说明头，保证每个数据库对象自带用途说明。
"""

import re
from datetime import datetime

from src.utils.sql_standard import STANDARD_HEADER_LABELS


def inject_sql_header(
    sql: str,
    *,
    name: str,
    obj_type: str = "存储过程",
    description: str = "",
    parameters: str = "",
    author: str = "",
    function_desc: str = "",
    called_sp: str = "",
    call_example: str = "",
    modify_record: str = "",
    created_at: str = "",
) -> str:
    """在 CREATE/ALTER PROCEDURE/VIEW 的 AS 关键字后插入标准说明头。

    Args:
        sql: 生成器返回的原始 SQL
        name: 存储过程/视图名称（用于填充调用实例）
        obj_type: 对象类型（存储过程 / 视图）
        description: 对象描述
        parameters: 参数说明（存储过程时传入参数列表，视图为空）
        author: 作者；为空时兜底为 "bx"
        function_desc: 功能说明；为空时回退用 description
        called_sp: 调用的存储过程；为空时填 "无"
        call_example: 调用实例；为空时按对象类型自动生成
        modify_record: 修改记录；为空时填 "{日期} 创建"

    Returns:
        插入说明头后的 SQL；若找不到 AS 关键字则原样返回，不破坏原 SQL。
    """
    now = datetime.now()
    now_str = created_at or now.strftime("%Y-%m-%d %H:%M:%S")
    today = now.strftime("%Y-%m-%d")

    author = author or "dlj"
    function_desc = function_desc or description or ""
    called_sp = called_sp or _extract_called_procedures(sql) or "无"
    example = call_example or _build_call_example(name, obj_type, parameters)
    record = modify_record or f"{today} 创建"

    header = (
        "/**********\n"
        f"[创建时间] {now_str}\n"
        f"[作者] {author}\n"
        "[版权] Copyright © 2018-2023 卫宁健康科技集团股份有限公司\n"
        f"[描述] {description}\n"
        f"[功能说明] {function_desc}\n"
        f"[参数说明] {parameters}\n"
        f"[调用的存储过程] {called_sp}\n"
        f"[调用实例] {example}\n"
        f"[修改记录] {record}\n"
        "**********/\n"
    )

    # 幂等处理：已有本规范说明头时先移除，再重新注入，避免重复说明头。
    sql = _remove_existing_standard_header(sql)

    # 定位 CREATE/ALTER PROC/VIEW 语句自身的 AS 关键字（body 里的 AS 别名不影响，
    # 因为从 CREATE 开始非贪婪匹配到第一个独立 AS）
    pattern = re.compile(
        r"(?i)(\b(?:CREATE(?:\s+OR\s+ALTER)?|ALTER)\s+(?:PROCEDURE|PROC|VIEW)\b.*?)(\s+AS\b)",
        re.DOTALL,
    )
    m = pattern.search(sql)
    if not m:
        return sql

    return sql[: m.end(2)] + "\n" + header + sql[m.end(2):]


def _remove_existing_standard_header(sql: str) -> str:
    """删除由本工具生成的旧版/新版标准说明头。"""
    labels = "|".join(re.escape(label) for label in STANDARD_HEADER_LABELS[:3])
    pattern = re.compile(
        rf"(?is)/\*+\s*\n?\s*(?:{labels}).*?\*+/\s*"
    )
    return pattern.sub("", sql, count=1)


def _extract_called_procedures(sql: str) -> str:
    """从过程体中提取直接 EXEC/EXECUTE 调用的存储过程。"""
    names = []
    pattern = re.compile(
        r"(?im)^\s*EXEC(?:UTE)?\s+(?!\()(?:@\w+\s*=\s*)?"
        r"((?:\[[^\]]+\]|[A-Za-z_][\w$#@]*)(?:\.\s*(?:\[[^\]]+\]|[A-Za-z_][\w$#@]*))?)"
    )
    for match in pattern.finditer(sql):
        name = re.sub(r"\s+", "", match.group(1))
        if name not in names:
            names.append(name)
    return "、".join(names)


def _build_call_example(name: str, obj_type: str, parameters: str) -> str:
    """按对象类型自动生成调用实例。

    存储过程: 从参数列表解析参数名，生成 EXEC name @p1, @p2
    视图:     SELECT * FROM name
    """
    if obj_type == "视图":
        return f"SELECT * FROM {name}"

    names = []
    for line in parameters.splitlines():
        line = line.strip()
        if line.startswith("@"):
            param = line.split()[0]
            if param not in names:
                names.append(param)
    if names:
        return f"EXEC {name} {', '.join(names)}"
    return f"EXEC {name}"
