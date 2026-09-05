import pyodbc
from typing import List, Dict, Optional

from src.config.settings import settings

# unixODBC 的连接池在 VPN/异地网络闪断后可能保留失效连接，后续连接会卡在
# SQLDriverConnectW/close_pooled_connection。服务端连接生命周期较短，禁用池化更稳妥。
pyodbc.pooling = False

class DatabaseService:
    def __init__(self):
        self.connection_string = (
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={settings.DB_SERVER},{settings.DB_PORT};"
            f"DATABASE={settings.DB_NAME};"
            f"UID={settings.DB_USER};"
            f"PWD={settings.DB_PASSWORD};"
            f"Encrypt={settings.DB_ENCRYPT};"
            f"TrustServerCertificate={settings.DB_TRUST_SERVER_CERTIFICATE}"
        )
        self.connection = None

    def connect(self, timeout: int = 10):
        """建立数据库连接"""
        if not self.connection:
            # timeout 作用于登录/建连阶段；连接成功后的 SQL 执行超时由 conn.timeout 控制。
            self.connection = pyodbc.connect(
                self.connection_string,
                timeout=max(1, int(timeout)),
            )
        return self.connection

    def execute_query(self, query: str, params: List = None) -> List[Dict]:
        """执行查询并返回结果"""
        conn = self.connect()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            # 遍历所有结果集，取最后一个有效结果集。
            # 存储过程/多语句会产生多个 DONE_IN_PROC 结果集，直接 fetchall 会报 HY010，
            # 需用 nextset() 跳过无列结果集，最终保留最后一次有效结果集。
            results = []
            while True:
                if cursor.description:
                    columns = [column[0] for column in cursor.description]
                    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
                if not cursor.nextset():
                    break
            return results
        finally:
            cursor.close()

    def execute_non_query(self, query: str, params: List = None) -> int:
        """执行非查询语句并返回影响的行数"""
        conn = self.connect()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def create_view(self, view_name: str, sql: str) -> bool:
        """创建视图"""
        try:
            # 若同名视图已存在，先自动备份再重建
            self._backup_before_overwrite(view_name)
            # 先检查视图是否存在
            check_query = f"""
            IF EXISTS (SELECT * FROM sys.views WHERE name = '{view_name}' AND schema_id = SCHEMA_ID('dbo'))
            BEGIN
                DROP VIEW dbo.{view_name}
            END
            """
            self.execute_non_query(check_query)

            # 创建新视图
            create_query = f"CREATE VIEW dbo.{view_name} AS {sql}"
            self.execute_non_query(create_query)

            return True
        except Exception as e:
            print(f"Error creating view: {e}")
            return False

    def create_stored_procedure(self, procedure_name: str, sql: str) -> bool:
        """创建存储过程"""
        try:
            # 若同名存储过程已存在，先自动备份再重建
            self._backup_before_overwrite(procedure_name)
            # 先检查存储过程是否存在
            check_query = f"""
            IF EXISTS (SELECT * FROM sys.procedures WHERE name = '{procedure_name}' AND schema_id = SCHEMA_ID('dbo'))
            BEGIN
                DROP PROCEDURE dbo.{procedure_name}
            END
            """
            self.execute_non_query(check_query)

            # 创建新存储过程
            self.execute_non_query(sql)

            return True
        except Exception as e:
            print(f"Error creating stored procedure: {e}")
            return False

    def _backup_before_overwrite(self, object_name: str) -> None:
        """DROP+CREATE 覆写对象前，自动备份同名原对象（幂等，失败不阻断）。"""
        try:
            from src.services.backup_service import backup_objects
            conn = self.connect()
            cursor = conn.cursor()
            try:
                backup_objects(cursor, f"DROP PROCEDURE {object_name}")
                conn.commit()
            finally:
                cursor.close()
        except Exception as e:
            print(f"Backup before overwrite {object_name} failed: {e}")

    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            self.connection = None
