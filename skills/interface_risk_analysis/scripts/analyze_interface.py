#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
接口清单风险分析脚本
用于分析医疗信息化项目接口清单，识别潜在风险
"""

import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class RiskItem:
    """风险项数据类"""
    序号: int
    风险等级: str
    风险类型: str
    业务系统: str
    接口名称: str
    厂商: str
    对接方式: str
    当前状态: str
    风险描述: str
    应对建议: str


class InterfaceRiskAnalyzer:
    """接口风险分析器"""
    
    # 风险等级定义
    HIGH_RISK_KEYWORDS = ['待调试', '未完成', '未开始', '延期', '风险', '卡点']
    MEDIUM_RISK_KEYWORDS = ['待定', '暂缓', '排期', '商务谈判中', '待确认']
    LOW_RISK_KEYWORDS = ['联调中', '测试中', '研发中', '开发中']
    
    # 核心业务系统关键词
    CORE_SYSTEM_KEYWORDS = ['HIS', 'EMR', 'LIS', 'PACS', 'RIS', '手麻', '重症', '血透']
    
    def __init__(self, excel_path: str):
        self.excel_path = Path(excel_path)
        self.data = None
        self.risks: List[RiskItem] = []
        
    def load_excel(self) -> pd.DataFrame:
        """加载Excel文件"""
        print(f"正在读取文件: {self.excel_path}")
        
        # 读取所有sheet
        xls = pd.ExcelFile(self.excel_path)
        print(f"发现 {len(xls.sheet_names)} 个工作表: {xls.sheet_names}")
        
        # 通常接口清单在第一个sheet
        self.data = pd.read_excel(self.excel_path, sheet_name=0)
        print(f"数据行数: {len(self.data)}")
        print(f"数据列名: {list(self.data.columns)}")
        
        return self.data
    
    def analyze_risk_level(self, row: pd.Series) -> tuple:
        """分析单行数据的风险等级"""
        # 获取状态列（可能有不同的列名）
        status = self._get_column_value(row, ['状态', '接口状态', '当前状态', '进度'])
        vendor = self._get_column_value(row, ['厂商', '对接厂商', '供应商'])
        system = self._get_column_value(row, ['业务系统', '系统名称', '所属系统'])
        interface_name = self._get_column_value(row, ['接口名称', '接口', '接口描述'])
        
        status_str = str(status).lower() if pd.notna(status) else ''
        vendor_str = str(vendor) if pd.notna(vendor) else ''
        system_str = str(system) if pd.notna(system) else ''
        
        risk_level = '低'
        risk_type = []
        risk_desc = []
        
        # 判断风险等级
        if any(keyword in status_str for keyword in [k.lower() for k in self.HIGH_RISK_KEYWORDS]):
            risk_level = '高'
            risk_type.append('进度风险')
            risk_desc.append(f"状态为'{status}'，存在进度风险")
        elif any(keyword in status_str for keyword in [k.lower() for k in self.MEDIUM_RISK_KEYWORDS]):
            risk_level = '中'
            risk_type.append('进度风险')
            risk_desc.append(f"状态为'{status}'，进度存在不确定性")
        
        # 厂商风险
        if not vendor_str or vendor_str in ['nan', '待定', '无', '']:
            risk_level = '高' if risk_level != '高' else risk_level
            risk_type.append('厂商未定风险')
            risk_desc.append("对接厂商未确定")
        
        # 核心业务系统风险
        if any(core in system_str.upper() for core in self.CORE_SYSTEM_KEYWORDS):
            if risk_level == '高':
                risk_type.append('核心业务风险')
                risk_desc.append("涉及核心业务系统，影响面广")
        
        # 互联互通接口风险
        if '互联互通' in system_str or '互联互通' in str(interface_name):
            risk_type.append('互联互通接口风险')
            risk_desc.append("互联互通标准接口，需符合测评要求")
        
        if not risk_type:
            risk_type.append('正常')
            risk_desc.append("暂无明显风险")
        
        return risk_level, ' / '.join(risk_type), '；'.join(risk_desc)
    
    def _get_column_value(self, row: pd.Series, possible_names: List[str]) -> Any:
        """根据可能的列名获取值"""
        for name in possible_names:
            if name in row.index:
                return row[name]
        return None
    
    def generate_suggestion(self, risk_level: str, risk_type: str, row: pd.Series) -> str:
        """生成应对建议"""
        suggestions = []
        
        if '厂商未定' in risk_type:
            suggestions.append("尽快确定对接厂商，启动商务谈判")
        
        if '进度风险' in risk_type:
            suggestions.append("制定详细实施计划，明确时间节点和责任人")
        
        if '核心业务' in risk_type:
            suggestions.append("优先安排资源，确保核心业务系统稳定")
        
        if '互联互通' in risk_type:
            suggestions.append("对照互联互通测评标准，提前准备相关文档")
        
        if risk_level == '高':
            suggestions.append("建议升级至项目管理层重点关注")
        elif risk_level == '中':
            suggestions.append("定期跟踪进度，及时调整计划")
        
        return '；'.join(suggestions) if suggestions else "持续监控"
    
    def analyze(self) -> List[RiskItem]:
        """执行风险分析"""
        if self.data is None:
            self.load_excel()
        
        print("\n开始风险分析...")
        
        for idx, row in self.data.iterrows():
            risk_level, risk_type, risk_desc = self.analyze_risk_level(row)
            
            # 只记录中高风险
            if risk_level in ['高', '中']:
                risk_item = RiskItem(
                    序号=len(self.risks) + 1,
                    风险等级=risk_level,
                    风险类型=risk_type,
                    业务系统=self._get_column_value(row, ['业务系统', '系统名称', '所属系统']) or '未知',
                    接口名称=self._get_column_value(row, ['接口名称', '接口', '接口描述']) or '未知',
                    厂商=self._get_column_value(row, ['厂商', '对接厂商', '供应商']) or '待定',
                    对接方式=self._get_column_value(row, ['对接方式', '接口类型', '技术方案']) or '未知',
                    当前状态=self._get_column_value(row, ['状态', '接口状态', '当前状态', '进度']) or '未知',
                    风险描述=risk_desc,
                    应对建议=self.generate_suggestion(risk_level, risk_type, row)
                )
                self.risks.append(risk_item)
        
        print(f"分析完成，发现 {len(self.risks)} 个风险项")
        return self.risks
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.risks:
            self.analyze()
        
        stats = {
            '总风险数': len(self.risks),
            '高风险数': sum(1 for r in self.risks if r.风险等级 == '高'),
            '中风险数': sum(1 for r in self.risks if r.风险等级 == '中'),
            '低风险数': sum(1 for r in self.risks if r.风险等级 == '低'),
            '按类型统计': {},
            '按系统统计': {},
            '按厂商统计': {}
        }
        
        # 按类型统计
        for risk in self.risks:
            for risk_type in risk.风险类型.split(' / '):
                stats['按类型统计'][risk_type] = stats['按类型统计'].get(risk_type, 0) + 1
        
        # 按系统统计
        for risk in self.risks:
            stats['按系统统计'][risk.业务系统] = stats['按系统统计'].get(risk.业务系统, 0) + 1
        
        # 按厂商统计
        for risk in self.risks:
            stats['按厂商统计'][risk.厂商] = stats['按厂商统计'].get(risk.厂商, 0) + 1
        
        return stats
    
    def export_to_json(self, output_path: str):
        """导出风险数据为JSON"""
        data = {
            '分析时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '源文件': str(self.excel_path),
            '统计信息': self.get_statistics(),
            '风险清单': [asdict(risk) for risk in self.risks]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"数据已导出到: {output_path}")


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python analyze_interface.py <excel文件路径>")
        sys.exit(1)
    
    excel_path = sys.argv[1]
    
    # 创建分析器
    analyzer = InterfaceRiskAnalyzer(excel_path)
    
    # 执行分析
    risks = analyzer.analyze()
    
    # 打印统计
    stats = analyzer.get_statistics()
    print("\n=== 统计摘要 ===")
    print(f"总风险数: {stats['总风险数']}")
    print(f"高风险: {stats['高风险数']}")
    print(f"中风险: {stats['中风险数']}")
    
    # 导出JSON
    output_path = Path(excel_path).stem + '_风险分析.json'
    analyzer.export_to_json(output_path)


if __name__ == '__main__':
    main()
