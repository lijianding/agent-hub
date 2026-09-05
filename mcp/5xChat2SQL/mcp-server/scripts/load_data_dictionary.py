#!/usr/bin/env python3
"""
解析 references 下的 3 个数据字典 markdown 文件，导入 THIS4.dict_* 元数据表。

用法:
    cd D:\\agent-hub\\mcp\\5xChat2SQL\\mcp-server
    python scripts\\load_data_dictionary.py              # 默认读取 references 目录
    python scripts\\load_data_dictionary.py --clear       # 清空后重导
    python scripts\\load_data_dictionary.py --dry-run     # 只解析不入库，输出统计
"""

import re
import json
import sys
import os
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Tuple

import pyodbc

# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------
REFERENCES_DIR = Path(r"D:\agent-hub\mcp\5xChat2SQL\mcp-server\docs")
HIS_FILE = REFERENCES_DIR / "HIS总数据字典.md"
CIS_FILE = REFERENCES_DIR / "CIS总数据字典.md"
INS_FILE = REFERENCES_DIR / "国家版医疗保险数据字典表.md"

# HIS 自定义类型 → 标准 SQL 类型映射
HIS_TYPE_MAP = {
    "ut_xh12": "DECIMAL(12,0)",
    "ut_xh9": "DECIMAL(9,0)",
    "ut_syxh": "DECIMAL(14,0)",
    "ut_ksdm": "VARCHAR(12)",
    "ut_czyh": "VARCHAR(16)",
    "ut_bz": "INT",
    "ut_zt": "INT",
    "ut_rq16": "VARCHAR(16)",
    "ut_rq8": "VARCHAR(8)",
    "ut_name": "NVARCHAR(64)",
    "ut_py": "VARCHAR(20)",
    "ut_blh": "VARCHAR(24)",
    "ut_cardno": "VARCHAR(32)",
    "ut_sfzh": "VARCHAR(20)",
    "ut_sex": "VARCHAR(4)",
    "ut_mc64": "NVARCHAR(64)",
    "ut_mc256": "NVARCHAR(256)",
    "ut_mc32": "NVARCHAR(32)",
    "ut_mc16": "NVARCHAR(16)",
    "ut_dm12": "VARCHAR(12)",
    "ut_dm2": "VARCHAR(2)",
    "ut_dm4": "VARCHAR(4)",
    "ut_money": "DECIMAL(14,2)",
    "ut_memo": "NVARCHAR(MAX)",
    "ut_menu": "VARCHAR(32)",
    "ut_ybdm": "VARCHAR(12)",
    "ut_ybdwdm": "VARCHAR(12)",
    "ut_qxdm": "VARCHAR(12)",
    "ut_dqdm": "VARCHAR(12)",
    "ut_lsh": "VARCHAR(32)",
    "ut_pzh": "VARCHAR(20)",
    "char(1)": "CHAR(1)",
}

# DB 连接参数（从 .env 或硬编码）
DB_CONFIG = {
    "server": "172.16.102.43",
    "port": 1433,
    "database": "THIS4",
    "username": "hlsa",
    "password": "Llxzyy@2025",
}


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------
def clean(s: str) -> str:
    """清理字段值：去空白、去 markdown bold、去 emoji"""
    s = s.strip()
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)  # **bold** → bold
    return s


def clean_field_name(s: str) -> Tuple[str, bool, bool, bool, bool]:
    """从字段名中提取 emoji 标记，返回 (clean_name, is_pk, is_fk, is_date, is_flag)"""
    is_pk = '🔑' in s
    is_fk = '🔗' in s
    is_date = '📅' in s
    is_flag = '⚠️' in s
    s = re.sub(r'[🔑🔗📅⚠️️\s]', '', s).strip()
    return s, is_pk, is_fk, is_date, is_flag


def map_his_type(raw_type: str) -> str:
    """将 HIS 自定义类型映射为标准 SQL 类型"""
    raw = raw_type.strip().lower()
    if raw in HIS_TYPE_MAP:
        return HIS_TYPE_MAP[raw]
    # 处理 numeric(12 这种截断格式
    m = re.match(r'numeric\((\d+)', raw)
    if m:
        return f"NUMERIC({m.group(1)})"
    # 原样返回（大写）
    return raw_type.strip()


