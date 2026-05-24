import pandas as pd
import os
from datetime import datetime
from openpyxl import load_workbook

# 读取全国巡检汇总报表
def read_inspection_report():
    file_path = r"/Users/wanghao/Desktop/trae/巡检分析/全国巡检汇总报表(合并)-202602151701.xlsx"
    try:
        # 读取Excel文件，使用第二行作为列名
        df = pd.read_excel(file_path, sheet_name='全国项目情况', header=1)
        return df
    except Exception as e:
        print(f"读取文件时出错: {e}")
        return None

# 读取Excel文件并获取单元格颜色信息
def read_excel_with_colors(file_path, sheet_name):
    """
    读取Excel文件，同时获取单元格颜色信息
    """
    # 加载工作簿
    wb = load_workbook(file_path)
    # 选择工作表
    ws = wb[sheet_name]
    
    # 读取数据到DataFrame
    data = []
    for row in ws.iter_rows(values_only=True):
        data.append(row)
    
    # 获取表头
    headers = data[0]
    # 创建DataFrame
    df = pd.DataFrame(data[1:], columns=headers)
    
    # 获取单元格颜色信息
    cell_colors = []
    for row in range(2, ws.max_row + 1):  # 从第二行开始（跳过表头）
        row_colors = {}
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(row=row, column=col)
            if cell.fill.start_color.index != '00000000':
                row_colors[headers[col-1]] = cell.fill.start_color.index
        cell_colors.append(row_colors)
    
    return df, cell_colors

# 读取医院的xxljob失败任务信息
def get_xxljob_failure_count(file_path, hospital_name):
    """
    读取医院的明细Sheet，获取xxljob失败任务的总次数
    """
    try:
        wb = load_workbook(file_path)
        if hospital_name not in wb.sheetnames:
            return 0
        
        ws = wb[hospital_name]
        
        # 查找xxl-job部分
        xxl_job_found = False
        total_failures = 0
        
        for row in ws.iter_rows(values_only=True):
            if row and isinstance(row[0], str) and 'xxl-job' in row[0]:
                xxl_job_found = True
                continue
            
            if xxl_job_found and row and len(row) > 5:
                # 检查是否是数据行（第6列是失败次数）
                if row[1] and isinstance(row[1], str) and row[5]:
                    try:
                        failure_count = int(row[5])
                        total_failures += failure_count
                    except (ValueError, TypeError):
                        pass
        
        return total_failures
    except Exception as e:
        print(f"读取医院 {hospital_name} 的xxljob信息失败: {e}")
        return 0

