"""
通用 SQL 查询 API 端点
提供安全的 SQL 查询执行能力
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Any
from dataclasses import asdict

from src.services.query_service import QueryService, QueryResult
from src.utils.sql_standard import (
    contains_documented_object_ddl,
    format_validation_error,
    validate_sql_standard,
)


router = APIRouter()


# === 请求/响应模型 ===

class QueryRequest(BaseModel):
    """SQL 查询请求"""
    sql: str = Field(..., description="SQL 语句（支持 SELECT / DDL / DML / EXEC）")
    params: Optional[List[Any]] = Field(None, description="参数化查询参数")
    top: int = Field(500, description="最大返回行数", ge=1, le=10000)
    timeout: int = Field(30, description="查询超时秒数", ge=1, le=300)


class QueryResponse(BaseModel):
    """SQL 查询响应"""
    success: bool
    columns: List[str] = []
    rows: List[dict] = []
    row_count: int = 0
    execution_time: float = 0.0
    message: str = ""
    error: str = ""
    backups: List[dict] = []


class TableSchemaResponse(BaseModel):
    """表结构响应"""
    tables: List[dict]
    status: str = "success"


class ObjectDefinitionResponse(BaseModel):
    """对象定义响应"""
    name: str = ""
    type: str = ""
    definition: str = ""
    create_date: str = ""
    modify_date: str = ""
    status: str = "success"


class HelptextResponse(BaseModel):
    """sp_helptext 响应"""
    success: bool
    name: str = ""
    schema: str = ""
    type: str = ""
    definition: str = ""
    line_count: int = 0
    create_date: str = ""
    modify_date: str = ""
    message: str = ""
    error: str = ""


class SearchResponse(BaseModel):
    """搜索结果响应"""
    objects: List[dict]
    status: str = "success"


# === API 端点 ===

@router.post("/execute", response_model=QueryResponse)
def execute_query(request: QueryRequest):
    """
    执行 SQL 语句（支持 SELECT / DDL / DML / EXEC）

    支持 SELECT、DDL、DML、EXEC 语句，强制 TOP 限制和超时控制。
    密码仅存于服务端，客户端无需提供。
    """
    from src.services.db_service import DatabaseService
    from src.services.backup_service import backup_objects

    sql_upper = request.sql.strip().upper()

    # 服务端强制执行过程/视图文档化规范，避免旧 MCP 包装进程或直接 API 调用绕过。
    if contains_documented_object_ddl(request.sql):
        standard_errors = validate_sql_standard(request.sql)
        if standard_errors:
            return QueryResponse(
                success=False,
                error=format_validation_error(standard_errors),
                message="存储过程/视图 DDL 未执行",
            )

    service = QueryService()

    # 非 SELECT 语句直接走 db_service，绕过可能的中间层限制
    if not sql_upper.startswith('SELECT') and not sql_upper.startswith('WITH'):
        db = DatabaseService()
        conn = None
        cursor = None
        backups = []
        try:
            conn = db.connect(timeout=request.timeout)
            conn.timeout = request.timeout
            cursor = conn.cursor()
            # 备份对象（存储过程/视图/触发器/函数的 ALTER/DROP）先于原 DDL 执行并独立提交，
            # 原 DDL 失败回滚也不影响已落库的备份。
            backups = backup_objects(cursor, request.sql)
            conn.commit()
            cursor.execute(request.sql)
            # 遍历所有结果集，取最后一个有效结果集（SP/多语句产生多个 DONE_IN_PROC 结果集时用 nextset 跳过）
            columns = []
            rows = []
            while True:
                if cursor.description:
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                if not cursor.nextset():
                    break
            # DDL/DML 需要显式提交，否则 pyodbc 默认 autocommit=False 不会持久化。
            # 必须在结果集全部消费后再 commit：活动结果集上直接 commit 会触发 ODBC HY010 函数序列错误。
            conn.commit()
            if columns:
                return QueryResponse(
                    success=True, columns=columns, rows=rows,
                    row_count=len(rows), message=f"查询成功，返回 {len(rows)} 行",
                    backups=backups
                )
            else:
                return QueryResponse(
                    success=True, row_count=cursor.rowcount,
                    message=f"执行成功，影响 {cursor.rowcount} 行",
                    backups=backups
                )
        except Exception as e:
            try:
                if conn is not None:
                    conn.rollback()
            except Exception:
                pass
            return QueryResponse(success=False, error=str(e), backups=backups)
        finally:
            try:
                if cursor is not None:
                    cursor.close()
            except Exception:
                pass
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass

    try:
        result = service.execute_query(
            sql=request.sql,
            params=request.params,
            top=request.top,
            timeout=request.timeout
        )

        return QueryResponse(
            success=result.success,
            columns=result.columns or [],
            rows=result.rows or [],
            row_count=result.row_count,
            execution_time=result.execution_time,
            message=result.message,
            error=result.error
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        service.close()


@router.get("/schema", response_model=TableSchemaResponse)
def get_table_schema(table_name: Optional[str] = None):
    """
    获取表结构信息

    参数:
        table_name: 表名，不传则返回所有表
    """
    service = QueryService()

    try:
        tables = service.get_table_schema(table_name)

        return TableSchemaResponse(
            tables=tables,
            status="success"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        service.close()


@router.get("/object-definition", response_model=ObjectDefinitionResponse)
def get_object_definition(object_name: str):
    """
    获取数据库对象定义（存储过程、视图、函数）

    参数:
        object_name: 对象名称
    """
    service = QueryService()

    try:
        result = service.get_object_definition(object_name)

        if not result:
            raise HTTPException(status_code=404, detail=f"对象 '{object_name}' 不存在")

        return ObjectDefinitionResponse(
            name=result.get('name', ''),
            type=result.get('type', ''),
            definition=result.get('definition', ''),
            create_date=str(result.get('create_date', '')),
            modify_date=str(result.get('modify_date', '')),
            status="success"
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        service.close()


@router.get("/helptext", response_model=HelptextResponse)
def get_helptext(
    object_name: str,
    object_type: Optional[str] = None
):
    """
    使用 sp_helptext 获取数据库对象定义

    支持查看存储过程、视图、触发器、函数等可编程对象的完整定义文本。

    参数:
        object_name: 对象名称，支持 schema.object 格式
        object_type: 可选的对象类型筛选 (PROCEDURE, VIEW, FUNCTION, TRIGGER)
    """
    service = QueryService()

    try:
        result = service.get_helptext(object_name, object_type)

        if not result.get("success"):
            return HelptextResponse(
                success=False,
                name=result.get("name", ""),
                type=result.get("type", ""),
                definition="",
                message="",
                error=result.get("error", "未知错误")
            )

        return HelptextResponse(
            success=True,
            name=result.get("name", ""),
            schema=result.get("schema", "dbo"),
            type=result.get("type", ""),
            definition=result.get("definition", ""),
            line_count=result.get("line_count", 0),
            create_date=result.get("create_date", ""),
            modify_date=result.get("modify_date", ""),
            message=result.get("message", ""),
            error=""
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        service.close()


@router.get("/search", response_model=SearchResponse)
def search_objects(
    keyword: str,
    object_type: Optional[str] = None
):
    """
    搜索数据库对象

    参数:
        keyword: 搜索关键词
        object_type: 对象类型筛选 (PROCEDURE, VIEW, FUNCTION, TABLE)
    """
    service = QueryService()

    try:
        objects = service.search_objects(keyword, object_type)

        return SearchResponse(
            objects=objects,
            status="success"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        service.close()
