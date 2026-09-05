"""5xChat2SQL 存储过程与视图文档化规范。"""

from __future__ import annotations

import re
from typing import List


STANDARD_HEADER_LABELS = (
    "[创建时间]",
    "[作者]",
    "[版权]",
    "[描述]",
    "[功能说明]",
    "[参数说明]",
    "[调用的存储过程]",
    "[调用实例]",
    "[修改记录]",
)


SQL_DOCUMENTATION_RULES = r"""
## 强制 SQL 文档化规范
1. CREATE/ALTER PROCEDURE、CREATE/ALTER VIEW 的 AS 后必须保留标准说明头；说明头由系统统一注入，不要在 AS 前另写重复说明头。
2. 每个对外输出 SELECT 的每个字段均必须在字段表达式同行追加中文注释，注释内容以接口文档或需求文档为准，使用中文分号分隔并直接列出内容：
   -- <字段说明或字段含义>；<数据类型及长度>；<代码或非代码>；<必填、条件必填或非必填>
3. 文档明确提供值域时，在数据类型后追加值域名称；没有值域时省略该项，代码和必填状态仍放在末尾：
   -- <字段说明或字段含义>；<数据类型及长度>；<值域名称>；<代码或非代码>；<必填、条件必填或非必填>
4. 使用 CASE WHEN 生成文档规定的字典代码或名称时，在值域名称后直接列出完整值域内容，再追加代码标识和必填状态：
   -- <字段说明或字段含义>；<数据类型及长度>；<值域名称>；<代码1>=<名称1>；<代码2>=<名称2>；代码；必填
   普通计算型 CASE 没有值域时仍按无值域格式书写；值域内容必须来自接口文档或需求文档，不得自行编造。
5. 字段注释禁止出现“字段说明：”“字段含义：”“数据类型：”“字段类型：”“值域名称：”“值域字典：”“值域明细：”等标签字样，也禁止添加来源表、查询统计口径、业务表直查、计算字段、常量等方括号标签。
6. 没有业务来源值的接口字段不得省略；必须按接口文档以 NULL、空字符串、0 或规定默认值显式输出，并保持字段名称、顺序、数量、类型、长度、代码标识、必填规则和值域章节与接口文档输入部分完全一致。
7. 表连接、WHERE、GROUP BY、ORDER BY 等非输出字段不要求逐项注释；临时表字段定义仍应保留必要的类型说明。
8. 在实现同样功能的前提下，优先采用最直接、最短、最容易维护的 SQL：直接查询业务表并使用清晰的 JOIN、WHERE 和聚合；不增加无必要的抽象层、临时层、重复查询或中间对象。
9. 尽量不使用嵌套查询，包括无必要的标量子查询、派生表、重复 CTE、`IN (SELECT ...)` 和 `APPLY (SELECT ...)`；能用直接 JOIN、条件聚合或一次查询完成时，不得改写成嵌套查询。只有聚合、去重、TOP 1、EXISTS、关联范围隔离等确有语义需要时才保留，并控制嵌套层级。
10. 接口存储过程默认必须直接查询业务表，禁止通过 EXEC/EXECUTE、INSERT ... EXEC 等方式嵌套调用其他存储过程。仅当用户明确要求嵌套或原存储过程已经存在且确需保留嵌套时允许，并分别在 SQL 中注明“嵌套调用依据：明确要求”或“嵌套调用依据：保留原逻辑”。
11. 不得猜测字段含义、类型、默认值或值域；文档要求存在但未提供具体内容时，在对应位置直接写“待确认”。
12. SQL 关键字、数据类型和标准函数统一使用大写；对象名、字段名、参数名和别名保持数据库原始大小写，不为格式统一改变标识符。
13. 统一使用 4 个空格缩进，禁止 Tab、行尾空格和连续空行；BEGIN/END、SELECT/FROM/JOIN/WHERE、CASE WHEN 等层级必须对齐。
14. 在不破坏逐字段注释、逻辑层级和可读性的前提下使用最少代码和最少行数：删除无效注释代码、未使用变量、重复表达式、重复查询及无必要的临时表；禁止用一行堆叠多个不同层级的语句。每个接口输出字段仍须独占一行并保留同行注释。
"""


_DDL_PATTERN = re.compile(
    r"(?is)\b(?:CREATE(?:\s+OR\s+ALTER)?|ALTER)\s+"
    r"(?:PROCEDURE|PROC|VIEW)\b"
)

