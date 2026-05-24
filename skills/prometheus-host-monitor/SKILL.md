---
name: prometheus-host-monitor
description: 通过 Prometheus API 扫描主机、微服务、中间件的资源异常（CPU、内存、磁盘、GC、连接池等）。支持医院名称自动查询租户、wxp-tunnel 自动安装、一键远程监控。
tags: [monitoring, devops, jvm, wxp-tunnel]
---

# Prometheus 主机监控

通过 Prometheus API 扫描资源异常，生成诊断报告。

## 使用时机

用户提及资源监控、异常扫描、体检报告，或具体指标（CPU、内存、磁盘、GC、线程、连接池）问题时使用。

## 核心功能

**医院名称一键监控** - 用户只需提供医院名称，系统自动：
1. 调用 wxp-tunnel 查询租户代码
2. 建立监控服务隧道
3. 执行综合体检扫描
4. 生成 Markdown 报告

## 使用流程

### 步骤 1: 检查 wxp-tunnel 环境

首先检查 wxp-tunnel 是否已安装：

```bash
# 检查安装
which wxp-tunnel

# 如果未安装，自动安装
cd /path/to/wxp-tunnel/assets/wxp-tunnel
npm install
npm link
```

### 步骤 2: 解析用户输入

**当用户提供医院名称时：**

```bash
# 用户输入示例
"巡检北人民环境"
"扫描北人民医院"
"检查 puphprod 租户"
```

执行以下逻辑：

1. **提取医院关键词**（如 "北人民"）
2. **调用 wxp-tunnel 查询租户**：
   ```bash
   wxp-tunnel tenants -k "北人民"
   ```

3. **解析返回结果**，获取租户代码：
   ```json
   [
     {"code": "puphprod", "name": "北人民-生产通道1"},
     {"code": "puphprod2", "name": "北人民-生产通道2"}
   ]
   ```

4. **如果有多个匹配**，使用 `AskUserQuestion` 让用户选择

### 步骤 3: 建立监控隧道

使用租户代码建立隧道：

```bash
wxp-tunnel open-services puphprod
```

返回示例：
```json
{
  "success": true,
  "services": [
    {"service": "Prometheus", "proxyAddress": "172.17.1.xxx:8006"},
    {"service": "Influxdb", "proxyAddress": "172.17.1.xxx:8007"}
  ]
}
```

### 步骤 4: 询问扫描模式

使用 `AskUserQuestion` 询问用户：

- **主机监控** - CPU、内存、磁盘、网络等资源
- **微服务监控** - JVM、GC、线程等
- **中间件监控** - Redis、ES、MySQL 等
- **综合体检** - 完整扫描所有项目

### 步骤 5: 执行扫描

```bash
# 使用代理地址执行扫描
python3 scripts/main.py --scan-merged \
  --prometheus http://172.17.1.xxx:8006 \
  --influxdb http://172.17.1.xxx:8007
```

### 步骤 6: 输出报告

报告保存在 `.claude/reports/prometheus-host-monitor/` 目录：
- `comprehensive_report_YYYYMMDD_HHMMSS.md`

打印报告路径并提供查看命令。

## 命令参考

### 租户模式（远程监控）

```bash
# 方式 1: 直接提供租户代码
python3 scripts/main.py --scan-all --tenant-code puphprod

# 方式 2: 使用医院名称（需要先查询租户）
wxp-tunnel tenants -k "北人民"  # 查询租户
python3 scripts/main.py --scan-all --tenant-code puphprod
```

### 直连模式（本地/内网）

```bash
# 综合体检
python3 scripts/main.py --scan-all --prometheus http://prometheus:9090

# 主机监控
python3 scripts/main.py --scan-hosts --prometheus {url}

# 微服务监控
python3 scripts/main.py --scan-services --prometheus {url}

# 中间件监控
python3 scripts/main.py --scan-middleware --prometheus {url}
```

## wxp-tunnel 集成

### 自动查找租户

```bash
# 搜索包含关键词的租户
wxp-tunnel tenants -k "人民"

# 列出所有租户
wxp-tunnel tenants
```

### 查看租户服务

```bash
# 查看租户的监控服务端口
wxp-tunnel service-ports puphprod

# 自动建立监控服务隧道
wxp-tunnel open-services puphprod
```

### 隧道管理

