#!/usr/bin/env python3
"""
MCP Wrapper for 5xChat2SQL FastAPI Service
将 FastAPI API 转换为 MCP (Model Context Protocol) 工具
"""

import asyncio
import json
import httpx
import sys
from pathlib import Path
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, ToolAnnotations, TextContent

MCP_SERVER_DIR = Path(__file__).resolve().parent.parent / "mcp-server"
if str(MCP_SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_SERVER_DIR))

from src.utils.sql_standard import (  # noqa: E402
    contains_documented_object_ddl,
    format_validation_error,
    validate_sql_standard,
)
from src.utils.sql_rules import (  # noqa: E402
    DEFAULT_DICT_MAPPING_RULE,
    DEFAULT_QUERY_ROUTING_RULE,
)

# FastAPI 服务地址
API_BASE_URL = "http://localhost:8001"

# 创建 MCP 服务器实例
server = Server("5xChat2SQL")

# 标注工具副作用，便于 MCP 客户端在 approval_policy=never 时安全放行只读调用。
# 可执行任意 DDL/DML 的 execute_sql 不标为只读，继续保留客户端审批保护。
READ_ONLY_ANNOTATIONS = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=False,
)

# 定义 MCP 工具列表
TOOLS = [
    Tool(
        name="generate_sql_view",
        description=f"生成标准化 SQL Server 视图。自动注入说明头；逐字段注释直接列出含义、类型、可选值域、代码/非代码和必填/非必填；优先直接表查询和 JOIN，尽量避免无必要嵌套查询；强制大写、4 空格缩进和精简代码。默认遵循：{DEFAULT_QUERY_ROUTING_RULE}；{DEFAULT_DICT_MAPPING_RULE}",
        inputSchema={
            "type": "object",
            "properties": {
                "interface_document_id": {
                    "type": "string",
                    "description": "接口文档ID或文件名"
                },
                "data_dictionary_id": {
                    "type": "string",
                    "description": "数据字典ID或文件名"
                },
                "table_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "表名列表"
                },
                "view_name": {
                    "type": "string",
                    "description": "视图名称"
                },
                "description": {
                    "type": "string",
                    "description": "视图描述"
                }
            },
            "required": ["interface_document_id", "data_dictionary_id", "table_names", "view_name"]
        }
    ),
    Tool(
        name="execute_sql_view",
        description="执行 SQL Server 视图并获取数据",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "view_name": {
                    "type": "string",
                    "description": "视图名称"
                },
                "limit": {
                    "type": "integer",
                    "description": "返回记录数量限制",
                    "default": 100
                }
            },
            "required": ["view_name"]
        }
    ),
    Tool(
        name="list_views",
        description="列出所有已生成的 SQL Server 视图",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="generate_stored_procedure",
        description=f"生成标准化 SQL Server 存储过程。自动注入说明头；逐字段注释直接列出含义、类型、可选值域、代码/非代码和必填/非必填；优先直接表查询和 JOIN，尽量避免无必要嵌套查询，默认禁止过程嵌套。默认遵循：{DEFAULT_QUERY_ROUTING_RULE}；{DEFAULT_DICT_MAPPING_RULE}",
        inputSchema={
            "type": "object",
            "properties": {
                "procedure_name": {
                    "type": "string",
                    "description": "存储过程名称"
                },
                "parameters": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "type": {"type": "string"},
                            "direction": {"type": "string"},
                            "description": {"type": "string"}
                        }
                    },
                    "description": "参数列表"
                },
                "sql_logic": {
                    "type": "string",
                    "description": "SQL逻辑描述"
                },
                "interface_document_id": {
                    "type": "string",
                    "description": "接口文档ID或文件名；与 sql_logic 至少提供一个"
                },
                "data_dictionary_id": {
                    "type": "string",
                    "description": "数据字典ID或文件名"
                },
                "description": {
                    "type": "string",
                    "description": "存储过程描述和功能说明"
                }
            },
            "required": ["procedure_name"],
            "anyOf": [
                {"required": ["sql_logic"]},
                {"required": ["interface_document_id"]}
            ]
        }
    ),
    Tool(
        name="list_stored_procedures",
        description="列出所有已生成的存储过程",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="validate_data",
        description="验证生成的视图或存储过程的数据准确性",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "view_name": {
                    "type": "string",
                    "description": "视图名称"
                },
                "expected_count": {
                    "type": "integer",
                    "description": "预期数据行数"
                },
                "validation_type": {
                    "type": "string",
                    "description": "验证类型",
                    "enum": ["count", "schema", "data"]
                }
            },
            "required": ["view_name"]
        }
    ),
    Tool(
        name="upload_document",
        description="上传接口文档",
        inputSchema={
            "type": "object",
            "properties": {
                "document_type": {
                    "type": "string",
                    "description": "文档类型",
                    "enum": ["interface", "dictionary"]
                },
                "file_path": {
                    "type": "string",
                    "description": "文件路径"
                }
            },
            "required": ["document_type", "file_path"]
        }
    ),
    Tool(
        name="check_server_status",
        description="检查 FastAPI 服务状态",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="get_object_helptext",
        description="使用 sp_helptext 获取数据库对象的完整定义文本。支持查看存储过程、视图、触发器、函数的源代码定义。返回对象类型、创建/修改时间和完整的 SQL 定义文本。",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "object_name": {
                    "type": "string",
                    "description": "对象名称，支持 schema.object 格式（如 dbo.usp_yy_createdjh）"
                },
                "object_type": {
                    "type": "string",
                    "description": "对象类型（可选），用于验证。可选值：PROCEDURE、VIEW、FUNCTION、TRIGGER",
                    "enum": ["PROCEDURE", "VIEW", "FUNCTION", "TRIGGER"]
                }
            },
            "required": ["object_name"]
        }
    ),
    Tool(
        name="search_objects",
        description="搜索数据库对象（存储过程、视图、函数、表等）。按名称关键词模糊搜索，可按类型筛选。",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "搜索关键词，支持模糊匹配"
                },
                "object_type": {
                    "type": "string",
                    "description": "对象类型筛选（可选）。如 SQL_STORED_PROCEDURE、VIEW、SQL_SCALAR_FUNCTION、SQL_TABLE_VALUED_FUNCTION、USER_TABLE 等"
                }
            },
            "required": ["keyword"]
        }
    ),
    Tool(
        name="search_data_dictionary",
        description="搜索数据字典。根据关键词（中文业务含义或英文表名/字段名）搜索已录入的表结构、字段说明和关联关系。生成 SQL 前先调用此工具了解相关表结构。",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "搜索关键词，如：门诊结算、药品、科室代码、BRZT 等"
                },
                "top_n": {
                    "type": "integer",
                    "description": "返回结果数量上限（默认10）",
                    "default": 10
                }
            },
            "required": ["keyword"]
        }
    ),
    Tool(
        name="get_table_definition",
        description="获取指定表的完整定义，包括所有字段的中文名、数据类型、说明、枚举值和关联关系。生成 SQL 前获取目标表的详细结构。",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "表名，如 SF_BRJSK、INP_BRSYK"
                },
                "db_name": {
                    "type": "string",
                    "description": "数据库名筛选（可选），如 THIS4、CIS"
                }
            },
            "required": ["table_name"]
        }
    ),
    Tool(
        name="execute_sql",
        description="执行任意 SQL 语句（支持 SELECT / DDL / DML / EXEC）。生成或执行查询前，默认按 VW_* 年表统一视图路由并核对视图字段；只有明细/原始数据/流水导出、短周期或明确指定物理表时才直查物理表。字典对照默认调用 fun_GetStrDictCode/fun_GetStrDictName，禁止业务 SQL 直接 JOIN API_DICT_JCZDDYK/API_DICT_JCZD，接口规定或经核验的原值归一化 CASE WHEN 除外。创建或修改存储过程、视图时强制校验标准说明头和无标签紧凑字段注释；不符合规范将拒绝执行。对象变更前自动备份。",
        inputSchema={
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "要执行的 SQL 语句"
                },
                "timeout": {
                    "type": "integer",
                    "description": "超时秒数（可选，默认 30，最大 300）"
                }
            },
            "required": ["sql"]
        }
    ),
    Tool(
        name="get_object_definition",
        description="获取数据库对象（存储过程、视图、函数、触发器）的完整定义脚本。使用 sys.sql_modules 读取原始定义文本，适合查看/导出对象的创建或修改脚本。",
        annotations=READ_ONLY_ANNOTATIONS,
        inputSchema={
            "type": "object",
            "properties": {
                "object_name": {
                    "type": "string",
                    "description": "对象名称，如 usp_his_tcm_GetOrdersInfo、VW_CQYZK"
                }
            },
            "required": ["object_name"]
        }
    ),
    Tool(
        name="alter_stored_procedure",
        description="修改存储过程。ALTER 脚本默认按 VW_* 年表统一视图路由，字典对照调用 fun_GetStrDictCode/fun_GetStrDictName，接口规定或经核验的原值归一化 CASE WHEN 除外；必须包含 AS 后标准说明头和无标签紧凑字段注释。不符合规范将拒绝执行。执行前自动备份原过程。",
        inputSchema={
            "type": "object",
            "properties": {
                "procedure_name": {
                    "type": "string",
                    "description": "存储过程名称，如 usp_his_tcm_GetOrdersInfo"
                },
                "alter_sql": {
                    "type": "string",
                    "description": "完整的 ALTER PROCEDURE 脚本（必须以 ALTER PROC/PROCEDURE 开头）"
                },
                "timeout": {
                    "type": "integer",
                    "description": "超时秒数（可选，默认 60）"
                }
            },
            "required": ["procedure_name", "alter_sql"]
        }
    )
]


