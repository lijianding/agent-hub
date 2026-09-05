"""临时测试脚本 - 在 8002 端口启动服务验证 DDL 支持"""
import sys
import os
sys.path.insert(0, r'D:\agent-hub\mcp\5xChat2SQL\mcp-server')

from src.services.query_service import QueryService

# 直接测试 QueryService
svc = QueryService()

# 测试 1: EXEC 语句
print("=== 测试 1: EXEC 语句验证 ===")
valid, err = svc.validate_sql("EXEC dbo.RPT_SS_SSPC_LIST @Ksrq = '2026-07-01', @Jsrq = '2026-07-03'")
print(f"验证结果: valid={valid}, error='{err}'")

# 测试 2: CREATE 语句
print("\n=== 测试 2: CREATE 语句验证 ===")
valid, err = svc.validate_sql("CREATE PROCEDURE test AS SELECT 1")
print(f"验证结果: valid={valid}, error='{err}'")

# 测试 3: SELECT 语句（应该也通过）
print("\n=== 测试 3: SELECT 语句验证 ===")
valid, err = svc.validate_sql("SELECT * FROM users")
print(f"验证结果: valid={valid}, error='{err}'")

# 测试 4: 实际执行 EXEC
print("\n=== 测试 4: 实际执行存储过程 ===")
result = svc.execute_query(
    sql="EXEC dbo.RPT_SS_SSPC_LIST @Ksrq = '2026-07-01', @Jsrq = '2026-07-03'",
    timeout=60,
    top=5
)
print(f"执行结果: success={result.success}, row_count={result.row_count}")
if result.error:
    print(f"错误: {result.error}")
if result.rows:
    r = result.rows[0]
    print(f"首行: Blh={r.get('Blh')}, Hzxm={r.get('Hzxm')}, Ssxh={r.get('Ssxh')}, Ssztsm={r.get('Ssztsm')}")

svc.close()
print("\n=== 测试完成 ===")
