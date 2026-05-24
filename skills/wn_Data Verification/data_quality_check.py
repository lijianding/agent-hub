import pandas as pd
import pyodbc
import cx_Oracle
from docx import Document
from docx.shared import Inches
import os
from datetime import datetime

class DatabaseConnector:
    def __init__(self, db_type, host, port, db_name, username, password, hospital_name):
        self.db_type = db_type.upper()
        # 标准化数据库类型
        if 'SQL' in self.db_type:
            self.db_type = 'SQL SERVER'
        elif 'ORA' in self.db_type:
            self.db_type = 'ORACLE'
        self.host = host
        self.port = port
        self.db_name = db_name
        self.username = username
        self.password = password
        self.hospital_name = hospital_name
        self.connection = None
    
    def connect(self):
        try:
            if self.db_type == 'ORACLE':
                try:
                    dsn = cx_Oracle.makedsn(self.host, self.port, service_name=self.db_name)
                    self.connection = cx_Oracle.connect(user=self.username, password=self.password, dsn=dsn)
                except cx_Oracle.DatabaseError as e:
                    error_message = str(e)
                    if 'DPI-1047' in error_message:
                        print("错误：Oracle客户端库缺失。请安装64位Oracle客户端库并设置PATH环境变量。")
                        print("详细错误信息：", error_message)
                        print("安装步骤：")
                        print("1. 访问Oracle官方网站下载64位Oracle Instant Client")
                        print("2. 解压到本地目录，例如：C:/Oracle/instantclient_19_15")
                        print("3. 将该目录添加到PATH环境变量中")
                        print("4. 重新启动命令提示符窗口")
                        print("\n如果您希望在不安装Oracle客户端库的情况下运行程序，请使用测试模式：")
                        print("python data_quality_check.py --test")
                        return False
                    else:
                        raise
            elif self.db_type == 'SQL SERVER':
                # 尝试多个SQL Server驱动程序
                drivers = [
                    '{ODBC Driver 17 for SQL Server}',
                    '{ODBC Driver 13 for SQL Server}',
                    '{ODBC Driver 11 for SQL Server}',
                    '{SQL Server Native Client 11.0}',
                    '{SQL Server}'
                ]
                
                connection_error = None
                for driver in drivers:
                    try:
                        conn_str = f'DRIVER={driver};SERVER={self.host},{self.port};DATABASE={self.db_name};UID={self.username};PWD={self.password}'
                        self.connection = pyodbc.connect(conn_str)
                        print(f"使用驱动程序: {driver}")
                        break
                    except Exception as e:
                        connection_error = e
                        print(f"尝试驱动程序 {driver} 失败: {str(e)}")
                
                if not self.connection:
                    if connection_error:
                        raise connection_error
                    else:
                        raise Exception("无法连接到SQL Server数据库，没有找到可用的驱动程序")
            else:
                raise ValueError(f"不支持的数据库类型: {self.db_type}")
            print(f"成功连接到{self.db_type}数据库: {self.db_name} (医院: {self.hospital_name})")
            return True
        except Exception as e:
            print(f"数据库连接失败: {str(e)}")
            return False
    
    def disconnect(self):
        if self.connection:
            self.connection.close()
            print(f"已断开与{self.db_type}数据库的连接 (医院: {self.hospital_name})")
    
    def execute_query(self, query):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()
            cursor.close()
            return rows
        except Exception as e:
            print(f"执行查询失败: {str(e)}")
            return None

class RuleParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.rules = []
    
    def parse_rules(self):
        try:
            df = pd.read_excel(self.file_path)
            print(f"成功读取规则文件，包含{len(df)}条规则")
            print(f"文件列名: {list(df.columns)}")
            
            # 解析规则
            for index, row in df.iterrows():
                rule_name = row.get('规则名称', '')
                handling_suggestion = row.get('处理建议', '')
                handling_opinion = row.get('处理意见', '')
                
                # 调试信息
                print(f"规则 {index+1}: {rule_name}, 处理建议: '{handling_suggestion}', 处理意见: '{handling_opinion}'")
                
                rule = {
                    'rule_name': rule_name,
                    'oracle_script': row.get('ORACLE核查脚本', ''),
                    'sql_server_script': row.get('SQL SERVER核查脚本', ''),
                    'handling_suggestion': handling_suggestion,
                    'handling_opinion': handling_opinion
                }
                self.rules.append(rule)
            
            return self.rules
        except Exception as e:
            print(f"读取规则文件失败: {str(e)}")
            return []