```bash
# 查看活跃隧道
wxp-tunnel status

# 关闭指定隧道
wxp-tunnel close <channelId>
```

## 监控范围

**主机**：Linux（CPU、内存、磁盘、负载、Swap、网络IO、磁盘IO）| Windows（CPU、内存、磁盘、页文件）

**微服务**：JVM（堆内存、GC、线程、堆外内存、类加载）

**中间件**：Redis、Elasticsearch、MySQL、Oracle、Nginx、Kafka 等

**数据库**：Oracle、PostgreSQL、SQL Server（连接数、表空间、性能）

**故障定位**：主机故障、中间件故障、慢接口分析

## 输出格式

Markdown 报告，包含：
- 概要统计（严重/警告/正常数量）
- 按资源类型分组的详细表格
- 24h 趋势（P99/P90 百分位数）
- 颜色标记：🔴 严重 | 🟠 警告 | 🟢 正常

## 报告输出路径

- **默认保存目录**: `.claude/reports/prometheus-host-monitor/` (相对路径)
- **数据存储目录**: `.claude/reports/prometheus-host-monitor/data/`
- **文件命名格式**:
  - 综合体检: `comprehensive_report_YYYYMMDD_HHMMSS.md`
  - 主机监控: `host_report_YYYYMMDD_HHMMSS.md`
  - 微服务监控: `services_report_YYYYMMDD_HHMMSS.md`
  - 中间件监控: `middleware_report_YYYYMMDD_HHMMSS.md`

## 参考

### 表结构文档
- `references/prometheus-schema.md` - Prometheus 监控指标表结构（主机、JVM、中间件、数据库）
- `references/influxdb-schema.md` - InfluxDB 数据表结构（GC、慢接口、服务错误、中间件）

### 配置与阈值
- `references/thresholds.yaml` - 检测阈值配置
- `config/config.ini` - Prometheus + InfluxDB 连接配置

### 其他参考
- `docs/wxp-tunnel-integration.md` - wxp-tunnel 集成详细说明
- `scripts/` - 扫描脚本实现

## 架构说明

本技能采用统一数据源抽象架构：

```
scripts/
├── core/              # 核心抽象层 (Protocol + Models)
│   ├── models.py           # 统一数据模型 (Finding, MetricPoint, ScanResult)
│   ├── datasource.py       # DataSource 协议定义
│   └── base_scanner.py     # BaseScanner 抽象类
├── datasources/       # 数据源适配器 (Prometheus/InfluxDB)
│   ├── prometheus_datasource.py  # Prometheus API 适配器
│   ├── influxdb_datasource.py    # InfluxDB API 适配器
│   └── factory.py               # DataSourceFactory 工厂
├── queries/           # 查询构建器 (PromQL/Flux)
│   ├── base.py             # QueryBuilder 抽象类
│   ├── prometheus.py       # PromQL 查询构建器
│   └── influxdb.py         # Flux 查询构建器
├── scanners/          # 扫描器实现
│   ├── host_scanner.py           # 主机扫描器
│   ├── microservice_scanner.py   # 微服务扫描器 (JVM)
│   ├── middleware_scanner.py     # 中间件扫描器
│   ├── database_scanner.py       # 数据库扫描器
│   └── factory.py                # ScannerFactory 工厂
├── reporters/         # 报告生成器
└── main.py           # 入口
```

**数据源切换零成本**: Scanner 层依赖 DataSource 协议，切换数据源只需修改工厂配置。

---

## 新架构使用方式

### 命令行使用

```bash
# 使用新架构扫描主机（数据源无关）
python main.py --use-new-architecture --prometheus http://prometheus:9090

# 使用 InfluxDB 数据源
python main.py --use-new-architecture --influxdb http://influxdb:8086

# 使用代理
python main.py --use-new-architecture --prometheus http://prometheus:9090 --proxy http://proxy:8080
```

### 代码集成

