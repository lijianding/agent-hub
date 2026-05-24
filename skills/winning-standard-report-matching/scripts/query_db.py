import psycopg2
import json

conn = psycopg2.connect(
    host="172.16.7.196",
    port=5432,
    database="base_dcp_inex",
    user="postgres",
    password="K%mi2c%oe5l",
    options="-c search_path=inex"
)

cursor = conn.cursor()

# 查询指标列表
indicator_sql = """
SELECT DISTINCT
  g.ch_name AS indicator_name,
  a.definition_comment AS fact_table
FROM fact_summary a
JOIN indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
WHERE a.IS_DEL = 0
ORDER BY g.ch_name
"""

cursor.execute(indicator_sql)
indicators = cursor.fetchall()

print("=== 指标列表 ===")
for row in indicators[:100]:
    print(f"{row[0]}|{row[1]}")

print(f"\n共 {len(indicators)} 个指标")

# 查询维度列表
dim_sql = """
SELECT DISTINCT
  d.dim_field_name AS dim_field,
  e.dim_table_no AS dim_table
FROM dim_summary_field d
JOIN dim_summary e ON d.dim_summary_id = e.dim_summary_id
WHERE d.IS_DEL = 0
ORDER BY d.dim_field_name
"""

cursor.execute(dim_sql)
dims = cursor.fetchall()

print("\n=== 维度列表 ===")
for row in dims[:100]:
    print(f"{row[0]}|{row[1]}")

print(f"\n共 {len(dims)} 个维度")

# 查询指标与维度关系
relation_sql = """
SELECT DISTINCT
  g.ch_name AS indicator_name,
  a.definition_comment AS fact_table,  
  d.dim_field_name AS dim_field,
  e.dim_table_no AS dim_table
FROM fact_summary a
JOIN fact_summary_field b ON a.fact_summary_id = b.fact_summary_id
JOIN fact_dim_relation c ON b.fact_summary_id = c.fact_summary_id
JOIN dim_summary_field d ON c.dim_field_oid = d.dim_field_oid
JOIN dim_summary e ON d.dim_summary_id = e.dim_summary_id
JOIN indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
WHERE a.IS_DEL = 0
  AND b.IS_DEL = 0
  AND c.IS_DEL = 0
  AND d.IS_DEL = 0 
ORDER BY a.definition_comment, g.ch_name
LIMIT 500
"""

cursor.execute(relation_sql)
relations = cursor.fetchall()

print("\n=== 指标维度关系 ===")
for row in relations[:100]:
    print(f"{row[0]}|{row[1]}|{row[2]}|{row[3]}")

print(f"\n共 {len(relations)} 条关系")

cursor.close()
conn.close()
