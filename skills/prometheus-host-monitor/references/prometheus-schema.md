# Prometheus 表结构参考

本文档描述 Prometheus 监控指标的数据结构和表规范。

---

## 1. 主机监控指标表

### 1.1 CPU 指标

| 指标名称 | 类型 | 标签 | 说明 | PromQL 示例 |
|---------|------|------|------|-------------|
| `node_cpu_seconds_total` | Counter | cpu, mode, instance | CPU 时间累计（秒） | `rate(node_cpu_seconds_total[5m])` |
| `node_load1` | Gauge | instance | 1分钟平均负载 | `node_load1{instance="..."}` |
| `node_load5` | Gauge | instance | 5分钟平均负载 | `node_load5{instance="..."}` |
| `node_load15` | Gauge | instance | 15分钟平均负载 | `node_load15{instance="..."}` |

**CPU 使用率查询：**
```promql
(1 - avg(rate(node_cpu_seconds_total{mode="idle",instance="xxx"}[5m])) by (instance)) * 100
```

### 1.2 内存指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `node_memory_MemTotal_bytes` | Gauge | instance | 总内存量 | bytes |
| `node_memory_MemAvailable_bytes` | Gauge | instance | 可用内存量 | bytes |
| `node_memory_MemFree_bytes` | Gauge | instance | 空闲内存量 | bytes |
| `node_memory_Buffers_bytes` | Gauge | instance | 缓冲区内存 | bytes |
| `node_memory_Cached_bytes` | Gauge | instance | 缓存内存 | bytes |
| `node_memory_SwapTotal_bytes` | Gauge | instance | 总 Swap 量 | bytes |
| `node_memory_SwapFree_bytes` | Gauge | instance | 可用 Swap 量 | bytes |

**内存使用率查询：**
```promql
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100
```

### 1.3 磁盘指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `node_filesystem_size_bytes` | Gauge | device, fstype, mountpoint, instance | 文件系统总大小 | bytes |
| `node_filesystem_avail_bytes` | Gauge | device, fstype, mountpoint, instance | 可用空间 | bytes |
| `node_filesystem_free_bytes` | Gauge | device, fstype, mountpoint, instance | 空闲空间 | bytes |
| `node_filesystem_readonly` | Gauge | device, fstype, mountpoint, instance | 是否只读 | 0/1 |
| `node_disk_io_time_seconds_total` | Counter | device, instance | 磁盘 I/O 时间累计 | seconds |
| `node_disk_reads_completed_total` | Counter | device, instance | 读完成次数累计 | - |
| `node_disk_writes_completed_total` | Counter | device, instance | 写完成次数累计 | - |

**磁盘使用率查询：**
```promql
(node_filesystem_size_bytes - node_filesystem_avail_bytes) / node_filesystem_size_bytes * 100
```

**磁盘 I/O 使用率查询：**
```promql
rate(node_disk_io_time_seconds_total[5m]) * 100
```

### 1.4 网络指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `node_network_receive_bytes_total` | Counter | device, instance | 接收字节累计 | bytes |
| `node_network_transmit_bytes_total` | Counter | device, instance | 发送字节累计 | bytes |
| `node_network_receive_errs_total` | Counter | device, instance | 接收错误累计 | - |
| `node_network_transmit_errs_total` | Counter | device, instance | 发送错误累计 | - |
| `node_network_receive_packets_total` | Counter | device, instance | 接收包数累计 | - |
| `node_network_transmit_packets_total` | Counter | device, instance | 发送包数累计 | - |

**网络错误率查询：**
```promql
rate(node_network_receive_errs_total[5m]) * 100
```

### 1.5 服务在线状态

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `up` | Gauge | job, instance | 服务/Exporter 是否在线 | 0/1 |

**发现在线主机：**
```promql
up{job="wxp_linux"} or up{job="wxp_windows"}
```

---

## 2. JVM 监控指标表

### 2.1 JVM 信息

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `jvm_info` | Gauge | instance, job | JVM 信息（版本、vendor等） | - |

