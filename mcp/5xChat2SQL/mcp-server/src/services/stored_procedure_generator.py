from typing import Dict, List, Optional, Any
import os
from datetime import date

from src.config.settings import settings
from src.services.ai_service import AIService
from src.services.dict_service import DictService
from src.utils.sql_header import inject_sql_header
from src.utils.sql_rules import (
    DEFAULT_DICT_MAPPING_RULE,
    DEFAULT_QUERY_ROUTING_RULE,
    DEFAULT_TABLE_HINT_RULE,
)
from src.utils.document_reader import read_document_text
from src.utils.sql_standard import (
    SQL_DOCUMENTATION_RULES,
    format_validation_error,
    validate_sql_standard,
)


class StoredProcedureGenerator:
    def __init__(self):
        self.ai_service = AIService()
        self.dict_service = DictService()

    def generate_stored_procedure(self, interface_document_id: Optional[str], data_dictionary_id: Optional[str],
                                 procedure_name: str, parameters: List[Dict[str, Any]],
                                 description: Optional[str] = None,
                                 sql_logic: Optional[str] = None) -> Dict:
        """根据接口文档和数据字典生成存储过程"""
        try:
            # 读取接口文档和数据字典
            interface_content = self._read_document(interface_document_id) if interface_document_id else ""
            dictionary_content = self._read_document(data_dictionary_id) if data_dictionary_id else ""
            if not interface_content and not sql_logic:
                raise ValueError("interface_document_id 与 sql_logic 至少提供一个")

            # 从表名参数中提取相关表，获取字典上下文
            # 尝试从 interface_content 和 parameters 中推断表名
            table_names = self._extract_table_names(interface_content, description)
            dict_context = self.dict_service.build_context(table_names, max_tables=5) if table_names else ""

            # 构建参数列表字符串
            params_str = "\n".join(
                [
                    f"@{param['name']} {param['type']}"
                    + (f" -- {param['description']}" if param.get("description") else "")
                    for param in parameters
                ]
            ) or "无"

            # 构建提示词
            prompt = f"""
            You are a SQL Server expert. Please generate a stored procedure based on the following information:

            ## Interface Document
            {interface_content}

            ## Data Dictionary
            {dictionary_content}

            {dict_context}

            ## Procedure Name
            {procedure_name}

            ## Parameters
            {params_str}

            ## Description
            {description or 'No description provided'}

            ## SQL Logic
            {sql_logic or 'Use the interface document and data dictionary above.'}

            Please generate only the SQL code for creating the stored procedure, without any additional explanation.
            The SQL should be valid for SQL Server and follow best practices.
            When referencing fields, use the Chinese descriptions from the table structure above to choose correct field names.
            {DEFAULT_TABLE_HINT_RULE}
            {DEFAULT_QUERY_ROUTING_RULE}
            {DEFAULT_DICT_MAPPING_RULE}
            Use proper status filtering (e.g., WHERE jlzt = 0 for valid records).
            {SQL_DOCUMENTATION_RULES}
            """

            # 使用 AI 生成 SQL
            sql = self.ai_service.generate_sql(prompt)

            # 在 AS 关键字后插入标准说明头注释（卫宁健康规范）
            sql = inject_sql_header(
                sql,
                name=procedure_name,
                obj_type="存储过程",
                description=description or "",
                parameters=params_str,
                author=settings.SQL_HEADER_AUTHOR or "dlj",
                function_desc=description or "",
                modify_record=f"{date.today():%Y-%m-%d} 创建并按 5xChat2SQL 规范生成",
            )

            standard_errors = validate_sql_standard(sql)
            if standard_errors:
                raise Exception(format_validation_error(standard_errors))

            # 验证 SQL
            if not sql or 'CREATE PROCEDURE' not in sql:
                raise Exception("Failed to generate valid SQL stored procedure")

            return {
                "procedure_name": procedure_name,
                "sql": sql,
                "status": "success"
            }
        except Exception as e:
            print(f"Error generating stored procedure: {e}")
            raise

    def _extract_table_names(self, content: str, description: Optional[str] = None) -> List[str]:
        """从文档内容和描述中提取可能的表名"""
        import re
        tables = set()

        # 从内容中提取大写表名模式（如 SF_BRJSK、INP_BRSYK 等）
        for match in re.finditer(r'\b([A-Z]{2,}_[A-Z][A-Z0-9_]{2,})\b', content):
            tables.add(match.group(1))

        # 从描述中提取
        if description:
            for match in re.finditer(r'\b([A-Z]{2,}_[A-Z][A-Z0-9_]{2,})\b', description):
                tables.add(match.group(1))

        return list(tables)[:10]

    def _read_document(self, document_id: str) -> str:
        """读取文档内容"""
        file_path = os.path.join(settings.UPLOAD_DIR, document_id)

        return read_document_text(file_path)