_PROCEDURE_DDL_PATTERN = re.compile(
    r"(?is)\b(?:CREATE(?:\s+OR\s+ALTER)?|ALTER)\s+"
    r"(?:PROCEDURE|PROC)\b"
)

_HEADER_BLOCK_PATTERN = re.compile(
    r"(?is)/\*+\s*\n?\s*\[创建时间\].*?\[修改记录\].*?\*+/"
)

_OUTPUT_ALIAS_PATTERN = re.compile(
    r"(?i)\bAS\s+(?:\[[^\]]+\]|\"[^\"]+\"|[A-Za-z_][A-Za-z0-9_]*)"
)

_SQL_IDENTIFIER = r"(?:\[[^\]]+\]|[A-Za-z_#][A-Za-z0-9_#$@]*)"
_NESTED_PROCEDURE_CALL_PATTERN = re.compile(
    rf"(?is)\bEXEC(?:UTE)?\s+(?!AS\b)(?!@){_SQL_IDENTIFIER}"
    rf"(?:\s*\.\s*{_SQL_IDENTIFIER}){{0,2}}"
)
_NESTED_PROCEDURE_ALLOW_MARKERS = (
    "嵌套调用依据：明确要求",
    "嵌套调用依据：保留原逻辑",
)

_OUTPUT_COMMENT_LABEL_PATTERN = re.compile(
    r"(?:字段说明|字段含义|数据类型|字段类型|值域名称|值域字典|值域明细)"
)
_OUTPUT_COMMENT_SOURCE_TAG_PATTERN = re.compile(r"^\s*\[[^\]]+\]")
_EMPTY_VALUE_DOMAIN_MARKERS = {"无", "无值域", "不适用", "N/A", "NA"}
_CODE_MARKERS = {"代码", "非代码"}
_REQUIRED_MARKERS = {"必填", "条件必填", "非必填"}

_SQL_UPPERCASE_TOKENS = (
    "ADD", "ALL", "ALTER", "AND", "AS", "ASC", "BEGIN", "BETWEEN", "BIGINT",
    "BIT", "BY", "CASE", "CAST", "CHAR", "COALESCE", "CONVERT", "CREATE", "CROSS",
    "ABS", "APPLY", "AVG", "CEILING", "CHARINDEX", "CONCAT", "COUNT", "DATE",
    "DATEADD", "DATEDIFF", "DATEFROMPARTS", "DATETIME", "DATETIME2", "DATALENGTH",
    "DAY", "DECIMAL", "DECLARE",
    "DELETE", "DESC", "DISTINCT", "DROP", "ELSE", "END", "EXEC", "EXECUTE", "EXISTS",
    "EOMONTH", "FLOAT", "FLOOR", "FORMAT", "FROM", "FULL", "GETDATE", "GROUP",
    "HAVING", "HOUR", "IF", "IIF", "IN", "INNER",
    "INSERT", "INT", "INTO", "IS", "ISNULL", "JOIN", "LEFT", "LEN", "LIKE", "LTRIM",
    "MAX", "MILLISECOND", "MIN", "MINUTE", "MONEY", "MONTH", "NCHAR", "NOCOUNT",
    "NOT", "NULL", "NUMERIC", "NVARCHAR", "ON", "OR",
    "ORDER", "OUTER", "OVER", "PARTITION", "PROCEDURE", "PROC", "RAISERROR", "REPLACE",
    "RETURN", "RIGHT", "ROW_NUMBER", "RTRIM", "SECOND", "SELECT", "SET", "SMALLINT",
    "STUFF", "SUBSTRING", "SUM", "SYSDATETIME", "TABLE", "THEN", "TOP", "TRANSACTION",
    "TRY_CAST", "TRY_CONVERT", "UNION", "UPDATE", "UPPER", "VALUES", "VARCHAR", "VIEW",
    "WHEN", "WHERE", "WITH", "XACT_ABORT", "YEAR",
)
_SQL_UPPERCASE_PATTERN = re.compile(
    r"(?i)\b(?:" + "|".join(sorted(_SQL_UPPERCASE_TOKENS, key=len, reverse=True)) + r")\b"
)


