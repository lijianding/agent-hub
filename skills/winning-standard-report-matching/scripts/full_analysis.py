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

# 获取指标维度关系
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
            'dimensions': set()
        }
    indicator_dim_map[indicator]['dimensions'].add((dim_field, dim_table))

# 转换set列表
for ind in indicator_dim_map:
    indicator_dim_map[ind]['dimensions'] = list(indicator_dim_map[ind]['dimensions'])

# 报表调研内容
reports = [
    {
        "name": "财务科 - 特需人次",
        "scene": "门诊挂号退号",
        "filter": "挂号类别：特需",
        "indicators": ["有效挂号人次"],
        "dimensions": ["挂号科室", "挂号医生"]
    },
    {
        "name": "财务科 - 国家重点监控合理用药药品",
        "scene": "药房发药，退药",
        "filter": "国家重点监控药品标志",
        "indicators": ["全院发药零售金额", "全院发药零售价单位数量"],
        "dimensions": ["药品", "药品编码", "药品名称", "包装规格", "最小单位", "零售价单位"]
    },
    {
        "name": "财务科 - 药库科室发药汇总单",
        "scene": "药库科室发药",
        "filter": "",
        "indicators": ["发药金额"],
        "dimensions": ["账目类别", "发药科室", "业务单元", "开立科室"]
    },
    {
        "name": "财务科 - 出院病人按科室病区统计(大华)",
        "scene": "出区明细、住院记账费用明细",
        "filter": "",
        "indicators": ["住院记账金额", "住院记账金额（是否药品）", "出区人次", "住院天数"],
        "dimensions": ["出院科室", "出院病区"]
    },
    {
        "name": "财务科 - 新冠住院减免费用查询",
        "scene": "住院结算",
        "filter": "新冠减免（LX='43'）",
        "indicators": ["住院结算金额", "住院优惠金额（新冠减免）"],
        "dimensions": ["患者姓名", "住院号", "身份证号", "结算日期", "结算操作员"]
    },
    {
        "name": "财务科 - 医用材料分类统计",
        "scene": "门诊结算，住院结算",
        "filter": "材料费",
        "indicators": ["门诊结算金额", "住院结算金额"],
        "dimensions": ["开立科室编码", "开立科室名称"]
    },
    {
        "name": "财务科 - 中医非药物疗法统计",
        "scene": "门诊结算，住院结算",
        "filter": "中医非药物疗法",
        "indicators": ["门诊结算金额", "住院结算金额"],
        "dimensions": ["业务范围", "统计时间（年月）", "病案分类名称"]
    },
    {
        "name": "药库 - 出院病人药物明细",
        "scene": "出院结算",
        "filter": "大项目（是否药品）",
        "indicators": ["住院结算金额", "住院结算零售单位数量"],
        "dimensions": ["住院号", "姓名", "性别", "年龄", "卡号", "出区日期", "结算日期", "药品编码", "药品名称", "药品规格", "生产厂家", "剂型", "药品零售单位"]
    },
    {
        "name": "医教部-病案室 - 出院病人按科室统计（大华）",
        "scene": "出院结算",
        "filter": "大项目（是否药品）",
        "indicators": ["住院结算金额", "住院结算金额（是否药品：是）", "住院结算金额（是否药品：否）", "住院结算金额（大项目：西药费）", "住院结算金额（大项目：中成药费）", "住院结算金额（大项目：中草药费）", "住院人数", "住院天数"],
        "dimensions": ["出院科室"]
    },
    {
        "name": "财务 - 住院人次查询",
        "scene": "入区明细、出区明细、每日留院",
        "filter": "去掉身份类型（不包含新生儿）",
        "indicators": ["入区人次", "出区人次", "转入人次", "转出人次", "留院人次（床日数）"],
        "dimensions": ["科室"]
    }
]

