# 示例代码

本文档提供WinNing标准报表匹配分析器的使用示例。

## 示例1：基本使用

最简单的使用方式，使用默认配置分析报表。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from main import ReportAnalyzer

def main():
    # 创建分析器
    analyzer = ReportAnalyzer()
    
    try:
        # 初始化
        if not analyzer.initialize():
            print("初始化失败")
            return 1
        
        # 准备报表数据
        reports = [
            {
                "name": "财务科 - 特需人次",
                "scene": "门诊挂号退号",
                "filter": "挂号类别：特需",
                "indicators": ["有效挂号人次"],
                "dimensions": ["挂号科室", "挂号医生"]
            }
        ]
        
        # 分析报表
        results = analyzer.analyze_reports(reports)
        
        # 生成报告
        output_path = os.path.join(os.path.dirname(__file__), '..', 'output', '示例1结果.md')
        analyzer.generate_markdown_report(results, output_path)
        
        print("示例1完成")
        return 0
        
    finally:
        analyzer.cleanup()

if __name__ == "__main__":
    sys.exit(main())
```

## 示例2：自定义数据库配置

使用自定义数据库配置。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from main import ReportAnalyzer

def main():
    # 自定义数据库配置
    custom_config = {
        'host': '172.16.7.196',
        'port': 5432,
        'database': 'base_dcp_inex',
        'username': 'postgres',
        'password': 'K%mi2c%oe5l',
        'schema': 'inex'
    }
    
    # 使用自定义配置创建分析器
    analyzer = ReportAnalyzer(db_config=custom_config)
    
    try:
        if not analyzer.initialize():
            print("初始化失败")
            return 1
        
        reports = [
            {
                "name": "测试报表",
                "scene": "测试场景",
                "filter": "",
                "indicators": ["有效挂号人次"],
                "dimensions": ["科室"]
            }
        ]
        
        results = analyzer.analyze_reports(reports)
        
        output_path = os.path.join(os.path.dirname(__file__), '..', 'output', '示例2结果.md')
        analyzer.generate_markdown_report(results, output_path)
        
        print("示例2完成")
        return 0
        
    finally:
        analyzer.cleanup()

if __name__ == "__main__":
    sys.exit(main())
```

## 示例3：批量分析多个报表

批量分析多个报表。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from main import ReportAnalyzer

def main():
    analyzer = ReportAnalyzer()
    
    try:
        if not analyzer.initialize():
            print("初始化失败")
            return 1
        
        # 批量报表数据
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
                "dimensions": ["药品", "药品编码", "药品名称"]
            },
            {
                "name": "财务科 - 药库科室发药汇总单",
                "scene": "药库科室发药",
                "filter": "",
                "indicators": ["发药金额"],
                "dimensions": ["账目类别", "发药科室", "业务单元"]
            }
        ]
        
        results = analyzer.analyze_reports(reports)
        
        output_path = os.path.join(os.path.dirname(__file__), '..', 'output', '示例3结果.md')
        analyzer.generate_markdown_report(results, output_path)
        
        print(f"示例3完成，共分析 {len(reports)} 个报表")
        return 0
        
    finally:
        analyzer.cleanup()

if __name__ == "__main__":
    sys.exit(main())