@server.list_tools()
async def list_tools():
    """返回可用工具列表"""
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    """调用工具并返回结果"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if name == "generate_sql_view":
                response = await client.post(
                    f"{API_BASE_URL}/api/views/generate",
                    json=arguments
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "execute_sql_view":
                response = await client.post(
                    f"{API_BASE_URL}/api/views/execute",
                    json=arguments
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "list_views":
                response = await client.get(
                    f"{API_BASE_URL}/api/views/list"
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "generate_stored_procedure":
                response = await client.post(
                    f"{API_BASE_URL}/api/stored-procedures/generate",
                    json=arguments
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "list_stored_procedures":
                response = await client.get(
                    f"{API_BASE_URL}/api/stored-procedures/list"
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "validate_data":
                response = await client.post(
                    f"{API_BASE_URL}/api/validation/validate",
                    json=arguments
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "upload_document":
                endpoint = "/api/upload/document" if arguments["document_type"] == "interface" else "/api/upload/dictionary"
                with open(arguments["file_path"], "rb") as f:
                    response = await client.post(
                        f"{API_BASE_URL}{endpoint}",
                        files={"file": f}
                    )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "check_server_status":
                response = await client.get(f"{API_BASE_URL}/")
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "get_object_helptext":
                params = {"object_name": arguments["object_name"]}
                if "object_type" in arguments and arguments["object_type"]:
                    params["object_type"] = arguments["object_type"]
                response = await client.get(
                    f"{API_BASE_URL}/api/query/helptext",
                    params=params
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "search_objects":
                params = {"keyword": arguments["keyword"]}
                if "object_type" in arguments and arguments["object_type"]:
                    params["object_type"] = arguments["object_type"]
                response = await client.get(
                    f"{API_BASE_URL}/api/query/search",
                    params=params
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "search_data_dictionary":
                params = {"keyword": arguments["keyword"]}
                if "top_n" in arguments:
                    params["top_n"] = arguments["top_n"]
                response = await client.get(
                    f"{API_BASE_URL}/api/dict/search",
                    params=params
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "get_table_definition":
                params = {"table_name": arguments["table_name"]} if isinstance(arguments.get("table_name"), str) else {}
                table_name = arguments.get("table_name", "")
                if "db_name" in arguments and arguments["db_name"]:
                    params["db_name"] = arguments["db_name"]
                response = await client.get(
                    f"{API_BASE_URL}/api/dict/table/{table_name}",
                    params=params
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "execute_sql":
                sql_text = arguments["sql"]
                if contains_documented_object_ddl(sql_text):
                    standard_errors = validate_sql_standard(sql_text)
                    if standard_errors:
                        return [TextContent(
                            type="text",
                            text=json.dumps(
                                {
                                    "success": False,
                                    "status": "sql_standard_validation_failed",
                                    "error": format_validation_error(standard_errors),
                                    "validation_errors": standard_errors,
                                },
                                indent=2,
                                ensure_ascii=False,
                            ),
                        )]
                query_timeout = arguments.get("timeout", 30)
                payload = {
                    "sql": sql_text,
                    "top": arguments.get("top", 500),
                    "timeout": query_timeout
                }
                response = await client.post(
                    f"{API_BASE_URL}/api/query/execute",
                    json=payload,
                    timeout=httpx.Timeout(float(query_timeout) + 5.0, connect=5.0)
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "get_object_definition":
                params = {"object_name": arguments["object_name"]}
                response = await client.get(
                    f"{API_BASE_URL}/api/query/object-definition",
                    params=params
                )
                result = response.json()
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            elif name == "alter_stored_procedure":
                sql_text = arguments["alter_sql"]
                standard_errors = validate_sql_standard(sql_text)
                if standard_errors:
                    return [TextContent(
                        type="text",
                        text=json.dumps(
                            {
                                "success": False,
                                "status": "sql_standard_validation_failed",
                                "procedure_name": arguments["procedure_name"],
                                "error": format_validation_error(standard_errors),
                                "validation_errors": standard_errors,
                            },
                            indent=2,
                            ensure_ascii=False,
                        ),
                    )]
                query_timeout = arguments.get("timeout", 60)
                payload = {
                    "sql": sql_text,
                    "top": 500,
                    "timeout": query_timeout
                }
                response = await client.post(
                    f"{API_BASE_URL}/api/query/execute",
                    json=payload,
                    timeout=httpx.Timeout(float(query_timeout) + 5.0, connect=5.0)
                )
                result = response.json()
                result["procedure_name"] = arguments["procedure_name"]
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )]

            else:
                return [TextContent(
                    type="text",
                    text=f"未知的工具: {name}"
                )]

        except httpx.ReadTimeout:
            query_timeout = arguments.get("timeout", 30)
            return [TextContent(
                type="text",
                text=(
                    f"❌ FastAPI 请求超时：数据库操作在 {query_timeout} 秒内未返回。"
                    "请检查数据库网络状态，必要时重启 FastAPI 服务以清理失效连接。"
                )
            )]
        except httpx.ConnectError:
            return [TextContent(
                type="text",
                text=f"❌ 无法连接到 FastAPI 服务，请确保服务已启动:\n启动命令: cd D:\\agent-hub\\mcp\\5xChat2SQL\\mcp-server && python main.py"
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"❌ 错误: {str(e)}"
            )]


async def main():
    """运行 MCP 服务器"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