### 2.2 内存指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `jvm_memory_used_bytes` | Gauge | area, instance, job | 已使用内存 | bytes |
| `jvm_memory_committed_bytes` | Gauge | area, instance, job | 已提交内存 | bytes |
| `jvm_memory_max_bytes` | Gauge | area, instance, job | 最大内存 | bytes |
| `jvm_memory_bytes_used` | Gauge | area, instance, job | 已使用内存（备用命名） | bytes |

**area 标签值：** `heap`（堆内存）、`nonheap`（非堆内存）

**JVM 堆内存使用率查询：**
```promql
(jvm_memory_used_bytes{area="heap"} / jvm_memory_max_bytes{area="heap"}) * 100
```

### 2.3 GC 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `jvm_gc_pause_seconds_count` | Gauge | gc, instance, job | GC 暂停次数 | - |
| `jvm_gc_pause_seconds_sum` | Gauge | gc, instance, job | GC 暂停总时间 | seconds |
| `jvm_gc_pause_seconds_max` | Gauge | gc, instance, job | GC 最大暂停时间 | seconds |
| `jvm_gc_collection_seconds_count` | Counter | gc, instance, job | GC 收集次数累计 | - |
| `jvm_gc_collection_seconds_sum` | Counter | gc, instance, job | GC 收集时间累计 | seconds |
| `jvm_gc_collection_seconds_bucket` | Histogram | gc, instance, job, le | GC 耗时分桶统计 | seconds |

**gc 标签值：** `G1 Young Generation`、`G1 Old Generation`、`ConcurrentMarkSweep` 等

**GC 频率查询：**
```promql
rate(jvm_gc_collection_seconds_count{gc=~".*Young.*"}[5m])
```

**GC 耗时 P99 查询：**
```promql
histogram_quantile(0.99, sum(rate(jvm_gc_collection_seconds_bucket[10m])) by (le))
```

**GC 次数增量查询：**
```promql
increase(jvm_gc_pause_seconds_count[1h])
```

### 2.4 线程指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `jvm_threads_current` | Gauge | instance, job | 当前线程数 | - |
| `jvm_threads_daemon` | Gauge | instance, job | 守护线程数 | - |
| `jvm_threads_peak` | Gauge | instance, job | 峰值线程数 | - |
| `jvm_threads_state` | Gauge | instance, job, state | 按状态统计的线程数 | - |
| `jvm_threads_blocked` | Gauge | instance, job | 阻塞线程数 | - |
| `jvm_threads_deadlocked` | Gauge | instance, job | 死锁线程数 | - |

**state 标签值：** `NEW`、`RUNNABLE`、`BLOCKED`、`WAITING`、`TIMED_WAITING`、`TERMINATED`

### 2.5 类加载指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `jvm_classes_loaded` | Gauge | instance, job | 已加载类数量 | - |
| `jvm_classes_loaded_total` | Gauge | instance, job | 累计加载类数量 | - |
| `jvm_classes_unloaded_total` | Gauge | instance, job | 累计卸载类数量 | - |
| `jvm_classes_currently_loaded` | Gauge | instance, job | 当前加载类数量 | - |

### 2.6 缓冲池指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `jvm_buffer_pool_used_bytes` | Gauge | id, instance, job | 已使用缓冲池内存 | bytes |
| `jvm_buffer_pool_capacity_bytes` | Gauge | id, instance, job | 缓冲池总容量 | bytes |
| `jvm_buffer_pool_used_buffers` | Gauge | id, instance, job | 已使用缓冲区数量 | - |

**id 标签值：** `direct`（直接内存）、`mapped`（映射内存）

---

## 3. 数据库连接池指标表

### 3.1 HikariCP 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `hikaricp_connections_active` | Gauge | pool, instance | 活跃连接数 | - |
| `hikaricp_connections_idle` | Gauge | pool, instance | 空闲连接数 | - |
| `hikaricp_connections_max` | Gauge | pool, instance | 最大连接数 | - |
| `hikaricp_connections_min` | Gauge | pool, instance | 最小连接数 | - |
| `hikaricp_connections_pending` | Gauge | pool, instance | 等待连接数 | - |