# 分析问题类型
def analyze_problems(df):
    if df is None:
        return None
    
    file_path = r"/Users/wanghao/Desktop/trae/巡检分析/全国巡检汇总报表(合并)-202602151701.xlsx"
    
    # 处理NA/NaN值，确保能够正确过滤数据
    # 首先检查'巡检评估'列是否存在
    if '巡检评估' not in df.columns:
        print("错误：Excel文件中缺少'巡检评估'列")
        return None
    
    # 检查'医院名称'列是否存在
    if '医院名称' not in df.columns:
        print("错误：Excel文件中缺少'医院名称'列")
        return None
    
    # 将'巡检评估'列转换为字符串类型，并填充NA/NaN值
    df['巡检评估'] = df['巡检评估'].astype(str).fillna('')
    
    # 将'医院名称'列转换为字符串类型，并填充NA/NaN值
    df['医院名称'] = df['医院名称'].astype(str).fillna('')
    
    # 过滤掉空的医院名称和非客户记录
    valid_df = df[df['医院名称'] != '']
    valid_df = valid_df[valid_df['医院名称'] != '医院名称']  # 排除标题行
    valid_df = valid_df[valid_df['医院名称'] != '总计']  # 排除总计行
    
    # 对于非必要字段，使用默认值代替
    valid_df['大区'] = valid_df['大区'].astype(str).fillna('未知区域')
    valid_df['省份'] = valid_df['省份'].astype(str).fillna('未知省份')
    
    # 确保大区和省份不为nan字符串
    valid_df = valid_df[valid_df['大区'] != 'nan']
    valid_df = valid_df[valid_df['省份'] != 'nan']
    
    # 统计总体情况（只包含有效记录）
    total_records = len(valid_df)
    
    # 计算唯一客户数量
    unique_hospitals = valid_df['医院名称'].nunique()
    
    # 统计正常记录数
    normal_records = len(valid_df[valid_df['巡检评估'].str.contains('正常')])
    problem_records = len(valid_df) - normal_records
    
    # 提取有问题的记录
    problem_df = valid_df[~valid_df['巡检评估'].str.contains('正常')]
    
    # 分类统计问题
    problem_categories = {
        '数据库磁盘空间': 0,
        '数据库tempdb占用': 0,
        '数据库时间偏移': 0,
        '数据库长事务': 0,
        '服务器CPU使用': 0,
        '服务器内存使用': 0,
        '服务器磁盘空间': 0,
        'xxljob调度任务': 0,
        '其他问题': 0
    }
    
    # 预警级别统计
    warning_levels = {
        '红色预警': 0,
        '橙色预警': 0,
        '黄色预警': 0
    }
    
    # 区域分布统计
    region_distribution = {}
    
    # 读取Excel文件获取颜色信息
    try:
        _, cell_colors = read_excel_with_colors(file_path, '全国项目情况')
    except Exception as e:
        print(f"读取颜色信息失败: {e}")
        cell_colors = [{} for _ in range(len(df))]
    
    # 分析每个问题记录
    problem_details = []
    for idx, row in problem_df.iterrows():
        hospital = row.get('医院名称', '未知医院')
        evaluation = row.get('巡检评估', '')
        region = row.get('大区', '未知区域')
        province = row.get('省份', '未知省份')
        
        # 确保evaluation是字符串类型
        if not isinstance(evaluation, str):
            evaluation = str(evaluation) if evaluation is not None else ''
            
        details = {
            '医院名称': hospital,
            '问题描述': evaluation,
            '问题类型': [],
            '预警级别': '',
            '区域': region,
            '省份': province,
            'xxljob失败次数': 0
        }
        
        # 识别问题类型
        has_xxljob = False
        if '磁盘空间' in evaluation:
            problem_categories['数据库磁盘空间'] += 1
            details['问题类型'].append('数据库磁盘空间')
        if 'tempdb' in evaluation:
            problem_categories['数据库tempdb占用'] += 1
            details['问题类型'].append('数据库tempdb占用')
        if '时间偏移' in evaluation:
            problem_categories['数据库时间偏移'] += 1
            details['问题类型'].append('数据库时间偏移')
        if '长事务' in evaluation:
            problem_categories['数据库长事务'] += 1
            details['问题类型'].append('数据库长事务')
        if 'CPU' in evaluation:
            problem_categories['服务器CPU使用'] += 1
            details['问题类型'].append('服务器CPU使用')
        if '内存' in evaluation:
            problem_categories['服务器内存使用'] += 1
            details['问题类型'].append('服务器内存使用')
        if '服务器磁盘空间' in evaluation:
            problem_categories['服务器磁盘空间'] += 1
            details['问题类型'].append('服务器磁盘空间')
        if 'xxljob' in evaluation.lower() or 'XxlJob' in evaluation:
            # 读取医院的xxljob失败次数
            failure_count = get_xxljob_failure_count(file_path, hospital)
            details['xxljob失败次数'] = failure_count
            
            # 只有失败次数>=10才统计为xxljob问题
            if failure_count >= 10:
                problem_categories['xxljob调度任务'] += 1
                details['问题类型'].append('xxljob调度任务')
                has_xxljob = True
        
        # 如果没有识别到问题类型，归类为其他
        if not details['问题类型']:
            problem_categories['其他问题'] += 1
            details['问题类型'].append('其他问题')
        
        # 根据单元格颜色确定预警级别
        # 获取当前行的颜色信息
        row_color = {}
        if idx < len(cell_colors):
            row_color = cell_colors[idx]
        
        # 根据颜色确定预警级别
        warning_level = ''
        if '巡检评估' in row_color:
            color = row_color['巡检评估']
            # 红色
            if color in ['FFFF0000', 'FFC00000']:
                warning_level = '红色预警'
            # 橙色
            elif color in ['FFFFA500', 'FFFF8C00']:
                warning_level = '橙色预警'
            # 黄色
            elif color in ['FFFFFF00', 'FFFFD700']:
                warning_level = '黄色预警'
        
        # 如果没有颜色信息，使用默认逻辑
        if not warning_level:
            problem_count = len(details['问题类型'])
            if problem_count >= 3:
                warning_level = '红色预警'
            elif problem_count == 2:
                warning_level = '橙色预警'
            else:
                warning_level = '黄色预警'
        
        details['预警级别'] = warning_level
        warning_levels[warning_level] += 1
        
        # 统计区域分布
        if region not in region_distribution:
            region_distribution[region] = 0
        region_distribution[region] += 1
        
        problem_details.append(details)
    
    # 按问题严重程度排序（基于问题类型数量和描述）
    problem_details.sort(key=lambda x: len(x['问题类型']), reverse=True)
    
    return {
        'total_records': total_records,
        'valid_records': len(valid_df),
        'unique_hospitals': unique_hospitals,
        'normal_records': normal_records,
        'problem_records': problem_records,
        'problem_categories': problem_categories,
        'problem_details': problem_details,
        'warning_levels': warning_levels,
        'region_distribution': region_distribution
    }

