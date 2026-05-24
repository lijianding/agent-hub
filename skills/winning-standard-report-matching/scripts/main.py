#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinNing 标准报表匹配分析器
主程序入口

功能：
1. 连接PostgreSQL数据库获取指标维度数据
2. 分析报表调研内容
3. 验证指标和维度的支持情况
4. 生成分析报告
"""

import sys
import os
from datetime import datetime
from typing import List, Dict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_connector import DatabaseConnector, get_default_config
from utils import (
    IndicatorDimensionMatcher,
    build_indicator_dimension_map,
    save_to_json
)


class ReportAnalyzer:
    """报表分析器"""
    
    def __init__(self, db_config: Dict = None):
        """
        初始化报表分析器
        
        Args:
            db_config: 数据库配置，如果为None则使用默认配置
        """
        self.db_config = db_config or get_default_config()
        self.db_connector = None
        self.matcher = None
        self.indicator_dim_map = {}
        
    def initialize(self) -> bool:
        """
        初始化分析器：连接数据库并加载数据
        
        Returns:
            初始化是否成功
        """
        try:
            self.db_connector = DatabaseConnector(self.db_config)
            if not self.db_connector.connect():
                return False
            
            relations = self.db_connector.get_indicator_dimension_relations()
            self.indicator_dim_map = build_indicator_dimension_map(relations)
            
            self.matcher = IndicatorDimensionMatcher(self.indicator_dim_map)
            
            print(f"✓ 初始化成功：加载 {len(self.indicator_dim_map)} 个指标")
            return True
        except Exception as e:
            print(f"✗ 初始化失败: {e}")
            return False
    
    def analyze_report(self, report: Dict) -> Dict:
        """
        分析单个报表
        
        Args:
            report: 报表信息字典
                {
                    'name': '报表名称',
                    'scene': '业务场景',
                    'filter': '筛选条件',
                    'indicators': ['指标1', '指标2'],
                    'dimensions': ['维度1', '维度2']
                }
                
        Returns:
            分析结果字典
        """
        result = {
            'name': report['name'],
            'scene': report.get('scene', ''),
            'filter': report.get('filter', ''),
            'analysis': [],
            'unsupported_indicators': [],
            'unsupported_dimensions': [],
            'unsupported_relations': []
        }
        
        for survey_ind in report['indicators']:
            for survey_dim in report['dimensions']:
                std_ind, fact_table, ind_supported = self.matcher.find_indicator(survey_ind)
                std_dim, dim_supported = self.matcher.find_dimension(survey_dim)
                
                relation_supported = False
                if ind_supported and dim_supported:
                    relation_supported = self.matcher.check_indicator_dimension_relation(
                        std_ind, std_dim
                    )
                
                if not ind_supported:
                    result['unsupported_indicators'].append({
                        'indicator': survey_ind,
                        'reason': '数据库中无匹配指标'
                    })
                
                if not dim_supported:
                    result['unsupported_dimensions'].append({
                        'dimension': survey_dim,
                        'reason': '数据库中无匹配维度'
                    })
                
                if ind_supported and dim_supported and not relation_supported:
                    result['unsupported_relations'].append({
                        'indicator': survey_ind,
                        'dimension': survey_dim,
                        'reason': '该指标不支持此维度'
                    })
                
                result['analysis'].append({
                    'survey_indicator': survey_ind,
                    'standard_indicator': std_ind or '-',
                    'survey_dimension': survey_dim,
                    'standard_dimension': std_dim or '-',
                    'indicator_supported': ind_supported,
                    'dimension_supported': dim_supported,
                    'relation_supported': relation_supported
                })
        
        return result
    
    def analyze_reports(self, reports: List[Dict]) -> List[Dict]:
        """
        分析多个报表
        
        Args:
            reports: 报表列表
            
        Returns:
            分析结果列表
        """
        results = []
        for i, report in enumerate(reports, 1):
            print(f"正在分析报表 {i}/{len(reports)}: {report['name']}")
            result = self.analyze_report(report)
            results.append(result)
        return results
    
    def generate_markdown_report(self, results: List[Dict], output_path: str):
        """
        生成Markdown格式的分析报告
        
        Args:
            results: 分析结果列表
            output_path: 输出文件路径
        """
        output = []
        output.append("# 报表分析结果")
        output.append("")
        output.append(f"**分析日期**：{datetime.now().strftime('%Y-%m-%d')}")
        output.append(f"**数据来源**：PostgreSQL数据库 ({self.db_config['database']}.{self.db_config['schema']})")
        output.append("")
        output.append("---")
        output.append("")
        
        all_unsupported_indicators = []
        all_unsupported_dimensions = []
        all_unsupported_relations = []
        
        for result in results:
            output.append(f"## 报表：{result['name']}")
            output.append("")
            output.append("**调研内容**：")
            output.append(f"- 业务场景：{result['scene']}")
            if result['filter']:
                output.append(f"- 筛选条件：{result['filter']}")
            output.append("")
            output.append("**指标维度分析**：")
            output.append("")
            output.append("| 调研指标 | 标准指标名称 | 调研维度 | 标准维度名称 | 指标支持状态 | 维度支持状态 | 指标维度关系 |")
            output.append("|---------|-------------|---------|-------------|-------------|-------------|-------------|")
            
            for analysis in result['analysis']:
                ind_status = "✅ 支持" if analysis['indicator_supported'] else "❌ 不支持"
                dim_status = "✅ 支持" if analysis['dimension_supported'] else "❌ 不支持"
                rel_status = "✅ 支持" if analysis['relation_supported'] else (
                    "❌ 不支持" if analysis['indicator_supported'] and analysis['dimension_supported'] else "-"
                )
                
                output.append(
                    f"| {analysis['survey_indicator']} | {analysis['standard_indicator']} | "
                    f"{analysis['survey_dimension']} | {analysis['standard_dimension']} | "
                    f"{ind_status} | {dim_status} | {rel_status} |"
                )
            
            output.append("")
            output.append("---")
            output.append("")
            
            all_unsupported_indicators.extend([
                {'report': result['name'], **item}
                for item in result['unsupported_indicators']
            ])
            all_unsupported_dimensions.extend([
                {'report': result['name'], **item}
                for item in result['unsupported_dimensions']
            ])
            all_unsupported_relations.extend([
                {'report': result['name'], **item}
                for item in result['unsupported_relations']
            ])
        
        output.append("## 不支持的指标汇总")
        output.append("")
        output.append("| 报表名称 | 调研指标 | 说明 |")
        output.append("|---------|---------|------|")
        for item in all_unsupported_indicators:
            output.append(f"| {item['report']} | {item['indicator']} | {item['reason']} |")
        
        output.append("")
        output.append("## 不支持的维度汇总")
        output.append("")
        output.append("| 报表名称 | 调研维度 | 说明 |")
        output.append("|---------|---------|------|")
        for item in all_unsupported_dimensions:
            output.append(f"| {item['report']} | {item['dimension']} | {item['reason']} |")
        
        output.append("")
        output.append("## 指标维度关系不支持汇总")
        output.append("")
        output.append("| 报表名称 | 指标 | 维度 | 说明 |")
        output.append("|---------|------|------|------|")
        for item in all_unsupported_relations:
            output.append(f"| {item['report']} | {item['indicator']} | {item['dimension']} | {item['reason']} |")
        
        report_content = "\n".join(output)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"✓ 分析报告已保存到: {output_path}")
    
    def cleanup(self):
        """清理资源"""
        if self.db_connector:
            self.db_connector.disconnect()


def main():
    """主函数"""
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
    
    analyzer = ReportAnalyzer()
    
    try:
        if not analyzer.initialize():
            print("初始化失败，程序退出")
            return 1
        
        results = analyzer.analyze_reports(reports)
        
        output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, '报表分析结果.md')
        
        analyzer.generate_markdown_report(results, output_path)
        
        print("\n分析完成！")
        return 0
        
    except Exception as e:
        print(f"程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        analyzer.cleanup()


if __name__ == "__main__":
    sys.exit(main())