### 3.2 Druid 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `druid_active_count` | Gauge | dataSource, instance | 活跃连接数 | - |
| `druid_max_active` | Gauge | dataSource, instance | 最大活跃连接数 | - |
| `druid_waiting_count` | Gauge | dataSource, instance | 等待连接数 | - |
| `druid_pooling_count` | Gauge | dataSource, instance | 池中连接数 | - |

---

## 4. 中间件监控指标表

### 4.1 Redis 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `redis_up` | Gauge | addr, instance | Redis 是否在线 | 0/1 |
| `redis_memory_used_bytes` | Gauge | addr, instance | 已使用内存 | bytes |
| `redis_memory_max_bytes` | Gauge | addr, instance | 最大内存 | bytes |
| `redis_connected_clients` | Gauge | addr, instance | 连接客户端数 | - |
| `redis_blocked_clients` | Gauge | addr, instance | 阻塞客户端数 | - |
| `redis_db_keys` | Gauge | addr, instance, db | 数据库 Key 数量 | - |
| `redis_memory_fragmentation_ratio` | Gauge | addr, instance | 内存碎片率 | 比率 |
| `redis_keyspace_hits` | Counter | addr, instance | 缓存命中次数 | - |
| `redis_keyspace_misses` | Counter | addr, instance | 缓存未命中次数 | - |

**缓存命中率查询：**
```promql
redis_keyspace_hits / (redis_keyspace_hits + redis_keyspace_misses) * 100
```

### 4.2 Elasticsearch 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `elasticsearch_cluster_health_status` | Gauge | cluster, instance | 集群健康状态 | 0=green, 1=yellow, 2=red |
| `elasticsearch_cluster_health_unassigned_shards` | Gauge | cluster, instance | 未分配分片数 | - |
| `elasticsearch_jvm_memory_used_bytes` | Gauge | cluster, instance, area | JVM 内存使用量 | bytes |
| `elasticsearch_jvm_memory_max_bytes` | Gauge | cluster, instance, area | JVM 最大内存 | bytes |
| `elasticsearch_process_cpu_percent` | Gauge | cluster, instance | CPU 使用率 | % |
| `elasticsearch_fs_total_available_bytes` | Gauge | cluster, instance, path | 可用磁盘空间 | bytes |

### 4.3 Kafka 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `kafka_server_brokertopicmetrics_messages_in_per_sec` | Gauge | topic, instance | 每秒消息数 | - |
| `kafka_server_brokertopicmetrics_bytes_in_per_sec` | Gauge | topic, instance | 每秒输入字节数 | bytes |
| `kafka_server_brokertopicmetrics_bytes_out_per_sec` | Gauge | topic, instance | 每秒输出字节数 | bytes |
| `kafka_server_brokertopicmetrics_partitions` | Gauge | topic, instance | 分区数量 | - |
| `kafka_consumer_lag` | Gauge | consumer, topic, partition, instance | 消费延迟 | - |

### 4.4 RabbitMQ 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `rabbitmq_queues` | Gauge | instance, vhost | 队列数量 | - |
| `rabbitmq_connections` | Gauge | instance | 连接数 | - |
| `rabbitmq_node_mem_used` | Gauge | instance, node | 节点已使用内存 | bytes |
| `rabbitmq_node_mem_limit` | Gauge | instance, node | 节点内存限制 | bytes |
| `rabbitmq_queue_messages` | Gauge | instance, queue, vhost | 队列消息数 | - |

### 4.5 RocketMQ 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `rocketmq_broker_message_size` | Gauge | broker, instance | 消息大小 | bytes |
| `rocketmq_broker_message_count` | Gauge | broker, topic, instance | 消息数量 | - |
| `rocketmq_consumer_lag` | Gauge | consumer, topic, instance | 消费延迟 | - |

