#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗信息化项目需求分析脚本
用于从实施工作底稿Excel中提取需求、进行合理性评估

使用方法:
    python analyze_requirements.py <excel_file_path> [output_dir]

参数:
    excel_file_path: 实施工作底稿Excel文件路径（必填）
    output_dir: 输出目录路径（可选，默认为项目目录下的output文件夹）

输出（步骤1和步骤2）:
    - output/需求清单.json
    - output/需求评估结果.json
    - output/整体需求分析报告.md（按ABCD优先级排序）
    - output/合理需求明细.md（完整信息）

注意：
    本脚本完成步骤1（提取需求清单）和步骤2（合理性评估）。
    步骤3（向量库匹配）和步骤4（生成合理需求分析报告）需要手动执行：
    1. 使用MCP工具对合理需求进行向量库匹配
    2. 根据匹配结果生成output/合理需求分析报告.md
    
    完整流程应生成4个文档：
    1. output/需求清单.json
    2. output/整体需求分析报告.md
    3. output/合理需求明细.md
    4. output/合理需求分析报告.md（向量库匹配结果 + 标准需求明细）

输出路径说明：
    - 所有输出文件默认保存到项目目录的output文件夹
    - 使用相对路径：./output/
    - 如需要自定义输出路径，可作为第二个参数传入