def parse_md_table(lines: List[str]) -> List[Dict[str, str]]:
    """解析 markdown 表格行，返回 list of dict（header→value）。自动清理 bold 标记"""
    rows = []
    header = None
    for line in lines:
        line = line.strip()
        if not line.startswith('|'):
            continue
        cells = [clean(c) for c in line.split('|')[1:-1]]
        if not cells:
            continue
        # 分隔行
        if all(re.match(r'^[-:]+$', c) for c in cells):
            continue
        if header is None:
            header = cells
        else:
            row = {}
            for i, h in enumerate(header):
                row[h] = cells[i] if i < len(cells) else ''
            rows.append(row)
    return rows


def extract_description(text: str) -> str:
    """从字段说明中提取枚举值说明，如 '0否/1是' → 返回枚举 JSON 和纯说明"""
    text = text.strip()
    # 检测枚举模式: 数字+中文/数字+中文
    enum_match = re.findall(r'(\d+)\s*[:：]?\s*([^\d/;,，]+)', text)
    if len(enum_match) >= 2:
        enum_dict = {k: v.strip() for k, v in enum_match}
        return json.dumps(enum_dict, ensure_ascii=False), text
    return None, text


# ---------------------------------------------------------------------------
# 解析器: HIS总数据字典
# ---------------------------------------------------------------------------
def parse_his_dictionary(filepath: Path) -> Dict:
    """解析 HIS总数据字典.md"""
    print(f"[HIS] 解析 {filepath.name} ...")
    text = filepath.read_text(encoding='utf-8')
    lines = text.split('\n')

    result = {
        'tables': [],       # [{table_name, chinese_name, db_name, module, description, key_fields, related_tables}]
        'columns': [],      # [{table_name, column_name, chinese_name, data_type, ...}]
        'relationships': [],
        'field_rules': [],
        'templates': [],
    }

    # ---- 阶段0: 从业务域分类段提取关系和表→模块映射 ----
    # 域标题 → 可读模块名映射
    domain_display_names = {
        'MZ_': '门诊', 'GH_': '门诊', 'SF_': '收费结算',
        'ZY_': '住院', 'BQ_': '病区医嘱',
        'YF_': '药房', 'YK_': '药库',
        'GZXYB': '医保',
        'YY_': '基础字典',
    }
    domain_module_map = {}  # table_name → module
    current_module = None
    for i, line in enumerate(lines[:300]):
        # 检测域标题
        m2 = re.match(r'###\s*\d+.*?[（(](.+?)[）)]', line)
        if m2:
            raw_module = m2.group(1)
            # 提取第一个前缀对应的可读名
            first_prefix = raw_module.split('/')[0].strip().rstrip('_') + '_'
            current_module = domain_display_names.get(first_prefix, raw_module.split('/')[0].strip())
            continue

        # 提取核心表中的 module 映射
        if current_module and line.strip().startswith('|') and '表名' not in line and '---' not in line:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if cells and re.match(r'[A-Z_]+', cells[0].replace('**', '')):
                tname = clean(cells[0])
                if tname:
                    domain_module_map[tname] = current_module

        # 提取关联关系（table.column → table.column）
        rel_match = re.match(r'\s*(\w+)\.(\w+)\s*→\s*(\w+)\.(\w+)', line)
        if rel_match:
            result['relationships'].append({
                'from_table': rel_match.group(1),
                'from_column': rel_match.group(2),
                'to_table': rel_match.group(3),
                'to_column': rel_match.group(4),
                'description': f'{rel_match.group(1)}.{rel_match.group(2)} → {rel_match.group(3)}.{rel_match.group(4)}',
                'db_name': 'THIS4',
            })

    # ---- 阶段1: 解析字段命名规则 (lines ~225-244) ----
    field_rules = []
    in_field_rules = False
    field_rules_lines = []
    for i, line in enumerate(lines):
        if '关键字段命名规则' in line:
            in_field_rules = True
            continue
        if in_field_rules:
            if line.strip().startswith('## ') and (line.strip().startswith('## 🔧') or 'SQL' in line):
                in_field_rules = False
                break
            if line.strip().startswith('|') and '---' not in line:
                field_rules_lines.append(line)

    if field_rules_lines:
        rows = parse_md_table(field_rules_lines)
        categories = ['通用字段', '状态码含义']
        cat_idx = 0
        for row in rows:
            field_name = clean(row.get('字段名', ''))
            meaning = clean(row.get('含义', ''))
            dtype = clean(row.get('数据类型', ''))
            if not field_name or field_name == '---':
                continue
            if field_name in ('jlzt值',):
                cat_idx = 1
                continue
            field_rules.append({
                'field_pattern': field_name,
                'chinese_name': meaning,
                'data_type': map_his_type(dtype) if dtype else None,
                'description': meaning,
                'category': categories[min(cat_idx, len(categories)-1)],
            })
    result['field_rules'] = field_rules

    # ---- 阶段3: 解析 SQL 模板 (lines ~247-297) ----
    templates = []
    in_templates = False
    current_template_name = None
    current_sql_lines = []
    for i, line in enumerate(lines):
        if 'SQL生成建议' in line or 'SQL生成模板' in line:
            in_templates = True
            continue
        if in_templates and line.strip().startswith('## ') and '使用建议' in line:
            in_templates = False
            break
        if in_templates:
            m = re.match(r'###\s+(.+)', line)
            if m:
                if current_template_name and current_sql_lines:
                    templates.append({
                        'template_name': current_template_name,
                        'sql_template': '\n'.join(current_sql_lines),
                        'module': current_template_name,
                    })
                current_template_name = m.group(1).strip()
                current_sql_lines = []
                continue
            if '```sql' in line:
                continue
            if line.strip() == '```':
                continue
            if current_template_name and line.strip():
                current_sql_lines.append(line)
    if current_template_name and current_sql_lines:
        templates.append({
            'template_name': current_template_name,
            'sql_template': '\n'.join(current_sql_lines),
            'module': current_template_name,
        })
    result['templates'] = templates

    # ---- 阶段4: 解析详细表定义 (line ~300+) ----
    tables = []
    columns = []
    relationships = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # 检测表头: ## TABLE_NAME
        m = re.match(r'^## ([A-Za-z_][A-Za-z0-9_]*)\s*$', line.strip())
        if m:
            table_name = m.group(1)
            table_desc = ''
            table_fields = []

            # 向后扫描，直到下一个 ## 或文件末尾
            j = i + 1
            field_table_lines = []
            in_field_section = False

            while j < len(lines):
                l = lines[j].strip()
                # 下一个表头
                if re.match(r'^## [A-Za-z_]', l):
                    break
                # 用途
                if l.startswith('**用途**'):
                    um = re.search(r'\*\*用途\*\*[：:]\s*(.+)', l)
                    if um:
                        table_desc = clean(um.group(1))
                # 字段列表 section
                if '字段列表' in l:
                    in_field_section = True
                    j += 1
                    continue
                if in_field_section and l.startswith('|'):
                    field_table_lines.append(lines[j])
                elif in_field_section and not l.startswith('|') and l and not l.startswith('-'):
                    if field_table_lines:
                        in_field_section = False

                # 关联关系（code block 中的箭头）
                rel_match = re.match(r'(\w+)\.(\w+)\s*→\s*(\w+)\.(\w+)', l)
                if rel_match:
                    relationships.append({
                        'from_table': rel_match.group(1),
                        'from_column': rel_match.group(2),
                        'to_table': rel_match.group(3),
                        'to_column': rel_match.group(4),
                        'description': f'{rel_match.group(1)}.{rel_match.group(2)} → {rel_match.group(3)}.{rel_match.group(4)}',
                        'db_name': 'THIS4',
                    })

                j += 1

            # 解析字段表
            if field_table_lines:
                rows = parse_md_table(field_table_lines)
                key_fields_list = []
                for row in rows:
                    raw_field = row.get('字段', '')
                    raw_type = row.get('类型', '')
                    raw_desc = row.get('说明', '')

                    fname, is_pk, is_fk, is_date, is_flag = clean_field_name(raw_field)
                    if not fname:
                        continue

                    ftype = map_his_type(raw_type)
                    fdesc = clean(raw_desc)

                    # 提取枚举值
                    enum_vals, pure_desc = extract_description(fdesc)

                    key_fields_list.append(fname)

                    columns.append({
                        'table_name': table_name,
                        'db_name': 'THIS4',
                        'column_name': fname,
                        'chinese_name': pure_desc if pure_desc and len(pure_desc) < 50 else None,
                        'data_type': ftype,
                        'nullable': None,
                        'is_primary_key': is_pk,
                        'is_foreign_key': is_fk,
                        'description': fdesc,
                        'enum_values': enum_vals,
                        'related_table': None,
                        'related_column': None,
                    })

                tables.append({
                    'table_name': table_name,
                    'chinese_name': table_desc if table_desc and len(table_desc) < 100 else None,
                    'db_name': 'THIS4',
                    'module': domain_module_map.get(table_name),
                    'description': table_desc,
                    'key_fields': ','.join(key_fields_list[:10]),
                    'related_tables': None,
                    'source_file': 'HIS总数据字典.md',
                })

            i = j
            continue
        i += 1

    result['tables'] = tables
    result['columns'] = columns
    result['relationships'].extend(relationships)

    print(f"[HIS] 解析完成: {len(tables)} 表, {len(columns)} 字段, {len(result['relationships'])} 关系")
    print(f"[HIS] 字段规则: {len(field_rules)}, 查询模板: {len(templates)}")
    return result


