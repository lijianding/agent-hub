# Prometheus 主机监控技能

通过 Prometheus API 监控主机 CPU、内存、磁盘、网络资源使用情况，检测异常并生成诊断报告。

## 功能特性

| 类别 | 检测项 |
|------|--------|
| **CPU** | CPU Steal、系统负载 |
| **内存** | 内存使用率、Swap 使用率 |
| **磁盘** | 磁盘空间使用率、磁盘 I/O |
| **网络** | 网络接收/发送错误率 |

## 环境要求

- Python >= 3.9
- Prometheus (带 Node Exporter)
- 可选: WxP 代理 (访问内网 Prometheus)

## 安装依赖

```bash
pip install requests PyYAML
```

## 使用方式

### 1. 命令行方式

```bash
# 诊断单台主机
python scripts/main.py --host 10.8.16.24:9100 --prometheus http://prometheus:9090

# 通过代理访问
python scripts/main.py --host 10.8.16.24:9100 \
    --prometheus http://prometheus:9090 \
    --proxy http://wxp-client:8080

# 从运维平台获取配置
python scripts/main.py --hospital-id hospital-001 \
    --ops-api http://ops-api/internal \
    --api-key YOUR_API_KEY

# 批量诊断
python scripts/main.py --hosts 10.8.16.24:9100,10.8.16.25:9100 \
    --prometheus http://prometheus:9090

# 输出 Markdown 格式
python scripts/main.py --host 10.8.16.24:9100 \
    --prometheus http://prometheus:9090 \
    --format markdown \
    --output report.md
```

### 2. Claude Code 技能调用

在 Claude Code 中使用 `/prometheus-host-monitor` 命令：

```bash
# 综合体检（推荐）Prometheus地址可以是WxP代理地址,一般是装在运维平台上的9090端口
/prometheus-host-monitor Prometheus地址

# 自然语言调用
请帮我扫描 10.8.16.24 主机的资源使用情况
诊断一下微服务的内存和 GC 问题
生成一份主机监控体检报告
```

**自动执行**：
- 自动扫描主机、微服务、中间件
- 生成 Markdown 报告保存到 `reports/` 目录
- 检测 CPU、内存、磁盘、GC、连接池等异常

### 3. 作为模块导入

```python
from prometheus_client import create_client
from host_diagnostics import create_diagnostics
from report_generator import create_report_generator

# 创建客户端
client = create_client(
    prometheus_url="http://prometheus:9090",
    proxy_url="http://wxp-client:8080"  # 可选
)

# 创建诊断器
diagnostics = create_diagnostics(client)

# 执行诊断
result = diagnostics.diagnose_host("10.8.16.24:9100")

# 生成报告
report_generator = create_report_generator()
report = report_generator.generate(result, format="json")
print(report)
```

## 配置说明

### 融合报告模式（支持优雅降级）

融合报告（`--scan-merged`）支持双数据源（Prometheus + InfluxDB）并具备优雅降级能力：

| 数据源配置 | 报告内容 |
|-----------|---------|
| 仅 Prometheus | 主机资源、微服务、中间件状态 |
| 仅 InfluxDB | 主机故障、数据库健康、慢接口分析 |
| 双数据源 | 全部内容，数据完全融合 |

**优雅降级行为**：
- 当某个数据源不可用时，报告仍会生成
- 报告头部会显示可用的数据源
- 缺失的内容会有明确标注
- 统计数据只包含可用数据源的信息

### 数据级整合模式

`--scan-merged` 采用数据级整合架构：

1. **异步并行扫描** - Prometheus 和 InfluxDB 同时扫描，速度提升约 50%
2. **JSON 中间格式** - 扫描结果保存到 `reports/prometheus-host-monitor/data/` 目录
3. **报告组装** - ReportAssembler 读取 JSON 并生成融合 Markdown
4. **优雅降级** - 单个数据源不可用时仍可生成报告

#### JSON 数据文件

扫描生成的 JSON 文件位于 `reports/prometheus-host-monitor/data/`：

- `prometheus_scan_YYYYMMDD_HHMMSS.json` - Prometheus 扫描结果
- `influxdb_scan_YYYYMMDD_HHMMSS.json` - InfluxDB 扫描结果

这些文件可用于：
- 调试和问题排查
- 离线报告重新生成
- 历史数据分析

