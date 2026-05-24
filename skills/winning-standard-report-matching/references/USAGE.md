# 使用说明

## 快速开始

### 1. 安装依赖

```bash
cd scripts
pip install -r requirements.txt
```

### 2. 运行分析

```bash
python main.py
```

### 3. 查看结果

分析结果将保存在 `output/报表分析结果.md` 文件中。

## 配置说明

### 数据库配置

默认数据库配置在 `db_connector.py` 的 `get_default_config()` 函数中：

```python
{
    'host': '172.16.7.196',
    'port': 5432,
    'database': 'base_dcp_inex',
    'username': 'postgres',
    'password': 'K%mi2c%oe5l',
    'schema': 'inex'
}
```

如需修改，可以在创建 `ReportAnalyzer` 实例时传入自定义配置：

```python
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

## 输入数据格式

### 报表数据结构

报表数据以字典列表形式提供，每个报表包含以下字段：

```python
{
    "name": "报表名称",
    "scene": "业务场景描述",
    "filter": "筛选条件（可选）",
    "indicators": ["指标1", "指标2", ...],
    "dimensions": ["维度1", "维度2", ...]
}
```

### 示例

```python
reports = [
    {
        "name": "财务科 - 特需人次",
        "scene": "门诊挂号退号",
        "filter": "挂号类别：特需",
        "indicators": ["有效挂号人次"],
        "dimensions": ["挂号科室", "挂号医生"]
    }
]
```

## 输出结果说明

### Markdown报告结构

生成的Markdown报告包含以下部分：

1. **报表分析详情**：每个报表的指标维度分析表格
2. **不支持的指标汇总**：列出所有未匹配的指标
3. **不支持的维度汇总**：列出所有未匹配的维度
4. **指标维度关系不支持汇总**：列出指标不支持特定维度的情况

### 分析表格字段说明

| 字段 | 说明 |
|------|------|
| 调研指标 | 用户提供的原始指标名称 |
| 标准指标名称 | 数据库中匹配的标准指标名称 |
| 调研维度 | 用户提供的原始维度名称 |
| 标准维度名称 | 数据库中匹配的标准维度名称 |
| 指标支持状态 | ✅ 支持 / ❌ 不支持 |
| 维度支持状态 | ✅ 支持 / ❌ 不支持 |
| 指标维度关系 | ✅ 支持 / ❌ 不支持 / - (不适用) |

## 高级用法

### 自定义指标映射

如需添加新的指标映射关系，修改 `utils.py` 中的 `_build_indicator_mapping()` 方法：

```python
def _build_indicator_mapping(self) -> Dict[str, List[str]]:
    return {
        "你的指标名称": ["标准指标名称1", "标准指标名称2"],
        # ... 其他映射
    }
```

### 自定义维度映射

如需添加新的维度映射关系，修改 `utils.py` 中的 `_build_dimension_mapping()` 方法：

```python
def _build_dimension_mapping(self) -> Dict[str, List[str]]:
    return {
        "你的维度名称": ["标准维度名称1", "标准维度名称2"],
        # ... 其他映射
    }
```

### 批量分析

可以修改 `main.py` 中的 `reports` 列表来批量分析多个报表。

## 常见问题

### 1. 数据库连接失败

**原因**：网络问题或数据库配置错误

**解决方案**：
- 检查网络连接
- 验证数据库配置参数
- 确认数据库服务正在运行

### 2. 指标/维度未匹配

**原因**：数据库中不存在或名称不匹配

**解决方案**：
- 检查指标/维度名称是否正确
- 添加自定义映射关系
- 使用模糊匹配功能

### 3. 指标维度关系不支持

**原因**：该指标确实不支持该维度

**解决方案**：
- 确认业务需求是否合理
- 考虑使用其他维度替代
- 联系数据团队确认

## 注意事项

1. **数据库连接**：确保能够访问PostgreSQL数据库
2. **数据安全**：数据库密码等敏感信息应妥善保管
3. **性能考虑**：大批量分析时注意数据库性能
4. **结果验证**：建议人工复核分析结果

## 更新日志

### v1.0.0 (2026-03-04)
- 初始版本发布
- 支持基本的指标维度分析功能
