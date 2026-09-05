import pytest
from unittest.mock import patch

from src.services.db_service import DatabaseService

class TestDatabaseService:
    def test_connect_sets_login_timeout(self):
        """建连超时必须传给 pyodbc，避免网络异常时无限阻塞。"""
        with patch("src.services.db_service.pyodbc.connect") as connect:
            expected_connection = connect.return_value
            db_service = DatabaseService()

            connection = db_service.connect(timeout=7)

            assert connection is expected_connection
            connect.assert_called_once_with(db_service.connection_string, timeout=7)

    def test_connect(self):
        """测试数据库连接"""
        db_service = DatabaseService()
        conn = db_service.connect()
        assert conn is not None
        db_service.close()

    def test_execute_query(self):
        """测试执行查询"""
        db_service = DatabaseService()
        try:
            # 执行一个简单的查询
            result = db_service.execute_query("SELECT 1 AS test")
            assert len(result) == 1
            assert result[0]["test"] == 1
        finally:
            db_service.close()

    def test_execute_non_query(self):
        """测试执行非查询语句"""
        db_service = DatabaseService()
        try:
            # 创建一个临时表
            create_table = """
            CREATE TABLE #temp_test (
                id INT PRIMARY KEY,
                name VARCHAR(50)
            )
            """
            result = db_service.execute_non_query(create_table)
            # DDL 没有稳定的影响行数；不同 ODBC 驱动可能返回 0 或 -1（不适用）。
            assert result in (0, -1)
        finally:
            db_service.close()
