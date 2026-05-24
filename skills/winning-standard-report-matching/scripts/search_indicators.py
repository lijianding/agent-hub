import psycopg2

conn = psycopg2.connect(
    host="172.16.7.196",
    port=5432,
    database="base_dcp_inex",
    user="postgres",
    password="K%mi2c%oe5l",
    options="-c search_path=inex"
)

cursor = conn.cursor()

# 要查找的指标关键词
keywords = ['挂号', '转入', '转出', '人次']

print("=" * 60)
print("第一步：模糊搜索包含关键词的指标")
print("=" * 60)

for kw in keywords:
    sql = f"""
    SELECT DISTINCT
      g.ch_name AS indicator_name,
      a.definition_comment AS fact_table
    FROM fact_summary a
    JOIN indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
    JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
    WHERE a.IS_DEL = 0
      AND g.ch_name LIKE '%{kw}%'
    ORDER BY g.ch_name
    """
    cursor.execute(sql)
    results = cursor.fetchall()
    print(f"\n关键词 '{kw}' 查询结果 ({len(results)} 条):")
    print("-" * 50)
    for row in results:
        print(f"  指标: {row[0]}")
        print(f"  事实表: {row[1]}")
        print()

print("=" * 60)
print("第二步：精确搜索特定指标名称")
print("=" * 60)

specific_indicators = ['有效挂号人次', '转入人次', '转出人次', '挂号人次']

for ind in specific_indicators:
    sql = f"""
    SELECT DISTINCT
      g.ch_name AS indicator_name,
      a.definition_comment AS fact_table
    FROM fact_summary a
    JOIN indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
    JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
    WHERE a.IS_DEL = 0
      AND g.ch_name = '{ind}'
    """
    cursor.execute(sql)
    results = cursor.fetchall()
    print(f"\n精确匹配 '{ind}': {len(results)} 条")
    if results:
        for row in results:
            print(f"  指标: {row[0]}")
            print(f"  事实表: {row[1]}")

print("=" * 60)
print("第三步：查看indicator表原始数据")
print("=" * 60)

# 直接查询indicator表
sql = """
SELECT ch_name, indicator_id 
FROM indicator 
WHERE IS_DEL = 0 
  AND (ch_name LIKE '%挂号%' OR ch_name LIKE '%转入%' OR ch_name LIKE '%转出%')
ORDER BY ch_name
"""
cursor.execute(sql)
results = cursor.fetchall()
print(f"\nindicator表中包含关键词的记录 ({len(results)} 条):")
print("-" * 50)
for row in results:
    print(f"  指标ID: {row[1]}, 指标名称: {row[0]}")

print("=" * 60)
print("第四步：检查indicator_by_atomic关联")
print("=" * 60)

# 检查这些指标是否在indicator_by_atomic表中
sql = """
SELECT g.ch_name, g.indicator_id, f.fact_table_oid
FROM indicator g
LEFT JOIN indicator_by_atomic f ON g.indicator_id = f.indicator_id AND f.IS_DEL = 0
WHERE g.IS_DEL = 0 
  AND (g.ch_name LIKE '%挂号%' OR g.ch_name LIKE '%转入%' OR g.ch_name LIKE '%转出%')
ORDER BY g.ch_name
"""
cursor.execute(sql)
results = cursor.fetchall()
print(f"\n指标与事实表关联情况 ({len(results)} 条):")
print("-" * 50)
for row in results:
    print(f"  指标: {row[0]}, ID: {row[1]}, fact_table_oid: {row[2]}")

cursor.close()
conn.close()