class DataQualityChecker:
    def __init__(self, connector, rules):
        self.connector = connector
        self.rules = rules
        self.results = []
    
    def check_data_quality(self):
        for rule in self.rules:
            if self.connector.db_type == 'ORACLE' and rule['oracle_script']:
                script = rule['oracle_script']
            elif self.connector.db_type == 'SQL SERVER' and rule['sql_server_script']:
                script = rule['sql_server_script']
            else:
                print(f"跳过规则 '{rule['rule_name']}'，没有对应数据库类型的脚本")
                continue
            
            print(f"执行规则: {rule['rule_name']}")
            rows = self.connector.execute_query(script)
            
            # 无论是否有结果，都添加到results列表中
            # 这样可以确保所有规则都能在报告中展示
            result = {
                'rule_name': rule['rule_name'],
                'has_result': bool(rows),
                'handling_suggestion': rule['handling_suggestion'],
                'handling_opinion': rule.get('handling_opinion', ''),
                'execution_result': rows or []
            }
            self.results.append(result)
            
            if rows:
                print(f"规则 '{rule['rule_name']}' 执行有结果")
            else:
                print(f"规则 '{rule['rule_name']}' 执行无结果")
        
        return self.results

class ReportGenerator:
    def __init__(self, results, db_info, total_rules):
        self.results = results
        self.db_info = db_info
        self.total_rules = total_rules
    
    def generate_report(self, output_path):
        try:
            doc = Document()
            
            # 添加标题
            title = doc.add_heading('数据质量核查报告', level=0)
            # 设置标题居中对齐
            title.alignment = 1  # 1 表示居中对齐
            
            # 添加汇总信息
            doc.add_heading('核查汇总', level=1)
            
            total_rules = self.total_rules
            has_result_rules = len([r for r in self.results if r.get('has_result', False)])
            no_result_rules = total_rules - has_result_rules
            
            summary_table = doc.add_table(rows=1, cols=2)
            summary_hdr = summary_table.rows[0].cells
            summary_hdr[0].text = '项目'
            summary_hdr[1].text = '数值'
            
            summary_items = [
                ('总核查规则数', str(total_rules)),
                ('发现问题的规则数', str(has_result_rules)),
                ('未发现问题的规则数', str(no_result_rules))
            ]
            
            for item in summary_items:
                row_cells = summary_table.add_row().cells
                row_cells[0].text = item[0]
                row_cells[1].text = item[1]
            
            # 添加数据库信息
            doc.add_heading('数据库信息', level=1)
            table = doc.add_table(rows=1, cols=2)
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = '项目'
            hdr_cells[1].text = '值'
            
            info_items = [
                ('医院连接名称', self.db_info.get('hospital_name', '')),
                ('数据库类型', self.db_info['db_type']),
                ('主机地址', self.db_info['host']),
                ('端口', str(self.db_info['port'])),
                ('数据库名', self.db_info['db_name']),
                ('用户名', self.db_info['username'])
            ]
            
            for item in info_items:
                row_cells = table.add_row().cells
                row_cells[0].text = item[0]
                row_cells[1].text = item[1]
            
            # 添加核查结果
            doc.add_heading('核查结果', level=1)
            
            # 过滤出有问题的规则（即有执行结果的规则）
            problematic_results = [result for result in self.results if result.get('has_result', False)]
            
            if not problematic_results:
                doc.add_paragraph('本次核查未发现任何问题。')
            else:
                # 为每个有问题的规则添加编号
                for index, result in enumerate(problematic_results, 1):
                    # 确保所有值都是字符串类型
                    rule_name = str(result.get('rule_name', ''))
                    handling_suggestion = str(result.get('handling_suggestion', ''))
                    handling_opinion = str(result.get('handling_opinion', ''))
                    
                    # 添加带编号的标题
                    numbered_rule_name = f"{index}. {rule_name}"
                    doc.add_heading(numbered_rule_name, level=2)
                    
                    # 合并执行处理和处理意见为处理说明
                    doc.add_paragraph('处理说明:', style='List Bullet')
                    
                    # 组合处理建议和处理意见
                    handling_instructions = []
                    if handling_suggestion:
                        handling_instructions.append(handling_suggestion)
                    if handling_opinion:
                        handling_instructions.append(handling_opinion)
                    
                    # 如果有处理说明内容，添加到报告中
                    if handling_instructions:
                        # 将多个处理说明合并为一个段落，或分别添加
                        for instruction in handling_instructions:
                            doc.add_paragraph(instruction, style='List Bullet 2')
                    else:
                        doc.add_paragraph('无处理说明', style='List Bullet 2')
                    
                    # 添加深度分析
                    doc.add_paragraph('深度分析:', style='List Bullet')
                    doc.add_paragraph('1. 问题原因分析：根据执行结果，该规则检测到了不符合预期的数据。', style='List Bullet 2')
                    doc.add_paragraph('2. 影响范围评估：此类问题可能会影响数据的准确性和一致性，进而影响业务决策。', style='List Bullet 2')
                    doc.add_paragraph('3. 建议解决方案：', style='List Bullet 2')
                    doc.add_paragraph('   - 对不符合规则的数据进行清洗和修正', style='List Bullet 3')
                    doc.add_paragraph('   - 建立数据录入校验机制，防止类似问题再次发生', style='List Bullet 3')
                    doc.add_paragraph('   - 定期执行数据质量核查，确保数据持续符合标准', style='List Bullet 3')
                    doc.add_paragraph('4. 参考标准：', style='List Bullet 2')
                    doc.add_paragraph('   - 《医院信息系统基本功能规范》', style='List Bullet 3')
                    doc.add_paragraph('   - 《电子病历系统功能应用水平分级评价方法及标准》', style='List Bullet 3')
                    doc.add_paragraph('   - 《健康医疗大数据标准体系》', style='List Bullet 3')
                    doc.add_paragraph('   - 《医疗机构病历管理规定》', style='List Bullet 3')
            
            # 保存报告
            doc.save(output_path)
            print(f"报告已生成: {output_path}")
            return True
        except Exception as e:
            print(f"生成报告失败: {str(e)}")
            return False

