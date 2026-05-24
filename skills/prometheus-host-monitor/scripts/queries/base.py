# .claude/skills/prometheus-host-monitor/scripts/queries/base.py
"""查询构建器基类"""

from abc import ABC, abstractmethod
from typing import Optional


class QueryBuilder(ABC):
    """查询构建器基类，封装不同数据源的查询语法差异"""

    def __init__(self, datasource_type: str):
        """
        初始化查询构建器

        Args:
            datasource_type: 数据源类型 ("prometheus" | "influxdb")
        """
        self.type = datasource_type

    @abstractmethod
    def cpu_usage(self, instance: str) -> str:
        """CPU 使用率查询"""
        pass

    @abstractmethod
    def memory_usage(self, instance: str) -> str:
        """内存使用率查询"""
        pass

    @abstractmethod
    def disk_usage(self, instance: str, mountpoint: str = "/") -> str:
        """磁盘使用率查询"""
        pass

    @abstractmethod
    def load_average(self, instance: str) -> str:
        """系统负载查询"""
        pass

    @abstractmethod
    def network_error_rate(self, instance: str) -> str:
        """网络错误率查询"""
        pass

    @abstractmethod
    def jvm_heap_usage(self, instance: str) -> str:
        """JVM 堆内存使用率查询"""
        pass

    @abstractmethod
    def jvm_gc_count(self, instance: str) -> str:
        """JVM GC 次数查询"""
        pass

    @abstractmethod
    def cpu_steal(self, instance: str) -> str:
        """CPU Steal 查询"""
        pass

    @abstractmethod
    def swap_usage(self, instance: str) -> str:
        """Swap 使用率查询"""
        pass

    @abstractmethod
    def disk_io(self, instance: str) -> str:
        """磁盘 I/O 查询"""
        pass

    # ============ JVM/微服务查询 ============

    @abstractmethod
    def jvm_ygc_rate(self, instance: str) -> str:
        """YGC 频率查询"""
        pass

    @abstractmethod
    def jvm_ygc_duration_p99(self, instance: str) -> str:
        """YGC 耗时 P99 查询"""
        pass

    @abstractmethod
    def jvm_fgc_count_30m(self, instance: str) -> str:
        """FGC 30分钟次数查询"""
        pass

    @abstractmethod
    def jvm_fgc_count_24h(self, instance: str) -> str:
        """FGC 24小时次数查询"""
        pass

    @abstractmethod
    def jvm_fgc_duration_p99(self, instance: str) -> str:
        """FGC 耗时 P99 查询"""
        pass

    @abstractmethod
    def jvm_threads_current(self, instance: str) -> str:
        """JVM 当前线程数查询"""
        pass

    @abstractmethod
    def jvm_threads_deadlocked(self, instance: str) -> str:
        """JVM 死锁线程数查询"""
        pass

    @abstractmethod
    def jvm_metaspace_usage(self, instance: str) -> str:
        """JVM Metaspace 使用率查询"""
        pass

    @abstractmethod
    def jvm_classes_loaded(self, instance: str) -> str:
        """JVM 当前加载类数查询"""
        pass

    @abstractmethod
    def jvm_offheap_memory(self, instance: str) -> str:
        """JVM 堆外内存使用量查询"""
        pass

    @abstractmethod
    def jvm_memory_max_heap(self, instance: str) -> str:
        """JVM 堆内存最大值查询"""
        pass

    @abstractmethod
    def jvm_memory_max_metaspace(self, instance: str) -> str:
        """JVM Metaspace 最大值查询"""
        pass

    # ============ 中间件查询 ============

    @abstractmethod
    def redis_memory_usage(self, instance: str) -> str:
        """Redis 内存使用率查询"""
        pass

    @abstractmethod
    def redis_memory_used(self, instance: str) -> str:
        """Redis 内存使用量查询"""
        pass

    @abstractmethod
    def redis_memory_max(self, instance: str) -> str:
        """Redis 最大内存配置查询"""
        pass

    @abstractmethod
    def redis_connected_clients(self, instance: str) -> str:
        """Redis 连接数查询"""
        pass

    @abstractmethod
    def redis_db_keys(self, instance: str) -> str:
        """Redis Key 数量查询"""
        pass

    @abstractmethod
    def elasticsearch_cluster_health(self) -> str:
        """Elasticsearch 集群健康状态查询"""
        pass

    @abstractmethod
    def elasticsearch_unassigned_shards(self) -> str:
        """Elasticsearch 未分配分片数查询"""
        pass

    @abstractmethod
    def nginx_connections_accepted(self, instance: str) -> str:
        """Nginx 接受的连接数查询"""
        pass

    @abstractmethod
    def nginx_http_requests_total(self, instance: str) -> str:
        """Nginx 总请求数查询"""
        pass

    @abstractmethod
    def rabbitmq_queues(self, instance: str) -> str:
        """RabbitMQ 队列数量查询"""
        pass

    @abstractmethod
    def rabbitmq_connections(self, instance: str) -> str:
        """RabbitMQ 连接数查询"""
        pass

    @abstractmethod
    def consul_peers(self, instance: str) -> str:
        """Consul 节点数查询"""
        pass

    @abstractmethod
    def consul_services(self, instance: str) -> str:
        """Consul 服务数量查询"""
        pass

    @abstractmethod
    def mysql_threads_connected(self, instance: str) -> str:
        """MySQL 连接数查询"""
        pass

    @abstractmethod
    def mysql_queries(self, instance: str) -> str:
        """MySQL 查询总数查询"""
        pass

    @abstractmethod
    def kafka_partitions(self, instance: str) -> str:
        """Kafka 分区数查询"""
        pass

    @abstractmethod
    def kafka_messages(self, instance: str) -> str:
        """Kafka 消息数查询"""
        pass

    # ============ 数据库查询 ============

    @abstractmethod
    def oracledb_sessions(self, instance: str) -> str:
        """Oracle 会话数查询"""
        pass

    @abstractmethod
    def oracledb_active_sessions(self, instance: str) -> str:
        """Oracle 活跃会话数查询"""
        pass

    @abstractmethod
    def oracledb_tablespace_usage(self, instance: str) -> str:
        """Oracle 表空间使用率查询"""
        pass

    @abstractmethod
    def postgresql_connections(self, instance: str) -> str:
        """PostgreSQL 连接数查询"""
        pass

    @abstractmethod
    def postgresql_long_transactions(self, instance: str) -> str:
        """PostgreSQL 长事务查询"""
        pass

    @abstractmethod
    def postgresql_locks(self, instance: str) -> str:
        """PostgreSQL 锁查询"""
        pass

    @abstractmethod
    def sqlserver_connections(self, instance: str) -> str:
        """SQL Server 连接数查询"""
        pass

    @abstractmethod
    def sqlserver_page_life_expectancy(self, instance: str) -> str:
        """SQL Server 页面生命周期查询"""
        pass

    @abstractmethod
    def mysql_connections(self, instance: str) -> str:
        """MySQL 连接数查询"""
        pass

    @abstractmethod
    def mysql_slow_queries(self, instance: str) -> str:
        """MySQL 慢查询查询"""
        pass

    @abstractmethod
    def mysql_replication_lag(self, instance: str) -> str:
        """MySQL 复制延迟查询"""
        pass

    @abstractmethod
    def dm_sessions(self, instance: str) -> str:
        """DM 会话数查询"""
        pass

    @abstractmethod
    def dm_tablespace_usage(self, instance: str) -> str:
        """DM 表空间使用率查询"""
        pass
