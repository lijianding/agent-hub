# WinNing 标准报表匹配分析器

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/WinNing)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-orange.svg)](https://www.python.org)

专业的报表分析工具，用于从报表调研内容中提取指标和维度，并通过数据库验证其支持情况。

## ✨ 核心特性

- 🔍 **智能解析** - 自动解析报表调研文档，识别指标和维度
- 🎯 **语义匹配** - 利用大模型理解语义进行智能匹配
- ✅ **支持性验证** - 通过PostgreSQL数据库验证指标和维度支持情况
- 🔗 **关系校验** - 验证指标是否支持特定维度
- 📊 **报告生成** - 自动生成Markdown格式的分析报告
- 🧪 **完整测试** - 包含单元测试和集成测试

## 🚀 快速开始

### 安装依赖

```bash
cd scripts
pip install -r requirements.txt
```

### 运行分析

```bash
python main.py
```

### 查看结果

分析结果将保存在 `output/报表分析结果.md` 文件中。

## 📖 文档

- [使用说明](references/USAGE.md) - 详细的使用指南
- [API文档](references/API.md) - 完整的API参考
- [示例代码](references/EXAMPLES.md) - 7个实用示例

## 📚 知识库资源

本Skill包含以下知识库资源：

### references/ 目录

1. **全量指标与维度.xlsx** - 完整的指标和维度数据清单
2. **指标与维度关系.txt** - 查询指标与维度关系的SQL语句

### input/ 目录

3. **大华医院报表文档.md** - 报表调研文档输入样例

## 🏗️ 项目结构

```
winning-standard-report-matching/
├── SKILL.md                  # 技能定义文件
├── README.md                 # 项目说明文档
├── scripts/                  # 可执行代码
│   ├── main.py              # 主程序入口
│   ├── db_connector.py      # 数据库连接模块
│   ├── utils.py             # 工具函数
│   └── requirements.txt     # Python依赖
├── references/               # 参考文档和知识库
│   ├── USAGE.md             # 使用说明
│   ├── API.md              # API文档
│   ├── EXAMPLES.md          # 示例代码
│   ├── 全量指标与维度.xlsx  # 指标维度数据清单
│   └── 指标与维度关系.txt   # SQL查询语句
├── assets/                   # 静态资源
│   └── templates/           # 模板文件
├── tests/                    # 测试代码
│   ├── test_main.py         # 单元测试
│   └── fixtures/            # 测试数据
├── input/                    # 输入数据目录
│   └── 大华医院报表文档.md  # 报表调研输入样例
└── output/                   # 输出结果目录
```

## 💡 核心功能

### 1. 报表内容解析

理解并解析用户提供的报表调研文档或描述，识别出每张报表的指标和维度。

### 2. 指标维度匹配

通过PostgreSQL数据库获取指标、维度及其关系数据，进行语义匹配。

### 3. 支持性验证

验证指标和维度是否被系统支持，并检查指标是否支持特定维度。

### 4. 报告生成

自动生成包含以下内容的Markdown格式报告：

- 报表分析详情
- 不支持的指标汇总
- 不支持的维度汇总
- 指标维度关系不支持汇总

## 🔧 配置说明

### 数据库配置

默认数据库配置：

```yaml
database:
  type: PostgreSQL
  host: 172.16.7.196
  port: 5432
  database: base_dcp_inex
  username: readonly_user
  password: readonly_user
  schema: inex
```

可通过代码自定义配置：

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

## 🧪 测试

运行单元测试：

```bash
cd tests
python test_main.py
```

运行验证脚本：

```bash
cd scripts
python validate_skill.py
```

## 📝 使用示例

### 基本使用

```python
from main import ReportAnalyzer

# 创建分析器
analyzer = ReportAnalyzer()

try:
    # 初始化
    analyzer.initialize()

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

finally:
    analyzer.cleanup()
```

更多示例请参考 [EXAMPLES.md](references/EXAMPLES.md)。

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

## 👥 作者

**WinNing Team**

## 🙏 致谢

感谢所有贡献者和用户的支持！

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件至 winning-team@example.com

---

**注意**：本工具需要连接PostgreSQL数据库才能正常工作。请确保数据库配置正确且网络连接正常。