### 4.6 Nginx 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `nginx_up` | Gauge | instance, server | Nginx 是否在线 | 0/1 |
| `nginx_connections_active` | Gauge | instance, server | 活跃连接数 | - |
| `nginx_connections_reading` | Gauge | instance, server | 正在读取的连接数 | - |
| `nginx_connections_writing` | Gauge | instance, server | 正在写入的连接数 | - |
| `nginx_connections_waiting` | Gauge | instance, server | 等待的连接数 | - |
| `nginx_http_requests_total` | Counter | instance, server, status | 请求总数 | - |

### 4.7 Consul 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `consul_up` | Gauge | instance, datacenter | Consul 是否在线 | 0/1 |
| `consul_serftag_peers` | Gauge | instance, datacenter | Peer 节点数 | - |
| `consul_catalog_services` | Gauge | instance, datacenter | 服务数量 | - |
| `consul_health_checks_failing` | Gauge | instance, datacenter | 失败的健康检查数 | - |
| `consul_service_health_healthy` | Gauge | service, instance, datacenter | 健康服务实例数 | - |
| `consul_service_health_critical` | Gauge | service, instance, datacenter | 严重服务实例数 | - |

### 4.8 MySQL 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `mysql_up` | Gauge | instance | MySQL 是否在线 | 0/1 |
| `mysql_global_status_threads_connected` | Gauge | instance | 当前连接数 | - |
| `mysql_global_status_questions` | Counter | instance | 执行语句总数 | - |
| `mysql_global_status_slow_queries` | Counter | instance | 慢查询总数 | - |

### 4.9 Oracle 指标

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `oracledb_up` | Gauge | instance | Oracle 是否在线 | 0/1 |
| `oracledb_sessions` | Gauge | instance | 当前会话数 | - |
| `oracledb_sessions_active` | Gauge | instance | 活跃会话数 | - |

### 4.10 MinIO 指标（InfluxDB）

**表名：** `middleware.minio`

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `node_status` | string | 节点状态：online/offline |
| `storage_used_gb` | float | 已使用存储（GB） |
| `storage_total_gb` | float | 总存储容量（GB） |
| `erasure_health` | string | 纠删码状态：healthy/degraded |
| `instance` | tag | 实例地址 |

### 4.11 XXL-Job 指标（InfluxDB）

**表名：** `middleware.xxljob` / `xxljob.fail.task`

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `scheduler_status` | string | 调度中心状态：running/stopped |
| `handle_time_seconds` | float | 任务执行耗时（秒） |
| `handle_time_ms` | float | 任务执行耗时（毫秒） |
| `blocked_count` | int | 阻塞任务数 |
| `status` | string | 任务状态 |
| `job_id` | string | 任务 ID |
| `instance` | tag | 实例地址 |

### 4.12 Nginx 访问日志（InfluxDB）

**表名：** `nginx.access.log`

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `status_code` | int | HTTP 状态码 |
| `request_count` | int | 请求计数 |
| `instance` | tag | 实例地址 |

---

## 5. InfluxDB 表结构

### 5.1 JVM 相关表

#### 5.1.1 jvm.fgc.time（Full GC 时间）

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `value` | float | Full GC 耗时（毫秒） |
| `endpoint` | tag | 服务端点（IP 地址） |

#### 5.1.2 jvm.ygc.time（Young GC 时间）

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `value` | float | Young GC 耗时（毫秒） |
| `endpoint` | tag | 服务端点（IP 地址） |

### 5.2 慢接口表

#### 5.2.1 location.fault.slowinterface.list

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `uri` | string | 接口 URI |
| `code` | string | HTTP 状态码 |
| `requestCnt` | int | 请求计数 |
| `endpoint` | tag | 服务端点（IP 地址） |

### 5.3 服务错误表

#### 5.3.1 location.fault.service.list

| 字段名 | 类型 | 说明 |
|---------|------|------|
| `service_name` | string | 服务名称 |
| `log_level` | string | 日志级别（ERROR/WARN/INFO） |
| `error_count` | int | 错误计数 |
| `instance` | tag | 实例地址 |

---

## 6. API 响应格式

