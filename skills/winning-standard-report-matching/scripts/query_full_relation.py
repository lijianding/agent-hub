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

# 查询指标与维度关系（完整）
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
"""

cursor.execute(relation_sql)
relations = cursor.fetchall()

# 构建指标-维度关系字典
indicator_dim_map = {}
for row in relations:
    indicator = row[0]
    fact_table = row[1]
    dim_field = row[2]
    dim_table = row[3]
    
    if indicator not in indicator_dim_map:
        indicator_dim_map[indicator] = {
            'fact_table': fact_table,
            'dimensions': []
        }
    indicator_dim_map[indicator]['dimensions'].append({
        'dim_field': dim_field,
        'dim_table': dim_table
    })

# 输出为JSON
output_file = 'd:/tre/报表指标维度分析/scripts/indicator_dim_relation.json'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(indicator_dim_map, f, ensure_ascii=False, indent=2)

print(f"共 {len(relations)} 条关系")
print(f"共 {len(indicator_dim_map)} 个指标")
print(f"数据已保存到: {output_file}")

cursor.close()
conn.close()
