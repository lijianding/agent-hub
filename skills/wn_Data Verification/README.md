# AI数据核查SKILL

## 项目简介

本项目是一个数据质量核查工具，用于连接数据库（支持ORACLE和SQL SERVER），根据本地Excel文件中的数据质量规则执行核查，并生成WORD格式的核查报告。

## 功能特点

- 支持Oracle和SQL Server数据库连接
- 从Excel文件读取数据质量规则
- 执行规则并生成详细的Word格式报告
- 支持测试模式，无需实际连接数据库
- 自动处理数据库驱动程序选择
- 详细的错误处理和日志输出

## 依赖项

### 必要的依赖库

- pandas: 用于读取Excel文件
- pyodbc: 用于连接SQL Server数据库
- cx_Oracle: 用于连接Oracle数据库
- python-docx: 用于生成WORD报告
- openpyxl: 用于读取Excel文件

### 安装命令

```bash
pip install pandas pyodbc cx_Oracle python-docx openpyxl
```

### 系统依赖

- **SQL Server连接**: 需要安装ODBC Driver 17 for SQL Server
- **Oracle连接**: 需要安装Oracle Instant Client

## 项目结构

```
AI数据核查SKILLS/
├── data_quality_check.py  # 主执行文件
├── SKILL.md              # 工具使用说明
├── 数据质量规则.xlsx       # 数据质量规则文件
└── README.md             # 项目说明文档
```

## 使用方法

### 1. 准备数据质量规则文件

- 文件名为：`数据质量规则.xlsx`
- 必须包含以下列：
  - `规则名称`：规则的名称
  - `ORACLE核查脚本`：Oracle数据库的核查SQL脚本
  - `SQL SERVER核查脚本`：SQL Server数据库的核查SQL脚本
  - `处理建议`：当规则执行有结果时的处理建议
  - `处理意见`：额外的处理意见（可选）

### 2. 运行工具

#### 交互式模式

执行命令：
```bash
python data_quality_check.py
```

根据提示输入数据库连接信息：
- 医院连接名称（手工定义）
- 数据库类型 (1=ORACLE, 2=SQL SERVER)
- 数据库IP (默认: 127.0.0.1)，直接按Enter使用默认值，或输入新值修改
- 端口
- 数据库名 (默认: WIN60)，直接按Enter使用默认值，或输入新值修改
- 用户名 (默认: WINDBA)，直接按Enter使用默认值，或输入新值修改
- 密码

#### 命令行参数模式

```bash
python data_quality_check.py --hospital "医院名称" --db-type 2 --host 127.0.0.1 --port 1433 --db-name WIN60 --username WINDBA --password your_password
```

#### 测试模式

```bash
python data_quality_check.py --test
```

测试模式会模拟数据库连接和规则执行，生成测试报告。

### 3. 查看报告

工具会生成名为 `数据质量核查报告_{医院连接名称}_{数据库类型}_{数据库名}_{时间戳}.docx` 的报告文件，其中时间戳格式为 `YYYYMMDD_HHMMSS`。

报告包含：
- 核查汇总信息
- 数据库连接信息
- 核查结果
- 每条规则的执行处理建议
- 深度分析和解决方案
- 参考标准（医学相关标准文献来源）

## 示例

### 规则文件示例

| 规则名称  | ORACLE核查脚本                                                             | SQL SERVER核查脚本                                                         | 处理建议  |
| ----- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------- | ----- |
| 空值检查  | SELECT * FROM table WHERE column IS NULL                               | SELECT * FROM table WHERE column IS NULL                               | 填充缺失值 |
| 唯一性检查 | SELECT column, COUNT(*) FROM table GROUP BY column HAVING COUNT(*) > 1 | SELECT column, COUNT(*) FROM table GROUP BY column HAVING COUNT(*) > 1 | 去重处理  |

### 运行示例

#### 示例1：使用默认值

```
请输入医院连接名称: 阳泉市第一人民医院
请输入数据库类型 (1=ORACLE, 2=SQL SERVER): 2
选择的数据库类型: SQL SERVER
请输入数据库IP: (默认: 127.0.0.1) 
请输入数据库端口: 17947
请输入数据库名: (默认: WIN60) 
请输入用户名: (默认: WINDBA) 
请输入密码: Win.2020

成功连接到SQL SERVER数据库: WIN60 (医院: 阳泉市第一人民医院)
成功读取规则文件，包含103条规则
执行规则: 系统科室数据无科室类型
规则 '系统科室数据无科室类型' 执行无结果
...
报告已生成: 数据质量核查报告_阳泉市第一人民医院_SQL SERVER_WIN60_20260204_191021.docx
已断开与SQL SERVER数据库的连接 (医院: 阳泉市第一人民医院)
```

#### 示例2：修改默认值

```
请输入医院连接名称: 示例医院
请输入数据库类型 (1=ORACLE, 2=SQL SERVER): 1
选择的数据库类型: ORACLE
请输入数据库IP: (默认: 127.0.0.1) 192.168.1.100
请输入数据库端口: 1521
请输入数据库名: (默认: WIN60) ORCL
请输入用户名: (默认: WINDBA) SYSTEM
请输入密码: password

成功连接到ORACLE数据库: ORCL (医院: 示例医院)
成功读取规则文件，包含2条规则
执行规则: 空值检查
规则 '空值检查' 执行无结果
执行规则: 唯一性检查
规则 '唯一性检查' 执行有结果
已断开与ORACLE数据库的连接 (医院: 示例医院)
报告已生成: 数据质量核查报告_示例医院_ORACLE_ORCL_20260204_123456.docx
```

## 故障排除

### 数据库连接失败

- 检查数据库服务是否正常运行
- 检查IP地址、端口、数据库名是否正确
- 检查用户名和密码是否正确
- 检查网络连接是否正常
- 注意：如果连接失败，可能是由于WXP数据库转发未成功或失效导致，亦或是端口号填写错误

### 读取规则文件失败

- 检查文件是否存在
- 检查文件格式是否正确
- 检查文件列名是否符合要求

### 生成报告失败

- 检查是否有写入权限
- 检查磁盘空间是否足够

### Oracle客户端错误

如果遇到 `DPI-1047` 错误，请安装64位Oracle客户端库并设置PATH环境变量：

1. 访问Oracle官方网站下载64位Oracle Instant Client
2. 解压到本地目录，例如：C:/Oracle/instantclient_19_15
3. 将该目录添加到PATH环境变量中
4. 重新启动命令提示符窗口

## 联系与支持

如果您在使用过程中遇到任何问题，请联系相关技术支持人员。