def _mask_non_code(sql: str) -> str:
    """保留换行并遮蔽字符串、标识符和注释，供格式校验使用。"""
    result: List[str] = []
    state = "code"
    index = 0
    while index < len(sql):
        char = sql[index]
        next_char = sql[index + 1] if index + 1 < len(sql) else ""

        if state == "code":
            if char == "'":
                state = "string"
                result.append(" ")
            elif char == '"':
                state = "quoted_identifier"
                result.append(" ")
            elif char == "[":
                state = "bracket_identifier"
                result.append(" ")
            elif char == "-" and next_char == "-":
                state = "line_comment"
                result.extend((" ", " "))
                index += 1
            elif char == "/" and next_char == "*":
                state = "block_comment"
                result.extend((" ", " "))
                index += 1
            else:
                result.append(char)
        elif state == "string":
            result.append("\n" if char == "\n" else " ")
            if char == "'" and next_char == "'":
                result.append(" ")
                index += 1
            elif char == "'":
                state = "code"
        elif state == "quoted_identifier":
            result.append("\n" if char == "\n" else " ")
            if char == '"' and next_char == '"':
                result.append(" ")
                index += 1
            elif char == '"':
                state = "code"
        elif state == "bracket_identifier":
            result.append("\n" if char == "\n" else " ")
            if char == "]" and next_char == "]":
                result.append(" ")
                index += 1
            elif char == "]":
                state = "code"
        elif state == "line_comment":
            result.append("\n" if char == "\n" else " ")
            if char == "\n":
                state = "code"
        else:
            result.append("\n" if char == "\n" else " ")
            if char == "*" and next_char == "/":
                result.append(" ")
                index += 1
                state = "code"
        index += 1
    return "".join(result)


def _validate_sql_format(sql: str) -> List[str]:
    """校验大小写、4 空格缩进及空白行规范。"""
    errors: List[str] = []
    if "\t" in sql:
        errors.append("SQL 格式禁止使用 Tab，必须统一使用 4 个空格缩进")

    previous_blank = False
    for line_no, raw_line in enumerate(sql.splitlines(), start=1):
        if raw_line.rstrip() != raw_line:
            errors.append(f"第 {line_no} 行存在行尾空格")
        if not raw_line.strip():
            if previous_blank:
                errors.append(f"第 {line_no} 行存在连续空行")
            previous_blank = True
            continue
        previous_blank = False
        leading_spaces = len(raw_line) - len(raw_line.lstrip(" "))
        if leading_spaces % 4:
            errors.append(f"第 {line_no} 行缩进不是 4 个空格的整数倍")

    masked_sql = _mask_non_code(sql)
    for line_no, code_line in enumerate(masked_sql.splitlines(), start=1):
        lowercase_tokens = sorted(
            {match.group(0) for match in _SQL_UPPERCASE_PATTERN.finditer(code_line)
             if match.group(0) != match.group(0).upper()}
        )
        if lowercase_tokens:
            errors.append(
                f"第 {line_no} 行 SQL 关键字、数据类型或标准函数必须大写："
                + "、".join(lowercase_tokens)
            )
    return errors


def contains_documented_object_ddl(sql: str) -> bool:
    """判断 SQL 是否包含需要强制执行文档化规范的对象 DDL。"""
    candidate = sql or ""
    candidate = re.sub(r"'(?:''|[^'])*'", "''", candidate)
    candidate = re.sub(r"(?m)--.*$", "", candidate)
    candidate = re.sub(r"(?s)/\*.*?\*/", "", candidate)
    return bool(_DDL_PATTERN.search(candidate))