# 维度名称映射
dim_mapping = {
    "挂号科室": ["业务单元标识", "员工标识", "科室标识"],
    "挂号医生": ["员工标识", "医生标识"],
    "药品": ["药品商品标识", "药品标识"],
    "药品编码": ["药品商品标识", "药品编码"],
    "药品名称": ["药品商品标识", "药品名称"],
    "包装规格": ["药品商品标识", "规格"],
    "最小单位": ["基本单位标识", "最小单位"],
    "零售价单位": ["零售单位标识", "零售单位"],
    "账目类别": ["会计项目标识", "账目类别", "费用类别"],
    "发药科室": ["业务单元标识", "科室标识"],
    "业务单元": ["业务单元标识"],
    "开立科室": ["业务单元标识", "开立科室标识"],
    "出院科室": ["业务单元标识", "出院科室标识", "科室标识"],
    "出院病区": ["业务单元标识", "病区标识", "出院病区标识"],
    "患者姓名": ["患者就诊基本信息标识", "患者姓名"],
    "住院号": ["住院就诊维度标识", "住院号"],
    "身份证号": ["患者就诊基本信息标识", "身份证号"],
    "结算日期": ["日期标识", "结算日期"],
    "结算操作员": ["员工标识", "操作员标识"],
    "开立科室编码": ["业务单元标识", "开立科室标识"],
    "开立科室名称": ["业务单元标识", "开立科室名称"],
    "业务范围": ["业务范围标识", "业务范围"],
    "统计时间（年月）": ["日期标识", "统计时间"],
    "病案分类名称": ["病案分类标识", "病案分类名称"],
    "姓名": ["患者就诊基本信息标识", "姓名"],
    "性别": ["患者就诊基本信息标识", "性别"],
    "年龄": ["患者就诊基本信息标识", "年龄"],
    "出区日期": ["日期标识", "出区日期"],
    "药品规格": ["药品商品标识", "规格"],
    "生产厂家": ["药品商品标识", "生产厂家"],
    "剂型": ["剂型标识", "剂型"],
    "药品零售单位": ["零售单位标识", "零售单位"],
    "科室": ["业务单元标识", "科室标识"]
}

# 指标名称映射
indicator_mapping = {
    "有效挂号人次": ["门急诊有效挂号人次", "有效挂号人次", "挂号人次"],
    "全院发药零售金额": ["住院发药零售金额", "发药零售金额", "药品科室发药零售金额"],
    "全院发药零售价单位数量": ["住院发药零售单位数量", "发药零售单位数量"],
    "发药金额": ["住院发药零售金额", "发药金额", "发药进价金额"],
    "住院记账金额": ["住院记账金额"],
    "住院记账金额（是否药品）": ["住院记账金额"],
    "出区人次": ["出院人次（护士出区）", "出区人次", "出院人次"],
    "住院天数": ["出院患者在院天数", "住院天数", "床日数（在院人天数）"],
    "住院结算金额": ["住院结算金额"],
    "住院优惠金额（新冠减免）": ["住院结算优惠金额（明细）", "住院结算优惠金额", "住院优惠金额"],
    "门诊结算金额": ["门急诊结算金额", "门诊结算金额"],
    "住院结算零售单位数量": ["住院结算零售单位数量"],
    "入区人次": ["入区人次"],
    "转入人次": ["转入人次"],
    "转出人次": ["转出人次"],
    "留院人次（床日数）": ["床日数（在院人天数）", "留院人次", "住院每日留院人次"],
    "住院人数": ["住院每日16点占床人数", "住院人数"],
    "住院结算金额（是否药品：是）": ["住院结算金额"],
    "住院结算金额（是否药品：否）": ["住院结算金额"],
    "住院结算金额（大项目：西药费）": ["住院结算金额"],
    "住院结算金额（大项目：中成药费）": ["住院结算金额"],
    "住院结算金额（大项目：中草药费）": ["住院结算金额"]
}

# 分析函数
def find_indicator(survey_ind):
    """查找指标匹配"""
    if survey_ind in indicator_dim_map:
        return survey_ind, indicator_dim_map[survey_ind]['fact_table'], True
    
    # 尝试映射名称
    if survey_ind in indicator_mapping:
        for mapped_name in indicator_mapping[survey_ind]:
            if mapped_name in indicator_dim_map:
                return mapped_name, indicator_dim_map[mapped_name]['fact_table'], True
    
    return None, None, False

def find_dimension(survey_dim):
    """查找维度匹配"""
    if survey_dim in dim_mapping:
        for mapped_name in dim_mapping[survey_dim]:
            return mapped_name, True
    return None, False

def check_indicator_dim_relation(indicator, dim_field):
    """检查指标是否支持维度"""
    if indicator in indicator_dim_map:
        for dim in indicator_dim_map[indicator]['dimensions']:
            if dim[0] == dim_field:
                return True
    return False

# 生成报告
output = []
output.append("# 大华医院报表分析结果")
output.append("")
output.append("**分析日期**：2026-02-25")
output.append("**数据来源**：PostgreSQL数据库 (base_dcp_inex.inex)")
output.append("")
output.append("---")
output.append("")

unsupported_indicators = []
unsupported_dimensions = []
unsupported_relations = []

