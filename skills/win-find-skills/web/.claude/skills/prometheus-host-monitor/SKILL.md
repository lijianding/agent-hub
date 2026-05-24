---
name: prometheus-host-monitor
description: 通过 Prometheus API 扫描主机、微服务、中间件的资源异常（CPU、内存、磁盘、GC、连接池等）。用户提及资源监控、异常扫描、体检报告时使用。
tags: [monitoring, devops, jvm]
---

# Prometheus 主机监控

通过 Prometheus API 扫描资源异常，生成诊断报告。

## 使用时机

用户提及资源监控、异常扫描、体检报告，或具体指标（CPU、内存、磁盘、GC、线程、连接池）问题时使用。

## 扫描命令

```bash
# 主机监控
python3 scripts/main.py --scan-hosts --prometheus {url}

# 微服务监控
python3 scripts/main.py --scan-services --prometheus {url}

# 中间件监控
python3 scripts/main.py --scan-middleware --prometheus {url}

# 综合体检
python3 scripts/main.py --scan-all --prometheus {url}
```

报告保存在 `reports/` 目录。

## 监控范围

**主机**：Linux（CPU、内存、磁盘、负载、Swap）| Windows（CPU、内存、磁盘、页文件）

**微服务**：JVM（堆内存、GC、线程、堆外内存）

**中间件**：Redis、Elasticsearch、MySQL

## 输出格式

Markdown 报告，包含：
- 概要统计（严重/警告/正常数量）
- 按资源类型分组的详细表格
- 24h 趋势（P99/P90 百分位数）
- 颜色标记：🔴 严重 | 🟠 警告 | 🟢 正常

## 参考

- `REFERENCE.md` - PromQL 查询、阈值详情、API 格式
- `scripts/` - 扫描脚本实现