# ---------------------------------------------------------------------------
# 解析器: CIS总数据字典
# ---------------------------------------------------------------------------
def parse_cis_dictionary(filepath: Path) -> Dict:
    """解析 CIS总数据字典.md"""
    print(f"[CIS] 解析 {filepath.name} ...")
    text = filepath.read_text(encoding='utf-8')
    lines = text.split('\n')

    result = {
        'tables': [],
        'columns': [],
        'relationships': [],
        'field_rules': [],
        'templates': [],
    }

    # ---- 字段命名规则 (lines ~28-80) ----
    field_rules = []
    current_category = None
    for i, line in enumerate(lines):
        # 检测分类标题
        m = re.match(r'【(.+?)】', line.strip())
        if m:
            current_category = m.group(1)
            continue
        # 检测字段定义: - FIELD: description
        m2 = re.match(r'-\s+(\w+)\s*[:：]\s*(.+)', line.strip())
        if m2 and current_category:
            fname = m2.group(1)
            fdesc = m2.group(2).strip()
            # 提取数据类型
            dtype_match = re.search(r'(DECIMAL\(\d+,\d+\)|VARCHAR\(\d+\)|NVARCHAR\(\d+\)|INT|DATETIME|DATE|CHAR\(\d+\))', fdesc)
            dtype = dtype_match.group(1) if dtype_match else None
            # 清理描述
            if dtype:
                fdesc = fdesc.replace(dtype, '').strip()
            field_rules.append({
                'field_pattern': fname,
                'chinese_name': fdesc,
                'data_type': dtype,
                'description': fdesc,
                'category': current_category,
            })
    result['field_rules'] = field_rules

    # ---- 查询模板 (lines ~727+) ----
    templates = []
    in_template_section = False
    current_name = None
    current_sql = []
    for i, line in enumerate(lines):
        if '常用SQL模板' in line and line.startswith('## '):
            in_template_section = True
            continue
        if in_template_section:
            m = re.match(r'###\s+\d+\.\d+\s+(.+)', line)
            if m:
                if current_name and current_sql:
                    templates.append({
                        'template_name': current_name,
                        'sql_template': '\n'.join(current_sql),
                        'module': 'CIS',
                    })
                current_name = m.group(1).strip()
                current_sql = []
                continue
            if '```sql' in line:
                continue
            if line.strip() == '```' and current_sql:
                continue
            if line.strip() == '```':
                continue
            if current_name and line.strip():
                current_sql.append(line)
    if current_name and current_sql:
        templates.append({
            'template_name': current_name,
            'sql_template': '\n'.join(current_sql),
            'module': 'CIS',
        })
    result['templates'] = templates

    # ---- 表关联关系 (lines ~549-618) ----
    relationships = []
    in_rel_section = False
    for i, line in enumerate(lines):
        if '表间关联关系' in line and line.startswith('## '):
            in_rel_section = True
            continue
        if in_rel_section and line.startswith('## ') and '表间关联关系' not in line:
            in_rel_section = False
            continue
        if in_rel_section:
            # 匹配 JOIN 模板中的关联
            rel_match = re.match(r'(\w+)\.(\w+)\s*→\s*(\w+)\.(\w+)', line.strip())
            if not rel_match:
                rel_match = re.search(r'(\w+)\.(\w+)\s*(?:=|→)\s*(\w+)\.(\w+)', line)
            if rel_match and '→' in line:
                relationships.append({
                    'from_table': rel_match.group(1),
                    'from_column': rel_match.group(2),
                    'to_table': rel_match.group(3),
                    'to_column': rel_match.group(4),
                    'description': None,
                    'db_name': 'CIS',
                })

    # 从代码块中提取关联路径
    in_code_block = False
    for i, line in enumerate(lines):
        if '查询链' in line or '关联路径' in line:
            in_code_block = True
            continue
        if in_code_block and line.strip() == '```':
            in_code_block = False
            continue
        if in_code_block:
            rel_match = re.search(r'(\w+)\.(\w+)\s*(?:─→|→)\s*(\w+)\.(\w+)', line)
            if rel_match:
                key = (rel_match.group(1), rel_match.group(2), rel_match.group(3), rel_match.group(4))
                if not any(r['from_table'] == key[0] and r['from_column'] == key[1]
                           and r['to_table'] == key[2] and r['to_column'] == key[3]
                           for r in relationships):
                    relationships.append({
                        'from_table': key[0],
                        'from_column': key[1],
                        'to_table': key[2],
                        'to_column': key[3],
                        'description': None,
                        'db_name': 'CIS',
                    })
    result['relationships'].extend(relationships)

    # ---- 详细表定义 ----
    tables = []
    columns = []

    # 匹配表定义: ### TABLE_NAME - 中文名
    i = 0
    while i < len(lines):
        line = lines[i]

        # 匹配: ### TABLE_NAME - 中文名（核心） 或 ### TABLE_NAME - 中文名
        m = re.match(r'^###\s+([A-Z_][A-Z0-9_]*)\s*-\s*(.+?)(?:\s*[（(]核心[）)])?\s*$', line.strip())
        if m:
            table_name = m.group(1)
            chinese_name = clean(m.group(2))
            table_desc = ''
            table_purpose = ''

            # 向后扫描
            j = i + 1
            field_table_lines = []
            in_field_section = False

            while j < len(lines):
                l = lines[j].strip()
                # 下一个表头（### 或 ## 级别）
                if re.match(r'^##[#]?\s+[A-Z_]', l) or (re.match(r'^## \d', l)):
                    break
                # 表用途
                if l.startswith('**表用途**'):
                    um = re.search(r'\*\*表用途\*\*[：:]\s*(.+)', l)
                    if um:
                        table_desc = clean(um.group(1))
                # 字段section
                if '核心字段' in l or '关键字段' in l:
                    in_field_section = True
                    j += 1
                    continue
                if in_field_section and l.startswith('|'):
                    field_table_lines.append(lines[j])
                elif in_field_section and not l.startswith('|') and l and not l.startswith('-'):
                    if field_table_lines:
                        in_field_section = False

                # 关联关系
                rel_match = re.match(r'-\s+(\w+)\s*→\s*(\w+)\.(\w+)', l)
                if rel_match:
                    relationships.append({
                        'from_table': table_name,
                        'from_column': rel_match.group(1),
                        'to_table': rel_match.group(2),
                        'to_column': rel_match.group(3),
                        'description': f'{table_name}.{rel_match.group(1)} → {rel_match.group(2)}.{rel_match.group(3)}',
                        'db_name': 'CIS',
                    })

                j += 1

            # 解析字段表
            if field_table_lines:
                rows = parse_md_table(field_table_lines)
                for row in rows:
                    fname = clean(row.get('字段名称', '') or row.get('字段', ''))
                    fchinese = clean(row.get('中文名称', '') or row.get('中文名', ''))
                    ftype = clean(row.get('数据类型', '') or row.get('类型', ''))
                    fdesc = clean(row.get('说明', '') or row.get('描述', ''))

                    if not fname:
                        continue

                    enum_vals, pure_desc = extract_description(fdesc)
                    full_desc = fdesc
                    if fchinese and fchinese != fname:
                        full_desc = f"{fchinese}。{fdesc}" if fdesc else fchinese

                    columns.append({
                        'table_name': table_name,
                        'db_name': 'CIS',
                        'column_name': fname,
                        'chinese_name': fchinese if fchinese else None,
                        'data_type': ftype,
                        'nullable': None,
                        'is_primary_key': fname == 'XH' or '主键' in fdesc,
                        'is_foreign_key': '关联' in fdesc or '→' in fdesc,
                        'description': full_desc,
                        'enum_values': enum_vals,
                        'related_table': None,
                        'related_column': None,
                    })

            # 确定模块
            module = None
            if table_name.startswith('EMR_'):
                module = '电子病历'
            elif table_name.startswith('INP_'):
                module = '住院'
            elif table_name.startswith('OUTP_'):
                module = '门诊'
            elif table_name.startswith('CISDB_') or table_name.startswith('EMR_BLK') or table_name.startswith('DC_'):
                module = '接口'

            tables.append({
                'table_name': table_name,
                'chinese_name': chinese_name,
                'db_name': 'CIS',
                'module': module,
                'description': table_desc,
                'key_fields': None,
                'related_tables': None,
                'source_file': 'CIS总数据字典.md',
            })

            i = j
            continue

        # 也匹配只有表名没有中文名的情况: ### TABLE_NAME
        m2 = re.match(r'^###\s+([A-Z_][A-Z0-9_]*)\s*$', line.strip())
        if m2:
            # 跳过，不是表定义
            pass

        i += 1

    result['tables'] = tables
    result['columns'] = columns

    print(f"[CIS] 解析完成: {len(tables)} 表, {len(columns)} 字段, {len(relationships)} 关系")
    print(f"[CIS] 字段规则: {len(field_rules)}, 查询模板: {len(templates)}")
    return result