```python
from datasources.factory import DataSourceFactory
from scanners.factory import ScannerFactory

# 创建数据源（自动适配 Prometheus/InfluxDB）
config = {
    "type": "prometheus",
    "url": "http://localhost:9090",
    "proxy": "http://proxy:8080"  # 可选
}
datasource = DataSourceFactory.create(config)

# 创建各类型扫描器（数据源无关）
host_scanner = ScannerFactory.create_host_scanner(datasource)
microservice_scanner = ScannerFactory.create_microservice_scanner(datasource)
middleware_scanner = ScannerFactory.create_middleware_scanner(datasource)
database_scanner = ScannerFactory.create_database_scanner(datasource)

# 执行扫描
hosts = host_scanner.scan_all()
microservices = microservice_scanner.scan_all()
middleware = middleware_scanner.scan_all()
databases = database_scanner.scan_all()

# 访问结果
for result in microservices["results"]:
    print(f"{result.target}: {result.status}")
    for finding in result.findings:
        print(f"  - [{finding.severity}] {finding.category}: {finding.message}")

# 访问指标数据
for result in microservices["results"]:
    print(f"{result.target}:")
    print(f"  heap_max_gb: {result.metrics.get('heap_max_gb', 'N/A')}")
    print(f"  heap_24h_p99: {result.metrics.get('heap_24h_p99', 'N/A')}%")
    print(f"  threads_24h_max: {result.metrics.get('threads_24h_max', 'N/A')}")
```

### 指定类型扫描

**中间件扫描器**支持指定中间件类型：

```python
# 只扫描 Redis
redis_scanner = ScannerFactory.create_middleware_scanner(datasource, middleware_type="redis")
results = redis_scanner.scan_all()

# 只扫描 Elasticsearch
es_scanner = ScannerFactory.create_middleware_scanner(datasource, middleware_type="elasticsearch")
results = es_scanner.scan_all()
```

**数据库扫描器**支持指定数据库类型：

```python
# 只扫描 Oracle
oracle_scanner = ScannerFactory.create_database_scanner(datasource, db_type="oracle")
results = oracle_scanner.scan_all()

# 只扫描 MySQL
mysql_scanner = ScannerFactory.create_database_scanner(datasource, db_type="mysql")
results = mysql_scanner.scan_all()
```

### 支持的中间件和数据库类型

**中间件类型**（middleware_type 参数）：
- `redis` - Redis 缓存
- `elasticsearch` - Elasticsearch 搜索引擎
- `nginx` - Nginx 反向代理
- `rabbitmq` - RabbitMQ 消息队列
- `consul` - Consul 服务发现
- `mysql` - MySQL 数据库（中间件模式）
- `kafka` - Kafka 消息队列

**数据库类型**（db_type 参数）：
- `oracle` - Oracle 数据库
- `postgresql` - PostgreSQL 数据库
- `sqlserver` - SQL Server 数据库
- `mysql` - MySQL 数据库
- `dm` - DM (达梦) 数据库

### 数据源切换示例

**切换到 InfluxDB**（只需修改配置，扫描器代码不变）：

```python
# 更换数据源配置
config = {
    "type": "influxdb",
    "url": "http://localhost:8086",
    "token": "your-token",
    "org": "winning",
    "bucket": "monitor"
}

# 相同的扫描器代码
datasource = DataSourceFactory.create(config)
scanner = ScannerFactory.create_host_scanner(datasource)
results = scanner.scan_all()
```

### 架构优势

1. **数据源无关**: Scanner 不依赖具体数据源实现
2. **查询语法封装**: PromQL/Flux 差异集中在 QueryBuilder
3. **统一结果模型**: ScanResult 提供一致的扫描结果格式
4. **易于扩展**: 添加新数据源只需实现 DataSource 协议

## 指标元数据导出

### 使用场景

当需要了解 Prometheus 中所有可用指标的详细信息时使用。

### 功能

- 导出所有指标元数据（类型、说明、单位）
- 按类别自动分类（主机/JVM/中间件/数据库等）
- 生成 JSON 原始数据 + Markdown 可读文档

### 使用方式

```bash
# 进入技能目录
cd .claude/skills/prometheus-host-monitor

# 交互式输入凭据
python scripts/metrics/export_prometheus_metrics.py

# 指定医院（查找配置）
python scripts/metrics/export_prometheus_metrics.py --hospital puphprod

# 命令行直接传入
python scripts/metrics/export_prometheus_metrics.py \
  --url http://172.16.9.87:9090 \
  --path-prefix /cluster/prometheus \
  --username xxx --password xxx
```

### 输出位置

- **JSON**: `references/prometheus-metrics.json`
- **Markdown**: `references/prometheus-{category}-metrics.md`

### 配置文件

复制 `config/hospitals.ini.example` 为 `config/hospitals.ini` 并配置医院信息。