# 生成处理建议
def generate_recommendations():
    return {
        '数据库磁盘空间': [
            '检查并清理数据库日志文件',
            '评估是否需要扩容存储设备',
            '优化数据库存储结构，清理不必要的数据',
            '设置定期清理策略'
        ],
        '数据库tempdb占用': [
            '检查并优化大型查询语句',
            '增加tempdb文件数量和大小',
            '监控并终止长时间运行的事务',
            '考虑调整tempdb配置参数'
        ],
        '数据库时间偏移': [
            '检查服务器时间同步配置',
            '确保数据库服务器与应用服务器时间一致',
            '配置NTP服务确保时间同步',
            '重启相关服务以应用时间同步'
        ],
        '数据库长事务': [
            '识别并分析长时间运行的SQL语句',
            '优化查询计划和索引',
            '考虑拆分大型事务为小型事务',
            '设置合理的事务超时时间'
        ],
        '服务器CPU使用': [
            '检查并优化占用CPU高的进程',
            '考虑增加服务器CPU资源',
            '优化应用程序代码，减少CPU密集型操作',
            '设置CPU使用监控告警'
        ],
        '服务器内存使用': [
            '检查内存泄漏问题',
            '增加服务器内存容量',
            '优化应用程序内存使用',
            '设置内存使用监控告警'
        ],
        '服务器磁盘空间': [
            '清理临时文件和日志文件',
            '归档旧数据',
            '考虑扩容存储设备',
            '设置磁盘空间监控告警'
        ],
        'xxljob调度任务': [
            '检查调度任务执行日志',
            '优化任务执行时间和频率',
            '确保任务依赖关系正确',
            '设置任务执行监控告警'
        ]
    }