import argparse

def main():
    parser = argparse.ArgumentParser(description='数据质量核查工具')
    parser.add_argument('--hospital', type=str, help='医院连接名称')
    parser.add_argument('--db-type', type=int, choices=[1, 2], help='数据库类型 (1=ORACLE, 2=SQL SERVER)')
    parser.add_argument('--host', type=str, help='数据库IP')
    parser.add_argument('--port', type=int, help='数据库端口')
    parser.add_argument('--db-name', type=str, help='数据库名')
    parser.add_argument('--username', type=str, help='用户名')
    parser.add_argument('--password', type=str, help='密码')
    parser.add_argument('--test', action='store_true', help='启用测试模式，不实际连接数据库')
    
    args = parser.parse_args()
    
    # 数据库连接信息
    if args.hospital:
        hospital_name = args.hospital
    else:
        hospital_name = input("请输入医院连接名称: ")
    
    # 数据库类型选择
    if args.db_type:
        db_type_map = {
            1: 'ORACLE',
            2: 'SQL SERVER'
        }
        db_type = db_type_map[args.db_type]
    else:
        db_type_input = input("请输入数据库类型 (1=ORACLE, 2=SQL SERVER): ")
        db_type_map = {
            '1': 'ORACLE',
            '2': 'SQL SERVER'
        }
        
        if db_type_input not in db_type_map:
            print("无效的数据库类型选择")
            return
        
        db_type = db_type_map[db_type_input]
    
    print(f"选择的数据库类型: {db_type}")
    
    if args.host:
        host = args.host
    else:
        host = input("请输入数据库IP: (默认: 127.0.0.1) ") or "127.0.0.1"
    
    if args.port:
        port = args.port
    else:
        port = int(input("请输入数据库端口: "))
    
    if args.db_name:
        db_name = args.db_name
    else:
        db_name = input("请输入数据库名: (默认: WIN60) ") or "WIN60"
    
    if args.username:
        username = args.username
    else:
        username = input("请输入用户名: (默认: WINDBA) ") or "WINDBA"
    
    if args.password is not None:
        password = args.password
    else:
        password = input("请输入密码: ")
    
    print(f"医院名称: {hospital_name}")
    print(f"数据库IP: {host}")
    print(f"数据库端口: {port}")
    print(f"数据库名: {db_name}")
    print(f"用户名: {username}")
    
    # 规则文件路径
    rule_file = "数据质量规则.xlsx"
    
    if not os.path.exists(rule_file):
        print(f"规则文件不存在: {rule_file}")
        return
    
    # 检查是否启用测试模式
    test_mode = args.test
    
    if test_mode:
        print("启用测试模式，跳过实际数据库连接...")
        
        try:
            # 解析规则
            parser = RuleParser(rule_file)
            rules = parser.parse_rules()
            
            if not rules:
                print("没有解析到规则")
                return
            
            # 获取实际的规则总数
            total_rules = len(rules)
            print(f"实际规则总数: {total_rules}")
            
            # 模拟执行结果
            results = []
            for rule in rules:
                # 只包含相应数据库类型且有脚本的规则
                has_script = False
                if db_type == 'ORACLE' and rule['oracle_script'].strip():
                    has_script = True
                elif db_type == 'SQL SERVER' and rule['sql_server_script'].strip():
                    has_script = True
                
                if not has_script:
                    continue
                
                # 模拟有返回值的规则（随机50%的概率有结果）
                import random
                has_result = random.choice([True, False])
                
                # 无论是否有结果，都添加到results列表中
                # 这样可以确保所有规则都能在报告中展示
                result = {
                    'rule_name': rule['rule_name'],
                    'has_result': has_result,
                    'handling_suggestion': rule['handling_suggestion'],
                    'handling_opinion': rule['handling_opinion'],
                    'execution_result': []
                }
                results.append(result)
                
                if has_result:
                    print(f"规则 '{rule['rule_name']}' 执行有结果")
                else:
                    print(f"规则 '{rule['rule_name']}' 执行无结果")
            
            print(f"模拟执行了 {len(results)} 条规则")
            
            # 生成报告
            db_info = {
                'hospital_name': hospital_name,
                'db_type': db_type,
                'host': host,
                'port': port,
                'db_name': db_name,
                'username': username
            }
            
            report_generator = ReportGenerator(results, db_info, total_rules)
            # 添加时间戳，确保每次生成的报告编号不一样
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = f"数据质量核查报告_{hospital_name}_{db_type}_{db_name}_{timestamp}.docx"
            report_generator.generate_report(report_path)
            
            print("测试模式执行完成，报告已生成")
            
        except Exception as e:
            print(f"测试模式执行失败: {str(e)}")
    else:
        # 连接数据库
        connector = DatabaseConnector(db_type, host, port, db_name, username, password, hospital_name)
        if not connector.connect():
            print("数据库连接失败，程序退出")
            return
        
        try:
            # 解析规则
            parser = RuleParser(rule_file)
            rules = parser.parse_rules()
            
            if not rules:
                print("没有解析到规则")
                return
            
            # 获取实际的规则总数
            total_rules = len(rules)
            print(f"实际规则总数: {total_rules}")
            
            # 执行数据质量检查
            checker = DataQualityChecker(connector, rules)
            results = checker.check_data_quality()
            
            # 生成报告
            db_info = {
                'hospital_name': hospital_name,
                'db_type': connector.db_type,
                'host': host,
                'port': port,
                'db_name': db_name,
                'username': username
            }
            
            report_generator = ReportGenerator(results, db_info, total_rules)
            # 添加时间戳，确保每次生成的报告编号不一样
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = f"数据质量核查报告_{hospital_name}_{connector.db_type}_{db_name}_{timestamp}.docx"
            report_generator.generate_report(report_path)
            
        finally:
            # 断开数据库连接
            connector.disconnect()

if __name__ == "__main__":
    main()