### 从运维平台 API 获取配置

```yaml
# 运维平台返回的配置格式
hospital_id: "hospital-001"
prometheus:
  url: "http://prometheus:9090"
  proxy_via: "wxp-client-h001"
ops_api:
  base_url: "http://ops-api.internal"
  api_key: "${OPS_API_KEY}"
instances:
  - service: "his-core-service"
    endpoints: ["10.8.16.24:8955", "10.8.16.25:8955"]
```

### 本地配置文件

```yaml
# config.yaml
prometheus:
  url: "http://prometheus:9090"
  proxy_via: "wxp-client-h001"

instances:
  - host: "10.8.16.24:9100"
    service: "his-core-service"
  - host: "10.8.16.25:9100"
    service: "appointment-service"
```

## 检测阈值

| 指标 | 警告阈值 | 严重阈值 |
|------|----------|----------|
| CPU Steal | 10% | 20% |
| 系统负载 | 2x核心数 | 4x核心数 |
| 内存使用率 | 80% | 90% |
| Swap 使用率 | 50% | 80% |
| 磁盘使用率 | 80% | 90% |
| 磁盘 I/O | 70% | 90% |
| 网络错误率 | 1% | 5% |

自定义阈值请修改 `references/thresholds.yaml`。

## 输出示例

### JSON 格式

```json
{
  "skill_id": "RCA-005",
  "skill_name": "prometheus-host-monitor",
  "host": "10.8.16.24:9100",
  "timestamp": "2025-02-03T11:30:00Z",
  "status": "critical",
  "findings": [
    {
      "category": "cpu",
      "metric": "cpu_steal",
      "severity": "critical",
      "value": 25.3,
      "threshold": 20,
      "message": "CPU Steal 达 25.3%，宿主机资源争用"
    }
  ],
  "recommendations": [
    {
      "priority": "high",
      "action": "联系云厂商检查宿主机负载",
      "details": "当前虚拟机 CPU Steal 达 25.3%，建议迁移到负载较低的宿主机"
    }
  ],
  "summary": {
    "total_issues": 1,
    "critical_issues": 1,
    "warning_issues": 0,
    "total_recommendations": 1
  }
}
```

### Markdown 格式

```markdown
# 主机诊断报告

**主机**: 10.8.16.24:9100
**时间**: 2025-02-03T11:30:00Z
**状态**: 🔴 CRITICAL

## 摘要

- 🔴 严重问题: 1
- ⚠️ 警告问题: 0
- 📋 建议数量: 1

## 发现的问题

### 🔴 CPU - Cpu Steal (25.3)
- **阈值**: 20
- **说明**: CPU Steal 达 25.3%，宿主机资源争用

## 修复建议

### [P0-High] 联系云厂商检查宿主机负载
当前虚拟机 CPU Steal 达 25.3%，建议迁移到负载较低的宿主机
```

## 运行测试

```bash
cd .claude/skills/prometheus-host-monitor
python -m pytest tests/ -v
```

## 项目结构

```
prometheus-host-monitor/
├── SKILL.md                    # 技能主文档
├── README.md                   # 使用说明
├── references/
│   └── thresholds.yaml         # 检测阈值配置
├── scripts/
│   ├── __init__.py
│   ├── main.py                 # 命令行入口
│   ├── prometheus_client.py    # Prometheus API 客户端
│   ├── host_diagnostics.py     # 主机诊断核心逻辑
│   ├── report_generator.py     # 报告生成器
│   ├── config_loader.py        # 配置加载器
│   └── exceptions.py           # 异常定义
├── templates/
│   └── report.md               # 报告模板
└── tests/
    └── test_host_diagnostics.py # 单元测试
```

## 故障排查

### Prometheus 连接失败

```
ConfigLoadError: 从运维平台加载配置失败
```

**解决方案**:
1. 检查 Prometheus 地址是否正确
2. 检查网络连接
3. 确认代理地址配置正确

### 查询无数据

```
查询返回空结果
```

**解决方案**:
1. 确认 Node Exporter 正在运行
2. 检查 instance 标签是否匹配
3. 使用 Prometheus UI 验证查询语句

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-02-11 | 数据级整合架构 - 异步并行扫描、JSON 中间格式、ReportAssembler |
| 1.0.0 | 2025-02-03 | 初始版本 |

## 维护者

石磊
