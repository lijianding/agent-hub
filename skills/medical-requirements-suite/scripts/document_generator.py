#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗需求文档生成器
确保生成完整的文档集合，包括SRS、追溯矩阵、汇总报告（Markdown+HTML）
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Any

class DocumentGenerator:
    """文档生成器类"""
    
    # 必须生成的文档清单
    REQUIRED_DOCUMENTS = [
        {
            'type': 'SRS',
            'filename_pattern': '{requirement_id}_{requirement_name}_SRS.md',
            'description': '软件需求规格说明书',
            'required': True
        },
        {
            'type': 'trace_matrix',
            'filename_pattern': '{requirement_id}_需求追溯矩阵.tsv',
            'description': '需求追溯矩阵',
            'required': True
        },
        {
            'type': 'summary_full',
            'filename_pattern': '{requirement_id}_需求分析汇总报告.md',
            'description': '需求分析汇总报告（完整版）',
            'required': True
        },
        {
            'type': 'summary_simple',
            'filename_pattern': '{requirement_id}_需求分析汇总报告_精简版.md',
            'description': '需求分析汇总报告（精简版）',
            'required': True
        },
        {
            'type': 'summary_html',
            'filename_pattern': '{requirement_id}_需求分析汇总报告_精简版.html',
            'description': '需求分析汇总报告（HTML版）',
            'required': True  # 确保HTML版本必须生成
        }
    ]
    
    def __init__(self, output_dir: str = 'output'):
        self.output_dir = output_dir
        self.generated_files = []
        
    def generate_all_documents(self, requirement_data: Dict[str, Any], 
                               analysis_result: Dict[str, Any]) -> List[str]:
        """
        生成所有必需的文档
        
        Args:
            requirement_data: 需求数据
            analysis_result: 分析结果
            
        Returns:
            生成的文件路径列表
        """
        print("=" * 60)
        print("开始生成医疗需求文档集合")
        print("=" * 60)
        
        # 1. 生成SRS文档
        print("\n[1/5] 生成SRS文档...")
        srs_path = self._generate_srs(requirement_data, analysis_result)
        self.generated_files.append(srs_path)
        print(f"✅ SRS文档已生成: {srs_path}")
        
        # 2. 生成追溯矩阵
        print("\n[2/5] 生成需求追溯矩阵...")
        matrix_path = self._generate_trace_matrix(requirement_data, analysis_result)
        self.generated_files.append(matrix_path)
        print(f"✅ 追溯矩阵已生成: {matrix_path}")
        
        # 3. 生成汇总报告（完整版）
        print("\n[3/5] 生成汇总报告（完整版）...")
        summary_full_path = self._generate_summary_full(requirement_data, analysis_result)
        self.generated_files.append(summary_full_path)
        print(f"✅ 汇总报告（完整版）已生成: {summary_full_path}")
        
        # 4. 生成汇总报告（精简版）
        print("\n[4/5] 生成汇总报告（精简版）...")
        summary_simple_path = self._generate_summary_simple(requirement_data, analysis_result)
        self.generated_files.append(summary_simple_path)
        print(f"✅ 汇总报告（精简版）已生成: {summary_simple_path}")
        
        # 5. 生成汇总报告（HTML版）- 确保不遗漏
        print("\n[5/5] 生成汇总报告（HTML版）...")
        summary_html_path = self._generate_summary_html(requirement_data, analysis_result)
        self.generated_files.append(summary_html_path)
        print(f"✅ 汇总报告（HTML版）已生成: {summary_html_path}")
        
        # 验证所有文档
        print("\n" + "=" * 60)
        print("文档生成完成，开始验证...")
        print("=" * 60)
        self._verify_documents(requirement_data)
        
        return self.generated_files
    
    def _generate_srs(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成SRS文档"""
        # 实现SRS文档生成逻辑
        pass
    
    def _generate_trace_matrix(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成追溯矩阵"""
        # 实现追溯矩阵生成逻辑
        pass
    
    def _generate_summary_full(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成汇总报告（完整版）"""
        # 实现完整版汇总报告生成逻辑
        pass
    
    def _generate_summary_simple(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成汇总报告（精简版）"""
        # 实现精简版汇总报告生成逻辑
        pass
    
    def _generate_summary_html(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成汇总报告（HTML版）"""
        # 实现HTML版汇总报告生成逻辑
        # 这是容易遗漏的部分，需要特别注意
        pass
    
    def _verify_documents(self, requirement_data: Dict) -> bool:
        """
        验证所有必需文档是否都已生成
        
        Returns:
            是否全部生成成功
        """
        requirement_id = requirement_data.get('id', 'UNKNOWN')
        requirement_name = requirement_data.get('name', 'Unknown')
        
        all_passed = True
        
        print("\n文档验证清单:")
        print("-" * 60)
        
        for doc_config in self.REQUIRED_DOCUMENTS:
            filename = doc_config['filename_pattern'].format(
                requirement_id=requirement_id,
                requirement_name=requirement_name
            )
            filepath = os.path.join(self.output_dir, filename)
            exists = os.path.exists(filepath)
            
            status = "✅ 已生成" if exists else "❌ 缺失"
            required_mark = "【必须】" if doc_config['required'] else "【可选】"
            
            print(f"{status} {required_mark} {doc_config['description']}")
            print(f"       文件: {filename}")
            
            if doc_config['required'] and not exists:
                all_passed = False
                print(f"       ⚠️ 警告: 必需文档缺失!")
        
        print("-" * 60)
        
        if all_passed:
            print("\n✅ 所有必需文档已成功生成!")
        else:
            print("\n❌ 部分必需文档缺失，请检查生成过程!")
            
        return all_passed
    
    def get_generation_report(self) -> Dict[str, Any]:
        """获取生成报告"""
        return {
            'generated_files': self.generated_files,
            'total_count': len(self.generated_files),
            'timestamp': datetime.now().isoformat(),
            'output_dir': self.output_dir
        }


def main():
    """主函数 - 示例用法"""
    # 示例需求数据
    requirement_data = {
        'id': 'CDSS-001',
        'name': 'CDSS任务列表与图形化规则编辑器',
        'description': '深度结合CDSS生成任务列表指导医生...',
        'priority': 'P0'
    }
    
    analysis_result = {
        'rationality_score': 0.94,
        'compliance_rate': 1.0,
        'match_score': 0.55,
        'decision': '合理 - 新增开发'
    }
    
    # 创建生成器并生成所有文档
    generator = DocumentGenerator(output_dir='output')
    generated_files = generator.generate_all_documents(requirement_data, analysis_result)
    
    # 打印生成报告
    report = generator.get_generation_report()
    print("\n" + "=" * 60)
    print("文档生成报告")
    print("=" * 60)
    print(f"生成时间: {report['timestamp']}")
    print(f"输出目录: {report['output_dir']}")
    print(f"生成数量: {report['total_count']}")
    print("\n生成文件列表:")
    for i, filepath in enumerate(report['generated_files'], 1):
        print(f"  {i}. {filepath}")


if __name__ == '__main__':
    main()