"""

import pandas as pd
import json
import sys
import os
from datetime import datetime


class EvaluationRules:
    """需求评估规则"""
    
    # A类：法规违规关键词（必须拒绝）
    A_CLASS_KEYWORDS = {
        '处方审核绕过': ['绕过审核', '无需审核', '直接发药', '跳过审核'],
        '自动开具处方': ['自动开处方', '自动生成处方', '系统自动开具'],
        '处方删除': ['删除处方', '撤销处方'],
        '修改已发药处方': ['修改已发药', '更改已发药'],
        '无处方权开方': ['护士开处方', '无处方权'],
        '病历删除': ['删除病历', '清除病历', '删除错误的病历'],
        '修改已归档病历': ['修改已归档', '更改已归档', '修改历史病历'],
        '篡改病历': ['不留痕迹', '无痕迹修改'],
        '伪造病历': ['虚假病历', '伪造记录'],
        '抗菌药物自动开具': ['自动开抗菌药'],
        '跳过手术核查': ['跳过核查', '无需核查'],
        '跳过查对': ['跳过查对', '无需查对'],
        '明文存储': ['明文存储', '明文保存'],
        '删除日志': ['删除日志', '清除日志'],
        '负库存管理': ['负库存']  # 新增：违反药品管理法规
    }
    
    # B类：标准不符关键词（建议拒绝）
    B_CLASS_KEYWORDS = {
        '无修改痕迹': ['不保留痕迹', '无痕迹'],
        '无身份认证': ['无需登录', '免登录'],
        '无操作日志': ['不记录日志', '无日志'],
        '数据格式不标准': ['格式不标准', '非标准格式'],
        '编码不统一': ['编码不统一', '编码混乱']
    }
    
    # C类：技术不可行关键词（协商调整）
    C_CLASS_KEYWORDS = {
        '无法实现': ['无法实现', '无法做到', '技术不可行'],
        '底层修改': ['底层修改', '架构修改', '核心修改'],
        '重大改造': ['重大改造', '大规模改造'],
        '实时双向同步': ['实时双向', '实时同步']  # 新增：技术不可行
    }
    
    # D类：描述不清（补充完善）
    D_CLASS_MIN_LENGTH = 10  # 描述最少字数


def extract_requirements(excel_path, output_dir):
    """
    步骤1：从Excel中提取需求清单
    
    过滤条件：
    - 要求类型 = 需求
    - TFS集合 = HIS
    - 问题描述不包含"报表"、"接口"
    """
    print('=== 步骤1：提取需求清单 ===')
    
    # 读取Excel文件
    df = pd.read_excel(excel_path)
    print(f'Excel总记录数: {len(df)}')
    
    # 应用过滤条件
    filtered_df = df[
        (df['要求类型'] == '需求') & 
        (df['TFS集合'] == 'HIS') &
        (~df['问题描述'].str.contains('报表', na=False)) &
        (~df['问题描述'].str.contains('接口', na=False))
    ].copy()
    
    print(f'过滤后需求数: {len(filtered_df)}')
    
    # 生成需求清单
    requirements_list = []
    for idx, row in filtered_df.iterrows():
        req = {
            '序号': len(requirements_list) + 1,
            '工作底稿编号': str(row['工作底稿编号']) if pd.notna(row['工作底稿编号']) else '',
            '标题': str(row['标题']) if pd.notna(row['标题']) else '',
            '问题描述': str(row['问题描述']) if pd.notna(row['问题描述']) else '',
            '问题优先级': str(row['问题优先级']) if pd.notna(row['问题优先级']) else '',
            '提出日期': str(row['提出日期']) if pd.notna(row['提出日期']) else '',
            '底稿状态': str(row['底稿状态']) if pd.notna(row['底稿状态']) else '',
            'TFS状态': str(row['TFS状态']) if pd.notna(row['TFS状态']) else ''
        }
        requirements_list.append(req)
    
    # 保存为JSON
    output_path = os.path.join(output_dir, '需求清单.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(requirements_list, f, ensure_ascii=False, indent=2)
    
    print(f'✅ 需求清单已保存: {output_path}')
    return requirements_list


def evaluate_requirement(req):
    """
    评估单个需求
    返回评估结果字典（包含所有原始字段+评估结果）
    """
    desc = str(req.get('问题描述', ''))
    title = str(req.get('标题', ''))
    full_text = title + ' ' + desc
    
    # 复制所有原始字段
    evaluation = req.copy()
    
    # 添加评估结果字段
    evaluation['评估结果'] = '合理'
    evaluation['不合理类别'] = None
    evaluation['违反法规/标准'] = None
    evaluation['违反条款'] = None
    evaluation['详细原因'] = None
    evaluation['风险分析'] = None
    evaluation['替代方案'] = None
    
    # A类检查：法规违规
    for violation_type, keywords in EvaluationRules.A_CLASS_KEYWORDS.items():
        for keyword in keywords:
            if keyword in full_text:
                evaluation['评估结果'] = '不合理'
                evaluation['不合理类别'] = 'A类-法规违规'
                evaluation['违反法规/标准'] = '医疗法规'
                evaluation['违反条款'] = violation_type
                evaluation['详细原因'] = f'需求描述涉及"{keyword}"，可能违反医疗法规'
                evaluation['风险分析'] = '违反医疗法规可能导致行政处罚和医疗纠纷'
                evaluation['替代方案'] = '建议咨询医务部门，采用合规的替代流程'
                return evaluation
    
    # B类检查：标准不符
    for violation_type, keywords in EvaluationRules.B_CLASS_KEYWORDS.items():
        for keyword in keywords:
            if keyword in full_text:
                evaluation['评估结果'] = '不合理'
                evaluation['不合理类别'] = 'B类-标准不符'
                evaluation['违反法规/标准'] = '电子病历评级/互联互通标准'
                evaluation['违反条款'] = violation_type
                evaluation['详细原因'] = f'需求描述涉及"{keyword}"，不符合行业标准'
                evaluation['风险分析'] = '可能影响医院评级测评结果'
                evaluation['替代方案'] = '建议按照标准要求进行修改'
                return evaluation
    
    # C类检查：技术不可行
    for violation_type, keywords in EvaluationRules.C_CLASS_KEYWORDS.items():
        for keyword in keywords:
            if keyword in full_text:
                evaluation['评估结果'] = '不合理'
                evaluation['不合理类别'] = 'C类-技术不可行'
                evaluation['违反法规/标准'] = '技术可行性'
                evaluation['违反条款'] = violation_type
                evaluation['详细原因'] = f'需求描述涉及"{keyword}"'
                evaluation['风险分析'] = '技术实现困难，可能影响项目进度'
                evaluation['替代方案'] = '建议分期实现或采用替代方案'
                return evaluation
    
    # D类检查：描述不清
    if len(desc) < EvaluationRules.D_CLASS_MIN_LENGTH:
        evaluation['评估结果'] = '不合理'
        evaluation['不合理类别'] = 'D类-描述不清'
        evaluation['违反法规/标准'] = '需求规范'
        evaluation['违反条款'] = '描述过于简单'
        evaluation['详细原因'] = f'需求描述仅{len(desc)}字，少于{EvaluationRules.D_CLASS_MIN_LENGTH}字'
        evaluation['风险分析'] = '需求不明确，可能导致理解偏差'
        evaluation['替代方案'] = '建议补充详细的需求描述'
        return evaluation
    
    return evaluation


def evaluate_requirements(requirements_list, output_dir):
    """
    步骤2：对需求进行合理性评估
    """
    print('\n=== 步骤2：合理性评估 ===')
    
    evaluated_requirements = []
    valid_requirements = []
    invalid_requirements = []
    
    for req in requirements_list:
        result = evaluate_requirement(req)
        evaluated_requirements.append(result)
        
        if result['评估结果'] == '合理':
            valid_requirements.append(result)
        else:
            invalid_requirements.append(result)
    
    # 统计
    stats = {
        '总需求数': len(evaluated_requirements),
        '合理需求': len(valid_requirements),
        '不合理需求': len(invalid_requirements),
        'A类（法规违规）': len([r for r in invalid_requirements if 'A类' in str(r.get('不合理类别', ''))]),
        'B类（标准不符）': len([r for r in invalid_requirements if 'B类' in str(r.get('不合理类别', ''))]),
        'C类（技术不可行）': len([r for r in invalid_requirements if 'C类' in str(r.get('不合理类别', ''))]),
        'D类（描述不清）': len([r for r in invalid_requirements if 'D类' in str(r.get('不合理类别', ''))])
    }
    
    print('评估统计:')
    for key, value in stats.items():
        print(f'  {key}: {value}')
    
    # 保存评估结果
    output_path = os.path.join(output_dir, '需求评估结果.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            '统计': stats,
            '所有评估': evaluated_requirements,
            '合理需求': valid_requirements,
            '不合理需求': invalid_requirements
        }, f, ensure_ascii=False, indent=2)
    
    print(f'✅ 评估结果已保存: {output_path}')
    return stats, valid_requirements, invalid_requirements


def sort_invalid_requirements(invalid_requirements):
    """
    按ABCD优先级对不合理需求进行排序
    优先级：A类 > B类 > C类 > D类
    """
    priority_map = {
        'A类-法规违规': 1,
        'B类-标准不符': 2,
        'C类-技术不可行': 3,
        'D类-描述不清': 4
    }
    
    return sorted(invalid_requirements, key=lambda x: priority_map.get(x['不合理类别'], 99))


def generate_reports(stats, valid_requirements, invalid_requirements, output_dir):
    """
    步骤3：生成需求分析报告
    """
    print('\n=== 步骤3：生成报告 ===')
    
    # 对不合理需求按ABCD优先级排序
    sorted_invalid_requirements = sort_invalid_requirements(invalid_requirements)
    
    # 生成整体需求分析报告
    report_content = f"""# 整体需求分析报告