| 指标名称 | 类型 | 标签 | 说明 | 单位 |
|---------|------|------|------|------|
| `xxl_job_admin_alive` | Gauge | instance | 调度中心是否存活 | 0/1 |
| `xxl_job_trigger_count_total` | Counter | job_group, instance | 触发次数累计 | - |
| `xxl_job_trigger_failed_total` | Counter | job_group, instance | 失败次数累计 | - |
| `xxl_job_executor_count` | Gauge | instance, job_group | 执行器数量 | - |

---

## 5. API 响应格式

### 5.1 即时查询响应格式

```json
{
  "status": "success",
  "data": {
    "resultType": "vector",
    "result": [
      {
        "metric": {
          "__name__": "node_cpu_seconds_total",
          "cpu": "0",
          "instance": "localhost:9100",
          "job": "node",
          "mode": "idle"
        },
        "value": [1234567890.123, "12345.678"]
      }
    ]
  }
}
```

**value 字段说明：** `[timestamp, value]`
- `timestamp`: Unix 时间戳（秒）
- `value`: 指标值（字符串格式）

### 5.2 范围查询响应格式

```json
{
  "status": "success",
  "data": {
    "resultType": "matrix",
    "result": [
      {
        "metric": {
          "__name__": "node_cpu_seconds_total",
          "cpu": "0",
          "instance": "localhost:9100"
        },
        "values": [
          [1234567890.123, "12345.678"],
          [1234567950.123, "12346.789"]
        ]
      }
    ]
  }
}
```

### 5.3 标签查询响应格式

```json
{
  "status": "success",
  "data": ["instance", "job", "cpu", "mode"]
}
```

### 5.4 元数据查询响应格式

```json
{
  "status": "success",
  "data": {
    "node_cpu_seconds_total": {
      "type": "counter",
      "help": "Export the statistic as cpu time.",
      "unit": "seconds"
    }
  }
}
```

---

## 6. 指标类型说明

| 类型 | 说明 | 示例 |
|------|------|------|
| Counter | 单调递增的计数器 | `node_cpu_seconds_total` |
| Gauge | 可增可减的瞬时值 | `node_memory_MemFree_bytes` |
| Histogram | 直方图分布统计 | `http_request_duration_seconds` |
| Summary | 摘要统计 | `jvm_gc_pause_seconds` |

---

## 7. 常用 PromQL 查询模板

### 7.1 按实例分组查询

```promql
sum by (instance) (rate(node_cpu_seconds_total{mode!="idle"}[5m])) * 100
```

### 7.2 Top N 查询

```promql
topk(10, rate(node_cpu_seconds_total[5m]))
```

### 7.3 范围过滤查询

```promql
rate(node_cpu_seconds_total[5m]) > 0.8
```

### 7.4 多指标聚合查询

```promql
avg(jvm_memory_used_bytes{area="heap"}) by (instance) / avg(jvm_memory_max_bytes{area="heap"}) by (instance) * 100
```

---

## 8. 数据模型

### 8.1 MetricPoint（单点数据）

```python
class MetricPoint:
    name: str           # 指标名称
    labels: dict        # 标签字典，如 {"instance": "xxx:9100", "job": "node"}
    value: float        # 指标值
    timestamp: datetime # 时间戳
```

### 8.2 MetricSeries（时间序列）

```python
class MetricSeries:
    name: str               # 指标名称
    labels: dict            # 标签字典
    points: List[MetricPoint]  # 数据点列表
```

---

## 9. 标签命名规范

| 标签名 | 说明 | 示例值 |
|--------|------|--------|
| `instance` | 实例地址 | `localhost:9100` |
| `job` | 任务名称 | `node`, `mysql` |
| `cpu` | CPU 编号 | `0`, `1`, `2` |
| `mode` | CPU 模式 | `idle`, `user`, `system` |
| `device` | 设备名 | `sda`, `nvme0n1` |
| `mountpoint` | 挂载点 | `/`, `/data` |
| `area` | JVM 内存区域 | `heap`, `nonheap` |
| `pool` | 连接池名称 | `HikariPool-1` |
| `gc` | GC 名称 | `G1 Young Generation` |
| `state` | 线程状态 | `RUNNABLE`, `BLOCKED` |
