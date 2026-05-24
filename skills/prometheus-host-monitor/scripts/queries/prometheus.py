# .claude/skills/prometheus-host-monitor/scripts/queries/prometheus.py
"""Prometheus PromQL 查询构建器"""

from .base import QueryBuilder


class PrometheusQueryBuilder(QueryBuilder):
    """Prometheus PromQL 查询构建器"""

    def __init__(self):
        super().__init__("prometheus")

    def cpu_usage(self, instance: str) -> str:
        """CPU 使用率查询"""
        return f'(1 - avg(rate(node_cpu_seconds_total{{mode="idle",instance="{instance}"}}[5m])) by (instance)) * 100'

    def memory_usage(self, instance: str) -> str:
        """内存使用率查询"""
        return f'(1 - (node_memory_MemAvailable_bytes{{instance="{instance}"}} / node_memory_MemTotal_bytes{{instance="{instance}"}})) * 100'

    def disk_usage(self, instance: str, mountpoint: str = "/") -> str:
        """磁盘使用率查询"""
        return f'(node_filesystem_size_bytes{{instance="{instance}",mountpoint="{mountpoint}"}} - node_filesystem_avail_bytes{{instance="{instance}",mountpoint="{mountpoint}"}}) / node_filesystem_size_bytes{{instance="{instance}",mountpoint="{mountpoint}"}} * 100'

    def load_average(self, instance: str) -> str:
        """系统负载查询"""
        return f'node_load1{{instance="{instance}"}}'

    def network_error_rate(self, instance: str) -> str:
        """网络错误率查询"""
        return f'rate(node_network_receive_errs_total{{instance="{instance}"}}[5m]) * 100'

    def jvm_heap_usage(self, instance: str) -> str:
        """JVM 堆内存使用率查询"""
        return f'(jvm_memory_used_bytes{{instance="{instance}",area="heap"}} / jvm_memory_max_bytes{{instance="{instance}",area="heap"}}) * 100'

    def jvm_gc_count(self, instance: str) -> str:
        """JVM GC 次数查询"""
        return f'increase(jvm_gc_pause_seconds_count{{instance="{instance}"}}[1h])'

    def cpu_steal(self, instance: str) -> str:
        """CPU Steal 查询"""
        return f'rate(node_cpu_seconds_total{{instance="{instance}",mode="steal"}}[2m]) * 100'

    def swap_usage(self, instance: str) -> str:
        """Swap 使用率查询"""
        return f'(1 - node_memory_SwapFree_bytes{{instance="{instance}"}} / node_memory_SwapTotal_bytes{{instance="{instance}"}}) * 100'

    def disk_io(self, instance: str) -> str:
        """磁盘 I/O 查询"""
        return f'rate(node_disk_io_time_seconds_total{{instance="{instance}"}}[5m]) * 100'

    # ============ JVM/微服务查询 ============

    def jvm_ygc_rate(self, instance: str) -> str:
        """YGC 频率查询"""
        return f'rate(jvm_gc_collection_seconds_count{{gc=~".*Young.*",instance="{instance}"}}[5m])'

    def jvm_ygc_duration_p99(self, instance: str) -> str:
        """YGC 耗时 P99 查询（毫秒）"""
        return f'histogram_quantile(0.99, sum(rate(jvm_gc_collection_seconds_bucket{{gc=~".*Young.*",instance="{instance}"}}[10m])) by (le)) * 1000'

    def jvm_fgc_count_30m(self, instance: str) -> str:
        """FGC 30分钟次数查询"""
        return f'increase(jvm_gc_collection_seconds_count{{gc=~".*Old.*",instance="{instance}"}}[30m])'

    def jvm_fgc_count_24h(self, instance: str) -> str:
        """FGC 24小时次数查询"""
        return f'increase(jvm_gc_collection_seconds_count{{gc=~".*Old.*",instance="{instance}"}}[24h])'

    def jvm_fgc_duration_p99(self, instance: str) -> str:
        """FGC 耗时 P99 查询（秒）"""
        return f'histogram_quantile(0.99, sum(rate(jvm_gc_collection_seconds_bucket{{gc=~".*Old.*",instance="{instance}"}}[24h])) by (le))'

    def jvm_threads_current(self, instance: str) -> str:
        """JVM 当前线程数查询"""
        return f'jvm_threads_current{{instance="{instance}"}}'

    def jvm_threads_deadlocked(self, instance: str) -> str:
        """JVM 死锁线程数查询"""
        return f'jvm_threads_deadlocked{{instance="{instance}"}}'

    def jvm_metaspace_usage(self, instance: str) -> str:
        """JVM Metaspace 使用率查询"""
        return f'(jvm_memory_bytes_used{{area="nonheap",id="Metaspace",instance="{instance}"}} / jvm_memory_bytes_max{{area="nonheap",id="Metaspace",instance="{instance}"}}) * 100'

    def jvm_classes_loaded(self, instance: str) -> str:
        """JVM 当前加载类数查询"""
        return f'jvm_classes_current_loaded{{instance="{instance}"}}'

    def jvm_offheap_memory(self, instance: str) -> str:
        """JVM 堆外内存使用量查询（MB）"""
        return f'jvm_buffer_pool_used_bytes{{id="direct",instance="{instance}"}} / 1024 / 1024'

    def jvm_memory_max_heap(self, instance: str) -> str:
        """JVM 堆内存最大值查询（GB）"""
        return f'jvm_memory_bytes_max{{area="heap",instance="{instance}"}} / 1024 / 1024 / 1024'

    def jvm_memory_max_metaspace(self, instance: str) -> str:
        """JVM Metaspace 最大值查询（MB）"""
        return f'jvm_memory_bytes_max{{area="nonheap",id="Metaspace",instance="{instance}"}} / 1024 / 1024'

    # ============ 中间件查询 ============

    def redis_memory_usage(self, instance: str) -> str:
        """Redis 内存使用率查询"""
        return f'(redis_memory_used_bytes{{instance="{instance}"}} / redis_memory_max_bytes{{instance="{instance}"}}) * 100'

    def redis_memory_used(self, instance: str) -> str:
        """Redis 内存使用量查询（MB）"""
        return f'redis_memory_used_bytes{{instance="{instance}"}} / 1024 / 1024'

    def redis_memory_max(self, instance: str) -> str:
        """Redis 最大内存配置查询（MB）"""
        return f'redis_memory_max_bytes{{instance="{instance}"}} / 1024 / 1024'

    def redis_connected_clients(self, instance: str) -> str:
        """Redis 连接数查询"""
        return f'redis_connected_clients{{instance="{instance}"}}'

    def redis_db_keys(self, instance: str) -> str:
        """Redis Key 数量查询"""
        return f'redis_db_keys{{instance="{instance}"}}'

    def elasticsearch_cluster_health(self) -> str:
        """Elasticsearch 集群健康状态查询"""
        return 'elasticsearch_cluster_health_status'

    def elasticsearch_unassigned_shards(self) -> str:
        """Elasticsearch 未分配分片数查询"""
        return 'elasticsearch_cluster_health_unassigned_shards'

    def nginx_connections_accepted(self, instance: str) -> str:
        """Nginx 接受的连接数查询"""
        return f'nginx_connections_accepted{{instance="{instance}"}}'

    def nginx_http_requests_total(self, instance: str) -> str:
        """Nginx 总请求数查询"""
        return f'nginx_http_requests_total{{instance="{instance}"}}'

    def rabbitmq_queues(self, instance: str) -> str:
        """RabbitMQ 队列数量查询"""
        return f'rabbitmq_queues{{instance="{instance}"}}'

    def rabbitmq_connections(self, instance: str) -> str:
        """RabbitMQ 连接数查询"""
        return f'rabbitmq_connections{{instance="{instance}"}}'

    def consul_peers(self, instance: str) -> str:
        """Consul 节点数查询"""
        return f'consul_serftag_peers{{instance="{instance}"}}'

    def consul_services(self, instance: str) -> str:
        """Consul 服务数量查询"""
        return f'consul_services{{instance="{instance}"}}'

    def mysql_threads_connected(self, instance: str) -> str:
        """MySQL 连接数查询"""
        return f'mysql_global_status_threads_connected{{instance="{instance}"}}'

    def mysql_queries(self, instance: str) -> str:
        """MySQL 查询总数查询"""
        return f'mysql_global_status_questions{{instance="{instance}"}}'

    def kafka_partitions(self, instance: str) -> str:
        """Kafka 分区数查询"""
        return f'kafka_server_brokertopicmetrics_partitions{{instance="{instance}"}}'

    def kafka_messages(self, instance: str) -> str:
        """Kafka 消息数查询"""
        return f'rate(kafka_producer_record_send_total{{instance="{instance}"}}[5m])'

    # ============ 数据库查询 ============

    def oracledb_sessions(self, instance: str) -> str:
        """Oracle 会话数查询"""
        return f'oracledb_sessions{{instance="{instance}"}}'

    def oracledb_active_sessions(self, instance: str) -> str:
        """Oracle 活跃会话数查询"""
        return f'oracledb_sessions_active{{instance="{instance}"}}'

    def oracledb_tablespace_usage(self, instance: str) -> str:
        """Oracle 表空间使用率查询"""
        return f'(oracledb_tablespace_bytes{{instance="{instance}",type="USED"}} / oracledb_tablespace_bytes{{instance="{instance}",type="SIZE"}}) * 100'

    def postgresql_connections(self, instance: str) -> str:
        """PostgreSQL 连接数查询"""
        return f'pg_stat_database_numbackends{{instance="{instance}",datname="postgres"}}'

    def postgresql_long_transactions(self, instance: str) -> str:
        """PostgreSQL 长事务查询"""
        return f'pg_stat_activity_count{{state="idle in transaction",instance="{instance}"}}'

    def postgresql_locks(self, instance: str) -> str:
        """PostgreSQL 锁查询"""
        return f'pg_locks_count{{instance="{instance}",mode="AccessExclusiveLock"}}'

    def sqlserver_connections(self, instance: str) -> str:
        """SQL Server 连接数查询"""
        return f'sqlserver_general_connections{{instance="{instance}"}}'

    def sqlserver_page_life_expectancy(self, instance: str) -> str:
        """SQL Server 页面生命周期查询"""
        return f'sqlserver_buffer_manager_page_life_expectancy{{instance="{instance}"}}'

    def mysql_connections(self, instance: str) -> str:
        """MySQL 连接数查询（通用）"""
        return f'mysql_global_status_threads_connected{{instance="{instance}"}}'

    def mysql_slow_queries(self, instance: str) -> str:
        """MySQL 慢查询查询"""
        return f'mysql_global_status_slow_queries{{instance="{instance}"}}'

    def mysql_replication_lag(self, instance: str) -> str:
        """MySQL 复制延迟查询"""
        return f'mysql_slave_status_seconds_behind_master{{instance="{instance}"}}'

    def dm_sessions(self, instance: str) -> str:
        """DM 会话数查询"""
        return f'dm_sessions{{instance="{instance}"}}'

    def dm_tablespace_usage(self, instance: str) -> str:
        """DM 表空间使用率查询"""
        return f'(dm_tablespace_used{{instance="{instance}"}} / dm_tablespace_size{{instance="{instance}"}}) * 100'