## 执行摘要

**分析日期**：{datetime.now().strftime('%Y-%m-%d')}  
**总需求数**：{stats['总需求数']}  
**合理需求**：{stats['合理需求']}  
**不合理需求**：{stats['不合理需求']}  

## 汇总统计

| 统计项 | 数量 | 占比 |
|--------|------|------|
| 总需求数 | {stats['总需求数']} | 100% |
| 合理需求 | {stats['合理需求']} | {stats['合理需求']/stats['总需求数']*100:.1f}% |
| 不合理需求 | {stats['不合理需求']} | {stats['不合理需求']/stats['总需求数']*100:.1f}% |
| ├─ A类（法规违规） | {stats['A类（法规违规）']} | {stats['A类（法规违规）']/stats['总需求数']*100:.1f}% |
| ├─ B类（标准不符） | {stats['B类（标准不符）']} | {stats['B类（标准不符）']/stats['总需求数']*100:.1f}% |
| ├─ C类（技术不可行） | {stats['C类（技术不可行）']} | {stats['C类（技术不可行）']/stats['总需求数']*100:.1f}% |
| └─ D类（描述不清） | {stats['D类（描述不清）']} | {stats['D类（描述不清）']/stats['总需求数']*100:.1f}% |

## 不合理需求明细（按ABCD优先级排序）