def validate_sql_standard(sql: str) -> List[str]:
    """校验过程/视图 DDL 的说明头和输出字段注释。

    返回空列表表示通过。该校验故意采用保守的逐行规则：只检查显式
    ``AS alias`` 输出行，避免将 JOIN 表别名误判为输出字段。
    """
    if not contains_documented_object_ddl(sql):
        return []

    errors: List[str] = []
    errors.extend(_validate_sql_format(sql))
    header_match = _HEADER_BLOCK_PATTERN.search(sql)
    if not header_match:
        errors.append("AS 后缺少标准说明头")
    else:
        header = header_match.group(0)
        for label in STANDARD_HEADER_LABELS:
            if label not in header:
                errors.append(f"标准说明头缺少 {label}")

    scan_sql = _HEADER_BLOCK_PATTERN.sub("", sql)
    if _PROCEDURE_DDL_PATTERN.search(scan_sql):
        executable_sql = re.sub(r"'(?:''|[^'])*'", "''", scan_sql)
        executable_sql = re.sub(r"(?m)--.*$", "", executable_sql)
        executable_sql = re.sub(r"(?s)/\*.*?\*/", "", executable_sql)
        has_nested_call = bool(_NESTED_PROCEDURE_CALL_PATTERN.search(executable_sql))
        has_allow_marker = any(
            marker in sql for marker in _NESTED_PROCEDURE_ALLOW_MARKERS
        )
        if has_nested_call and not has_allow_marker:
            errors.append(
                "接口存储过程默认禁止嵌套调用其他存储过程；请直接查询业务表。"
                "仅明确要求或保留原逻辑时可注明嵌套调用依据"
            )

    select_depth = False
    case_pending = False
    for line_no, raw_line in enumerate(scan_sql.splitlines(), start=1):
        stripped = raw_line.strip()
        upper = stripped.upper()
        select_match = re.search(r"\bSELECT\b", upper)
        alias_line = raw_line
        if select_match:
            select_depth = True
            alias_line = raw_line[select_match.end():]
            case_pending = "CASE" in alias_line.upper()
        if select_depth and re.match(r"^(FROM|INTO)\b", upper):
            select_depth = False
            case_pending = False

        if select_depth and "CASE" in upper:
            case_pending = True

        if not select_depth or not _OUTPUT_ALIAS_PATTERN.search(alias_line):
            continue

        # 排除 SELECT 子句中的数据类型转换 ``CAST(... AS type)``。
        alias_part = _OUTPUT_ALIAS_PATTERN.search(alias_line)
        if alias_part and re.match(
            r"(?i)AS\s+(?:varchar|nvarchar|char|nchar|decimal|numeric|int|bigint|date|datetime|datetime2|float|money|bit)\b",
            alias_part.group(0),
        ):
            continue

        comment = raw_line.split("--", 1)[1].strip() if "--" in raw_line else ""
        comment_parts = [part.strip() for part in comment.split("；")]
        if not comment or len(comment_parts) < 2 or any(not part for part in comment_parts):
            errors.append(
                f"第 {line_no} 行输出字段注释不完整，必须直接写字段含义和数据类型，"
                "并使用中文分号分隔"
            )
        if _OUTPUT_COMMENT_LABEL_PATTERN.search(comment):
            errors.append(
                f"第 {line_no} 行输出字段注释禁止写字段含义、数据类型、值域名称等标签，"
                "请直接列出内容"
            )
        if _OUTPUT_COMMENT_SOURCE_TAG_PATTERN.search(comment):
            errors.append(
                f"第 {line_no} 行输出字段注释禁止添加来源、统计口径、计算字段或常量标签"
            )
        code_index = required_index = None
        domain_present = False
        value_details = []
        if len(comment_parts) < 4:
            errors.append(
                f"第 {line_no} 行输出字段注释缺少代码标识或必填状态，末尾必须写代码/非代码和必填/非必填"
            )
        elif len(comment_parts) == 4 or comment_parts[2] in _CODE_MARKERS:
            code_index, required_index = 2, 3
            value_details = comment_parts[4:]
        else:
            domain_present = True
            code_index, required_index = len(comment_parts) - 2, len(comment_parts) - 1
            value_details = comment_parts[3:code_index]

        if domain_present and comment_parts[2].upper() in _EMPTY_VALUE_DOMAIN_MARKERS:
            errors.append(
                f"第 {line_no} 行没有值域时必须省略值域项，禁止输出无值域占位内容"
            )

        if code_index is not None and required_index < len(comment_parts):
            if comment_parts[code_index] not in _CODE_MARKERS:
                errors.append(
                    f"第 {line_no} 行代码标识必须写代码或非代码"
                )
            if comment_parts[required_index] not in _REQUIRED_MARKERS:
                errors.append(
                    f"第 {line_no} 行必填状态必须写必填或非必填"
                )

        if case_pending and domain_present:
            if not value_details or not any("=" in part or part == "待确认" for part in value_details):
                errors.append(f"第 {line_no} 行 CASE 字典字段缺少值域内容")
        case_pending = False

    return errors


def format_validation_error(errors: List[str]) -> str:
    """生成适合 MCP 返回的简洁错误信息。"""
    shown = errors[:20]
    suffix = "" if len(errors) <= len(shown) else f"；另有 {len(errors) - len(shown)} 项"
    return "SQL 文档化规范校验失败：" + "；".join(shown) + suffix
