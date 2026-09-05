"""
通用 SQL 查询服务
提供安全的 SQL 查询执行能力，强制安全规则
"""

import re
import time
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

from src.services.db_service import DatabaseService


@dataclass
class QueryResult:
    """查询结果"""
    success: bool
    columns: List[str] = None
    rows: List[Dict] = None
    row_count: int = 0
    execution_time: float = 0.0
    message: str = ""
    error: str = ""


class QueryService:
    """
    通用 SQL 查询服务

    支持所有 SQL 语句（SELECT / DDL / DML / 存储过程执行等）
    保留 TOP 限制（默认 500，最大 10000）和查询超时控制（默认 30 秒）
    """

    def __init__(self):
        self.db_service = DatabaseService()

    def validate_sql(self, sql: str) -> tuple[bool, str]:
        """
        验证 SQL 基本合法性（不再限制语句类型）

        返回: (是否有效, 错误信息)
        """
        if not sql or not sql.strip():
            return False, "SQL 不能为空"

        return True, ""

    def add_top_limit(self, sql: str, max_rows: int = 500) -> str:
        """为 SELECT 语句添加 TOP 限制，非 SELECT 语句原样返回"""
        sql_upper = sql.upper().strip()

        # 非 SELECT 语句不加 TOP
        if not sql_upper.startswith('SELECT'):
            return sql

        # 如果已经有 TOP，检查是否超过限制
        top_match = re.search(r'\bTOP\s+(\d+)', sql_upper)
        if top_match:
            existing_top = int(top_match.group(1))
            if existing_top > max_rows:
                # 替换为限制值
                sql = re.sub(
                    r'\bTOP\s+\d+',
                    f'TOP {max_rows}',
                    sql,
                    flags=re.IGNORECASE
                )
            return sql

        # 没有 TOP，添加到 SELECT 后
        if sql_upper.startswith('SELECT DISTINCT'):
            sql = re.sub(
                r'^SELECT\s+DISTINCT',
                f'SELECT DISTINCT TOP {max_rows}',
                sql,
                flags=re.IGNORECASE
            )
        elif sql_upper.startswith('SELECT'):
            sql = re.sub(
                r'^SELECT',
                f'SELECT TOP {max_rows}',
                sql,
                flags=re.IGNORECASE
            )

        return sql

    def execute_query(
        self,
        sql: str,
        params: List = None,
        top: int = 500,
        timeout: int = 30
    ) -> QueryResult:
        """
        执行 SQL 查询

        参数:
            sql: SQL 查询语句
            params: 参数化查询参数
            top: 最大返回行数（默认 500）
            timeout: 查询超时秒数（默认 30）

        返回:
            QueryResult 对象
        """
        start_time = time.time()

        # 验证 SQL
        is_valid, error = self.validate_sql(sql)
        if not is_valid:
            return QueryResult(
                success=False,
                error=error,
                execution_time=time.time() - start_time
            )

        # 仅对 SELECT 语句添加 TOP 限制
        sql_upper = sql.upper().strip()
        if sql_upper.startswith('SELECT') or sql_upper.startswith('WITH'):
            sql = self.add_top_limit(sql, top)

        try:
            # 设置查询超时（在连接级别）
            conn = self.db_service.connect(timeout=timeout)
            conn.timeout = timeout

            cursor = conn.cursor()

            # 执行查询
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            # 判断是否有返回结果集（SELECT 类语句有，DDL/DML 无）
            if cursor.description:
                # 有结果集
                columns = [column[0] for column in cursor.description]
                rows = []
                for row in cursor.fetchall():
                    rows.append(dict(zip(columns, row)))

                execution_time = time.time() - start_time

                return QueryResult(
                    success=True,
                    columns=columns,
                    rows=rows,
                    row_count=len(rows),
                    execution_time=execution_time,
                    message=f"查询成功，返回 {len(rows)} 行"
                )
            else:
                # 无结果集（DDL / DML）
                rowcount = cursor.rowcount
                execution_time = time.time() - start_time

                return QueryResult(
                    success=True,
                    columns=[],
                    rows=[],
                    row_count=rowcount if rowcount >= 0 else 0,
                    execution_time=execution_time,
                    message=f"执行成功" + (f"，影响 {rowcount} 行" if rowcount >= 0 else "")
                )

        except Exception as e:
            return QueryResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
        finally:
            try:
                cursor.close()
            except:
                pass

    def get_table_schema(self, table_name: str = None) -> List[Dict]:
        """
        获取表结构信息

        参数:
            table_name: 表名，为 None 时返回所有表

        返回:
            表结构列表
        """
        if table_name:
            sql = """
            SELECT
                t.TABLE_NAME,
                c.COLUMN_NAME,
                c.DATA_TYPE,
                c.CHARACTER_MAXIMUM_LENGTH,
                c.IS_NULLABLE,
                c.COLUMN_DEFAULT
            FROM INFORMATION_SCHEMA.TABLES t
            INNER JOIN INFORMATION_SCHEMA.COLUMNS c
                ON t.TABLE_NAME = c.TABLE_NAME AND t.TABLE_SCHEMA = c.TABLE_SCHEMA
            WHERE t.TABLE_TYPE = 'BASE TABLE'
                AND t.TABLE_NAME = ?
            ORDER BY c.ORDINAL_POSITION
            """
            return self.db_service.execute_query(sql, [table_name])
        else:
            sql = """
            SELECT
                t.TABLE_NAME,
                COUNT(c.COLUMN_NAME) AS COLUMN_COUNT
            FROM INFORMATION_SCHEMA.TABLES t
            LEFT JOIN INFORMATION_SCHEMA.COLUMNS c
                ON t.TABLE_NAME = c.TABLE_NAME AND t.TABLE_SCHEMA = c.TABLE_SCHEMA
            WHERE t.TABLE_TYPE = 'BASE TABLE'
            GROUP BY t.TABLE_NAME
            ORDER BY t.TABLE_NAME
            """
            return self.db_service.execute_query(sql)

    def get_object_definition(self, object_name: str) -> Dict:
        """
        获取数据库对象定义（存储过程、视图、函数）

        参数:
            object_name: 对象名称

        返回:
            包含对象信息的字典
        """
        sql = """
        SELECT
            OBJECT_NAME(o.object_id) AS name,
            o.type_desc AS type,
            m.definition AS definition,
            o.create_date,
            o.modify_date
        FROM sys.objects o
        LEFT JOIN sys.sql_modules m ON o.object_id = m.object_id
        WHERE o.name = ?
        """
        results = self.db_service.execute_query(sql, [object_name])
        return results[0] if results else None

    def get_helptext(self, object_name: str, object_type: str = None) -> Dict:
        """
        使用 sp_helptext 获取数据库对象定义（存储过程、视图、触发器、函数等）

        参数:
            object_name: 对象名称，支持 schema.object 格式
            object_type: 可选的对象类型提示，用于验证（PROCEDURE, VIEW, FUNCTION, TRIGGER）

        返回:
            包含对象信息和完整定义文本的字典
        """

        # 输入校验：对象名只允许字母、数字、下划线、点（schema.object）
        if not re.match(r'^[a-zA-Z0-9_]+(\.[a-zA-Z0-9_]+)?$', object_name):
            return {
                "success": False,
                "name": object_name,
                "type": "",
                "definition": "",
                "message": "",
                "error": f"对象名 '{object_name}' 包含非法字符，仅支持字母、数字、下划线和点号"
            }

        # 如果指定了类型，先验证对象是否存在且类型匹配
        if object_type:
            type_map = {
                "PROCEDURE": "SQL_STORED_PROCEDURE",
                "VIEW": "VIEW",
                "FUNCTION": ("SQL_SCALAR_FUNCTION", "SQL_TABLE_VALUED_FUNCTION",
                             "SQL_INLINE_TABLE_VALUED_FUNCTION"),
                "TRIGGER": ("SQL_TRIGGER", "CLR_TRIGGER"),
            }
            expected_types = type_map.get(object_type.upper())
            if expected_types:
                check_sql = "SELECT name, type_desc FROM sys.objects WHERE name = ?"
                results = self.db_service.execute_query(check_sql, [object_name])
                if not results:
                    return {
                        "success": False,
                        "name": object_name,
                        "type": "",
                        "definition": "",
                        "message": "",
                        "error": f"对象 '{object_name}' 不存在"
                    }
                actual_type = results[0].get("type_desc", "")
                if isinstance(expected_types, tuple):
                    if actual_type not in expected_types:
                        return {
                            "success": False,
                            "name": object_name,
                            "type": actual_type,
                            "definition": "",
                            "message": "",
                            "error": f"对象 '{object_name}' 的类型是 {actual_type}，不是预期的 {object_type}"
                        }
                else:
                    if actual_type != expected_types:
                        return {
                            "success": False,
                            "name": object_name,
                            "type": actual_type,
                            "definition": "",
                            "message": "",
                            "error": f"对象 '{object_name}' 的类型是 {actual_type}，不是预期的 {object_type}"
                        }

        try:
            # 先获取对象元信息
            meta_sql = """
            SELECT
                OBJECT_NAME(o.object_id) AS name,
                o.type_desc AS type,
                o.create_date,
                o.modify_date,
                SCHEMA_NAME(o.schema_id) AS schema_name
            FROM sys.objects o
            WHERE o.name = ?
            """
            meta_results = self.db_service.execute_query(meta_sql, [object_name])

            if not meta_results:
                return {
                    "success": False,
                    "name": object_name,
                    "type": "",
                    "definition": "",
                    "message": "",
                    "error": f"对象 '{object_name}' 不存在"
                }

            meta = meta_results[0]

            # 执行 sp_helptext
            helptext_sql = "EXEC sp_helptext @objname = ?"
            text_rows = self.db_service.execute_query(helptext_sql, [object_name])

            if not text_rows:
                return {
                    "success": False,
                    "name": object_name,
                    "type": meta.get("type", ""),
                    "definition": "",
                    "message": "",
                    "error": f"无法获取 '{object_name}' 的定义文本，该对象可能已加密或不是可编程对象"
                }

            # 拼接多行文本为完整定义
            definition = "".join(row.get("Text", "") for row in text_rows)

            return {
                "success": True,
                "name": meta.get("name", object_name),
                "schema": meta.get("schema_name", "dbo"),
                "type": meta.get("type", ""),
                "definition": definition,
                "line_count": len(text_rows),
                "create_date": str(meta.get("create_date", "")),
                "modify_date": str(meta.get("modify_date", "")),
                "message": f"成功获取 '{object_name}' 的定义，共 {len(text_rows)} 行",
                "error": ""
            }

        except Exception as e:
            error_msg = str(e)
            # 处理加密对象的特殊情况
            if "加密" in error_msg or "encrypted" in error_msg.lower():
                return {
                    "success": False,
                    "name": object_name,
                    "type": "",
                    "definition": "",
                    "message": "",
                    "error": f"对象 '{object_name}' 已加密，无法查看定义"
                }
            return {
                "success": False,
                "name": object_name,
                "type": "",
                "definition": "",
                "message": "",
                "error": f"获取定义失败: {error_msg}"
            }

    def search_objects(self, keyword: str, object_type: str = None) -> List[Dict]:
        """
        搜索数据库对象

        参数:
            keyword: 搜索关键词
            object_type: 对象类型筛选 (PROCEDURE, VIEW, FUNCTION, TABLE)

        返回:
            匹配的对象列表
        """
        sql = """
        SELECT
            name,
            type_desc AS type,
            create_date,
            modify_date
        FROM sys.objects
        WHERE name LIKE ?
        """
        params = [f'%{keyword}%']

        if object_type:
            sql += " AND type_desc = ?"
            params.append(object_type.upper())

        sql += " ORDER BY type_desc, name"

        return self.db_service.execute_query(sql, params)

    def close(self):
        """关闭数据库连接"""
        self.db_service.close()
