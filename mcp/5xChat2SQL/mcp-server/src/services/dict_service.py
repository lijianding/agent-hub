"""
数据字典查询服务
从 THIS4.dict_* 元数据表中查询表结构、字段说明、关联关系等，
为 AI SQL 生成提供上下文注入。
"""

from typing import Dict, List, Optional, Any
import json

from src.services.db_service import DatabaseService


class DictService:
    def __init__(self):
        self.db = DatabaseService()

    def get_table_info(self, table_name: str, db_name: Optional[str] = None) -> Optional[Dict]:
        """获取表的完整定义（表信息 + 全部字段描述）"""
        conn = self.db.connect()
        try:
            cursor = conn.cursor()

            # 查表信息
            if db_name:
                cursor.execute("""
                    SELECT table_name, chinese_name, db_name, module, description, key_fields
                    FROM dbo.dict_tables
                    WHERE LOWER(table_name) = LOWER(?) AND LOWER(db_name) = LOWER(?)
                """, [table_name, db_name])
            else:
                cursor.execute("""
                    SELECT table_name, chinese_name, db_name, module, description, key_fields
                    FROM dbo.dict_tables
                    WHERE LOWER(table_name) = LOWER(?)
                """, [table_name])

            row = cursor.fetchone()
            if not row:
                return None

            table_info = {
                'table_name': row[0],
                'chinese_name': row[1],
                'db_name': row[2],
                'module': row[3],
                'description': row[4],
                'key_fields': row[5],
            }

            # 查字段
            cursor.execute("""
                SELECT column_name, chinese_name, data_type, nullable, is_primary_key,
                       is_foreign_key, description, enum_values, related_table, related_column
                FROM dbo.dict_columns
                WHERE LOWER(table_name) = LOWER(?)
                ORDER BY id
            """, [table_name])

            columns = []
            for col in cursor.fetchall():
                columns.append({
                    'column_name': col[0],
                    'chinese_name': col[1],
                    'data_type': col[2],
                    'nullable': col[3],
                    'is_primary_key': col[4],
                    'is_foreign_key': col[5],
                    'description': col[6],
                    'enum_values': col[7],
                    'related_table': col[8],
                    'related_column': col[9],
                })

            table_info['columns'] = columns
            return table_info

        finally:
            self.db.close()

    def get_related_tables(self, table_name: str, db_name: Optional[str] = None) -> List[Dict]:
        """获取指定表的关联表及关系说明"""
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT from_table, from_column, to_table, to_column, relation_type, description
                FROM dbo.dict_relationships
                WHERE LOWER(from_table) = LOWER(?) OR LOWER(to_table) = LOWER(?)
            """, [table_name, table_name])

            results = []
            for row in cursor.fetchall():
                results.append({
                    'from_table': row[0],
                    'from_column': row[1],
                    'to_table': row[2],
                    'to_column': row[3],
                    'relation_type': row[4],
                    'description': row[5],
                })
            return results
        finally:
            self.db.close()

    def search_dict(self, keyword: str, top_n: int = 10) -> Dict[str, List]:
        """按关键词搜索数据字典，返回匹配的表和字段"""
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            pattern = f'%{keyword}%'

            # 搜索表
            cursor.execute(f"""
                SELECT TOP({top_n}) table_name, chinese_name, db_name, module, description
                FROM dbo.dict_tables
                WHERE LOWER(table_name) LIKE LOWER(?) OR chinese_name LIKE ? OR description LIKE ?
            """, [pattern, keyword, keyword])

            tables = []
            for row in cursor.fetchall():
                tables.append({
                    'table_name': row[0],
                    'chinese_name': row[1],
                    'db_name': row[2],
                    'module': row[3],
                    'description': row[4],
                })

            # 搜索字段
            cursor.execute(f"""
                SELECT TOP({top_n}) table_name, column_name, chinese_name, data_type, description, db_name
                FROM dbo.dict_columns
                WHERE LOWER(column_name) LIKE LOWER(?) OR chinese_name LIKE ? OR description LIKE ?
            """, [pattern, keyword, keyword])

            columns = []
            for row in cursor.fetchall():
                columns.append({
                    'table_name': row[0],
                    'column_name': row[1],
                    'chinese_name': row[2],
                    'data_type': row[3],
                    'description': row[4],
                    'db_name': row[5],
                })

            return {'tables': tables, 'columns': columns}
        finally:
            self.db.close()

    def get_field_rules(self, category: Optional[str] = None) -> List[Dict]:
        """获取通用字段命名规则"""
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            if category:
                cursor.execute("""
                    SELECT field_pattern, chinese_name, data_type, description, category
                    FROM dbo.dict_field_rules WHERE category = ?
                """, [category])
            else:
                cursor.execute("""
                    SELECT field_pattern, chinese_name, data_type, description, category
                    FROM dbo.dict_field_rules
                """)

            results = []
            for row in cursor.fetchall():
                results.append({
                    'field_pattern': row[0],
                    'chinese_name': row[1],
                    'data_type': row[2],
                    'description': row[3],
                    'category': row[4],
                })
            return results
        finally:
            self.db.close()

    def get_query_templates(self, module: Optional[str] = None) -> List[Dict]:
        """获取查询模板"""
        conn = self.db.connect()
        try:
            cursor = conn.cursor()
            if module:
                cursor.execute("""
                    SELECT template_name, scenario, sql_template, description, module
                    FROM dbo.dict_query_templates WHERE module = ?
                """, [module])
            else:
                cursor.execute("""
                    SELECT template_name, scenario, sql_template, description, module
                    FROM dbo.dict_query_templates
                """)

            results = []
            for row in cursor.fetchall():
                results.append({
                    'template_name': row[0],
                    'scenario': row[1],
                    'sql_template': row[2],
                    'description': row[3],
                    'module': row[4],
                })
            return results
        finally:
            self.db.close()

    def build_context(self, table_names: List[str], max_tables: int = 5,
                      include_related: bool = True) -> str:
        """
        根据表名列表，组装结构化上下文文本，供 AI prompt 注入。
        max_tables: 最大注入表数量（默认5）
        """
        parts = []

        for tname in table_names[:max_tables]:
            info = self.get_table_info(tname)
            if not info:
                continue

            # 表头
            header = f"### {info['table_name']}"
            if info.get('chinese_name'):
                header += f"（{info['chinese_name']}）"
            parts.append(header)

            if info.get('description'):
                parts.append(f"**用途**：{info['description']}")
            if info.get('module'):
                parts.append(f"**模块**：{info['module']}")

            # 字段列表
            if info.get('columns'):
                parts.append("\n**字段**：")
                for col in info['columns']:
                    pk_mark = " 🔑" if col.get('is_primary_key') else ""
                    fk_mark = " 🔗" if col.get('is_foreign_key') else ""
                    cn = f" {col['chinese_name']}" if col.get('chinese_name') else ""
                    dtype = f" {col['data_type']}" if col.get('data_type') else ""
                    desc = ""
                    if col.get('enum_values'):
                        desc = f" [{col['enum_values']}]"
                    elif col.get('description') and len(col['description']) < 80:
                        desc = f" — {col['description']}"

                    related = ""
                    if col.get('related_table'):
                        related = f" → {col['related_table']}.{col['related_column']}"

                    parts.append(f"- {col['column_name']}{cn}{dtype}{pk_mark}{fk_mark}{desc}{related}")

            # 关联表
            if include_related:
                rels = self.get_related_tables(tname)
                if rels:
                    parts.append("\n**关联**：")
                    for rel in rels[:8]:
                        from_part = f"{rel['from_table']}.{rel['from_column']}" if rel.get('from_column') else rel['from_table']
                        to_part = f"{rel['to_table']}.{rel['to_column']}" if rel.get('to_column') else rel['to_table']
                        parts.append(f"- {from_part} → {to_part}")

            parts.append("")  # 空行分隔

        if not parts:
            return ""

        return "## 相关表结构\n\n" + "\n".join(parts)

    def search_and_build_context(self, keyword: str, max_tables: int = 5) -> str:
        """根据关键词搜索并构建上下文（用于 AI prompt 自动注入）"""
        search_result = self.search_dict(keyword, top_n=max_tables)

        # 收集匹配到的表名（去重）
        table_names = []
        seen = set()
        for t in search_result.get('tables', []):
            if t['table_name'] not in seen:
                table_names.append(t['table_name'])
                seen.add(t['table_name'])

        # 从字段搜索结果中提取表名
        for c in search_result.get('columns', []):
            if c['table_name'] not in seen and len(table_names) < max_tables:
                table_names.append(c['table_name'])
                seen.add(c['table_name'])

        return self.build_context(table_names, max_tables=max_tables)
