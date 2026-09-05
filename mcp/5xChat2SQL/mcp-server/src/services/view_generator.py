from typing import Dict, List, Optional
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


class ViewGenerator:
    def __init__(self):
        self.ai_service = AIService()
        self.dict_service = DictService()

    def generate_view(self, interface_document_id: str, data_dictionary_id: str,
                     table_names: List[str], view_name: str, description: Optional[str] = None) -> Dict:
        """根据接口文档和数据字典生成 SQL 视图"""
        try:
            # 读取接口文档和数据字典
            interface_content = self._read_document(interface_document_id)
            dictionary_content = self._read_document(data_dictionary_id)

            # 从 dict_* 表获取相关表结构上下文（最多5张表）
            dict_context = self.dict_service.build_context(table_names, max_tables=5)

            # 构建提示词
            prompt = f"""
            You are a SQL Server expert. Please generate a SQL view based on the following information:

            ## Interface Document
            {interface_content}

            ## Data Dictionary
            {dictionary_content}

            {dict_context}

            ## Tables to Use
            {', '.join(table_names)}

            ## View Name
            {view_name}

            ## Description
            {description or 'No description provided'}

            Please generate only the SQL code for creating the view, without any additional explanation.
            The SQL should be valid for SQL Server and follow best practices.
            When referencing fields, use the Chinese descriptions from the table structure above to choose correct field names.
            {DEFAULT_TABLE_HINT_RULE}
            {DEFAULT_QUERY_ROUTING_RULE}
            {DEFAULT_DICT_MAPPING_RULE}
            {SQL_DOCUMENTATION_RULES}
            """

            # 使用 AI 生成 SQL
            sql = self.ai_service.generate_sql(prompt)

            # 在 AS 关键字后插入标准说明头注释（卫宁健康规范）
            sql = inject_sql_header(
                sql,
                name=view_name,
                obj_type="视图",
                description=description or "",
                author=settings.SQL_HEADER_AUTHOR or "dlj",
                function_desc=description or "",
                parameters="无",
                modify_record=f"{date.today():%Y-%m-%d} 创建并按 5xChat2SQL 规范生成",
            )

            standard_errors = validate_sql_standard(sql)
            if standard_errors:
                raise Exception(format_validation_error(standard_errors))

            # 验证 SQL
            if not sql or 'CREATE VIEW' not in sql:
                raise Exception("Failed to generate valid SQL view")

            return {
                "view_name": view_name,
                "sql": sql,
                "status": "success"
            }
        except Exception as e:
            print(f"Error generating view: {e}")
            raise

    def _read_document(self, document_id: str) -> str:
        """读取文档内容"""
        file_path = os.path.join(settings.UPLOAD_DIR, document_id)

        return read_document_text(file_path)
