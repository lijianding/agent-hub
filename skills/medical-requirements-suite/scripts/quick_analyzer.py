#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗需求快速分析器
当用户输入包含特定关键词时，仅输出HTML格式的汇总报告

触发关键词：
- "快速分析"
- "简要说明"
- "需求概述"
- "简单分析"
- "快速评估"
- "简要分析"

V2.5 更新：
- 精简版标题改为标准版
- 生成后自动打开浏览器展示结果
"""

import re
import os
import webbrowser
from typing import Dict, List, Any, Optional
from datetime import datetime


class QuickAnalyzer:
    """快速分析器类"""
    
    # 快速分析模式触发关键词
    QUICK_ANALYSIS_KEYWORDS = [
        '快速分析',
        '简要说明',
        '需求概述',
        '简单分析',
        '快速评估',
        '简要分析'
    ]
    
    def __init__(self):
        self.is_quick_mode = False
        self.detected_keyword = None
    
    def check_quick_mode(self, user_input: str) -> bool:
        """
        检查是否触发快速分析模式
        
        Args:
            user_input: 用户输入文本
            
        Returns:
            是否触发快速分析模式
        """
        for keyword in self.QUICK_ANALYSIS_KEYWORDS:
            if keyword in user_input:
                self.is_quick_mode = True
                self.detected_keyword = keyword
                return True
        
        self.is_quick_mode = False
        self.detected_keyword = None
        return False
    
    def get_analysis_mode(self) -> str:
        """获取当前分析模式"""
        if self.is_quick_mode:
            return f"快速分析模式（触发词：{self.detected_keyword}）"
        return "标准分析模式"
    
    def generate_documents(self, requirement_data: Dict[str, Any], 
                          analysis_result: Dict[str, Any]) -> List[str]:
        """
        根据分析模式生成相应文档
        
        Args:
            requirement_data: 需求数据
            analysis_result: 分析结果
            
        Returns:
            生成的文件路径列表
        """
        if self.is_quick_mode:
            return self._generate_quick_mode_documents(requirement_data, analysis_result)
        else:
            return self._generate_standard_mode_documents(requirement_data, analysis_result)
    
    def _generate_quick_mode_documents(self, requirement_data: Dict, 
                                       analysis_result: Dict) -> List[str]:
        """
        快速分析模式：仅生成HTML汇总报告
        
        Args:
            requirement_data: 需求数据
            analysis_result: 分析结果
            
        Returns:
            生成的文件路径列表
        """
        print("=" * 60)
        print("【快速分析模式】仅生成HTML汇总报告")
        print("=" * 60)
        print(f"\n检测到触发关键词：{self.detected_keyword}")
        print("跳过SRS文档、追溯矩阵、完整版汇总报告的生成")
        print("直接生成HTML格式报告...\n")
        
        # 仅生成HTML版
        html_path = self._generate_html_summary(requirement_data, analysis_result)
        
        print(f"✅ HTML汇总报告已生成: {html_path}")
        
        # 自动打开浏览器
        self._open_in_browser(html_path)
        
        print("\n快速分析完成！")
        
        return [html_path]
    
    def _open_in_browser(self, file_path: str):
        """
        使用默认浏览器打开HTML文件
        
        Args:
            file_path: HTML文件路径
        """
        try:
            # 转换为绝对路径
            abs_path = os.path.abspath(file_path)
            # 添加file://协议
            file_url = f"file://{abs_path}"
            
            print(f"\n🌐 正在打开浏览器展示结果...")
            webbrowser.open(file_url, new=2)  # new=2表示在新标签页打开
            print(f"✅ 已在浏览器中打开: {file_url}")
        except Exception as e:
            print(f"⚠️ 自动打开浏览器失败: {e}")
            print(f"请手动打开文件: {file_path}")
    
    def _generate_standard_mode_documents(self, requirement_data: Dict, 
                                          analysis_result: Dict) -> List[str]:
        """
        标准分析模式：生成全部5份文档
        
        Args:
            requirement_data: 需求数据
            analysis_result: 分析结果
            
        Returns:
            生成的文件路径列表
        """
        print("=" * 60)
        print("【标准分析模式】生成完整文档集合")
        print("=" * 60)
        
        generated_files = []
        
        # 1. 生成SRS文档
        print("\n[1/5] 生成SRS文档...")
        srs_path = self._generate_srs(requirement_data, analysis_result)
        generated_files.append(srs_path)
        print(f"✅ SRS文档已生成: {srs_path}")
        
        # 2. 生成追溯矩阵
        print("\n[2/5] 生成需求追溯矩阵...")
        matrix_path = self._generate_trace_matrix(requirement_data, analysis_result)
        generated_files.append(matrix_path)
        print(f"✅ 追溯矩阵已生成: {matrix_path}")
        
        # 3. 生成汇总报告（完整版）
        print("\n[3/5] 生成汇总报告（完整版）...")
        summary_full_path = self._generate_summary_full(requirement_data, analysis_result)
        generated_files.append(summary_full_path)
        print(f"✅ 汇总报告（完整版）已生成: {summary_full_path}")
        
        # 4. 生成汇总报告（精简版）
        print("\n[4/5] 生成汇总报告（精简版）...")
        summary_simple_path = self._generate_summary_simple(requirement_data, analysis_result)
        generated_files.append(summary_simple_path)
        print(f"✅ 汇总报告（精简版）已生成: {summary_simple_path}")
        
        # 5. 生成汇总报告（HTML版）
        print("\n[5/5] 生成汇总报告（HTML版）...")
        summary_html_path = self._generate_html_summary(requirement_data, analysis_result)
        generated_files.append(summary_html_path)
        print(f"✅ 汇总报告（HTML版）已生成: {summary_html_path}")
        
        # 自动打开HTML版本
        self._open_in_browser(summary_html_path)
        
        print("\n" + "=" * 60)
        print("标准分析完成！")
        print("=" * 60)
        
        return generated_files
    
    def _generate_srs(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成SRS文档"""
        requirement_id = requirement_data.get('id', 'UNKNOWN')
        return f"output/{requirement_id}_SRS.md"
    
    def _generate_trace_matrix(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成追溯矩阵"""
        requirement_id = requirement_data.get('id', 'UNKNOWN')
        return f"output/{requirement_id}_需求追溯矩阵.tsv"
    
    def _generate_summary_full(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成汇总报告（完整版）"""
        requirement_id = requirement_data.get('id', 'UNKNOWN')
        return f"output/{requirement_id}_需求分析汇总报告.md"
    
    def _generate_summary_simple(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成汇总报告（精简版）"""
        requirement_id = requirement_data.get('id', 'UNKNOWN')
        return f"output/{requirement_id}_需求分析汇总报告_精简版.md"
    
    def _generate_html_summary(self, requirement_data: Dict, analysis_result: Dict) -> str:
        """生成汇总报告（HTML版）"""
        requirement_id = requirement_data.get('id', 'UNKNOWN')
        # V2.5: 去除"精简版"字样
        return f"output/{requirement_id}_需求分析汇总报告.html"


def main():
    """主函数 - 示例用法"""
    
    # 示例1：标准模式输入
    standard_input = """
    需求背景：门急诊输液存在打狂犬疫苗和皮试业务
    需求详细描述：打狂犬疫苗、皮试患者，在大屏上显示倒计时
    """
    
    # 示例2：快速分析模式输入
    quick_input = """
    快速分析：门急诊输液大屏倒计时功能
    需求概述：狂犬疫苗观察30分钟，皮试20分钟，大屏显示倒计时
    """
    
    analyzer = QuickAnalyzer()
    
    print("示例1：标准模式")
    print("-" * 60)
    if analyzer.check_quick_mode(standard_input):
        print(f"模式：{analyzer.get_analysis_mode()}")
    else:
        print(f"模式：{analyzer.get_analysis_mode()}")
    
    print("\n" + "=" * 60)
    print("\n示例2：快速分析模式")
    print("-" * 60)
    if analyzer.check_quick_mode(quick_input):
        print(f"模式：{analyzer.get_analysis_mode()}")
        print("\n将仅生成HTML汇总报告！")
    else:
        print(f"模式：{analyzer.get_analysis_mode()}")


if __name__ == '__main__':
    main()
