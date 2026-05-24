# API 文档

## 概述

WinNing 标准报表匹配分析器提供以下核心API：

- `DatabaseConnector`: 数据库连接器
- `IndicatorDimensionMatcher`: 指标维度匹配器
- `ReportAnalyzer`: 报表分析器

## DatabaseConnector

数据库连接器，负责与PostgreSQL数据库交互。

### 初始化

```python
from db_connector import DatabaseConnector, get_default_config

# 使用默认配置
config = get_default_config()
db = DatabaseConnector(config)

# 连接数据库
db.connect()
```

### 方法

#### `connect() -> bool`

连接数据库。

**返回值**：
- `True`: 连接成功
- `False`: 连接失败

**示例**：
```python
if db.connect():
    print("连接成功")
else:
    print("连接失败")
```

#### `disconnect()`

断开数据库连接。

**示例**：
```python
db.disconnect()
```

#### `execute_query(sql: str) -> List[Tuple]`

执行SQL查询。

**参数**：
- `sql`: SQL查询语句

**返回值**：
- 查询结果列表，每个元素是一个元组

**示例**：
```python
results = db.execute_query("SELECT * FROM indicator LIMIT 10")
for row in results:
    print(row)
```

#### `get_indicators() -> List[Tuple]`

获取所有指标列表。

**返回值**：
- `[(指标名称, 事实表), ...]`

**示例**：
```python
indicators = db.get_indicators()
print(f"共 {len(indicators)} 个指标")
```

#### `get_dimensions() -> List[Tuple]`

获取所有维度列表。

**返回值**：
- `[(维度字段, 维度表), ...]`

**示例**：
```python
dimensions = db.get_dimensions()
print(f"共 {len(dimensions)} 个维度")
```

#### `get_indicator_dimension_relations() -> List[Tuple]`

获取指标与维度关系。

**返回值**：
- `[(指标名称, 事实表, 维度字段, 维度表), ...]`

**示例**：
```python
relations = db.get_indicator_dimension_relations()
print(f"共 {len(relations)} 条关系")
```

### 上下文管理器

支持 `with` 语句自动管理连接：

```python
with DatabaseConnector(config) as db:
    indicators = db.get_indicators()
    # 自动断开连接
```

---

## IndicatorDimensionMatcher

指标维度匹配器，负责指标和维度的语义匹配。

### 初始化

```python
from utils import IndicatorDimensionMatcher, build_indicator_dimension_map

# 构建指标维度关系字典
indicator_dim_map = build_indicator_dimension_map(relations)

# 创建匹配器
matcher = IndicatorDimensionMatcher(indicator_dim_map)
```

### 方法

#### `find_indicator(survey_indicator: str) -> Tuple[Optional[str], Optional[str], bool]`

查找指标匹配。

**参数**：
- `survey_indicator`: 调研指标名称

**返回值**：
- `(标准指标名称, 事实表名, 是否支持)`

**示例**：
```python
std_ind, fact_table, supported = matcher.find_indicator("有效挂号人次")
if supported:
    print(f"匹配成功: {std_ind}, 事实表: {fact_table}")
else:
    print("未找到匹配指标")
```

#### `find_dimension(survey_dimension: str) -> Tuple[Optional[str], bool]`

查找维度匹配。

**参数**：
- `survey_dimension`: 调研维度名称

**返回值**：
- `(标准维度名称, 是否支持)`

**示例**：
```python
std_dim, supported = matcher.find_dimension("挂号科室")
if supported:
    print(f"匹配成功: {std_dim}")
else:
    print("未找到匹配维度")
```

#### `check_indicator_dimension_relation(indicator: str, dimension_field: str) -> bool`

检查指标是否支持维度。

**参数**：
- `indicator`: 指标名称
- `dimension_field`: 维度字段名

**返回值**：
- `True`: 支持
- `False`: 不支持

**示例**：
```python
if matcher.check_indicator_dimension_relation("有效挂号人次", "科室标识"):
    print("该指标支持此维度")
else:
    print("该指标不支持此维度")
```

---

## ReportAnalyzer

报表分析器，整合数据库连接和匹配功能，提供完整的报表分析能力。

### 初始化

```python
from main import ReportAnalyzer

# 使用默认配置
analyzer = ReportAnalyzer()

# 使用自定义配置
custom_config = {
    'host': 'your_host',
    'port': 5432,
    'database': 'your_database',
    'username': 'your_username',
    'password': 'your_password',
    'schema': 'your_schema'
}
analyzer = ReportAnalyzer(db_config=custom_config)
```

### 方法

#### `initialize() -> bool`

初始化分析器：连接数据库并加载数据。

**返回值**：
- `True`: 初始化成功
- `False`: 初始化失败

**示例**：
```python
if analyzer.initialize():
    print("初始化成功")
else:
    print("初始化失败")
```

#### `analyze_report(report: Dict) -> Dict`

分析单个报表。

**参数**：
- `report`: 报表信息字典

**返回值**：
- 分析结果字典

**示例**：
```python
report = {
    "name": "财务科 - 特需人次",
    "scene": "门诊挂号退号",
    "filter": "挂号类别：特需",
    "indicators": ["有效挂号人次"],
    "dimensions": ["挂号科室", "挂号医生"]
}

result = analyzer.analyze_report(report)
print(result)
```

#### `analyze_reports(reports: List[Dict]) -> List[Dict]`

分析多个报表。

**参数**：
- `reports`: 报表列表

**返回值**：
- 分析结果列表

**示例**：
```python
reports = [
    {"name": "报表1", ...},
    {"name": "报表2", ...}
]

results = analyzer.analyze_reports(reports)
```

#### `generate_markdown_report(results: List[Dict], output_path: str)`

生成Markdown格式的分析报告。

**参数**：
- `results`: 分析结果列表
- `output_path`: 输出文件路径

**示例**：
```python
analyzer.generate_markdown_report(results, "output/分析报告.md")
```

#### `cleanup()`

清理资源，断开数据库连接。

**示例**：
```python
analyzer.cleanup()
```

---

## 工具函数

### `build_indicator_dimension_map(relations: List[Tuple]) -> Dict`

构建指标-维度关系字典。

**参数**：
- `relations`: 关系列表

**返回值**：
- 指标-维度关系字典

**示例**：
```python
from utils import build_indicator_dimension_map

relations = db.get_indicator_dimension_relations()
indicator_dim_map = build_indicator_dimension_map(relations)
```

### `save_to_json(data: Dict, filepath: str)`

保存数据到JSON文件。

**参数**：
- `data`: 要保存的数据
- `filepath`: 文件路径

**示例**：
```python
from utils import save_to_json

save_to_json(indicator_dim_map, "output/indicator_dim_map.json")
```

### `load_from_json(filepath: str) -> Dict`

从JSON文件加载数据。

**参数**：
- `filepath`: 文件路径

**返回值**：
- 加载的数据

**示例**：
```python
from utils import load_from_json

data = load_from_json("output/indicator_dim_map.json")
```

---

## 完整示例

```python
from main import ReportAnalyzer

# 创建分析器
analyzer = ReportAnalyzer()

try:
    # 初始化
    if not analyzer.initialize():
        print("初始化失败")
        exit(1)
    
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
    analyzer.generate_markdown_report(results, "output/分析报告.md")
    
    print("分析完成")
    
finally:
    # 清理资源
    analyzer.cleanup()
```
