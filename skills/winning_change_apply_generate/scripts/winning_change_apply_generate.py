import sys
sys.stdout.reconfigure(encoding='utf-8')
import os
import re
import time
from docx import Document

# 尝试导入 win32com 用于 .doc 转换
try:
    import win32com.client
    HAS_WIN32COM = True
except ImportError:
    HAS_WIN32COM = False

# 日志输出函数
def log(message):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}")

# 模板文件扩展名
template_ext = '.docx'

# 获取当前项目目录（技能运行时的相对路径）
def get_project_dir():
    # 优先使用环境变量中的 BASE_DIR（skill 运行时提供）
    base_dir = os.environ.get('BASE_DIR')
    if base_dir:
        return base_dir
    # 回退：使用当前工作目录
    cwd = os.getcwd()
    # 如果当前工作目录包含 .claude/skills，则向上两级
    if '.claude\\skills' in cwd or '.claude/skills' in cwd:
        return os.path.abspath(os.path.join(cwd, '..', '..'))
    # 否则返回当前工作目录（假设从项目根目录运行）
    return cwd

# 将 .doc 转换为临时 .docx
def convert_doc_to_docx(doc_path):
    """将 .doc 文件转换为临时 .docx 文件"""
    if not HAS_WIN32COM:
        raise ImportError("需要安装 pywin32 来处理 .doc 文件。请运行: pip install pywin32")

    # 每次转换创建独立的 Word 实例，避免干扰正在运行的 WPS/Word
    word = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        word.ScreenUpdating = False

        doc = word.Documents.Open(os.path.abspath(doc_path), ReadOnly=True, Visible=False, AddToRecentFiles=False)
        temp_docx = get_temp_name()

        # 保存为 .docx 格式 (16 代表 wdFormatXMLDocument)
        doc.SaveAs(os.path.abspath(temp_docx), FileFormat=16)
        doc.Close(SaveChanges=0)

        return temp_docx
    except Exception as e:
        log(f"转换 .doc 文件时出错: {e}")
        raise
    finally:
        # 确保退出 Word 实例
        if word is not None:
            try:
                word.Quit(SaveChanges=0)
            except:
                pass

# 生成唯一临时文件名
def get_temp_name(prefix='.tmp'):
    return f'{time.time()}_{prefix}.docx'

