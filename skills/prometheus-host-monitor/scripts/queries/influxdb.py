# .claude/skills/prometheus-host-monitor/scripts/queries/influxdb.py
"""InfluxDB Flux 查询构建器"""

from .base import QueryBuilder


class InfluxDBQueryBuilder(QueryBuilder):
    """InfluxDB Flux 查询构建器"""

    def __init__(self):
        super().__init__("influxdb")

    def cpu_usage(self, instance: str) -> str:
        """CPU 使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "cpu" and r.instance == "{instance}" and r.mode == "idle") |> map(fn: (r) => ({{...r, _value: 100.0 - r._value}}))'

    def memory_usage(self, instance: str) -> str:
        """内存使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "mem" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: (1.0 - r.available / r.total) * 100.0}}))'

    def disk_usage(self, instance: str, mountpoint: str = "/") -> str:
        """磁盘使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "disk" and r.instance == "{instance}" and r.mountpoint == "{mountpoint}") |> map(fn: (r) => ({{...r, _value: (r.total - r.free) / r.total * 100.0}}))'

    def load_average(self, instance: str) -> str:
        """系统负载查询"""
        return f'|> filter(fn: (r) => r._measurement == "load" and r.instance == "{instance}")'

    def network_error_rate(self, instance: str) -> str:
        """网络错误率查询"""
        return f'|> filter(fn: (r) => r._measurement == "network" and r.instance == "{instance}") |> derivative(unit: 1s) |> map(fn: (r) => ({{...r, _value: r._value * 100.0}}))'

    def jvm_heap_usage(self, instance: str) -> str:
        """JVM 堆内存使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_memory" and r.instance == "{instance}" and r.area == "heap") |> map(fn: (r) => ({{...r, _value: r.used / r.max * 100.0}}))'

    def jvm_gc_count(self, instance: str) -> str:
        """JVM GC 次数查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_gc" and r.instance == "{instance}") |> increase(columns: ["_value"])'

    def cpu_steal(self, instance: str) -> str:
        """CPU Steal 查询"""
        return f'|> filter(fn: (r) => r._measurement == "cpu" and r.instance == "{instance}" and r.mode == "steal")'

    def swap_usage(self, instance: str) -> str:
        """Swap 使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "mem" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: (1.0 - r.swap_free / r.swap_total) * 100.0}}))'

    def disk_io(self, instance: str) -> str:
        """磁盘 I/O 查询"""
        return f'|> filter(fn: (r) => r._measurement == "disk_io" and r.instance == "{instance}")'

    # ============ JVM/微服务查询 ============

    def jvm_ygc_rate(self, instance: str) -> str:
        """YGC 频率查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_gc_collection" and r.instance == "{instance}" and r.gc =~ /Young/) |> rate(window: 5m)'

    def jvm_ygc_duration_p99(self, instance: str) -> str:
        """YGC 耗时 P99 查询（毫秒）"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_gc_pause" and r.instance == "{instance}" and r.action =~ /Young/) |> histogramQuantile(q: 0.99, column: "_value") |> map(fn: (r) => ({{...r, _value: r._value * 1000.0}}))'

    def jvm_fgc_count_30m(self, instance: str) -> str:
        """FGC 30分钟次数查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_gc_collection" and r.instance == "{instance}" and r.gc =~ /Old/) |> range(start: -30m) |> count()'

    def jvm_fgc_count_24h(self, instance: str) -> str:
        """FGC 24小时次数查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_gc_collection" and r.instance == "{instance}" and r.gc =~ /Old/) |> range(start: -24h) |> count()'

    def jvm_fgc_duration_p99(self, instance: str) -> str:
        """FGC 耗时 P99 查询（秒）"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_gc_pause" and r.instance == "{instance}" and r.action =~ /Old/) |> histogramQuantile(q: 0.99)'

    def jvm_threads_current(self, instance: str) -> str:
        """JVM 当前线程数查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_threads" and r.instance == "{instance}")'

    def jvm_threads_deadlocked(self, instance: str) -> str:
        """JVM 死锁线程数查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_threads_deadlocked" and r.instance == "{instance}")'

    def jvm_metaspace_usage(self, instance: str) -> str:
        """JVM Metaspace 使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_memory" and r.instance == "{instance}" and r.id == "Metaspace") |> map(fn: (r) => ({{...r, _value: r.used / r.max * 100.0}}))'

    def jvm_classes_loaded(self, instance: str) -> str:
        """JVM 当前加载类数查询"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_classes" and r.instance == "{instance}")'

    def jvm_offheap_memory(self, instance: str) -> str:
        """JVM 堆外内存使用量查询（MB）"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_buffer_pool" and r.instance == "{instance}" and r.id == "direct") |> map(fn: (r) => ({{...r, _value: r._value / 1024.0 / 1024.0}}))'

    def jvm_memory_max_heap(self, instance: str) -> str:
        """JVM 堆内存最大值查询（GB）"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_memory" and r.instance == "{instance}" and r.area == "heap") |> map(fn: (r) => ({{...r, _value: r.max / 1024.0 / 1024.0 / 1024.0}}))'

    def jvm_memory_max_metaspace(self, instance: str) -> str:
        """JVM Metaspace 最大值查询（MB）"""
        return f'|> filter(fn: (r) => r._measurement == "jvm_memory" and r.instance == "{instance}" and r.id == "Metaspace") |> map(fn: (r) => ({{...r, _value: r.max / 1024.0 / 1024.0}}))'

    # ============ 中间件查询 ============

    def redis_memory_usage(self, instance: str) -> str:
        """Redis 内存使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "redis_memory" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: r.used / r.max * 100.0}}))'

    def redis_memory_used(self, instance: str) -> str:
        """Redis 内存使用量查询（MB）"""
        return f'|> filter(fn: (r) => r._measurement == "redis_memory" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: r._value / 1024.0 / 1024.0}}))'

    def redis_memory_max(self, instance: str) -> str:
        """Redis 最大内存配置查询（MB）"""
        return f'|> filter(fn: (r) => r._measurement == "redis_memory_max" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: r._value / 1024.0 / 1024.0}}))'

    def redis_connected_clients(self, instance: str) -> str:
        """Redis 连接数查询"""
        return f'|> filter(fn: (r) => r._measurement == "redis_clients" and r.instance == "{instance}")'

    def redis_db_keys(self, instance: str) -> str:
        """Redis Key 数量查询"""
        return f'|> filter(fn: (r) => r._measurement == "redis_db_keys" and r.instance == "{instance}")'

    def elasticsearch_cluster_health(self) -> str:
        """Elasticsearch 集群健康状态查询"""
        return '|> filter(fn: (r) => r._measurement == "elasticsearch_cluster_health")'

    def elasticsearch_unassigned_shards(self) -> str:
        """Elasticsearch 未分配分片数查询"""
        return '|> filter(fn: (r) => r._measurement == "elasticsearch_cluster_health" and r._field == "unassigned_shards")'

    def nginx_connections_accepted(self, instance: str) -> str:
        """Nginx 接受的连接数查询"""
        return f'|> filter(fn: (r) => r._measurement == "nginx_connections" and r.instance == "{instance}")'

    def nginx_http_requests_total(self, instance: str) -> str:
        """Nginx 总请求数查询"""
        return f'|> filter(fn: (r) => r._measurement == "nginx_http_requests" and r.instance == "{instance}")'

    def rabbitmq_queues(self, instance: str) -> str:
        """RabbitMQ 队列数量查询"""
        return f'|> filter(fn: (r) => r._measurement == "rabbitmq_queues" and r.instance == "{instance}")'

    def rabbitmq_connections(self, instance: str) -> str:
        """RabbitMQ 连接数查询"""
        return f'|> filter(fn: (r) => r._measurement == "rabbitmq_connections" and r.instance == "{instance}")'

    def consul_peers(self, instance: str) -> str:
        """Consul 节点数查询"""
        return f'|> filter(fn: (r) => r._measurement == "consul_peers" and r.instance == "{instance}")'

    def consul_services(self, instance: str) -> str:
        """Consul 服务数量查询"""
        return f'|> filter(fn: (r) => r._measurement == "consul_services" and r.instance == "{instance}")'

    def mysql_threads_connected(self, instance: str) -> str:
        """MySQL 连接数查询"""
        return f'|> filter(fn: (r) => r._measurement == "mysql_global_status" and r.instance == "{instance}" and r._field == "threads_connected")'

    def mysql_queries(self, instance: str) -> str:
        """MySQL 查询总数查询"""
        return f'|> filter(fn: (r) => r._measurement == "mysql_global_status" and r.instance == "{instance}" and r._field == "questions")'

    def kafka_partitions(self, instance: str) -> str:
        """Kafka 分区数查询"""
        return f'|> filter(fn: (r) => r._measurement == "kafka_server_brokertopicmetrics" and r.instance == "{instance}")'

    def kafka_messages(self, instance: str) -> str:
        """Kafka 消息数查询"""
        return f'|> filter(fn: (r) => r._measurement == "kafka_producer_record_send" and r.instance == "{instance}") |> rate(window: 5m)'

    # ============ 数据库查询 ============

    def oracledb_sessions(self, instance: str) -> str:
        """Oracle 会话数查询"""
        return f'|> filter(fn: (r) => r._measurement == "oracledb_sessions" and r.instance == "{instance}")'

    def oracledb_active_sessions(self, instance: str) -> str:
        """Oracle 活跃会话数查询"""
        return f'|> filter(fn: (r) => r._measurement == "oracledb_sessions_active" and r.instance == "{instance}")'

    def oracledb_tablespace_usage(self, instance: str) -> str:
        """Oracle 表空间使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "oracledb_tablespace" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: r.used / r.size * 100.0}}))'

    def postgresql_connections(self, instance: str) -> str:
        """PostgreSQL 连接数查询"""
        return f'|> filter(fn: (r) => r._measurement == "pg_stat_database" and r.instance == "{instance}" and r.datname == "postgres")'

    def postgresql_long_transactions(self, instance: str) -> str:
        """PostgreSQL 长事务查询"""
        return f'|> filter(fn: (r) => r._measurement == "pg_stat_activity" and r.instance == "{instance}" and r.state == "idle in transaction") |> count()'

    def postgresql_locks(self, instance: str) -> str:
        """PostgreSQL 锁查询"""
        return f'|> filter(fn: (r) => r._measurement == "pg_locks" and r.instance == "{instance}" and r.mode == "AccessExclusiveLock") |> count()'

    def sqlserver_connections(self, instance: str) -> str:
        """SQL Server 连接数查询"""
        return f'|> filter(fn: (r) => r._measurement == "sqlserver_general" and r.instance == "{instance}" and r._field == "connections")'

    def sqlserver_page_life_expectancy(self, instance: str) -> str:
        """SQL Server 页面生命周期查询"""
        return f'|> filter(fn: (r) => r._measurement == "sqlserver_buffer_manager" and r.instance == "{instance}" and r._field == "page_life_expectancy")'

    def mysql_connections(self, instance: str) -> str:
        """MySQL 连接数查询（通用）"""
        return f'|> filter(fn: (r) => r._measurement == "mysql_global_status" and r.instance == "{instance}" and r._field == "threads_connected")'

    def mysql_slow_queries(self, instance: str) -> str:
        """MySQL 慢查询查询"""
        return f'|> filter(fn: (r) => r._measurement == "mysql_global_status" and r.instance == "{instance}" and r._field == "slow_queries")'

    def mysql_replication_lag(self, instance: str) -> str:
        """MySQL 复制延迟查询"""
        return f'|> filter(fn: (r) => r._measurement == "mysql_slave_status" and r.instance == "{instance}" and r._field == "seconds_behind_master")'

    def dm_sessions(self, instance: str) -> str:
        """DM 会话数查询"""
        return f'|> filter(fn: (r) => r._measurement == "dm_sessions" and r.instance == "{instance}")'

    def dm_tablespace_usage(self, instance: str) -> str:
        """DM 表空间使用率查询"""
        return f'|> filter(fn: (r) => r._measurement == "dm_tablespace" and r.instance == "{instance}") |> map(fn: (r) => ({{...r, _value: r.used / r.size * 100.0}}))'