# ---------------------------------------------------------------------------
# 解析器: 国家版医疗保险数据字典表
# ---------------------------------------------------------------------------
def parse_insurance_dictionary(filepath: Path) -> Dict:
    """解析 国家版医疗保险数据字典表.md"""
    print(f"[INS] 解析 {filepath.name} ...")
    text = filepath.read_text(encoding='utf-8')
    lines = text.split('\n')

    result = {
        'tables': [],
        'columns': [],
        'relationships': [],
        'field_rules': [],
        'templates': [],
    }

    # ---- 表前缀命名规则 ----
    # 提取到 field_rules 中
    for i, line in enumerate(lines):
        if '表前缀命名规则' in line:
            # 读后面的表格
            table_lines = []
            j = i + 1
            while j < len(lines) and j < i + 30:
                if lines[j].strip().startswith('|'):
                    table_lines.append(lines[j])
                elif table_lines and not lines[j].strip():
                    break
                j += 1
            if table_lines:
                rows = parse_md_table(table_lines)
                for row in rows:
                    prefix = clean(row.get('前缀', ''))
                    meaning = clean(row.get('含义', ''))
                    scenario = clean(row.get('业务场景', ''))
                    if prefix:
                        result['field_rules'].append({
                            'field_pattern': prefix,
                            'chinese_name': meaning,
                            'data_type': None,
                            'description': scenario,
                            'category': '医保表前缀',
                        })
            break

    # ---- 详细表定义 ----
    tables = []
    columns = []
    relationships = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # 匹配: ### 2.1 TABLE_NAME - 中文名
        m = re.match(r'^###\s+\d+\.\d+\s+([A-Z_][A-Z0-9_]*)\s*-\s*(.+)', line.strip())
        if m:
            table_name = m.group(1)
            chinese_name = clean(m.group(2))
            table_desc = ''
            field_count = None

            j = i + 1
            field_table_lines = []
            in_field_section = False

            while j < len(lines):
                l = lines[j].strip()
                # 下一个 ### 标题
                if re.match(r'^###\s+', l):
                    break
                # 下一个 ## 标题
                if re.match(r'^## [^#]', l):
                    break
                # 表用途
                if l.startswith('**表用途**'):
                    um = re.search(r'\*\*表用途\*\*[：:]\s*(.+)', l)
                    if um:
                        table_desc = clean(um.group(1))
                # 字段数
                if l.startswith('**字段数**'):
                    fm = re.search(r'\*\*字段数\*\*[：:]\s*(\d+)', l)
                    if fm:
                        field_count = int(fm.group(1))
                # 核心字段 section
                if '核心字段' in l or (l.startswith('|') and '字段名' in l):
                    in_field_section = True
                if in_field_section and l.startswith('|'):
                    field_table_lines.append(lines[j])
                elif in_field_section and not l.startswith('|') and l and not l.startswith('-'):
                    if field_table_lines:
                        in_field_section = False

                # 关联关系
                rel_match = re.match(r'-\s+(\w+)\s*→\s*(\w+)\.(\w+)', l)
                if rel_match:
                    relationships.append({
                        'from_table': table_name,
                        'from_column': rel_match.group(1),
                        'to_table': rel_match.group(2),
                        'to_column': rel_match.group(3),
                        'description': f'{table_name}.{rel_match.group(1)} → {rel_match.group(2)}.{rel_match.group(3)}',
                        'db_name': 'THIS4',
                    })

                j += 1

            # 解析字段表
            if field_table_lines:
                rows = parse_md_table(field_table_lines)
                for row in rows:
                    fname = clean(row.get('字段名', ''))
                    fchinese = clean(row.get('中文名称', ''))
                    ftype = clean(row.get('数据类型', ''))
                    required = clean(row.get('是否必填', ''))
                    fdesc = clean(row.get('字段说明', ''))

                    if not fname or fname == '...':
                        continue

                    nullable = required == 'N' if required in ('Y', 'N') else None
                    enum_vals, pure_desc = extract_description(fdesc)
                    full_desc = fdesc
                    if fchinese and fchinese != fname:
                        full_desc = f"{fchinese}。{fdesc}" if fdesc else fchinese

                    columns.append({
                        'table_name': table_name,
                        'db_name': 'THIS4',
                        'column_name': fname,
                        'chinese_name': fchinese if fchinese else None,
                        'data_type': ftype,
                        'nullable': nullable,
                        'is_primary_key': '主键' in fdesc or fname == 'jssjh' or fname == 'jsxh',
                        'is_foreign_key': '→' in fdesc or '关联' in fdesc,
                        'description': full_desc,
                        'enum_values': enum_vals,
                        'related_table': None,
                        'related_column': None,
                    })

            # 确定模块
            module = None
            if 'MZ' in table_name:
                module = '医保门诊'
            elif 'ZY' in table_name:
                module = '医保住院'
            elif 'N' in table_name.split('_')[-1][:1] if '_' in table_name else False:
                module = '医保新版接口'
            else:
                module = '医保其他'

            tables.append({
                'table_name': table_name,
                'chinese_name': chinese_name,
                'db_name': 'THIS4',
                'module': module,
                'description': table_desc,
                'key_fields': None,
                'related_tables': None,
                'source_file': '国家版医疗保险数据字典表.md',
            })

            i = j
            continue
        i += 1

    result['tables'] = tables
    result['columns'] = columns
    result['relationships'].extend(relationships)

    print(f"[INS] 解析完成: {len(tables)} 表, {len(columns)} 字段, {len(result['relationships'])} 关系")
    return result