# 解析变更内容文件
def parse_change_file(file_path):
    doc = Document(file_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

    data = {
        'publish_no': '',
        'publish_theme': '',
        'deadline': '',
        'problem_desc': '',
        'fix_versions': '',
        'modify_module': '',
        'upgrade_desc': '',
        'test_cases': '',
        'tech_support': ''
    }

    def find_section_index(keyword):
        for i, p in enumerate(paragraphs):
            if keyword in p:
                return i
        return -1

    for p in paragraphs:
        if '发布编号' in p:
            match = re.search(r'(FB\d+)', p)
            if match:
                data['publish_no'] = match.group(1)

    for p in paragraphs:
        if '发布主题' in p:
            match = re.search(r'发布主题[：:]\s*(.+)', p)
            if match:
                data['publish_theme'] = match.group(1).strip()

    for p in paragraphs:
        if '变更时限' in p:
            match = re.search(r'变更时限[：:]\s*(.+)', p)
            if match:
                data['deadline'] = match.group(1).strip()

    idx = find_section_index('一、问题')
    if idx == -1:
        idx = find_section_index('一、问题简述')
    if idx >= 0:
        next_idx = find_section_index('二、')
        if next_idx > idx:
            data['problem_desc'] = '\n'.join(paragraphs[idx+1:next_idx]).strip()
        elif idx + 1 < len(paragraphs):
            data['problem_desc'] = paragraphs[idx + 1].strip()

    idx = find_section_index('二、')
    if idx >= 0:
        next_idx = find_section_index('三、')
        if next_idx > idx:
            data['fix_versions'] = '\n'.join(paragraphs[idx+1:next_idx]).strip()
        elif idx + 1 < len(paragraphs):
            data['fix_versions'] = paragraphs[idx + 1].strip()

    idx = find_section_index('三、')
    if idx >= 0:
        next_idx = find_section_index('四、')
        if next_idx > idx:
            data['modify_module'] = '\n'.join(paragraphs[idx+1:next_idx]).strip()
        elif idx + 1 < len(paragraphs):
            data['modify_module'] = paragraphs[idx + 1].strip()

    idx = find_section_index('四、升级说明')
    if idx >= 0:
        next_idx = find_section_index('五、')
        if next_idx > idx:
            data['upgrade_desc'] = '\n'.join(paragraphs[idx+1:next_idx]).strip()
        elif idx + 1 < len(paragraphs):
            data['upgrade_desc'] = paragraphs[idx + 1].strip()

    idx = find_section_index('五、')
    if idx >= 0:
        next_idx = find_section_index('六、')
        if next_idx > idx:
            data['test_cases'] = '\n'.join(paragraphs[idx+1:next_idx]).strip()
        elif idx + 1 < len(paragraphs):
            data['test_cases'] = paragraphs[idx + 1].strip()

    idx = find_section_index('六、技术支持')
    if idx >= 0:
        next_idx = find_section_index('七、')
        if next_idx > idx:
            data['tech_support'] = '\n'.join(paragraphs[idx+1:next_idx]).strip()
        elif idx + 1 < len(paragraphs):
            data['tech_support'] = paragraphs[idx + 1].strip()

    return data

# 读取医院信息（多家医院）
def read_hospital_info(file_path):
    hospitals = []
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    sections = content.split('\n\n')

    for section in sections:
        if not section.strip():
            continue

        hospital = {}
        lines = [line.strip() for line in section.split('\n') if line.strip()]

        for line in lines:
            if '医院客户全称' in line:
                hospital['hospital_name'] = line.split('：')[-1].strip()
            elif '计划升级时间' in line:
                hospital['upgrade_date'] = line.split('：')[-1].strip()
            elif '测试时间' in line:
                hospital['test_time'] = line.split('：')[-1].strip()
            elif '测试结果' in line:
                hospital['test_result'] = line.split('：')[-1].strip()
            elif '测试地点' in line:
                hospital['test_location'] = line.split('：')[-1].strip()
            elif '实施人员' in line:
                hospital['implement_person'] = line.split('：')[-1].strip()
            elif '院方参与人员' in line:
                hospital['hospital_person'] = line.split('：')[-1].strip()

        if hospital:
            hospitals.append(hospital)

    return hospitals

# 生成变更申请.docx
def create_change_request(data, output_dir):
    template_file = os.path.join(get_project_dir(), 'references', '变更申请' + template_ext)

    # 直接使用 .docx 模板
    doc = Document(template_file)

    table = doc.tables[0]

    table.rows[0].cells[0].text = '客    户：'
    table.rows[0].cells[1].text = data['hospital_name']

    table.rows[1].cells[0].text = '变更标题/\n模块信息：'
    table.rows[1].cells[1].text = data['publish_theme']
    table.rows[1].cells[2].text = '变更原因：'
    table.rows[1].cells[3].text = data['problem_desc']

    table.rows[2].cells[0].text = '紧 急 度：'
    table.rows[2].cells[1].text = '一般'
    table.rows[2].cells[2].text = '计划日期：'
    table.rows[2].cells[3].text = data['upgrade_date']

    table.rows[3].cells[0].text = '申 请 人：'
    table.rows[3].cells[1].text = data['implement_person']
    table.rows[3].cells[2].text = '测试情况：'
    table.rows[3].cells[3].text = data['test_result']

    table.rows[4].cells[0].text = '关联费用'
    table.rows[4].cells[1].text = '否'
    table.rows[4].cells[2].text = '关联三方'
    table.rows[4].cells[3].text = '否'

    table.rows[5].cells[0].text = '变更摘要：'
    table.rows[5].cells[1].text = data['problem_desc']

    change_risk = f"风险等级：中等\n影响范围：{data['modify_module']}\n修改版本：{data['fix_versions']}\n风险说明：涉及核心功能，升级期间建议暂停相关业务操作"
    table.rows[6].cells[0].text = '变更风险/\n影响分析：'
    table.rows[6].cells[1].text = change_risk

    steps = data['upgrade_desc'].replace('\n', '。')
    table.rows[7].cells[0].text = '变更内容/\n具体具体步骤:'
    table.rows[7].cells[1].text = steps

    table.rows[8].cells[0].text = '实施情况：'
    table.rows[8].cells[1].text = f"院方测试验收人员：{data['hospital_person']}               测试验收日期：{data['test_time']}\n \n院方负责人签字：                 实施日期：{data['upgrade_date']}\n                        \n实施变更人员：{data['implement_person']}                   变更日期：{data['upgrade_date']}"

    output_file = os.path.join(output_dir, f"{data['hospital_name']}_变更申请.docx")
    doc.save(output_file)
    log(f"  生成 {data['hospital_name']}_变更申请.docx")

# 生成测试报告.docx
def create_test_report(data, output_dir):
    template_file = os.path.join(get_project_dir(), 'references', '测试报告' + template_ext)

    # 直接使用 .docx 模板
    doc = Document(template_file)

    for para in doc.paragraphs:
        if '医院：' in para.text:
            para.text = f"医院：{data['hospital_name']}"
        elif '变更标题/模块信息：' in para.text:
            para.text = f"变更标题/模块信息：{data['publish_theme']}"
        elif '时间：' in para.text:
            para.text = f"时间：{data['test_time']}"
        elif '地点：' in para.text:
            para.text = f"地点：{data['test_location']}"
        elif '参与人员：' in para.text:
            para.text = f"参与人员：{data['implement_person']}"
        elif '事件：' in para.text:
            para.text = f"事件：{data['publish_theme']}"

    test_table = doc.tables[0]
    test_steps = data['test_cases']

    test_data = [
        ['功能测试', '验证', test_steps[:200] if test_steps else '按升级说明验证', '验证功能正常', data['test_result']]
    ]

    while len(test_table.rows) < len(test_data) + 1:
        test_table.add_row()

    for i, row_data in enumerate(test_data):
        for j, cell_data in enumerate(row_data):
            if j < len(test_table.columns):
                test_table.rows[i+1].cells[j].text = cell_data

    output_file = os.path.join(output_dir, f"{data['hospital_name']}_测试报告.docx")
    doc.save(output_file)
    log(f"  生成 {data['hospital_name']}_测试报告.docx")

# 生成回退方案.docx
def create_rollback_plan(data, output_dir):
    template_file = os.path.join(get_project_dir(), 'references', '回退方案' + template_ext)

    # 直接使用 .docx 模板
    doc = Document(template_file)

    for para in doc.paragraphs:
        if '医院名称' in para.text and '回退方案' not in para.text:
            para.text = data['hospital_name']
        elif '实施负责人：' in para.text:
            para.text = f"实施负责人：{data['implement_person']}"
        elif '技术支持联系人：' in para.text:
            para.text = f"技术支持联系人：{data['tech_support']}"
        elif '院方配合人员：' in para.text:
            para.text = f"院方配合人员：{data['hospital_person']}"
        elif '第一联系人：' in para.text:
            para.text = f"第一联系人：{data['implement_person']}"
        elif '第二联系人：' in para.text:
            para.text = '第二联系人：技术支持部门'

    output_file = os.path.join(output_dir, f"{data['hospital_name']}_回退方案.docx")
    doc.save(output_file)
    log(f"  生成 {data['hospital_name']}_回退方案.docx")

# 生成实施计划.docx
def create_implement_plan(data, output_dir):
    template_file = os.path.join(get_project_dir(), 'references', '实施计划' + template_ext)

    # 直接使用 .docx 模板
    doc = Document(template_file)

    for para in doc.paragraphs:
        if '医院名称' in para.text and '升级变更计划' not in para.text:
            para.text = data['hospital_name']
        elif '目的：' in para.text:
            para.text = f"目的：{data['publish_theme']}"
        elif '医院方：' in para.text:
            para.text = f"医院方：{data['hospital_person']}"
        elif '公司方：' in para.text:
            para.text = f"公司方：{data['implement_person']}"

    for i, para in enumerate(doc.paragraphs):
        if '升级步骤' in para.text:
            insert_index = i + 1
            steps = data['upgrade_desc'].replace('\n', '。')
            step_content = [
                '三、升级后验证：',
                f'   {steps[:500]}',
                '',
                '二、升级执行：',
                '   按升级说明执行',
                '',
                '一、升级前准备：',
                '   备份相关文件和数据'
            ]
            for step in step_content:
                new_para = doc.paragraphs[insert_index].insert_paragraph_before('')
                new_para.text = step
            break

    if len(doc.tables) > 0:
        schedule_table = doc.tables[0]
        schedule_data = [
            [f"{data['upgrade_date']} 18:00-19:00", '环境准备，系统备份', data['implement_person']],
            [f"{data['upgrade_date']} 19:00-20:00", '执行升级', data['implement_person']],
            [f"{data['upgrade_date']} 20:00-21:00", '功能测试验证', data['implement_person']],
            [f"{data['upgrade_date']} 21:00-22:00", '院方验收测试', data['hospital_person']],
            [f"{data['upgrade_date']} 22:00-22:30", '系统确认，签字归档', f"{data['implement_person']}、{data['hospital_person']}"]
        ]

        while len(schedule_table.rows) < len(schedule_data) + 1:
            schedule_table.add_row()

        for i, row_data in enumerate(schedule_data):
            for j, cell_data in enumerate(row_data):
                if j < len(schedule_table.columns):
                    schedule_table.rows[i+1].cells[j].text = cell_data

    output_file = os.path.join(output_dir, f"{data['hospital_name']}_实施计划.docx")
    doc.save(output_file)
    log(f"  生成 {data['hospital_name']}_实施计划.docx")

# 生成登记内容.txt
def create_register_content(data, output_dir):
    content = f"""一、基本信息
变更：重大变更
客户：{data['hospital_name']}
变更时间：{data['upgrade_date']}

二、关联信息
重点发布单
发布编号：{data['publish_no']}
发布主题：{data['publish_theme']}

三、变更信息
变更范围：前台系统、后台系统
变更标题：{data['publish_theme']}
变更摘要：{data['problem_desc']}
变更内容：{data['modify_module']}
变更原因：重大发布修复
"""

    output_file = os.path.join(output_dir, f"{data['hospital_name']}_登记内容.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    log(f"  生成 {data['hospital_name']}_登记内容.txt")

# 主执行函数
def main():
    try:
        log("开始生成变更文档")
        project_dir = get_project_dir()
        log(f"项目目录: {project_dir}")
        
        change_content_dir = os.path.join(project_dir, 'input')
        template_dir = os.path.join(project_dir, 'references')
        output_base_dir = os.path.join(project_dir, 'output')
        hospital_info_file = os.path.join(project_dir, 'input', '变更信息.txt')

        # 检查模板文件是否存在
        required_templates = ['变更申请', '测试报告', '回退方案', '实施计划']
        for template in required_templates:
            template_path = os.path.join(template_dir, template + template_ext)
            if not os.path.exists(template_path):
                log(f"错误: 模板文件不存在: {template_path}")
                return
        log("所有模板文件检查通过")

        # 检查文件和目录
        log(f"检查变更内容目录: {change_content_dir}")
        if not os.path.exists(change_content_dir):
            log(f"错误: 变更内容目录不存在: {change_content_dir}")
            return
        
        log(f"检查变更模板目录: {template_dir}")
        if not os.path.exists(template_dir):
            log(f"错误: 变更模板目录不存在: {template_dir}")
            return
        
        log(f"检查变更信息文件: {hospital_info_file}")
        if not os.path.exists(hospital_info_file):
            log(f"错误: 变更信息文件不存在: {hospital_info_file}")
            return

        # 读取医院信息（多家医院）
        log("读取医院信息...")
        hospitals = read_hospital_info(hospital_info_file)
        log(f"读取医院信息{len(hospitals)} 家医院:")
        for h in hospitals:
            log(f"  - {h.get('hospital_name', '')}: {h.get('implement_person', '')}")

        # 读取变更内容文件
        change_files = [f for f in os.listdir(change_content_dir) if f.endswith('.docx')]
        log(f"找到变更内容文件: {len(change_files)} 个")
        for f in change_files:
            log(f"  - {f}")

        # 确保输出目录存在
        if not os.path.exists(output_base_dir):
            log(f"创建输出目录: {output_base_dir}")
            os.makedirs(output_base_dir)

        # 对每个变更内容文件生成文档
        for filename in change_files:
            log(f"处理文件: {filename}")

            # 读取变更内容
            change_file_path = os.path.join(change_content_dir, filename)
            log(f"读取变更内容: {change_file_path}")
            change_data = parse_change_file(change_file_path)
            log(f"变更内容解析完成: 发布编号={change_data['publish_no']}, 发布主题={change_data['publish_theme']}")

            # 创建变更内容文件夹（以文件名命名，去除扩展名）
            change_folder_name = os.path.splitext(filename)[0]
            change_output_dir = os.path.join(output_base_dir, change_folder_name)
            if not os.path.exists(change_output_dir):
                log(f"创建变更内容输出目录: {change_output_dir}")
                os.makedirs(change_output_dir)

            # 为每家医院生成文档
            for hospital in hospitals:
                hospital_name = hospital['hospital_name']
                log(f"处理医院: {hospital_name}")

                # 合并数据
                data = {**hospital, **change_data}

                # 创建医院输出文件夹（以医院全称命名）
                hospital_output_dir = os.path.join(change_output_dir, hospital_name)
                if not os.path.exists(hospital_output_dir):
                    log(f"创建医院输出目录: {hospital_output_dir}")
                    os.makedirs(hospital_output_dir)

                # 生成文档
                log(f"生成变更申请...")
                create_change_request(data, hospital_output_dir)
                log(f"生成测试报告...")
                create_test_report(data, hospital_output_dir)
                log(f"生成回退方案...")
                create_rollback_plan(data, hospital_output_dir)
                log(f"生成实施计划...")
                create_implement_plan(data, hospital_output_dir)
                log(f"生成登记内容...")
                create_register_content(data, hospital_output_dir)
                log(f"完成: {hospital_output_dir}")

        log(f"{'='*50}")
        log(f"所有文档已生成完成！")
        log(f"输出目录: {output_base_dir}")
        log(f"生成内容：")
        for filename in change_files:
            change_folder_name = os.path.splitext(filename)[0]
            log(f"  {change_folder_name}/")
            for hospital in hospitals:
                hospital_name = hospital['hospital_name']
                log(f"    - {hospital_name}/")
                log(f"      - {hospital_name}_变更申请.docx")
                log(f"      - {hospital_name}_测试报告.docx")
                log(f"      - {hospital_name}_回退方案.docx")
                log(f"      - {hospital_name}_实施计划.docx")
                log(f"      - {hospital_name}_登记内容.txt")
    except Exception as e:
        log(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