for report in reports:
    output.append(f"## 报表：{report['name']}")
    output.append("")
    output.append("**调研内容**：")
    output.append(f"- 业务场景：{report['scene']}")
    if report['filter']:
        output.append(f"- 筛选条件：{report['filter']}")
    output.append("")
    output.append("**指标维度分析**：")
    output.append("")
    output.append("| 调研指标 | 标准指标名称 | 调研维度 | 标准维度名称 | 指标支持状态 | 维度支持状态 | 指标维度关系 |")
    output.append("|---------|-------------|---------|-------------|-------------|-------------|-------------|")
    
    for survey_ind in report['indicators']:
        for survey_dim in report['dimensions']:
            # 查找指标
            std_ind, fact_table, ind_supported = find_indicator(survey_ind)
            
            # 查找维度
            std_dim, dim_supported = find_dimension(survey_dim)
            
            # 检查指标维度关系
            relation_supported = False
            if ind_supported and dim_supported:
                relation_supported = check_indicator_dim_relation(std_ind, std_dim)
            
            # 记录不支持项
            if not ind_supported:
                unsupported_indicators.append({
                    'report': report['name'],
                    'indicator': survey_ind,
                    'reason': '数据库中无匹配指标'
                })
            if not dim_supported:
                unsupported_dimensions.append({
                    'report': report['name'],
                    'dimension': survey_dim,
                    'reason': '数据库中无匹配维度'
                })
            if ind_supported and dim_supported and not relation_supported:
                unsupported_relations.append({
                    'report': report['name'],
                    'indicator': survey_ind,
                    'dimension': survey_dim,
                    'reason': '该指标不支持此维度'
                })
            
            # 输出行
            ind_status = "✅ 支持" if ind_supported else "❌ 不支持"
            dim_status = "✅ 支持" if dim_supported else "❌ 不支持"
            rel_status = "✅ 支持" if relation_supported else ("❌ 不支持" if ind_supported and dim_supported else "-")
            
            std_ind_name = std_ind if std_ind else "-"
            std_dim_name = std_dim if std_dim else "-"
            
            output.append(f"| {survey_ind} | {std_ind_name} | {survey_dim} | {std_dim_name} | {ind_status} | {dim_status} | {rel_status} |")
    
    output.append("")
    output.append("---")
    output.append("")

# 汇总
output.append("## 不支持的指标汇总")
output.append("")
output.append("| 报表名称 | 调研指标 | 说明 |")
output.append("|---------|---------|------|")
for item in unsupported_indicators:
    output.append(f"| {item['report']} | {item['indicator']} | {item['reason']} |")

output.append("")
output.append("## 不支持的维度汇总")
output.append("")
output.append("| 报表名称 | 调研维度 | 说明 |")
output.append("|---------|---------|------|")
for item in unsupported_dimensions:
    output.append(f"| {item['report']} | {item['dimension']} | {item['reason']} |")

output.append("")
output.append("## 指标维度关系不支持汇总")
output.append("")
output.append("| 报表名称 | 指标 | 维度 | 说明 |")
output.append("|---------|------|------|------|")
for item in unsupported_relations:
    output.append(f"| {item['report']} | {item['indicator']} | {item['dimension']} | {item['reason']} |")

output.append("")
output.append("## 统计汇总")
output.append("")
output.append("| 统计项 | 数量 |")
output.append("|-------|------|")
total_indicators = sum(len(r['indicators']) for r in reports)
supported_ind_count = total_indicators * len(reports) * len(report['dimensions']) - len(unsupported_indicators)
output.append(f"| 报表总数 | {len(reports)} |")
output.append(f"| 调研指标总数 | {total_indicators} |")
output.append(f"| 支持指标数 | {total_indicators - len(unsupported_indicators)} |")
output.append(f"| 不支持指标数 | {len(unsupported_indicators)} |")
total_dims = sum(len(r['dimensions']) for r in reports)
output.append(f"| 调研维度总数 | {total_dims} |")
output.append(f"| 支持维度数 | {total_dims - len(unsupported_dimensions)} |")
output.append(f"| 不支持维度数 | {len(unsupported_dimensions)} |")

# 保存报告
report_content = "\n".join(output)
with open('d:/tre/报表指标维度分析/scripts/大华医院报表分析结果.md', 'w', encoding='utf-8') as f:
    f.write(report_content)

print("分析完成！报告已保存到: d:/tre/报表指标维度分析/scripts/大华医院报表分析结果.md")

cursor.close()
conn.close()