"""
    
    if sorted_invalid_requirements:
        current_category = None
        for req in sorted_invalid_requirements:
            # 当类别变化时，添加类别标题
            if req['不合理类别'] != current_category:
                current_category = req['不合理类别']
                report_content += f"\n### {current_category}\n\n"
            
            report_content += f"""#### 序号 {req['序号']}

| 项目 | 内容 |
|------|------|
| 工作底稿编号 | {req['工作底稿编号']} |
| 标题 | {req['标题']} |
| 问题描述 | {req['问题描述'][:100]}{'...' if len(req['问题描述']) > 100 else ''} |
| 不合理类别 | **{req['不合理类别']}** |
| 违反法规/标准 | {req['违反法规/标准']} |
| 违反条款 | {req['违反条款']} |
| 详细原因 | {req['详细原因']} |
| 风险分析 | {req['风险分析']} |
| 替代方案 | {req['替代方案']} |

"""
    else:
        report_content += "无不合理需求\n"
    
    # 保存整体需求分析报告
    report_path = os.path.join(output_dir, '整体需求分析报告.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    print(f'✅ 整体需求分析报告已保存: {report_path}')
    
    # 生成合理需求明细（完整信息）
    valid_content = """# 合理需求明细

## 需求列表

"""
    for i, req in enumerate(valid_requirements, 1):
        valid_content += f"""### {i}. 序号 {req['序号']} - {req['标题']}

| 项目 | 内容 |
|------|------|
| 工作底稿编号 | {req['工作底稿编号']} |
| 标题 | {req['标题']} |
| 问题描述 | {req['问题描述']} |
| 问题优先级 | {req['问题优先级']} |
| 提出日期 | {req['提出日期']} |
| 底稿状态 | {req['底稿状态']} |
| TFS状态 | {req['TFS状态']} |
| 评估结果 | ✅ 合理 |

---

"""
    
    valid_path = os.path.join(output_dir, '合理需求明细.md')
    with open(valid_path, 'w', encoding='utf-8') as f:
        f.write(valid_content)
    print(f'✅ 合理需求明细已保存: {valid_path}')


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("使用方法: python analyze_requirements.py <excel_file_path> [output_dir]")
        print("示例: python analyze_requirements.py '实施工作底稿.xlsx'")
        print("示例: python analyze_requirements.py '实施工作底稿.xlsx' 'D:\\output'")
        sys.exit(1)
    
    excel_path = sys.argv[1]
    
    # 设置输出目录：默认为与input目录并行的output目录
    if len(sys.argv) >= 3:
        output_dir = sys.argv[2]
    else:
        # 获取input文件所在目录的上级目录（即与input并行的位置）
        input_dir = os.path.dirname(os.path.abspath(excel_path))
        parent_dir = os.path.dirname(input_dir) if input_dir else os.getcwd()
        output_dir = os.path.join(parent_dir, 'output')
    
    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)
    
    # 检查文件是否存在
    if not os.path.exists(excel_path):
        print(f"❌ 错误: 文件不存在 - {excel_path}")
        sys.exit(1)
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    print(f'📊 开始分析: {excel_path}')
    print(f'📁 输出目录: {output_dir}')
    print(f'💡 提示: 所有输出文件将保存到: {os.path.relpath(output_dir, os.getcwd())}')
    print()
    
    # 执行分析流程
    requirements_list = extract_requirements(excel_path, output_dir)
    stats, valid_requirements, invalid_requirements = evaluate_requirements(requirements_list, output_dir)
    generate_reports(stats, valid_requirements, invalid_requirements, output_dir)
    
    print('\n✅ 分析完成！')
    print(f'📁 输出文件位置: {os.path.relpath(output_dir, os.getcwd())}/')


if __name__ == '__main__':
    main()