# ---------------------------------------------------------------------------
# 数据库操作
# ---------------------------------------------------------------------------
def get_connection():
    """获取 SQL Server 连接"""
    conn_str = (
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={DB_CONFIG['server']},{DB_CONFIG['port']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"UID={DB_CONFIG['username']};"
        f"PWD={DB_CONFIG['password']};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


def clear_tables(conn):
    """清空 dict_* 表"""
    cursor = conn.cursor()
    for table in ['dict_columns', 'dict_relationships', 'dict_field_rules', 'dict_query_templates', 'dict_tables']:
        cursor.execute(f"DELETE FROM dbo.{table}")
    conn.commit()
    print("[DB] 已清空所有 dict_* 表")


def insert_data(conn, data: Dict, db_name: str = None):
    """插入解析结果到 dict_* 表"""
    cursor = conn.cursor()
    counts = {'tables': 0, 'columns': 0, 'relationships': 0, 'field_rules': 0, 'templates': 0}

    # 插入表元数据
    for t in data.get('tables', []):
        try:
            cursor.execute("""
                MERGE dbo.dict_tables AS target
                USING (SELECT ? AS table_name, ? AS db_name) AS source
                ON target.table_name = source.table_name AND target.db_name = source.db_name
                WHEN MATCHED THEN UPDATE SET
                    chinese_name = ?, module = ?, description = ?,
                    key_fields = ?, related_tables = ?, source_file = ?
                WHEN NOT MATCHED THEN INSERT
                    (table_name, chinese_name, db_name, module, description, key_fields, related_tables, source_file)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """, [
                t['table_name'], t.get('db_name', db_name),
                t.get('chinese_name'), t.get('module'), t.get('description'),
                t.get('key_fields'), t.get('related_tables'), t.get('source_file'),
                t['table_name'], t.get('chinese_name'), t.get('db_name', db_name),
                t.get('module'), t.get('description'), t.get('key_fields'),
                t.get('related_tables'), t.get('source_file'),
            ])
            counts['tables'] += 1
        except Exception as e:
            print(f"  [WARN] 插入表 {t['table_name']} 失败: {e}")

    # 插入字段元数据
    for c in data.get('columns', []):
        try:
            cursor.execute("""
                MERGE dbo.dict_columns AS target
                USING (SELECT ? AS table_name, ? AS db_name, ? AS column_name) AS source
                ON target.table_name = source.table_name AND target.db_name = source.db_name AND target.column_name = source.column_name
                WHEN MATCHED THEN UPDATE SET
                    chinese_name = ?, data_type = ?, nullable = ?, is_primary_key = ?,
                    is_foreign_key = ?, description = ?, enum_values = ?,
                    related_table = ?, related_column = ?
                WHEN NOT MATCHED THEN INSERT
                    (table_name, db_name, column_name, chinese_name, data_type, nullable,
                     is_primary_key, is_foreign_key, description, enum_values, related_table, related_column)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, [
                c['table_name'], c.get('db_name', db_name), c['column_name'],
                c.get('chinese_name'), c.get('data_type'), c.get('nullable'),
                c.get('is_primary_key', 0), c.get('is_foreign_key', 0),
                c.get('description'), c.get('enum_values'),
                c.get('related_table'), c.get('related_column'),
                c['table_name'], c.get('db_name', db_name), c['column_name'],
                c.get('chinese_name'), c.get('data_type'), c.get('nullable'),
                c.get('is_primary_key', 0), c.get('is_foreign_key', 0),
                c.get('description'), c.get('enum_values'),
                c.get('related_table'), c.get('related_column'),
            ])
            counts['columns'] += 1
        except Exception as e:
            if 'truncat' not in str(e).lower():
                print(f"  [WARN] 插入字段 {c['table_name']}.{c['column_name']} 失败: {e}")

    # 插入关系
    for r in data.get('relationships', []):
        try:
            cursor.execute("""
                MERGE dbo.dict_relationships AS target
                USING (SELECT ? AS from_table, ? AS from_column, ? AS to_table, ? AS to_column) AS source
                ON target.from_table = source.from_table AND ISNULL(target.from_column,'') = ISNULL(source.from_column,'')
                   AND target.to_table = source.to_table AND ISNULL(target.to_column,'') = ISNULL(source.to_column,'')
                WHEN MATCHED THEN UPDATE SET description = ?, db_name = ?
                WHEN NOT MATCHED THEN INSERT
                    (from_table, from_column, to_table, to_column, description, db_name)
                VALUES (?, ?, ?, ?, ?, ?);
            """, [
                r['from_table'], r.get('from_column'), r['to_table'], r.get('to_column'),
                r.get('description'), r.get('db_name', db_name),
                r['from_table'], r.get('from_column'), r['to_table'], r.get('to_column'),
                r.get('description'), r.get('db_name', db_name),
            ])
            counts['relationships'] += 1
        except Exception as e:
            pass  # 关系重复很常见，静默忽略

    # 插入字段规则
    for f in data.get('field_rules', []):
        try:
            cursor.execute("""
                INSERT INTO dbo.dict_field_rules (field_pattern, chinese_name, data_type, description, category)
                VALUES (?, ?, ?, ?, ?)
            """, [
                f['field_pattern'], f.get('chinese_name'), f.get('data_type'),
                f.get('description'), f.get('category'),
            ])
            counts['field_rules'] += 1
        except Exception as e:
            pass

    # 插入查询模板
    for t in data.get('templates', []):
        try:
            cursor.execute("""
                INSERT INTO dbo.dict_query_templates (template_name, scenario, sql_template, description, module, db_name)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                t['template_name'], t.get('scenario'), t.get('sql_template'),
                t.get('description'), t.get('module'), t.get('db_name', db_name),
            ])
            counts['templates'] += 1
        except Exception as e:
            pass

    conn.commit()
    return counts


# ---------------------------------------------------------------------------
# 主函数
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description='加载数据字典到 THIS4.dict_* 表')
    parser.add_argument('--clear', action='store_true', help='清空后重导')
    parser.add_argument('--dry-run', action='store_true', help='只解析不入库')
    parser.add_argument('--source', choices=['his', 'cis', 'ins', 'all'], default='all',
                        help='指定数据源')
    args = parser.parse_args()

    # 解析
    all_data = {}
    if args.source in ('his', 'all'):
        all_data['his'] = parse_his_dictionary(HIS_FILE)
    if args.source in ('cis', 'all'):
        all_data['cis'] = parse_cis_dictionary(CIS_FILE)
    if args.source in ('ins', 'all'):
        all_data['ins'] = parse_insurance_dictionary(INS_FILE)

    # 统计
    total = {'tables': 0, 'columns': 0, 'relationships': 0, 'field_rules': 0, 'templates': 0}
    for src, data in all_data.items():
        for key in total:
            total[key] += len(data.get(key, []))

    print(f"\n{'='*50}")
    print(f"解析汇总:")
    print(f"  表: {total['tables']}")
    print(f"  字段: {total['columns']}")
    print(f"  关系: {total['relationships']}")
    print(f"  字段规则: {total['field_rules']}")
    print(f"  查询模板: {total['templates']}")
    print(f"{'='*50}")

    if args.dry_run:
        print("\n[DRY-RUN] 仅解析，不入库。")
        return

    # 连接数据库
    print("\n连接数据库 ...")
    try:
        conn = get_connection()
        print("[DB] 连接成功")
    except Exception as e:
        print(f"[ERROR] 数据库连接失败: {e}")
        sys.exit(1)

    if args.clear:
        clear_tables(conn)

    # 导入
    for src, data in all_data.items():
        print(f"\n导入 {src} ...")
        counts = insert_data(conn, data)
        print(f"  表: {counts['tables']}, 字段: {counts['columns']}, "
              f"关系: {counts['relationships']}, 规则: {counts['field_rules']}, "
              f"模板: {counts['templates']}")

    conn.close()
    print("\n✅ 数据字典导入完成！")


if __name__ == '__main__':
    main()