```

## 示例4：使用数据库连接器直接查询

直接使用数据库连接器查询数据。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from db_connector import DatabaseConnector, get_default_config

def main():
    config = get_default_config()
    
    # 使用上下文管理器
    with DatabaseConnector(config) as db:
        # 查询指标
        print("=== 指标列表 ===")
        indicators = db.get_indicators()
        for i, (name, fact_table) in enumerate(indicators[:10], 1):
            print(f"{i}. {name} ({fact_table})")
        print(f"共 {len(indicators)} 个指标\n")
        
        # 查询维度
        print("=== 维度列表 ===")
        dimensions = db.get_dimensions()
        for i, (field, table) in enumerate(dimensions[:10], 1):
            print(f"{i}. {field} ({table})")
        print(f"共 {len(dimensions)} 个维度\n")
        
        # 查询关系
        print("=== 指标维度关系 ===")
        relations = db.get_indicator_dimension_relations()
        for i, (ind, fact, dim, dim_table) in enumerate(relations[:10], 1):
            print(f"{i}. {ind} -> {dim}")
        print(f"共 {len(relations)} 条关系\n")
    
    print("示例4完成")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

## 示例5：使用匹配器进行语义匹配

使用匹配器进行指标和维度的语义匹配。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from db_connector import DatabaseConnector, get_default_config
from utils import IndicatorDimensionMatcher, build_indicator_dimension_map

def main():
    config = get_default_config()
    
    with DatabaseConnector(config) as db:
        # 获取关系数据
        relations = db.get_indicator_dimension_relations()
        
        # 构建关系字典
        indicator_dim_map = build_indicator_dimension_map(relations)
        
        # 创建匹配器
        matcher = IndicatorDimensionMatcher(indicator_dim_map)
        
        # 测试指标匹配
        print("=== 指标匹配测试 ===")
        test_indicators = ["有效挂号人次", "发药金额", "不存在的指标"]
        for ind in test_indicators:
            std_ind, fact_table, supported = matcher.find_indicator(ind)
            status = "✅" if supported else "❌"
            print(f"{status} {ind} -> {std_ind or '未匹配'} ({fact_table or '-'})")
        
        print()
        
        # 测试维度匹配
        print("=== 维度匹配测试 ===")
        test_dimensions = ["挂号科室", "药品名称", "不存在的维度"]
        for dim in test_dimensions:
            std_dim, supported = matcher.find_dimension(dim)
            status = "✅" if supported else "❌"
            print(f"{status} {dim} -> {std_dim or '未匹配'}")
        
        print()
        
        # 测试指标维度关系
        print("=== 指标维度关系测试 ===")
        test_relations = [
            ("有效挂号人次", "科室标识"),
            ("有效挂号人次", "药品编码"),
            ("发药金额", "药品编码")
        ]
        for ind, dim in test_relations:
            std_ind, _, ind_supported = matcher.find_indicator(ind)
            std_dim, dim_supported = matcher.find_dimension(dim)
            
            if ind_supported and dim_supported:
                relation_supported = matcher.check_indicator_dimension_relation(std_ind, std_dim)
                status = "✅" if relation_supported else "❌"
                print(f"{status} {ind} + {dim} -> {'支持' if relation_supported else '不支持'}")
            else:
                print(f"⚠️  {ind} + {dim} -> 指标或维度未匹配")
    
    print("\n示例5完成")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

## 示例6：保存和加载关系数据

将关系数据保存到JSON文件，后续可直接加载使用。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from db_connector import DatabaseConnector, get_default_config
from utils import build_indicator_dimension_map, save_to_json, load_from_json

def main():
    config = get_default_config()
    output_file = os.path.join(os.path.dirname(__file__), '..', 'output', 'indicator_dim_map.json')
    
    # 第一步：从数据库获取并保存
    print("=== 从数据库获取数据 ===")
    with DatabaseConnector(config) as db:
        relations = db.get_indicator_dimension_relations()
        indicator_dim_map = build_indicator_dimension_map(relations)
        save_to_json(indicator_dim_map, output_file)
        print(f"已保存 {len(indicator_dim_map)} 个指标的关系数据")
    
    # 第二步：从文件加载
    print("\n=== 从文件加载数据 ===")
    loaded_data = load_from_json(output_file)
    print(f"已加载 {len(loaded_data)} 个指标的关系数据")
    
    # 验证数据
    print("\n=== 数据验证 ===")
    sample_indicator = list(loaded_data.keys())[0]
    print(f"示例指标: {sample_indicator}")
    print(f"事实表: {loaded_data[sample_indicator]['fact_table']}")
    print(f"维度数量: {len(loaded_data[sample_indicator]['dimensions'])}")
    
    print("\n示例6完成")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

## 示例7：自定义分析逻辑

自定义分析逻辑，处理特殊需求。

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from main import ReportAnalyzer

def main():
    analyzer = ReportAnalyzer()
    
    try:
        if not analyzer.initialize():
            print("初始化失败")
            return 1
        
        # 自定义报表数据
        reports = [
            {
                "name": "自定义分析报表",
                "scene": "自定义场景",
                "filter": "",
                "indicators": ["有效挂号人次", "发药金额"],
                "dimensions": ["科室", "药品"]
            }
        ]
        
        # 分析报表
        results = analyzer.analyze_reports(reports)
        
        # 自定义处理结果
        print("=== 自定义分析结果 ===")
        for result in results:
            print(f"\n报表: {result['name']}")
            print(f"不支持指标数: {len(result['unsupported_indicators'])}")
            print(f"不支持维度数: {len(result['unsupported_dimensions'])}")
            print(f"不支持关系数: {len(result['unsupported_relations'])}")
            
            # 输出详细信息
            if result['unsupported_indicators']:
                print("\n不支持的指标:")
                for item in result['unsupported_indicators']:
                    print(f"  - {item['indicator']}: {item['reason']}")
            
            if result['unsupported_dimensions']:
                print("\n不支持的维度:")
                for item in result['unsupported_dimensions']:
                    print(f"  - {item['dimension']}: {item['reason']}")
            
            if result['unsupported_relations']:
                print("\n不支持的关系:")
                for item in result['unsupported_relations']:
                    print(f"  - {item['indicator']} + {item['dimension']}: {item['reason']}")
        
        # 生成标准报告
        output_path = os.path.join(os.path.dirname(__file__), '..', 'output', '示例7结果.md')
        analyzer.generate_markdown_report(results, output_path)
        
        print("\n示例7完成")
        return 0
        
    finally:
        analyzer.cleanup()

if __name__ == "__main__":
    sys.exit(main())
```

## 运行示例

将示例代码保存到 `tests/` 目录下，然后运行：

```bash
cd tests
python 示例1_基本使用.py
python 示例2_自定义配置.py
python 示例3_批量分析.py
# ... 其他示例
```

## 注意事项

1. 确保数据库连接正常
2. 确保已安装所需依赖 (`pip install -r scripts/requirements.txt`)
3. 输出目录 `output/` 需要存在或自动创建
4. 示例代码仅供参考，实际使用时请根据需求调整
