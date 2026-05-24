#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
提供指标维度匹配和分析相关的工具函数
"""

from typing import Dict, List, Set, Tuple, Optional
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IndicatorDimensionMatcher:
    """指标维度匹配器"""
    
    def __init__(self, indicator_dim_map: Dict):
        """
        初始化匹配器
        
        Args:
            indicator_dim_map: 指标-维度关系字典
                {
                    '指标名称': {
                        'fact_table': '事实表名',
                        'dimensions': [('维度字段', '维度表'), ...]
                    }
                }
        """
        self.indicator_dim_map = indicator_dim_map
        self.indicator_mapping = self._build_indicator_mapping()
        self.dimension_mapping = self._build_dimension_mapping()
    
    def _build_indicator_mapping(self) -> Dict[str, List[str]]:
        """
        构建指标名称映射表
        
        Returns:
            指标映射字典
        """
        return {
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
    
    def _build_dimension_mapping(self) -> Dict[str, List[str]]:
        """
        构建维度名称映射表
        
        Returns:
            维度映射字典
        """
        return {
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
    
    def find_indicator(self, survey_indicator: str) -> Tuple[Optional[str], Optional[str], bool]:
        """
        查找指标匹配
        
        Args:
            survey_indicator: 调研指标名称
            
        Returns:
            (标准指标名称, 事实表名, 是否支持)
        """
        if survey_indicator in self.indicator_dim_map:
            return (
                survey_indicator,
                self.indicator_dim_map[survey_indicator]['fact_table'],
                True
            )
        
        if survey_indicator in self.indicator_mapping:
            for mapped_name in self.indicator_mapping[survey_indicator]:
                if mapped_name in self.indicator_dim_map:
                    return (
                        mapped_name,
                        self.indicator_dim_map[mapped_name]['fact_table'],
                        True
                    )
        
        return None, None, False
    
    def find_dimension(self, survey_dimension: str) -> Tuple[Optional[str], bool]:
        """
        查找维度匹配
        
        Args:
            survey_dimension: 调研维度名称
            
        Returns:
            (标准维度名称, 是否支持)
        """
        if survey_dimension in self.dimension_mapping:
            for mapped_name in self.dimension_mapping[survey_dimension]:
                return mapped_name, True
        return None, False
    
    def check_indicator_dimension_relation(
        self, 
        indicator: str, 
        dimension_field: str
    ) -> bool:
        """
        检查指标是否支持维度
        
        Args:
            indicator: 指标名称
            dimension_field: 维度字段名
            
        Returns:
            是否支持
        """
        if indicator in self.indicator_dim_map:
            for dim in self.indicator_dim_map[indicator]['dimensions']:
                if dim[0] == dimension_field:
                    return True
        return False


def build_indicator_dimension_map(relations: List[Tuple]) -> Dict:
    """
    构建指标-维度关系字典
    
    Args:
        relations: 关系列表 [(指标名称, 事实表, 维度字段, 维度表), ...]
        
    Returns:
        指标-维度关系字典
    """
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
    
    for ind in indicator_dim_map:
        indicator_dim_map[ind]['dimensions'] = list(indicator_dim_map[ind]['dimensions'])
    
    return indicator_dim_map


def save_to_json(data: Dict, filepath: str):
    """
    保存数据到JSON文件
    
    Args:
        data: 要保存的数据
        filepath: 文件路径
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info(f"数据已保存到: {filepath}")


def load_from_json(filepath: str) -> Dict:
    """
    从JSON文件加载数据
    
    Args:
        filepath: 文件路径
        
    Returns:
        加载的数据
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    logger.info(f"数据已从 {filepath} 加载")
    return data
