#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成Word格式的项目日报
"""

import pandas as pd
import docx
from docx.shared import Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from datetime import datetime
import json
import os
import tempfile

# 检测操作系统和可用的嵌入方法
import platform

# 检测操作系统
OS_TYPE = platform.system()
print(f"当前操作系统: {OS_TYPE}")

# 尝试导入win32com.client用于Windows平台的嵌入
try:
    import win32com.client
    import pythoncom
    HAS_WIN32COM = True
except ImportError:
    HAS_WIN32COM = False

# 检测是否为macOS
IS_MACOS = OS_TYPE == 'Darwin'
print(f"是否为macOS: {IS_MACOS}")

class WordReportGenerator:
    def __init__(self, excel_file, special_note=""):
        # 处理相对路径
        if excel_file.startswith('../../'):
            self.excel_file = os.path.join(os.path.dirname(__file__), '..', '..', excel_file[6:])
        else:
            self.excel_file = excel_file
        self.special_note = special_note
        self.today = datetime.now().strftime('%Y-%m-%d')
        self.df = None
        self.threshold_df = None  # 阈值sheet页数据
        self.module_to_category_map = {}  # 模块到条线的映射
        self.fields = {
            'task_content': None,
            'status': None,
            'create_time': None,
            'complete_time': None,
            'plan_complete_time': None,
            'priority': None,
            'category': None,
            'remark': None,
            'reporter': None,
            'owner': None
        }
        self.priority_keywords = {
            'S': ['系统核心功能', '上线阻塞点', '院方必须确认', '患者数据', '医保接口', '诊疗流程', '系统崩溃风险', '影响业务正常运行', '必须今日完成'],
            'A': ['辅助功能', '非阻塞配置', '医生培训', '护士操作', '报表配置', '用户体验', '协作完成', '需跨部门配合', '影响局部功能'],
            'B': ['文档整理', '记录归档', '非核心测试', '后续优化', '数据核对（非关键数据）', '会议纪要', '进度同步', '普通沟通事项'],
            'C': ['其他事项', '常规维护', '临时任务', '低优先级任务']
        }
        self.category_keywords = {
            '系统部署条线': ['系统安装', '部署', '服务器配置', '环境搭建', '软件安装', '系统启动', '部署调试'],
            '数据处理条线': ['数据迁移', '数据导入', '数据核对', '患者数据', '医保数据', '数据清洗', '数据验证', '数据补录'],
            '培训指导条线': ['医生培训', '护士培训', '院方操作培训', '使用指导', '操作演示', '培训文档', '培训考核'],
            '配置调试条线': ['参数配置', '功能调试', '模块配置', '接口调试', '流程配置', '规则配置', '权限配置', '菜单配置'],
            '问题处理条线': ['问题修复', '故障排除', 'bug处理', '异常解决', '报错处理', '故障修复']
        }
    
    def load_excel(self):
        """加载Excel文件"""
        try:
            # 猴子补丁：修复DataValidation的问题
            from openpyxl.worksheet.datavalidation import DataValidation
            original_init = DataValidation.__init__
            
            def patched_init(self, *args, **kwargs):
                # 移除id参数
                if 'id' in kwargs:
                    del kwargs['id']
                original_init(self, *args, **kwargs)
            
            DataValidation.__init__ = patched_init
            
            # 读取'工作底稿'工作表
            self.df = pd.read_excel(self.excel_file, sheet_name='工作底稿')
            
            # 尝试读取'阈值'工作表
            try:
                self.threshold_df = pd.read_excel(self.excel_file, sheet_name='阈值')
                print("✅ 加载阈值工作表成功")
                # 解析模块到条线的映射
                self.parse_module_mapping()
            except Exception as e2:
                print(f"加载阈值工作表失败: {e2}")
                print("使用默认的模块到条线映射")
            
            print("✅ 加载Excel文件成功")
            return True
        except Exception as e:
            print(f"加载Excel文件失败: {e}")
            # 尝试使用openpyxl的只读模式
            print("尝试使用openpyxl只读模式加载...")
            try:
                from openpyxl import load_workbook
                wb = load_workbook(self.excel_file, read_only=True, data_only=True)
                
                # 读取'工作底稿'工作表
                ws = wb['工作底稿']
                # 手动读取数据
                data = []
                headers = []
                for row_idx, row in enumerate(ws.iter_rows()):
                    row_data = []
                    for cell in row:
                        row_data.append(cell.value)
                    if row_idx == 0:
                        headers = row_data
                    else:
                        data.append(row_data)
                # 创建DataFrame
                self.df = pd.DataFrame(data, columns=headers)
                
                # 尝试读取'阈值'工作表
                try:
                    if '阈值' in wb.sheetnames:
                        ws_threshold = wb['阈值']
                        # 手动读取阈值数据
                        threshold_data = []
                        threshold_headers = []
                        for row_idx, row in enumerate(ws_threshold.iter_rows()):
                            row_data = []
                            for cell in row:
                                row_data.append(cell.value)
                            if row_idx == 0:
                                threshold_headers = row_data
                            else:
                                threshold_data.append(row_data)
                        # 创建阈值DataFrame
                        self.threshold_df = pd.DataFrame(threshold_data, columns=threshold_headers)
                        print("✅ 使用openpyxl加载阈值工作表成功")
                        # 解析模块到条线的映射
                        self.parse_module_mapping()
                except Exception as e2:
                    print(f"使用openpyxl加载阈值工作表失败: {e2}")
                    print("使用默认的模块到条线映射")
                
                print("✅ 使用openpyxl只读模式加载成功")
                return True
            except Exception as e3:
                print(f"使用openpyxl只读模式加载也失败: {e3}")
                return False
    
    def identify_fields(self):
        """识别表头字段"""
        if self.df is None:
            return False
        
        # 获取所有列名，并预处理（移除换行符和多余空格）
        raw_columns = self.df.columns.tolist()
        processed_columns = []
        column_map = {}
        
        for col in raw_columns:
            processed_col = str(col).replace('\n', '').replace('\r', '').strip()
            processed_columns.append(processed_col)
            column_map[processed_col] = col
        
        # 任务内容字段
        task_content_keywords = ['任务名称', '工作事项', '事项描述', '任务详情', '工作内容', '问题描述']
        for processed_col, raw_col in column_map.items():
            for keyword in task_content_keywords:
                if keyword in processed_col:
                    self.fields['task_content'] = raw_col
                    break
            if self.fields['task_content']:
                break
        
        # 状态字段
        status_keywords = ['进度', '完成情况', '状态', '任务状态', '当前进度', '底稿状态']
        for processed_col, raw_col in column_map.items():
            for keyword in status_keywords:
                if keyword in processed_col:
                    self.fields['status'] = raw_col
                    break
            if self.fields['status']:
                break
        
        # 时间字段
        time_keywords = {
            'create_time': ['创建时间', '新增日期', '提出日期', '登记时间'],
            'complete_time': ['完成时间', '计划完成时间', '截止时间', '开发实际完成日期', '实际升级完成日期', '关闭日期', '关闭时间'],
            'plan_complete_time': ['计划完成时间', '开发计划完成日期', '计划升级完成日期']
        }
        # 识别所有可能的完成时间字段
        self.complete_time_fields = []
        for processed_col, raw_col in column_map.items():
            # 精确匹配原有关键词
            exact_match = False
            for keyword in time_keywords['complete_time']:
                if keyword in processed_col:
                    self.complete_time_fields.append(raw_col)
                    exact_match = True
                    break
            # 模糊匹配：包含"实际"和"完成"
            if not exact_match and '实际' in processed_col and '完成' in processed_col:
                self.complete_time_fields.append(raw_col)
            # 模糊匹配：包含"实际"和"关闭"
            if not exact_match and '实际' in processed_col and '关闭' in processed_col:
                self.complete_time_fields.append(raw_col)
            # 模糊匹配：包含"实施"和"完成"
            if not exact_match and '实施' in processed_col and '完成' in processed_col:
                self.complete_time_fields.append(raw_col)
            # 模糊匹配：包含"实施"和"关闭"
            if not exact_match and '实施' in processed_col and '关闭' in processed_col:
                self.complete_time_fields.append(raw_col)
        
        # 识别所有可能的计划完成时间字段（模糊匹配：包含"计划"和"完成"）
        self.plan_complete_time_fields = []
        for processed_col, raw_col in column_map.items():
            # 精确匹配原有关键词
            exact_match = False
            for keyword in time_keywords['plan_complete_time']:
                if keyword in processed_col:
                    self.plan_complete_time_fields.append(raw_col)
                    exact_match = True
                    break
            # 模糊匹配：包含"计划"和"完成"
            if not exact_match and '计划' in processed_col and '完成' in processed_col:
                self.plan_complete_time_fields.append(raw_col)
        
        # 识别主要字段
        for time_type, keywords in time_keywords.items():
            for processed_col, raw_col in column_map.items():
                # 精确匹配
                for keyword in keywords:
                    if keyword in processed_col:
                        self.fields[time_type] = raw_col
                        break
                # 如果还没找到，使用模糊匹配
                if not self.fields.get(time_type):
                    if time_type == 'complete_time' and '实际' in processed_col and '完成' in processed_col:
                        self.fields[time_type] = raw_col
                    elif time_type == 'plan_complete_time' and '计划' in processed_col and '完成' in processed_col:
                        self.fields[time_type] = raw_col
                if self.fields[time_type]:
                    break
        
        # 如果完成时间字段仍未设置，但有识别到的完成时间字段列表，使用第一个
        if not self.fields['complete_time'] and self.complete_time_fields:
            self.fields['complete_time'] = self.complete_time_fields[0]
        
        # 优先级字段
        priority_keywords = ['优先级', '重要级', 'Prio', '优先级等级', '任务级别', '问题优先级']
        for processed_col, raw_col in column_map.items():
            for keyword in priority_keywords:
                if keyword in processed_col:
                    self.fields['priority'] = raw_col
                    break
            if self.fields['priority']:
                break
        
        # 条线分类字段
        category_keywords = ['条线', '任务分类', '工作模块', '模块名称', '分类', '模块', '专班']
        for processed_col, raw_col in column_map.items():
            for keyword in category_keywords:
                if keyword in processed_col:
                    self.fields['category'] = raw_col
                    break
            if self.fields['category']:
                break
        
        # 提出人字段 - 优先识别"提出人"列
        reporter_keywords = ['提出人']
        # 首先专门搜索"提出人"列
        for processed_col, raw_col in column_map.items():
            if '提出人' in processed_col:
                self.fields['reporter'] = raw_col
                break
        
        # 如果没找到，再搜索其他关键词
        if not self.fields['reporter']:
            other_reporter_keywords = ['申请人', '提交人', '创建人', '登记人', '接收人']
            for processed_col, raw_col in column_map.items():
                for keyword in other_reporter_keywords:
                    if keyword in processed_col:
                        self.fields['reporter'] = raw_col
                        break
                if self.fields['reporter']:
                    break
        
        # 责任人字段
        owner_keywords = ['交付责任人', '责任人', '负责人', '处理人', '执行人']
        for processed_col, raw_col in column_map.items():
            for keyword in owner_keywords:
                if keyword in processed_col:
                    self.fields['owner'] = raw_col
                    break
            if self.fields['owner']:
                break
        
        # 备注/问题字段
        remark_keywords = ['备注', '问题描述', '需配合事项', '院方需求', '待处理事项', '测试备注', '解决方案及跟踪记录']
        for processed_col, raw_col in column_map.items():
            for keyword in remark_keywords:
                if keyword in processed_col:
                    self.fields['remark'] = raw_col
                    break
            if self.fields['remark']:
                break
        
        # 检查必选字段
        if not self.fields['task_content']:
            print("请补充Excel中'任务内容'相关列（如任务名称/工作事项），否则无法生成日报")
            return False
        
        # 添加字段识别日志
        print(f"=== 字段识别结果 ===")
        print(f"任务内容字段: {self.fields['task_content']}")
        print(f"状态字段: {self.fields['status']}")
        print(f"创建时间字段: {self.fields['create_time']}")
        print(f"完成时间字段: {self.fields['complete_time']}")
        if self.complete_time_fields:
            print(f"识别到的所有完成时间字段: {', '.join(self.complete_time_fields)}")
        print(f"计划完成时间字段: {self.fields['plan_complete_time']}")
        if hasattr(self, 'plan_complete_time_fields') and self.plan_complete_time_fields:
            print(f"识别到的所有计划完成时间字段: {', '.join(self.plan_complete_time_fields)}")
        print(f"优先级字段: {self.fields['priority']}")
        print(f"分类字段: {self.fields['category']}")
        print(f"提出人字段: {self.fields['reporter']}")
        print(f"责任人字段: {self.fields.get('owner', '未识别')}")
        print(f"备注字段: {self.fields['remark']}")
        
        return True
    
    def get_priority(self, task_content):
        """根据任务内容判断优先级"""
        for level, keywords in self.priority_keywords.items():
            for keyword in keywords:
                if keyword in task_content:
                    return level
        return 'B'  # 默认B级
    
    def parse_module_mapping(self):
        """解析阈值工作表中的模块到条线的映射关系"""
        print("=== 解析模块到条线的映射 ===")
        
        # 重置映射表
        self.module_to_category_map = {}
        
        # 检查阈值工作表是否存在
        if self.threshold_df is None:
            print("阈值工作表不存在，使用默认映射")
            return
        
        # 打印阈值工作表的前20行，查看结构
        print("阈值工作表前20行:")
        print(self.threshold_df.head(20))
        
        # 遍历阈值工作表，寻找类别为'专班'的行
        team_rows = self.threshold_df[self.threshold_df['类别'].astype(str).str.contains('专班', na=False)]
        print(f"找到 {len(team_rows)} 行类别为'专班'的记录")
        
        if not team_rows.empty:
            # 遍历每个专班记录
            for _, row in team_rows.iterrows():
                category_option = row.get('分类选项')
                option_explanation = row.get('选项解释和要求')
                
                if pd.notna(category_option) and pd.notna(option_explanation):
                    team_name = str(category_option).strip()
                    modules_str = str(option_explanation).strip()
                    
                    print(f"处理专班: {team_name}")
                    print(f"包含模块: {modules_str}")
                    
                    # 分割模块列表
                    modules = [module.strip() for module in modules_str.split('、')]
                    print(f"分割后得到 {len(modules)} 个模块")
                    
                    # 为每个模块创建映射
                    for module in modules:
                        if module:
                            self.module_to_category_map[module] = team_name
                            # 添加一些常见的系统后缀
                            if not module.endswith('系统'):
                                self.module_to_category_map[f"{module}系统"] = team_name
                            if not module.endswith('站'):
                                self.module_to_category_map[f"{module}站"] = team_name
                    
                    print(f"为 {team_name} 专班添加了 {len(modules)} 个模块映射")
        
        # 添加一些常见的模块变体作为默认映射（仅当阈值工作表中没有对应映射时使用）
        additional_variants = {
            '挂号收费系统': 'HIS专班组',
            '门诊收费系统': 'HIS专班组',
            '住院收费系统': 'HIS专班组',
            '药房药库': 'HIS专班组',
            '医技确费系统': 'HIS专班组',
            '自助机系统': 'HIS专班组',
            '门急诊医生站': '门急诊专班组',
            '急诊医生站': '门急诊专班组',
            '门诊医生站': '门急诊专班组',
            '急诊护士站': '门急诊专班组',
            '门诊护士站': '护理专班组',
            '住院医生站': '住院专班组',
            '住院病历': '住院专班组',
            '病历质控': '住院专班组',
            '病区护士站': '护理专班组',
            '护士文书': '护理专班组',
            '移动护理': '护理专班组',
            '护理管理': '护理专班组',
            '手麻': '护理专班组',
            '重症': '护理专班组',
            'ESB': '平台专班组',
            'MDM': '平台专班组',
            'EPMI': '平台专班组',
            '单点登录': '平台专班组',
            'CDR': '平台专班组',
            '患者360': '平台专班组',
            'ODR': '平台专班组',
            'BI': '平台专班组',
            'CDSS': '平台专班组',
            '医务': '配套专班组',
            '病案': '配套专班组',
            '康复': '配套专班组',
            '高压氧': '配套专班组',
            '报表': '配套专班组',
            '不良事件': '配套专班组',
            '院感': '配套专班组',
            'LIS': '医技专班组',
            'RIS': '医技专班组',
            'PACS': '医技专班组',
            '体检': '医技专班组',
            '病理': '医技专班组',
            '全院检查预约': '医技专班组',
            'WINNY': '移动专班组',
            '互联网纳里': '移动专班组',
            '院内接口': '接口专班组',
            '院外接口': '接口专班组',
            '医保控费': '接口专班组',
            '全院消息平台': '接口专班组',
            'Fhir': '接口专班组',
            '基础数据(5X)': '数据专班组',
            'MDM': '数据专班组',
            '60': '数据专班组',
            '易用数据': '数据专班组',
            '历史数据': '数据专班组',
            '数据配置': '数据专班组',
            '计费策略': '数据专班组',
            '医嘱流向': '数据专班组',
            '报表': '报表专班组',
            '快享HRP': 'HRP专班组',
            '硬件网络': '硬件专班组',
            '操作系统': '硬件专班组',
            '中间件': '硬件专班组',
            '微服务': '硬件专班组',
            '数据库': '硬件专班组'
        }
        
        # 计算从阈值工作表读取的映射数量
        threshold_mapping_count = 0
        if 'team_rows' in locals() and not team_rows.empty:
            for _, row in team_rows.iterrows():
                option_explanation = row.get('选项解释和要求')
                if pd.notna(option_explanation):
                    modules_str = str(option_explanation).strip()
                    modules = [module.strip() for module in modules_str.split('、')]
                    # 每个模块和其变体都算一个映射
                    for module in modules:
                        if module:
                            threshold_mapping_count += 1
                            # 变体也算
                            if not module.endswith('系统'):
                                threshold_mapping_count += 1
                            if not module.endswith('站'):
                                threshold_mapping_count += 1
        
        # 只添加阈值工作表中没有的映射
        added_default_count = 0
        for module, category in additional_variants.items():
            if module not in self.module_to_category_map:
                self.module_to_category_map[module] = category
                added_default_count += 1
        
        print(f"成功添加 {len(self.module_to_category_map)} 个映射关系")
        print(f"其中从阈值工作表读取 {threshold_mapping_count} 个映射")
        print(f"补充默认映射 {added_default_count} 个")
        
        # 保存完整映射表到文件（按专班组排序）
        mapping_file = os.path.join(os.path.dirname(__file__), '..', 'report', 'mapping_table.txt')
        with open(mapping_file, 'w', encoding='utf-8') as f:
            f.write(f"完整映射表 (共 {len(self.module_to_category_map)} 个映射关系):\n\n")
            # 按专班组排序
            sorted_items = sorted(self.module_to_category_map.items(), key=lambda x: x[1])
            for module, category in sorted_items:
                f.write(f"  {module}: {category}\n")
        
        print(f"完整映射表已保存到: {mapping_file}")
        print(f"映射表前20个条目: {list(self.module_to_category_map.items())[:20]}")
    
    def get_category(self, task_content, module=None):
        """根据模块列和任务内容判断条线分类"""
        # 优先使用模块列进行聚类
        if module and pd.notna(module):
            module_str = str(module).strip()
            
            # 首先使用从阈值工作表中解析的映射
            if self.module_to_category_map:
                print(f"尝试映射模块: {module_str}")
                print(f"映射表内容: {self.module_to_category_map}")
                
                # 精确匹配
                if module_str in self.module_to_category_map:
                    print(f"精确匹配成功: {self.module_to_category_map[module_str]}")
                    return self.module_to_category_map[module_str]
                
                # 模糊匹配：检查模块名是否包含映射中的关键词
                for map_module, category in self.module_to_category_map.items():
                    if map_module in module_str:
                        print(f"模糊匹配成功: {map_module} -> {category}")
                        return category
                
                # 反向模糊匹配：检查映射中的关键词是否包含模块名
                for map_module, category in self.module_to_category_map.items():
                    if module_str in map_module:
                        print(f"反向模糊匹配成功: {module_str} in {map_module} -> {category}")
                        return category
                
                # 改进的模糊匹配：检查模块名和映射中的关键词是否有重叠
                for map_module, category in self.module_to_category_map.items():
                    # 去除常见后缀
                    module_base = module_str.replace('系统', '').replace('模块', '').replace('管理', '').strip()
                    map_base = map_module.replace('系统', '').replace('模块', '').replace('管理', '').strip()
                    
                    if module_base and map_base and (module_base in map_base or map_base in module_base):
                        print(f"改进模糊匹配成功: {map_module} -> {category}")
                        return category
                
                # 未映射到，直接使用模块名作为条线
                print(f"未映射到，直接使用模块名: {module_str}")
                return module_str
            else:
                # 使用默认的模块到条线映射
                module_to_category = {
                    '系统': '系统部署条线',
                    '数据': '数据处理条线',
                    '培训': '培训指导条线',
                    '配置': '配置调试条线',
                    '问题': '问题处理条线',
                    '部署': '系统部署条线',
                    '安装': '系统部署条线',
                    '调试': '配置调试条线',
                    '迁移': '数据处理条线',
                    '导入': '数据处理条线',
                    '清洗': '数据处理条线',
                    '验证': '数据处理条线',
                    '测试': '配置调试条线',
                    '优化': '配置调试条线',
                    '维护': '配置调试条线',
                    '升级': '系统部署条线'
                }
                # 检查模块名是否包含关键词
                for key, category in module_to_category.items():
                    if key in module_str:
                        return category
                # 如果没有匹配的关键词，直接使用模块名作为条线
                return module_str
        
        # 如果没有模块列或模块为空，根据任务内容判断
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in task_content:
                    return category
        return '其他'  # 默认其他
    
    def process_data(self):
        """处理数据"""
        if self.df is None:
            return False
        
        # 添加数据处理日志
        print(f"=== 数据处理日志 ===")
        print(f"原始数据行数: {len(self.df)}")
        
        # 填充缺失值，只保留有实际内容的任务行
        before_dropna = len(self.df)
        self.df = self.df.dropna(subset=[self.fields['task_content']])
        after_dropna = len(self.df)
        print(f"移除空任务内容后: {after_dropna} (移除 {before_dropna - after_dropna} 条)")
        
        # 不再移除短任务内容
        print(f"保留所有任务内容: {len(self.df)} 条")
        
        # 处理优先级
        if self.fields['priority']:
            def get_priority_level(row):
                priority_val = row[self.fields['priority']]
                if pd.notna(priority_val):
                    try:
                        return str(priority_val)[0].upper()
                    except:
                        return self.get_priority(str(row[self.fields['task_content']]))
                else:
                    # 优先级为空，直接使用系统建议的优先级
                    return self.get_priority(str(row[self.fields['task_content']]))
            self.df['priority_level'] = self.df.apply(get_priority_level, axis=1)
        else:
            self.df['priority_level'] = self.df[self.fields['task_content']].astype(str).apply(self.get_priority)
        
        # 处理条线分类
        def get_task_category(row):
            # 传递模块列的值
            module_val = None
            if self.fields['category'] and pd.notna(row.get(self.fields['category'])):
                # 如果有分类字段，使用它作为模块值
                module_val = row[self.fields['category']]
            else:
                # 否则尝试获取模块列的值
                module_val = row.get('模块', None)
            # 始终使用get_category方法进行映射
            return self.get_category(str(row[self.fields['task_content']]), module_val)
        self.df['task_category'] = self.df.apply(get_task_category, axis=1)
        
        # 处理状态
        exclude_statuses = ['重复登记', '搁置']
        if self.fields['status']:
            # 定义完成状态关键词
            completed_keywords = ['已完成', '已升级', '已关闭', '已解决', '已确认已解决', '已确认已关闭', '已确认关闭', '已确认解决']
            
            # 预处理状态，将"已确认已关闭"改为"已确认关闭"
            def preprocess_status(status_str):
                if '已确认已关闭' in status_str:
                    return status_str.replace('已确认已关闭', '已确认关闭')
                return status_str
            
            # 映射实际的Excel状态值到标准状态
            def map_status(x):
                if pd.isna(x):
                    return '其他'
                status_str = str(x)
                
                # 预处理状态，将"已确认已关闭"改为"已确认关闭"
                status_str = preprocess_status(status_str)
                
                # 检查是否包含完成状态关键词
                for keyword in completed_keywords:
                    if keyword in status_str:
                        return '已完成'
                
                # 其他状态映射
                status_map = {
                    '待分析': '未开始',
                    '待开发': '进行中',
                    '待测试': '进行中',
                    '待生产升级': '进行中',
                    '待UAT升级': '进行中',
                    '实施处理': '进行中',
                    '院方处理': '进行中',
                    '新收集': '未开始',
                    '待观察': '其他'
                }
                
                # 检查是否包含其他状态关键词
                for key, value in status_map.items():
                    if key in status_str:
                        return value
                
                return '其他'
            
            self.df['task_status'] = self.df[self.fields['status']].apply(map_status)
        else:
            self.df['task_status'] = '其他'  # 默认其他
        
        # 排除重复登记和搁置的任务（使用包含匹配）
        if self.fields['status']:
            before_exclude = len(self.df)
            # 使用包含匹配来排除
            def should_exclude(status):
                if pd.isna(status):
                    return False
                status_str = str(status)
                for exclude in exclude_statuses:
                    if exclude in status_str:
                        return True
                return False
            self.df = self.df[~self.df[self.fields['status']].apply(should_exclude)]
            after_exclude = len(self.df)
            print(f"移除重复登记和搁置任务后: {after_exclude} (移除 {before_exclude - after_exclude} 条)")
        
        print(f"最终处理后数据行数: {len(self.df)}")
        print(f"总计移除: {before_dropna - len(self.df)} 条数据")
        
        # 处理时间
        if self.fields['create_time']:
            # 处理YYYY/MM/DD格式的日期
            self.df['create_date'] = pd.to_datetime(self.df[self.fields['create_time']], errors='coerce').dt.strftime('%Y-%m-%d')
        else:
            self.df['create_date'] = None
        
        # 处理多个完成时间字段
        if self.complete_time_fields:
            print(f"=== 完成时间字段处理 ===")
            print(f"识别到的完成时间字段: {self.complete_time_fields}")
            # 初始化complete_date列为None
            self.df['complete_date'] = None
            # 遍历所有完成时间字段，使用第一个非空值
            for field in self.complete_time_fields:
                if field in self.df.columns:
                    print(f"处理完成时间字段: {field}")
                    # 查看该字段的非空值数量
                    non_null_count = self.df[field].notna().sum()
                    print(f"非空值数量: {non_null_count}")
                    # 查看该字段中等于今天的数量
                    if non_null_count > 0:
                        # 处理YYYY/MM/DD格式的日期
                        field_date = pd.to_datetime(self.df[field], errors='coerce')
                        today_count = (field_date.dt.strftime('%Y-%m-%d') == self.today).sum()
                        print(f"等于今天的数量: {today_count}")
                    # 处理YYYY/MM/DD格式的日期
                    field_date = pd.to_datetime(self.df[field], errors='coerce').dt.strftime('%Y-%m-%d')
                    # 填充空值
                    self.df['complete_date'] = self.df['complete_date'].combine_first(field_date)
        elif self.fields['complete_time']:
            # 处理YYYY/MM/DD格式的日期
            self.df['complete_date'] = pd.to_datetime(self.df[self.fields['complete_time']], errors='coerce').dt.strftime('%Y-%m-%d')
        else:
            self.df['complete_date'] = None
        
        # 查看最终的complete_date字段情况
        print(f"最终complete_date非空值数量: {self.df['complete_date'].notna().sum()}")
        print(f"最终complete_date等于今天的数量: {(self.df['complete_date'] == self.today).sum()}")
        
        # 处理计划完成时间字段
        if hasattr(self, 'plan_complete_time_fields') and self.plan_complete_time_fields:
            # 初始化plan_complete_date列为None
            self.df['plan_complete_date'] = None
            # 遍历所有计划完成时间字段，使用第一个非空值
            for field in self.plan_complete_time_fields:
                if field in self.df.columns:
                    # 处理YYYY/MM/DD格式的日期
                    field_date = pd.to_datetime(self.df[field], errors='coerce').dt.strftime('%Y-%m-%d')
                    # 填充空值
                    self.df['plan_complete_date'] = self.df['plan_complete_date'].combine_first(field_date)
        elif self.fields.get('plan_complete_time'):
            # 处理YYYY/MM/DD格式的日期
            self.df['plan_complete_date'] = pd.to_datetime(self.df[self.fields['plan_complete_time']], errors='coerce').dt.strftime('%Y-%m-%d')
        else:
            self.df['plan_complete_date'] = None
        
        return True
    
    def generate_word_report(self):
        """生成Word报告"""
        print("开始生成医疗软件上线项目日报...")
        print("步骤1: 加载Excel工作底稿数据")
        if not self.load_excel():
            print("❌ 加载Excel文件失败，无法继续生成报告")
            return False
        
        print("步骤2: 识别Excel表头字段")
        if not self.identify_fields():
            print("❌ 字段识别失败，无法继续生成报告")
            return False
        
        print("步骤3: 处理任务数据")
        if not self.process_data():
            print("❌ 数据处理失败，无法继续生成报告")
            return False
        
        print("步骤4: 创建Word文档")
        doc = docx.Document()
        
        # 设置页面边距
        sections = doc.sections
        for section in sections:
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
        
        # 设置默认字体为宋体
        style = doc.styles['Normal']
        font = style.font
        font.name = '宋体'
        font._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        
        # 标题
        title = doc.add_heading('医疗软件上线台账自动生成项目日报', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # 设置标题字体为宋体
        for run in title.runs:
            run.font.name = '宋体'
            run.font._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        
        # 日期
        date_paragraph = doc.add_paragraph()
        date_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        date_run = date_paragraph.add_run(f'日期：{self.today}')
        date_run.font.size = docx.shared.Pt(10)
        # 设置日期字体为宋体
        date_run.font.name = '宋体'
        date_run.font._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        
        if self.special_note:
            note_paragraph = doc.add_paragraph()
            note_paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            note_run = note_paragraph.add_run(f'今日特殊说明：{self.special_note}')
            note_run.font.size = docx.shared.Pt(10)
            note_run.font.color.rgb = RGBColor(139, 0, 0)  # 深红色
            # 设置特殊说明字体为宋体
            note_run.font.name = '宋体'
            note_run.font._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        
        doc.add_paragraph()
        
        # 1. 总体情况
        self.add_section(doc, '1. 总体情况')
        # 过滤掉优先级为None的任务
        valid_tasks_df = self.df[self.df['priority_level'].notna()]
        total_tasks = len(valid_tasks_df)
        priority_counts = valid_tasks_df['priority_level'].value_counts().to_dict()
        category_counts = self.df['task_category'].value_counts().to_dict()
        
        # 定义完成状态列表
        completed_statuses = ['已完成', '已升级', '已关闭', '已解决', '已确认已解决', '已确认已关闭', '已确认关闭', '已确认解决']
        
        # 计算已完成任务数（只统计优先级不为None的）
        completed_tasks = len(valid_tasks_df[valid_tasks_df['task_status'].isin(completed_statuses)])
        # 计算解决率
        if total_tasks > 0:
            resolution_rate = (completed_tasks / total_tasks) * 100
        else:
            resolution_rate = 0
        
        # 计算各优先级解决率
        priority_resolution_rates = {}
        for priority in ['S', 'A', 'B', 'C']:
            priority_tasks = len(valid_tasks_df[valid_tasks_df['priority_level'] == priority])
            if priority_tasks > 0:
                priority_completed = len(valid_tasks_df[(valid_tasks_df['priority_level'] == priority) & (valid_tasks_df['task_status'].isin(completed_statuses))])
                priority_resolution_rates[priority] = (priority_completed / priority_tasks) * 100
            else:
                priority_resolution_rates[priority] = 0
        
        overall_text = f"项目累计任务 {total_tasks} 条（S级 {priority_counts.get('S', 0)} 条、A级 {priority_counts.get('A', 0)} 条、B级 {priority_counts.get('B', 0)} 条、C级 {priority_counts.get('C', 0)} 条）。"
        resolution_text = f"已解决任务 {completed_tasks} 条，解决率 {resolution_rate:.1f}%。"
        priority_resolution_text = f"各优先级解决率：S级 {priority_resolution_rates['S']:.1f}%、A级 {priority_resolution_rates['A']:.1f}%、B级 {priority_resolution_rates['B']:.1f}%、C级 {priority_resolution_rates['C']:.1f}%。"
        
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(overall_text)
        run.font.size = docx.shared.Pt(11)
        
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(resolution_text)
        run.font.size = docx.shared.Pt(11)
        
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(priority_resolution_text)
        run.font.size = docx.shared.Pt(11)
        
        # 添加优先级×条线的矩阵表格（只显示未解决任务）
        doc.add_paragraph('按条线分类数据（优先级×条线矩阵）：（仅未解决任务）')
        
        # 提取所有唯一的条线
        categories = list(category_counts.keys())
        # 定义优先级顺序
        priorities = ['S', 'A', 'B', 'C']
        
        # 过滤掉所有优先级都为0的条线
        filtered_categories = []
        for category in categories:
            # 统计该条线下各优先级的未解决任务数
            category_df = valid_tasks_df[valid_tasks_df['task_category'] == category]
            # 未解决任务：状态不是'已完成'
            unresolved_category_df = category_df[category_df['task_status'] != '已完成']
            
            # 检查是否所有优先级的任务数都为0
            all_zero = True
            for priority in priorities:
                count = len(unresolved_category_df[unresolved_category_df['priority_level'] == priority])
                if count > 0:
                    all_zero = False
                    break
            
            # 如果不是所有优先级都为0，保留该条线
            if not all_zero:
                filtered_categories.append(category)
        
        # 使用过滤后的条线列表
        categories = filtered_categories
        
        # 创建表格，行=条线数+1，列=优先级数+1
        table = doc.add_table(rows=len(categories)+1, cols=len(priorities)+1)
        table.style = 'Table Grid'
        
        # 设置表头
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = '条线\\优先级'
        for i, priority in enumerate(priorities):
            hdr_cells[i+1].text = priority
        
        # 设置表头样式
        for cell in hdr_cells:
            cell.paragraphs[0].runs[0].font.bold = True
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 填充数据（只统计未解决任务）
        for i, category in enumerate(categories):
            row_cells = table.rows[i+1].cells
            row_cells[0].text = category
            
            # 统计该条线下各优先级的未解决任务数
            category_df = valid_tasks_df[valid_tasks_df['task_category'] == category]
            # 未解决任务：状态不是'已完成'
            unresolved_category_df = category_df[category_df['task_status'] != '已完成']
            
            for j, priority in enumerate(priorities):
                count = len(unresolved_category_df[unresolved_category_df['priority_level'] == priority])
                row_cells[j+1].text = str(count)
                
                # 设置优先级颜色
                if priority == 'S' and count > 0:
                    row_cells[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 0, 0)  # 红色
                elif priority == 'A' and count > 0:
                    row_cells[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 165, 0)  # 橙色
                elif priority == 'B' and count > 0:
                    row_cells[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 100, 0)  # 深绿色
                elif priority == 'C' and count > 0:
                    row_cells[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 0, 139)  # 深蓝色
            
            # 设置条线名称单元格样式
            row_cells[0].paragraphs[0].runs[0].font.bold = True
        
        # 添加汇总行
        summary_row = table.add_row().cells
        summary_row[0].text = '汇总'
        summary_row[0].paragraphs[0].runs[0].font.bold = True
        summary_row[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 计算各优先级未解决任务总数
        for j, priority in enumerate(priorities):
            total_unresolved = len(valid_tasks_df[(valid_tasks_df['priority_level'] == priority) & (valid_tasks_df['task_status'] != '已完成')])
            summary_row[j+1].text = str(total_unresolved)
            summary_row[j+1].paragraphs[0].runs[0].font.bold = True
            summary_row[j+1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 设置优先级颜色
            if priority == 'S' and total_unresolved > 0:
                summary_row[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 0, 0)  # 红色
            elif priority == 'A' and total_unresolved > 0:
                summary_row[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 165, 0)  # 橙色
            elif priority == 'B' and total_unresolved > 0:
                summary_row[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 100, 0)  # 深绿色
            elif priority == 'C' and total_unresolved > 0:
                summary_row[j+1].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 0, 139)  # 深蓝色
        
        doc.add_paragraph()
        
        # 添加条线总数统计（只显示未解决任务）
        doc.add_paragraph('条线任务总数统计：（仅未解决任务）')
        # 计算各条线未解决任务数
        unresolved_category_counts = {}
        for category in categories:
            unresolved_count = len(valid_tasks_df[(valid_tasks_df['task_category'] == category) & (valid_tasks_df['task_status'] != '已完成')])
            if unresolved_count > 0:
                unresolved_category_counts[category] = unresolved_count
        
        category_paragraph = doc.add_paragraph()
        if unresolved_category_counts:
            category_text = "、".join([f"{cat}{cnt}条" for cat, cnt in unresolved_category_counts.items()])
        else:
            category_text = "无未解决任务"
        category_run = category_paragraph.add_run(category_text + "。")
        category_run.font.size = docx.shared.Pt(10)
        
        doc.add_paragraph()
        
        # 2. 今日完成
        self.add_section(doc, '2. 今日完成')
        today_completed = []
        # 定义完成状态列表
        completed_statuses = ['已完成', '已升级', '已关闭', '已解决', '已确认已解决', '已确认已关闭', '已确认关闭', '已确认解决']
        
        # 添加日志输出
        print(f"=== 今日完成任务诊断 ===")
        print(f"识别到的完成时间字段: {self.fields['complete_time']}")
        print(f"识别到的状态字段: {self.fields['status']}")
        print(f"当前日期: {self.today}")
        print(f"完成状态列表: {completed_statuses}")
        
        # 检查是否有识别到的完成时间字段
        has_complete_time = self.fields['complete_time'] or hasattr(self, 'complete_time_fields') and self.complete_time_fields
        
        if has_complete_time:
            print(f"\n完成时间列前5行值:")
            if self.fields['complete_time']:
                print(self.df[self.fields['complete_time']].head())
            elif hasattr(self, 'complete_time_fields') and self.complete_time_fields:
                print(f"识别到的完成时间字段: {self.complete_time_fields}")
                if self.complete_time_fields[0] in self.df.columns:
                    print(self.df[self.complete_time_fields[0]].head())
            print(f"\n状态列前5行值:")
            print(self.df[self.fields['status']].head())
            
            # 基于完成日期为今天来统计
            # 首先查看所有完成日期为今天的任务
            today_date_tasks = self.df[self.df['complete_date'] == self.today]
            print(f"\n完成日期为今天的任务数量: {len(today_date_tasks)}")
            
            # 查看这些任务的状态分布
            if not today_date_tasks.empty:
                print("这些任务的状态分布:")
                print(today_date_tasks['task_status'].value_counts())
                
                # 查看前5条完成日期为今天的任务详情
                print("\n完成日期为今天的前5条任务:")
                for i, row in today_date_tasks.head().iterrows():
                    print(f"任务{i}: 状态={row.get('task_status', 'N/A')}, 原始状态={row.get(self.fields['status'], 'N/A')}, 完成日期={row.get('complete_date', 'N/A')}")
            
            # 基于完成日期为今天且状态为完成来统计
            today_completed_df = self.df[(self.df['complete_date'] == self.today) & (self.df['task_status'].isin(completed_statuses))]
            print(f"\n今日完成任务数量: {len(today_completed_df)}")
            
            today_completed = today_completed_df.to_dict('records')
        else:
            print("未识别到完成时间字段，无法统计今日完成任务")
            today_completed = []
        
        if today_completed:
            # 计算今日完成任务的汇总数据
            completed_count = len(today_completed)
            completed_s = sum(1 for task in today_completed if task['priority_level'] == 'S')
            completed_a = sum(1 for task in today_completed if task['priority_level'] == 'A')
            completed_b = sum(1 for task in today_completed if task['priority_level'] == 'B')
            completed_c = sum(1 for task in today_completed if task['priority_level'] == 'C')
            completed_other = sum(1 for task in today_completed if task['priority_level'] not in ['S', 'A', 'B', 'C'])
            
            # 生成汇总文本
            completed_text = f"今日共完成 {completed_count} 条任务（S级 {completed_s} 条、A级 {completed_a} 条、B级 {completed_b} 条、C级 {completed_c} 条、其他 {completed_other} 条）。"
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(completed_text)
            run.font.size = docx.shared.Pt(11)
            doc.add_paragraph()
            
            # 按优先级排序：S > A > B > C > 其他
            priority_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3}
            today_completed.sort(key=lambda x: priority_order.get(x['priority_level'], 4))
            
            # 限制最多显示5个任务
            display_tasks = today_completed[:5]
            
            if display_tasks:
                # 创建表格
                table = doc.add_table(rows=1, cols=5)
                table.style = 'Table Grid'
                # 设置表格宽度为页面宽度
                table.autofit = True
                table.allow_autofit = True
                
                # 设置表头
                hdr_cells = table.rows[0].cells
                hdr_cells[0].text = '优先级'
                hdr_cells[1].text = '条线'
                hdr_cells[2].text = '提出人'
                hdr_cells[3].text = '任务内容'
                hdr_cells[4].text = '完成时间'
                
                # 设置表头样式
                for cell in hdr_cells:
                    cell.paragraphs[0].runs[0].font.bold = True
                    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # 填充数据
                for task in display_tasks:
                    row_cells = table.add_row().cells
                    # 优先级列：左对齐
                    row_cells[0].text = task['priority_level']
                    row_cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 条线列：左对齐
                    row_cells[1].text = task['task_category']
                    row_cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 提出人列：左对齐
                    reporter = ''
                    # 优先级1：提出人列
                    if self.fields.get('reporter') and self.fields['reporter'] in task:
                        reporter_val = task[self.fields['reporter']]
                        if pd.notna(reporter_val):
                            reporter = str(reporter_val)
                    # 优先级2：提出科室列
                    if not reporter:
                        for key in task:
                            if '提出科室' in key:
                                reporter_val = task[key]
                                if pd.notna(reporter_val):
                                    reporter = str(reporter_val)
                                    break
                    # 优先级3：登记人或接收人列
                    if not reporter:
                        for key in task:
                            if '登记人' in key or '接收人' in key:
                                reporter_val = task[key]
                                if pd.notna(reporter_val):
                                    reporter = str(reporter_val)
                                    break
                    row_cells[2].text = reporter
                    row_cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 任务内容列：左对齐
                    row_cells[3].text = str(task[self.fields['task_content']])
                    row_cells[3].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 完成时间列：左对齐
                    complete_date = task.get('complete_date', self.today)
                    row_cells[4].text = str(complete_date) if complete_date else self.today
                    row_cells[4].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    
                    # 设置优先级颜色
                    if task['priority_level'] == 'S':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 0, 0)  # 红色
                    elif task['priority_level'] == 'A':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 165, 0)  # 橙色
                    elif task['priority_level'] == 'B':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 100, 0)  # 深绿色
                    elif task['priority_level'] == 'C':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 0, 139)  # 深蓝色
                
                # 设置所有行的任务内容列宽度为约50个字符
                from docx.shared import Cm
                for row in table.rows:
                    # 任务内容列：约50个字符宽度
                    row.cells[3].width = Cm(8)  # 约50个字符宽度
                
                # 如果任务数量超过5个，添加说明
                if len(today_completed) > 5:
                    more_text = f"（共 {len(today_completed)} 条完成任务，详细清单见附件）"
                    more_paragraph = doc.add_paragraph()
                    more_run = more_paragraph.add_run(more_text)
                    more_run.font.size = docx.shared.Pt(10)
                    more_run.font.italic = True
                    doc.add_paragraph()
            
            # 保存完整任务列表用于附件
            self.today_completed_full = today_completed
            

        else:
            # 查找进行中的S级任务
            in_progress_s = self.df[(self.df['task_status'] == '进行中') & (self.df['priority_level'] == 'S')]
            if not in_progress_s.empty:
                key_task = in_progress_s.iloc[0][self.fields['task_content']]
                completed_text = f"今日暂无已完成任务，重点推进 {key_task} 等进行中任务。"
            else:
                completed_text = "今日暂无已完成任务，重点推进进行中任务。"
            
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(completed_text)
            run.font.size = docx.shared.Pt(11)
        
        doc.add_paragraph()
        
        # 3. 延期情况
        self.add_section(doc, '3. 延期情况')
        overdue_tasks = []
        # 定义完成状态列表（与今日完成一致）
        completed_statuses = ['已完成', '已升级', '已关闭', '已解决', '已确认已解决', '已确认已关闭', '已确认关闭', '已确认解决']
        # 定义排除状态列表
        exclude_statuses = ['重复登记', '搁置']
        if self.fields['complete_time']:
            # 构建延期条件
            conditions = []
            # 条件1：状态为延期
            conditions.append(self.df['task_status'] == '延期')
            # 条件2：计划完成时间小于等于今天且未完成，且计划完成时间不为空
            if 'plan_complete_date' in self.df.columns:
                conditions.append((pd.to_datetime(self.df['plan_complete_date'], errors='coerce') <= pd.to_datetime(self.today)) & (~self.df['task_status'].isin(completed_statuses)) & (~self.df['plan_complete_date'].isna()))
            
            # 组合所有条件
            overdue_condition = conditions[0]
            for cond in conditions[1:]:
                overdue_condition |= cond
            
            # 添加排除状态条件
            overdue_condition &= (~self.df['task_status'].isin(exclude_statuses))
            
            overdue_df = self.df[overdue_condition]
            overdue_tasks = overdue_df.to_dict('records')
        
        if overdue_tasks:
            # 按优先级排序：S > A > B > C > 其他
            priority_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3}
            overdue_tasks.sort(key=lambda x: priority_order.get(x['priority_level'], 4))
            
            overdue_count = len(overdue_tasks)
            overdue_s = sum(1 for task in overdue_tasks if task['priority_level'] == 'S')
            overdue_a = sum(1 for task in overdue_tasks if task['priority_level'] == 'A')
            overdue_b = sum(1 for task in overdue_tasks if task['priority_level'] == 'B')
            overdue_c = sum(1 for task in overdue_tasks if task['priority_level'] == 'C')
            
            # 提取重点跟进任务
            s_overdue_tasks = [task[self.fields['task_content']] for task in overdue_tasks if task['priority_level'] == 'S'][:2]
            
            if s_overdue_tasks:
                overdue_text = f"共 {overdue_count} 条任务延期（S级 {overdue_s} 条、A级 {overdue_a} 条、B级 {overdue_b} 条、C级 {overdue_c} 条），需重点跟进：{'; '.join(s_overdue_tasks)}（建议明日17:00前推进）。"
            else:
                overdue_text = f"共 {overdue_count} 条任务延期（S级 {overdue_s} 条、A级 {overdue_a} 条、B级 {overdue_b} 条、C级 {overdue_c} 条）。"
            
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(overdue_text)
            run.font.size = docx.shared.Pt(11)
            
            # 创建延期任务表格
            doc.add_paragraph('延期任务详情：')
            table = doc.add_table(rows=1, cols=5)
            table.style = 'Table Grid'
            # 设置表格宽度为页面宽度
            table.autofit = True
            table.allow_autofit = True
            
            # 设置表头
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = '优先级'
            hdr_cells[1].text = '条线'
            hdr_cells[2].text = '提出人'
            hdr_cells[3].text = '任务内容'
            hdr_cells[4].text = '状态'
            
            # 设置表头样式
            for cell in hdr_cells:
                cell.paragraphs[0].runs[0].font.bold = True
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 限制显示5个任务
            display_tasks = overdue_tasks[:5]
            
            # 填充数据
            for task in display_tasks:
                row_cells = table.add_row().cells
                # 优先级列：左对齐
                row_cells[0].text = task['priority_level']
                row_cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                # 条线列：左对齐
                row_cells[1].text = task['task_category']
                row_cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                # 提出人列：左对齐
                reporter = ''
                # 优先级1：提出人列
                if self.fields.get('reporter') and self.fields['reporter'] in task:
                    reporter_val = task[self.fields['reporter']]
                    if pd.notna(reporter_val):
                        reporter = str(reporter_val)
                # 优先级2：提出科室列
                if not reporter:
                    for key in task:
                        if '提出科室' in key:
                            reporter_val = task[key]
                            if pd.notna(reporter_val):
                                reporter = str(reporter_val)
                                break
                # 优先级3：接收人或登记人列
                if not reporter:
                    for key in task:
                        if '接收人' in key or '登记人' in key:
                            reporter_val = task[key]
                            if pd.notna(reporter_val):
                                reporter = str(reporter_val)
                                break
                row_cells[2].text = reporter
                row_cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                # 任务内容列：左对齐
                row_cells[3].text = str(task[self.fields['task_content']])
                row_cells[3].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                # 显示原始的底稿状态
                status_value = task['task_status']
                # 尝试获取原始的底稿状态
                if self.fields['status']:
                    # 检查原始状态字段是否在任务中
                    if self.fields['status'] in task:
                        status_value = str(task[self.fields['status']])
                    else:
                        # 尝试处理带换行符的字段名
                        status_field = self.fields['status']
                        # 检查是否有类似的字段名
                        for key in task:
                            if '状态' in key:
                                status_value = str(task[key])
                                break
                # 状态列：左对齐
                row_cells[4].text = status_value
                row_cells[4].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                
                # 设置优先级颜色
                if task['priority_level'] == 'S':
                    row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 0, 0)  # 红色
                elif task['priority_level'] == 'A':
                    row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 165, 0)  # 橙色
                elif task['priority_level'] == 'B':
                    row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 100, 0)  # 深绿色
                elif task['priority_level'] == 'C':
                    row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 0, 139)  # 深蓝色
            
            # 设置所有行的任务内容列宽度为约50个字符
            from docx.shared import Cm
            for row in table.rows:
                # 任务内容列：约50个字符宽度
                row.cells[3].width = Cm(8)  # 约50个字符宽度
            
            # 如果任务数量超过5个，添加说明
            if len(overdue_tasks) > 5:
                more_text = f"（共 {len(overdue_tasks)} 条延期任务，详细清单见附件）"
                more_paragraph = doc.add_paragraph()
                more_run = more_paragraph.add_run(more_text)
                more_run.font.size = docx.shared.Pt(10)
                more_run.font.italic = True
                doc.add_paragraph()
            
            # 保存完整任务列表用于附件
            self.overdue_tasks_full = overdue_tasks
        else:
            overdue_text = "今日无延期任务，所有进行中任务按计划推进。"
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(overdue_text)
            run.font.size = docx.shared.Pt(11)
        
        doc.add_paragraph()
        
        # 4. 明日计划完成
        self.add_section(doc, '4. 明日计划完成')
        # 定义完成状态列表（与延期一致）
        completed_statuses = ['已完成', '已升级', '已关闭', '已解决', '已确认已解决', '已确认已关闭', '已确认关闭', '已确认解决']
        # 定义排除状态列表（与延期一致）
        exclude_statuses = ['重复登记', '搁置']
        # 计算明日日期
        tomorrow = (datetime.now() + pd.Timedelta(days=1)).strftime('%Y-%m-%d')
        # 查找计划完成时间为明日的未完成及延期的所有任务
        if 'plan_complete_date' in self.df.columns:
            # 筛选计划完成时间为明日的任务
            tomorrow_tasks = self.df[(self.df['plan_complete_date'] == tomorrow) & (~self.df['task_status'].isin(completed_statuses)) & (~self.df['task_status'].isin(exclude_statuses))]
            # 按优先级排序
            tomorrow_tasks = tomorrow_tasks.sort_values('priority_level', key=lambda x: x.map({'S': 0, 'A': 1, 'B': 2, 'C': 3}))
            plan_tasks = tomorrow_tasks.to_dict('records')
        else:
            # 如果没有计划完成时间字段，使用原来的逻辑
            pending_tasks = self.df[(~self.df['task_status'].isin(completed_statuses)) & (~self.df['task_status'].isin(exclude_statuses))]
            pending_tasks = pending_tasks.sort_values('priority_level', key=lambda x: x.map({'S': 0, 'A': 1, 'B': 2, 'C': 3}))
            total_pending = len(pending_tasks)
            if total_pending <= 10:
                plan_total = min(3, total_pending)
            elif total_pending <= 20:
                plan_total = min(5, total_pending)
            else:
                plan_total = 4
            plan_tasks = pending_tasks.head(plan_total).to_dict('records')
        plan_s = sum(1 for task in plan_tasks if task['priority_level'] == 'S')
        plan_a = sum(1 for task in plan_tasks if task['priority_level'] == 'A')
        plan_b = sum(1 for task in plan_tasks if task['priority_level'] == 'B')
        plan_c = sum(1 for task in plan_tasks if task['priority_level'] == 'C')
        
        if plan_tasks:
            plan_other = sum(1 for task in plan_tasks if task['priority_level'] not in ['S', 'A', 'B', 'C'])
            plan_text = f"明日计划完成任务 {len(plan_tasks)} 条（S级 {plan_s} 条、A级 {plan_a} 条、B级 {plan_b} 条、C级 {plan_c} 条、其他 {plan_other} 条）。"
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(plan_text)
            run.font.size = docx.shared.Pt(11)
            doc.add_paragraph()
            
            # 按优先级排序：S > A > B > C > 其他
            priority_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3}
            plan_tasks.sort(key=lambda x: priority_order.get(x['priority_level'], 4))
            
            # 限制最多显示5个任务
            display_tasks = plan_tasks[:5]
            
            if display_tasks:
                # 创建表格
                doc.add_paragraph('重点任务详情：')
                table = doc.add_table(rows=1, cols=5)
                table.style = 'Table Grid'
                # 设置表格宽度为页面宽度
                table.autofit = True
                table.allow_autofit = True
                
                # 设置表头
                hdr_cells = table.rows[0].cells
                hdr_cells[0].text = '优先级'
                hdr_cells[1].text = '条线'
                hdr_cells[2].text = '提出人'
                hdr_cells[3].text = '任务内容'
                hdr_cells[4].text = '计划完成时间'
                
                # 设置表头样式
                for cell in hdr_cells:
                    cell.paragraphs[0].runs[0].font.bold = True
                    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # 填充数据
                for task in display_tasks:
                    row_cells = table.add_row().cells
                    # 优先级列：左对齐
                    row_cells[0].text = task['priority_level']
                    row_cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 条线列：左对齐
                    row_cells[1].text = task['task_category']
                    row_cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 提出人列：左对齐
                    reporter = ''
                    # 优先级1：提出人列
                    if self.fields.get('reporter') and self.fields['reporter'] in task:
                        reporter_val = task[self.fields['reporter']]
                        if pd.notna(reporter_val):
                            reporter = str(reporter_val)
                    # 优先级2：提出科室列
                    if not reporter:
                        for key in task:
                            if '提出科室' in key:
                                reporter_val = task[key]
                                if pd.notna(reporter_val):
                                    reporter = str(reporter_val)
                                    break
                    # 优先级3：登记人或接收人列
                    if not reporter:
                        for key in task:
                            if '登记人' in key or '接收人' in key:
                                reporter_val = task[key]
                                if pd.notna(reporter_val):
                                    reporter = str(reporter_val)
                                    break
                    row_cells[2].text = reporter
                    row_cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 任务内容列：左对齐
                    row_cells[3].text = str(task[self.fields['task_content']])
                    row_cells[3].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    # 使用计划完成时间
                    plan_date = task.get('plan_complete_date', '')
                    # 计划完成时间列：左对齐
                    row_cells[4].text = str(plan_date) if plan_date else ''
                    row_cells[4].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                    
                    # 设置优先级颜色
                    if task['priority_level'] == 'S':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 0, 0)  # 红色
                    elif task['priority_level'] == 'A':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 165, 0)  # 橙色
                    elif task['priority_level'] == 'B':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 100, 0)  # 深绿色
                    elif task['priority_level'] == 'C':
                        row_cells[0].paragraphs[0].runs[0].font.color.rgb = RGBColor(0, 0, 139)  # 深蓝色
                
                # 设置所有行的任务内容列宽度为约50个字符
                from docx.shared import Cm
                for row in table.rows:
                    # 任务内容列：约50个字符宽度
                    row.cells[3].width = Cm(8)  # 约50个字符宽度
                
                # 如果任务数量超过5个，添加说明
                if len(plan_tasks) > 5:
                    more_text = f"（共 {len(plan_tasks)} 条计划任务，详细清单见附件）"
                    more_paragraph = doc.add_paragraph()
                    more_run = more_paragraph.add_run(more_text)
                    more_run.font.size = docx.shared.Pt(10)
                    more_run.font.italic = True
                    doc.add_paragraph()
            
            # 保存完整任务列表用于附件
            self.plan_tasks_full = plan_tasks
        else:
            plan_text = "明日暂无计划任务。"
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(plan_text)
            run.font.size = docx.shared.Pt(11)
        
        doc.add_paragraph()
        
        # 5. 需要院方处理的清单
        print("步骤5: 添加院方处理清单章节")
        self.add_section(doc, '5. 需要院方处理的清单')
        hospital_tasks = []
        for _, row in self.df.iterrows():
            status = row['task_status']
            
            if status != '已完成':
                # 简化判断：状态中包含"院方"即可
                if self.fields['status'] in row:
                    raw_status = str(row[self.fields['status']])
                    if '院方' in raw_status:
                        hospital_tasks.append(row)
        
        if hospital_tasks:
            # 创建表格
            table = doc.add_table(rows=1, cols=3)
            table.style = 'Table Grid'
            # 设置表格宽度为页面宽度
            table.autofit = True
            table.allow_autofit = True
            
            # 设置表头
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = '序号'
            hdr_cells[1].text = '任务内容'
            hdr_cells[2].text = '需要院方配合的工作'
            
            # 设置表头样式
            for cell in hdr_cells:
                cell.paragraphs[0].runs[0].font.bold = True
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 填充数据
            for i, task in enumerate(hospital_tasks[:5]):  # 最多显示5条
                row_cells = table.add_row().cells
                # 序号列：右对齐（数字）
                row_cells[0].text = str(i+1)
                row_cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
                # 任务内容列：左对齐
                row_cells[1].text = str(task[self.fields['task_content']])
                row_cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
                
                action = "配合完成相关工作"
                task_content = str(task[self.fields['task_content']])
                if '需提供' in task_content:
                    action = "提供相关资料"
                elif '需确认' in task_content:
                    action = "确认相关事项"
                
                # 需要院方配合的工作列：左对齐
                row_cells[2].text = f"{action}，建议截止时间：明日12:00前"
                row_cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
            
            # 设置所有行的任务内容列宽度为约50个字符
            from docx.shared import Cm
            for row in table.rows:
                # 任务内容列：约50个字符宽度
                row.cells[1].width = Cm(8)  # 约50个字符宽度
        else:
            hospital_text = "今日无需要院方处理的紧急事项，后续有需求将及时同步。"
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(hospital_text)
            run.font.size = docx.shared.Pt(11)
        
        doc.add_paragraph()
        
        # 6. 附件
        print("步骤6: 添加附件章节")
        self.add_section(doc, '6. 附件')
        
        # 添加今日完成任务Excel附件
        if hasattr(self, 'today_completed_full') and self.today_completed_full:
            print("步骤6.1: 添加今日完成任务Excel附件")
            # 创建Excel附件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            excel_filename = f"今日完成任务清单_{timestamp}.xlsx"
            excel_path = self.create_excel_attachment(
                self.today_completed_full, 
                excel_filename, 
                '今日完成任务'
            )
            
            if excel_path:
                # 添加Excel文件作为附件（只保留超链接）
                attachment_successful = self.add_attachment_to_word(
                    doc, 
                    excel_path, 
                    excel_filename
                )
                if attachment_successful:
                    print(f"✅ 今日完成任务Excel附件添加成功: {excel_filename}")
                else:
                    print("❌ 今日完成任务Excel附件添加失败")
        
        # 添加明日计划任务Excel附件
        if hasattr(self, 'plan_tasks_full') and self.plan_tasks_full:
            print("步骤6.2: 添加明日计划任务Excel附件")
            # 创建Excel附件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            excel_filename = f"明日计划任务清单_{timestamp}.xlsx"
            excel_path = self.create_excel_attachment(
                self.plan_tasks_full, 
                excel_filename, 
                '明日计划任务'
            )
            
            if excel_path:
                # 添加Excel文件作为附件（只保留超链接）
                attachment_successful = self.add_attachment_to_word(
                    doc, 
                    excel_path, 
                    excel_filename
                )
                if attachment_successful:
                    print(f"✅ 明日计划任务Excel附件添加成功: {excel_filename}")
                else:
                    print("❌ 明日计划任务Excel附件添加失败")
        
        # 添加延期任务Excel附件
        if hasattr(self, 'overdue_tasks_full') and self.overdue_tasks_full:
            print("步骤6.3: 添加延期任务Excel附件")
            # 创建Excel附件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            excel_filename = f"延期任务清单_{timestamp}.xlsx"
            excel_path = self.create_excel_attachment(
                self.overdue_tasks_full, 
                excel_filename, 
                '延期任务'
            )
            
            if excel_path:
                # 添加Excel文件作为附件（只保留超链接）
                attachment_successful = self.add_attachment_to_word(
                    doc, 
                    excel_path, 
                    excel_filename
                )
                if attachment_successful:
                    print(f"✅ 延期任务Excel附件添加成功: {excel_filename}")
                else:
                    print("❌ 延期任务Excel附件添加失败")
        
        doc.add_paragraph()
        
        # 保存文档
        print("步骤7: 保存Word报告文件")
        # 确保report文件夹存在（在项目根目录）
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(script_dir))
        report_dir = os.path.join(project_root, "report")
        if not os.path.exists(report_dir):
            os.makedirs(report_dir)
            print(f"✅ 创建report文件夹: {report_dir}")
        
        output_file = f"医疗软件上线项目日报_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.docx"
        output_path = os.path.join(report_dir, output_file)
        doc.save(output_path)
        print(f"✅ Word日报已成功生成并保存到: '{output_path}'")
        print(f"✅ 报告生成完成！")
        print(f"\n📊 生成总结:")
        print(f"   • 处理Excel文件: {self.excel_file}")
        print(f"   • 生成报告文件: {output_path}")
        print(f"   • 报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return True
    
    def add_section(self, doc, title):
        """添加章节标题"""
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(title)
        run.font.size = docx.shared.Pt(12)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 51, 102)  # 深蓝色
        # 设置章节标题字体为宋体
        run.font.name = '宋体'
        run.font._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    def add_hyperlink(self, paragraph, url, text):
        """添加超链接到段落"""
        try:
            # 创建超链接关系
            part = paragraph.part
            r_id = part.relate_to(url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
            
            # 创建超链接元素
            hyperlink = docx.oxml.shared.OxmlElement('w:hyperlink')
            hyperlink.set(docx.oxml.shared.qn('r:id'), r_id)
            hyperlink.set(docx.oxml.shared.qn('w:history'), '1')
            
            # 创建运行元素
            new_run = docx.oxml.shared.OxmlElement('w:r')
            rPr = docx.oxml.shared.OxmlElement('w:rPr')
            new_run.append(rPr)
            t = docx.oxml.shared.OxmlElement('w:t')
            t.text = text
            new_run.append(t)
            hyperlink.append(new_run)
            
            # 添加到段落
            paragraph._p.append(hyperlink)
            
            # 添加一个普通的运行来返回，因为超链接中的运行可能无法直接访问
            run = paragraph.add_run()
            run.text = text
            run.font.color.rgb = RGBColor(0, 0, 255)
            run.underline = True
            return run
        except Exception as e:
            print(f"创建超链接失败: {e}")
            # 失败时添加普通文本
            run = paragraph.add_run(text)
            run.font.color.rgb = RGBColor(0, 0, 255)
            run.underline = True
            return run
    
    def create_excel_attachment(self, tasks, filename, sheet_name):
        """创建Excel附件文件"""
        try:
            # 创建一个临时目录
            temp_dir = tempfile.mkdtemp()
            excel_path = os.path.join(temp_dir, filename)
            
            # 创建Excel写入器
            with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
                # 准备数据
                data = []
                for i, task in enumerate(tasks, 1):
                    # 安全获取任务内容
                    task_content = ""
                    if self.fields['task_content'] in task:
                        task_content = str(task[self.fields['task_content']])
                    elif '问题描述' in task:
                        task_content = str(task['问题描述'])
                    
                    # 安全获取其他字段
                    priority = task.get('priority_level', '')
                    category = task.get('task_category', '')
                    complete_date = task.get('complete_date', '')
                    plan_date = task.get('plan_complete_date', '')
                    
                    # 获取责任人
                    owner = ''
                    # 优先取交付责任人
                    if self.fields.get('owner') and self.fields['owner'] in task:
                        owner_val = task[self.fields['owner']]
                        if pd.notna(owner_val):
                            owner = str(owner_val)
                    # 如果没有交付责任人，从%责任人%中找一个
                    if not owner:
                        # 查找包含"责任人"的字段
                        for key in task:
                            if '责任人' in key:
                                owner_val = task[key]
                                if pd.notna(owner_val):
                                    owner = str(owner_val)
                                    break
                    
                    # 根据sheet_name决定使用哪个日期
                    if sheet_name == '今日完成任务':
                        date_value = complete_date
                    elif sheet_name == '延期任务':
                        date_value = plan_date
                    else:
                        date_value = plan_date
                    
                    # 获取状态（用于延期任务）
                    status = ''
                    if sheet_name == '延期任务':
                        status = task.get('task_status', '')
                        # 尝试获取原始状态
                        if self.fields.get('status') and self.fields['status'] in task:
                            status_val = task[self.fields['status']]
                            if pd.notna(status_val):
                                status = str(status_val)
                    
                    # 构建数据字典
                    data_dict = {
                        '序号': i,
                        '优先级': priority,
                        '条线': category,
                        '任务内容': task_content,
                        '完成时间' if sheet_name == '今日完成任务' else '计划完成时间': date_value,
                        '责任人': owner
                    }
                    
                    # 为延期任务添加状态列
                    if sheet_name == '延期任务':
                        data_dict['状态'] = status
                    
                    data.append(data_dict)
                
                # 创建DataFrame
                df = pd.DataFrame(data)
                
                # 写入Excel
                df.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # 获取xlsxwriter工作簿和工作表对象
                workbook = writer.book
                worksheet = writer.sheets[sheet_name]
                
                # 设置列宽
                worksheet.set_column('A:A', 8)    # 序号
                worksheet.set_column('B:B', 10)   # 优先级
                worksheet.set_column('C:C', 15)   # 条线
                worksheet.set_column('D:D', 40)   # 任务内容
                worksheet.set_column('E:E', 15)   # 时间
                worksheet.set_column('F:F', 15)   # 责任人
                # 为延期任务添加状态列宽度
                if sheet_name == '延期任务':
                    worksheet.set_column('G:G', 15)   # 状态
                
                # 添加表头格式
                header_format = workbook.add_format({
                    'bold': True,
                    'text_wrap': True,
                    'valign': 'top',
                    'fg_color': '#D7E4BC',
                    'border': 1
                })
                
                # 写入表头
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, header_format)
            
            return excel_path
        except Exception as e:
            print(f"创建Excel附件失败: {e}")
            return None
    
    def add_attachment_to_word(self, doc, file_path, display_name):
        """将Excel文件添加为报告附件"""
        try:
            # 确保report文件夹存在（在项目根目录）
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(script_dir))
            report_dir = os.path.join(project_root, "report")
            if not os.path.exists(report_dir):
                os.makedirs(report_dir)
                print(f"✅ 创建report文件夹: {report_dir}")
            
            # 复制Excel文件到report文件夹
            import shutil
            dest_path = os.path.join(report_dir, display_name)
            shutil.copy2(file_path, dest_path)
            
            # 只添加超链接，去掉所有说明
            doc.add_paragraph()
            # 创建超链接
            hyperlink_para = doc.add_paragraph()
            hyperlink = self.add_hyperlink(hyperlink_para, dest_path, os.path.basename(dest_path))
            hyperlink.font.color.rgb = RGBColor(0, 0, 255)  # 蓝色
            hyperlink.underline = True
            
            print(f"✅ Excel附件已成功添加: {display_name}")
            print(f"✅ Excel文件已保存到: {dest_path}")
            
            return True
        except Exception as e:
            print(f"添加附件到Word失败: {e}")
            # 失败时使用极简备用方法
            import shutil
            # 确保report文件夹存在（与scripts同一级）
            report_dir = os.path.join(os.path.dirname(os.getcwd()), "report")
            if not os.path.exists(report_dir):
                os.makedirs(report_dir)
                print(f"✅ 创建report文件夹: {report_dir}")
            
            dest_path = os.path.join(report_dir, display_name)
            shutil.copy2(file_path, dest_path)
            
            doc.add_paragraph()
            para = doc.add_paragraph()
            run = para.add_run()
            run.add_break()
            run.add_text(f"附件: {display_name}")
            run.add_break()
            para.add_run(f"Excel文件已保存到: {dest_path}")
            
            print(f"⚠️ 使用备用方法保存Excel附件: {dest_path}")
            return True

if __name__ == "__main__":
    # 测试脚本
    import sys
    import os
    if len(sys.argv) > 1:
        excel_file = sys.argv[1]
    else:
        # 默认使用"医疗软件项目上线报告管理-工作底稿"作为源文件名
        # 尝试多种可能的路径
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(script_dir))
        
        # 可能的文件路径
        possible_files = [
            # 项目根目录
            os.path.join(project_root, "医疗软件项目上线报告管理-工作底稿.xlsx"),
            # 当前工作目录
            os.path.join(os.getcwd(), "医疗软件项目上线报告管理-工作底稿.xlsx"),
            # 脚本所在目录的上上级
            os.path.join(script_dir, "../../医疗软件项目上线报告管理-工作底稿.xlsx"),
            # 其他可能的文件名
            os.path.join(project_root, "医疗软件项目上线报告管理-工作底稿-1.xlsx"),
            os.path.join(project_root, "医疗软件项目上线报告管理-工作底稿-2.xlsx"),
            os.path.join(project_root, "《工作底稿》--六安人民医院 (1)_no_images.xlsx"),
            os.path.join(project_root, "工作底稿.xlsx")
        ]
        
        excel_file = None
        for file in possible_files:
            if os.path.exists(file):
                excel_file = file
                print(f"使用源文件: {file}")
                break
        
        if not excel_file:
            print("未找到源Excel文件，请手动指定文件路径")
            sys.exit(1)
    report_generator = WordReportGenerator(excel_file)
    report_generator.generate_word_report()