# 生成巡检总结
def generate_summary():
    # 读取和分析数据
    df = read_inspection_report()
    if df is None:
        return "无法读取巡检报表数据"
    
    # 处理NA/NaN值，确保能够正确过滤数据
    # 首先检查'巡检评估'列是否存在
    if '巡检评估' not in df.columns:
        return "错误：Excel文件中缺少'巡检评估'列"
    
    # 检查'医院名称'列是否存在
    if '医院名称' not in df.columns:
        return "错误：Excel文件中缺少'医院名称'列"
    
    # 将'巡检评估'列转换为字符串类型，并填充NA/NaN值
    df['巡检评估'] = df['巡检评估'].astype(str).fillna('')
    
    # 将'医院名称'列转换为字符串类型，并填充NA/NaN值
    df['医院名称'] = df['医院名称'].astype(str).fillna('')
    
    # 过滤掉空的医院名称和非客户记录
    valid_df = df[df['医院名称'] != '']
    valid_df = valid_df[valid_df['医院名称'] != '医院名称']  # 排除标题行
    valid_df = valid_df[valid_df['医院名称'] != '总计']  # 排除总计行
    
    # 计算唯一客户数量
    unique_hospitals = valid_df['医院名称'].nunique()
    
    # 统计正常记录数
    normal_records = len(valid_df[valid_df['巡检评估'].str.contains('正常')])
    problem_records = len(valid_df) - normal_records
    
    # 分析数据
    analysis_result = analyze_problems(df)
    
    if analysis_result is None:
        return "无法分析巡检报表数据"
    
    # 生成建议
    recommendations = generate_recommendations()
    
    # 生成总结文本
    summary = []
    summary.append(f"# 全国巡检汇总报告")
    summary.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary.append(f"\n## 一、总体情况")
    summary.append(f"- 每日巡检客户数: {unique_hospitals}")
    summary.append(f"- 总记录数: {len(valid_df)}")
    summary.append(f"- 正常记录数: {normal_records}")
    summary.append(f"- 问题记录数: {problem_records}")
    summary.append(f"- 问题占比: {round(problem_records/len(valid_df)*100, 2)}%")
    
    summary.append(f"\n## 二、预警级别分析")
    sorted_warnings = sorted(analysis_result['warning_levels'].items(), key=lambda x: x[1], reverse=True)
    for level, count in sorted_warnings:
        if count > 0:
            summary.append(f"- {level}: {count} 个")
    
    summary.append(f"\n## 三、问题类型分布")
    # 按问题个数从多到少排序
    sorted_categories = sorted(analysis_result['problem_categories'].items(), key=lambda x: x[1], reverse=True)
    for category, count in sorted_categories:
        if count > 0:
            summary.append(f"- {category}: {count} 个")
    
    summary.append(f"\n## 四、问题区域分布")
    # 按区域问题数量从多到少排序
    sorted_regions = sorted(analysis_result['region_distribution'].items(), key=lambda x: x[1], reverse=True)
    for region, count in sorted_regions:
        if count > 0:
            summary.append(f"- {region}: {count} 个")
    
    summary.append(f"\n## 五、重点问题列表")
    # 选取前20个问题作为重点
    top_problems = analysis_result['problem_details'][:20]
    for i, problem in enumerate(top_problems, 1):
        summary.append(f"### {i}. {problem['医院名称']}")
        summary.append(f"   - 问题描述: {problem['问题描述']}")
        summary.append(f"   - 问题类型: {', '.join(problem['问题类型'])}")
        if problem['xxljob失败次数'] > 0:
            summary.append(f"   - xxljob失败次数: {problem['xxljob失败次数']} 次")
        summary.append(f"   - 预警级别: {problem['预警级别']}")
        summary.append(f"   - 区域: {problem['区域']}")
        summary.append(f"   - 省份: {problem['省份']}")
    
    summary.append(f"\n## 六、后续处理建议")
    for category, recs in recommendations.items():
        if analysis_result['problem_categories'].get(category, 0) > 0:
            summary.append(f"### {category}")
            for rec in recs:
                summary.append(f"- {rec}")
    
    summary.append(f"\n## 七、总结")
    summary.append(f"本次巡检共发现 {problem_records} 个问题，主要集中在数据库和服务器方面。")
    summary.append(f"建议各项目负责人根据上述问题和建议进行及时处理，确保系统稳定运行。")
    summary.append(f"对于重点问题，建议安排专人跟踪处理进度，确保问题得到及时解决。")
    summary.append(f"\n**注：xxljob调度任务仅统计失败次数>=10次的情况。**")
    
    return '\n'.join(summary)

# 保存总结到文件
def save_summary():
    summary = generate_summary()
    output_dir = r"/Users/wanghao/Desktop/trae/巡检分析"
    output_file = os.path.join(output_dir, f"巡检总结_{datetime.now().strftime('%Y%m%d%H%M')}.txt")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    return output_file

if __name__ == "__main__":
    output_file = save_summary()
    print(f"巡检总结已生成并保存到: {output_file}")
    print("\n巡检总结内容预览:")
    with open(output_file, 'r', encoding='utf-8') as f:
        content = f.read()
        # 打印前1000个字符作为预览
        print(content[:1000] + "..." if len(content) > 1000 else content)
