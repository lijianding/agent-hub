"""
中间件扫描器 - 扫描所有中间件实例

支持的中间件类型:
- Redis, Elasticsearch, Nginx, RabbitMQ
- Oracle DB, Consul, Kafka, MySQL
- MinIO, XXL-JOB (InfluxDB 数据源)

数据源:
- Prometheus: 大多数中间件指标
- InfluxDB: MinIO, XXL-JOB, Nginx 日志

Python >= 3.9
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class MiddlewareScanner:
    """中间件扫描器"""

    # 离线过滤天数阈值
    OFFLINE_DAYS_THRESHOLD = 7

    # 中间件配置：job 名称和端口
    MIDDLEWARE_CONFIG = {
        "redis": {
            "job": "redis_export",
            "name": "Redis",
            "metrics": {
                "up": 'up{job="redis_export"}',
                "memory": 'redis_memory_used_bytes',
                "connections": 'redis_connected_clients',
                "keys": 'redis_db_keys',
                "maxmemory": 'redis_memory_max_bytes'
            }
        },
        "elasticsearch": {
            "job": "elasticsearch_export",
            "name": "Elasticsearch",
            "metrics": {
                "up": 'up{job="elasticsearch_export"}',
                "cluster_health": 'elasticsearch_cluster_health_status',
                "unassigned_shards": 'elasticsearch_cluster_health_unassigned_shards',
                "heap_percent": '(jvm_memory_bytes_used{area="heap"} / jvm_memory_bytes_max{area="heap"}) * 100'
            }
        },
        "nginx": {
            "job": "nginx_export",
            "name": "Nginx",
            "metrics": {
                "up": 'up{job="nginx_export"}',
                "connections": 'nginx_connections_accepted',
                "requests": 'nginx_http_requests_total'
            }
        },
        "rabbitmq": {
            "job": "rabbitmq_export",
            "name": "RabbitMQ",
            "metrics": {
                "up": 'up{job="rabbitmq_export"}',
                "queues": 'rabbitmq_queues',
                "connections": 'rabbitmq_connections'
            }
        },
        "oracle": {
            "job": "oracledb-exporter",
            "name": "Oracle DB",
            "metrics": {
                "up": 'up{job="oracledb-exporter"}',
                "sessions": 'oracledb_sessions',
                "active_sessions": 'oracledb_sessions_active'
            }
        },
        "consul": {
            "job": "consul_export",
            "name": "Consul",
            "metrics": {
                "up": 'up{job="consul_export"}',
                "peers": 'consul_serftag_peers',
                "services": 'consul_catalog_services'
            }
        },
        "mysql": {
            "job": "mysqld_exporter",
            "name": "MySQL",
            "metrics": {
                "up": 'up{job="mysqld_exporter"}',
                "connections": 'mysql_global_status_threads_connected',
                "queries": 'mysql_global_status_questions'
            }
        },
        "kafka": {
            "job": "kafka_export",
            "name": "Kafka",
            "metrics": {
                "up": 'up{job="kafka_export"}',
                "partitions": 'kafka_server_brokertopicmetrics_partitions',
                "messages": 'kafka_server_brokertopicmetrics_messages_in_per_sec'
            }
        },
        "minio": {
            "job": "minio_export",
            "name": "MinIO",
            "source": "influxdb",  # 使用 InfluxDB 数据源
            "metrics": {}
        },
        "xxljob": {
            "job": "xxljob_export",
            "name": "XXL-JOB",
            "source": "influxdb",  # 使用 InfluxDB 数据源
            "metrics": {}
        }
    }

    def __init__(self, prometheus_client, config=None):
        """
        初始化扫描器

        Args:
            prometheus_client: PrometheusClient 实例
            config: 配置字典，可选包含 influxdb 配置
        """
        self.client = prometheus_client
        self.excluded_long_term_offline = []
        from recommendation_engine import create_recommendation_engine
        self.rec_engine = create_recommendation_engine()

        # 初始化 InfluxDB 客户端
        self.influxdb = None
        if config and 'influxdb' in config:
            try:
                from influxdb_client import InfluxDBClient as LocalInfluxDBClient
                influxdb_config = config['influxdb']
                self.influxdb = LocalInfluxDBClient(
                    host=influxdb_config.get('host', '127.0.0.1'),
                    port=int(influxdb_config.get('port', 8101)),
                    username=influxdb_config.get('username', 'admin'),
                    password=influxdb_config.get('password', 'admin'),
                    database=influxdb_config.get('database', 'monitor'),
                    timeout=int(influxdb_config.get('timeout', 10))
                )
                logger.info("InfluxDB 客户端初始化成功")
            except Exception as e:
                logger.error(f"InfluxDB 客户端初始化失败: {e}")
                self.influxdb = None

    def scan_all(self) -> Dict[str, Any]:
        """
        扫描所有中间件
        离线超过 3 天的实例不纳入统计

        Returns:
            {
                "timestamp": "...",
                "summary": {...},
                "middleware": {...},  # 按类型分组
                "excluded_long_term_offline": [...]
            }
        """
        logger.info("开始扫描所有中间件...")
        self.excluded_long_term_offline = []

        results = {}
        summary = {
            "total_instances": 0,
            "offline": 0,
            "critical": 0,
            "warning": 0,
            "normal": 0,
            "excluded_long_term_offline": 0,
            "by_type": {}
        }

        for mw_type, config in self.MIDDLEWARE_CONFIG.items():
            logger.info(f"扫描 {config['name']}...")
            type_result = self._scan_middleware_type(mw_type, config)
            results[mw_type] = type_result

            # 更新汇总
            summary["total_instances"] += type_result["total"]
            summary["offline"] += type_result["offline"]
            summary["critical"] += type_result["critical"]
            summary["warning"] += type_result["warning"]
            summary["normal"] += type_result["normal"]
            summary["excluded_long_term_offline"] += type_result.get("excluded", 0)
            summary["by_type"][mw_type] = {
                "name": config["name"],
                "total": type_result["total"],
                "offline": type_result["offline"],
                "critical": type_result["critical"],
                "warning": type_result["warning"],
                "normal": type_result["normal"]
            }

        excluded_count = len(self.excluded_long_term_offline)
        logger.info(f"中间件扫描完成: {summary['total_instances']} 个实例, {excluded_count} 个长期离线已排除")

        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "summary": summary,
            "middleware": results,
            "excluded_long_term_offline": self.excluded_long_term_offline
        }

    def _is_long_term_offline(self, instance: str) -> bool:
        """
        检查实例是否长期离线（超过阈值天数）

        Args:
            instance: 实例地址

        Returns:
            True 如果离线超过阈值天数，False 否则
        """
        now = datetime.utcnow()
        start_time = now - timedelta(days=self.OFFLINE_DAYS_THRESHOLD)

        # 查询过去 N 天的 up 指标
        promql = f'up{{instance="{instance}"}}'
        result = self.client.query_range(
            promql,
            start=int(start_time.timestamp()),
            end=int(now.timestamp()),
            step="1h"
        )

        if result.get("status") != "success":
            return False

        data = result.get("data", {}).get("result", [])
        if not data:
            return False

        values = data[0].get("values", [])
        if not values:
            return False

        # 如果所有值都是 0（离线），则认为是长期离线
        all_down = all(float(v[1]) == 0 for v in values)
        return all_down

    def _scan_influxdb_middleware(self, mw_type: str, config: Dict) -> Dict[str, Any]:
        """
        扫描使用 InfluxDB 数据源的中间件（MinIO、XXL-JOB）

        Args:
            mw_type: 中间件类型
            config: 中间件配置

        Returns:
            扫描结果字典
        """
        if not self.influxdb:
            logger.warning(f"InfluxDB 客户端不可用，跳过 {config['name']} 扫描")
            return {
                "name": config["name"],
                "total": 0,
                "offline": 0,
                "critical": 0,
                "warning": 0,
                "normal": 0,
                "excluded": 0,
                "instances": []
            }

        # 根据中间件类型查询不同的 InfluxDB 表
        if mw_type == "minio":
            table_name = "middleware.minio"
        elif mw_type == "xxljob":
            table_name = "middleware.xxljob"
        else:
            logger.warning(f"未知的 InfluxDB 中间件类型: {mw_type}")
            return {
                "name": config["name"],
                "total": 0,
                "offline": 0,
                "critical": 0,
                "warning": 0,
                "normal": 0,
                "excluded": 0,
                "instances": []
            }

        # 查询所有实例的最新数据
        query = f'SELECT * FROM "{table_name}" WHERE time > now() - 1h GROUP BY instance ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if not result:
            logger.info(f"未查询到 {config['name']} 数据")
            return {
                "name": config["name"],
                "total": 0,
                "offline": 0,
                "critical": 0,
                "warning": 0,
                "normal": 0,
                "excluded": 0,
                "instances": []
            }

        instances = []
        total = critical = warning = normal = 0

        # 处理每个实例的数据
        for data in result:
            instance = data.get('instance', 'unknown')

            # 根据中间件类型执行不同的健康检查
            if mw_type == "minio":
                findings = self._check_minio(instance, data)
            elif mw_type == "xxljob":
                findings = self._check_xxljob_with_data(instance, data)
            else:
                findings = []

            # 确定实例状态
            if any(f["severity"] == "critical" for f in findings):
                status = "critical"
                critical += 1
            elif any(f["severity"] == "warning" for f in findings):
                status = "warning"
                warning += 1
            else:
                status = "normal"
                normal += 1

            total += 1
            instances.append({
                "instance": instance,
                "status": status,
                "type": mw_type,
                "findings": findings
            })

        # 按状态排序
        instances.sort(key=lambda x: self._status_sort_key(x["status"]))

        return {
            "name": config["name"],
            "total": total,
            "offline": 0,
            "critical": critical,
            "warning": warning,
            "normal": normal,
            "excluded": 0,
            "instances": instances
        }

    def _check_xxljob_with_data(self, instance: str, data: Dict) -> List[Dict]:
        """
        使用已有数据检查 XXL-JOB 实例（MW-29/30/31）

        Args:
            instance: 实例地址
            data: InfluxDB 查询返回的数据

        Returns:
            检查发现列表
        """
        findings = []

        # MW-29: 调度中心状态
        status = data.get('status', 'unknown')
        if status != 'online':
            findings.append({
                "severity": "critical" if status == 'offline' else "warning",
                "metric": "xxljob_status",
                "value": status,
                "message": f"XXL-JOB 调度中心状态: {status}"
            })

        # MW-30: 任务执行耗时
        handle_time = data.get('handle_time_seconds', 0)
        if handle_time > 60:
            findings.append({
                "severity": "critical",
                "metric": "xxljob_handle_time",
                "value": handle_time,
                "message": f"XXL-JOB 任务执行耗时 {handle_time}s"
            })
        elif handle_time > 30:
            findings.append({
                "severity": "warning",
                "metric": "xxljob_handle_time",
                "value": handle_time,
                "message": f"XXL-JOB 任务执行耗时 {handle_time}s"
            })

        # MW-31: 阻塞任务统计
        blocked_count = data.get('blocked_count', 0)
        if blocked_count > 10:
            findings.append({
                "severity": "critical",
                "metric": "xxljob_blocked_tasks",
                "value": blocked_count,
                "message": f"XXL-JOB 阻塞任务: {blocked_count} 个"
            })
        elif blocked_count > 5:
            findings.append({
                "severity": "warning",
                "metric": "xxljob_blocked_tasks",
                "value": blocked_count,
                "message": f"XXL-JOB 阻塞任务: {blocked_count} 个"
            })

        return findings

    def _scan_middleware_type(self, mw_type: str, config: Dict) -> Dict[str, Any]:
        """
        扫描特定类型的中间件

        Args:
            mw_type: 中间件类型
            config: 中间件配置

        Returns:
            {
                "name": "Redis",
                "total": 10,
                "offline": 2,
                "critical": 1,
                "warning": 3,
                "normal": 4,
                "excluded": 1,  # 长期离线被排除的
                "instances": [...]
            }
        """
        # 检查数据源类型
        data_source = config.get("source", "prometheus")

        # InfluxDB 数据源的中间件使用不同的扫描逻辑
        if data_source == "influxdb":
            return self._scan_influxdb_middleware(mw_type, config)

        # 获取所有实例（Prometheus 数据源）
        up_result = self.client.query(config["metrics"]["up"])

        instances = []
        total = offline = critical = warning = normal = excluded = 0

        if up_result.get("status") == "success":
            for item in up_result.get("data", {}).get("result", []):
                instance_addr = item["metric"].get("instance", "")
                is_up = item["value"][1] == "1"

                total += 1

                if not is_up:
                    # 离线实例，检查是否长期离线
                    if self._is_long_term_offline(instance_addr):
                        # 长期离线，排除并记录
                        excluded += 1
                        self.excluded_long_term_offline.append({
                            "instance": instance_addr,
                            "type": mw_type,
                            "name": config["name"],
                            "reason": f"离线超过 {self.OFFLINE_DAYS_THRESHOLD} 天"
                        })
                        logger.info(f"排除长期离线中间件实例: {instance_addr} ({config['name']})")
                        continue

                    offline += 1
                    instances.append({
                        "instance": instance_addr,
                        "status": "offline",
                        "type": mw_type,
                        "findings": [{"severity": "critical", "message": "实例离线"}]
                    })
                else:
                    # 在线实例，检查详细指标
                    instance_info = self._check_instance_health(
                        mw_type, instance_addr, config
                    )
                    instances.append(instance_info)

                    if instance_info["status"] == "critical":
                        critical += 1
                    elif instance_info["status"] == "warning":
                        warning += 1
                    else:
                        normal += 1

        # 按状态排序
        instances.sort(key=lambda x: self._status_sort_key(x["status"]))

        return {
            "name": config["name"],
            "total": total,
            "offline": offline,
            "critical": critical,
            "warning": warning,
            "normal": normal,
            "excluded": excluded,
            "instances": instances
        }

    def _check_instance_health(
        self, mw_type: str, instance: str, config: Dict
    ) -> Dict[str, Any]:
        """
        检查单个实例的健康状况

        Args:
            mw_type: 中间件类型
            instance: 实例地址
            config: 配置

        Returns:
            实例信息字典
        """
        findings = []

        # 根据类型检查不同指标
        if mw_type == "redis":
            findings.extend(self._check_redis(instance))
        elif mw_type == "elasticsearch":
            findings.extend(self._check_elasticsearch(instance))
        elif mw_type == "nginx":
            findings.extend(self._check_nginx(instance))
            findings.extend(self._check_nginx_extended(instance))
        elif mw_type == "rabbitmq":
            findings.extend(self._check_rabbitmq(instance))
        elif mw_type == "oracle":
            findings.extend(self._check_oracle(instance))
        elif mw_type == "consul":
            findings.extend(self._check_consul(instance))
        elif mw_type == "mysql":
            findings.extend(self._check_mysql(instance))
        elif mw_type == "kafka":
            findings.extend(self._check_kafka(instance))
        elif mw_type == "minio":
            findings.extend(self._check_minio(instance))
        elif mw_type == "xxljob":
            findings.extend(self._check_xxljob(instance))

        # 确定状态
        status = "normal"
        if any(f["severity"] == "critical" for f in findings):
            status = "critical"
        elif any(f["severity"] == "warning" for f in findings):
            status = "warning"

        return {
            "instance": instance,
            "status": status,
            "type": mw_type,
            "findings": findings,
            "recommendations": self.rec_engine.generate(findings)
        }

    def _check_redis(self, instance: str) -> List[Dict]:
        """检查 Redis 实例（增强版：包含详细指标和24h趋势）"""
        findings = []

        # 检查 max_memory 配置和内存使用率
        maxmem_result = self.client.query(
            f'redis_memory_max_bytes{{instance="{instance}"}}'
        )
        has_max_memory = False
        maxmem = 0

        if maxmem_result.get("status") == "success":
            data = maxmem_result.get("data", {}).get("result", [])
            if data:
                maxmem = float(data[0]["value"][1])
                if maxmem > 0:
                    has_max_memory = True

        if has_max_memory:
            # 有配置 max_memory，检查使用率
            mem_result = self.client.query(
                f'(redis_memory_used_bytes{{instance="{instance}"}} / '
                f'redis_memory_max_bytes{{instance="{instance}"}}) * 100'
            )
            if mem_result.get("status") == "success":
                data = mem_result.get("data", {}).get("result", [])
                if data:
                    usage = float(data[0]["value"][1])
                    # 根据预警策略CSV：≥90% critical
                    if usage >= 90:
                        findings.append({
                            "severity": "critical",
                            "metric": "memory_usage",
                            "value": usage,
                            "message": f"内存使用率 {usage:.1f}%"
                        })
                    elif usage > 85:
                        findings.append({
                            "severity": "warning",
                            "metric": "memory_usage",
                            "value": usage,
                            "message": f"内存使用率 {usage:.1f}%"
                        })
                    else:
                        findings.append({
                            "severity": "info",
                            "metric": "memory_usage",
                            "value": usage,
                            "message": f"内存使用率 {usage:.1f}%"
                        })
        else:
            # 未配置 max_memory，记录当前使用内存大小（不作为异常）
            used_mem_result = self.client.query(
                f'redis_memory_used_bytes{{instance="{instance}"}} / 1024 / 1024 / 1024'
            )
            if used_mem_result.get("status") == "success":
                data = used_mem_result.get("data", {}).get("result", [])
                if data:
                    used_gb = float(data[0]["value"][1])
                    findings.append({
                        "severity": "info",
                        "metric": "memory_used",
                        "value": used_gb,
                        "message": f"内存使用: {used_gb:.1f}GB (未配置maxmemory限制)"
                    })

        # 检查连接数（根据预警策略：>1000 warning）
        conn_result = self.client.query(
            f'redis_connected_clients{{instance="{instance}"}}'
        )
        if conn_result.get("status") == "success":
            data = conn_result.get("data", {}).get("result", [])
            if data:
                conn = int(data[0]["value"][1])
                if conn > 1500:
                    findings.append({
                        "severity": "critical",
                        "metric": "connections",
                        "value": conn,
                        "message": f"连接数过高: {conn}"
                    })
                elif conn > 1000:
                    findings.append({
                        "severity": "warning",
                        "metric": "connections",
                        "value": conn,
                        "message": f"连接数偏高: {conn}"
                    })

        # 检查Keys统计
        keys_result = self.client.query(
            f'redis_db_keys{{instance="{instance}"}}'
        )
        if keys_result.get("status") == "success":
            data = keys_result.get("data", {}).get("result", [])
            if data:
                total_keys = sum(int(item["value"][1]) for item in data)
                findings.append({
                    "severity": "info",
                    "metric": "total_keys",
                    "value": total_keys,
                    "message": f"总Keys: {total_keys}"
                })

        # 检查内存碎片率（MW-08: Redis内存碎片率）
        frag_result = self.client.query(
            f'redis_memory_fragmentation_ratio{{instance="{instance}"}}'
        )
        if frag_result.get("status") == "success":
            data = frag_result.get("data", {}).get("result", [])
            if data:
                frag_ratio = float(data[0]["value"][1])
                # MW-08 阈值: >1.5 warning, >2.0 critical
                if frag_ratio > 2.0:
                    findings.append({
                        "severity": "critical",
                        "metric": "memory_fragmentation_ratio",
                        "value": frag_ratio,
                        "message": f"内存碎片率 {frag_ratio:.2f}"
                    })
                elif frag_ratio > 1.5:
                    findings.append({
                        "severity": "warning",
                        "metric": "memory_fragmentation_ratio",
                        "value": frag_ratio,
                        "message": f"内存碎片率 {frag_ratio:.2f}"
                    })
                else:
                    findings.append({
                        "severity": "info",
                        "metric": "memory_fragmentation_ratio",
                        "value": frag_ratio,
                        "message": f"内存碎片率 {frag_ratio:.2f}"
                    })

        return findings

    def _check_elasticsearch(self, instance: str) -> List[Dict]:
        """检查 Elasticsearch 实例（增强版：包含详细指标）"""
        findings = []

        # 检查集群健康状态 (0=green, 1=yellow, 2=red)
        health_result = self.client.query(
            f'elasticsearch_cluster_health_status{{instance="{instance}"}}'
        )
        if health_result.get("status") == "success":
            data = health_result.get("data", {}).get("result", [])
            if data:
                status = data[0]["value"][1]
                if status == "2":  # red
                    findings.append({
                        "severity": "critical",
                        "metric": "cluster_health",
                        "value": "red",
                        "message": "集群状态 red"
                    })
                elif status == "1":  # yellow
                    findings.append({
                        "severity": "warning",
                        "metric": "cluster_health",
                        "value": "yellow",
                        "message": "集群状态 yellow"
                    })
                # status == "0" 是 green（正常），不需要添加 findings

        # 检查未分配分片
        shards_result = self.client.query(
            f'elasticsearch_cluster_health_unassigned_shards{{instance="{instance}"}}'
        )
        if shards_result.get("status") == "success":
            data = shards_result.get("data", {}).get("result", [])
            if data:
                shards = int(data[0]["value"][1])
                if shards >= 50:
                    findings.append({
                        "severity": "critical",
                        "metric": "unassigned_shards",
                        "value": shards,
                        "message": f"未分配分片: {shards} 个"
                    })
                elif shards > 0:
                    findings.append({
                        "severity": "warning",
                        "metric": "unassigned_shards",
                        "value": shards,
                        "message": f"未分配分片: {shards} 个"
                    })

        # 检查 JVM 堆内存使用率（根据预警策略：≥85% warning, ≥90% critical）
        heap_result = self.client.query(
            f'(jvm_memory_bytes_used{{area="heap",instance="{instance}"}} / '
            f'jvm_memory_bytes_max{{area="heap",instance="{instance}"}}) * 100'
        )
        if heap_result.get("status") == "success":
            data = heap_result.get("data", {}).get("result", [])
            if data:
                heap = float(data[0]["value"][1])
                if heap >= 90:
                    findings.append({
                        "severity": "critical",
                        "metric": "heap_memory",
                        "value": heap,
                        "message": f"堆内存使用率 {heap:.1f}%"
                    })
                elif heap >= 85:
                    findings.append({
                        "severity": "warning",
                        "metric": "heap_memory",
                        "value": heap,
                        "message": f"堆内存使用率 {heap:.1f}%"
                    })

        # 检查磁盘使用率（根据预警策略：≥80% warning, ≥90% critical）
        disk_result = self.client.query(
            f'(1 - node_filesystem_avail_bytes{{instance="{instance}",mountpoint=~"^/data|^/usr"}} / '
            f'node_filesystem_size_bytes{{instance="{instance}",mountpoint=~"^/data|^/usr"}}) * 100'
        )
        if disk_result.get("status") == "success":
            data = disk_result.get("data", {}).get("result", [])
            if data:
                for item in data:
                    disk_usage = float(item["value"][1])
                    mountpoint = item["metric"].get("mountpoint", "unknown")
                    if disk_usage >= 90:
                        findings.append({
                            "severity": "critical",
                            "metric": "disk_usage",
                            "value": disk_usage,
                            "message": f"磁盘 {mountpoint} 使用率 {disk_usage:.1f}%"
                        })
                    elif disk_usage >= 80:
                        findings.append({
                            "severity": "warning",
                            "metric": "disk_usage",
                            "value": disk_usage,
                            "message": f"磁盘 {mountpoint} 使用率 {disk_usage:.1f}%"
                        })

        return findings

    def _check_nginx(self, instance: str) -> List[Dict]:
        """检查 Nginx 实例"""
        findings = []

        # Nginx 主要检查是否在线，详细指标通常不是关键告警
        return findings

    def _check_rabbitmq(self, instance: str) -> List[Dict]:
        """检查 RabbitMQ 实例"""
        findings = []

        # 检查队列数量
        queue_result = self.client.query(
            f'rabbitmq_queues{{instance="{instance}"}}'
        )
        if queue_result.get("status") == "success":
            data = queue_result.get("data", {}).get("result", [])
            if data:
                queues = int(data[0]["value"][1])
                # 队列数量过多可能表示有问题
                if queues > 1000:
                    findings.append({
                        "severity": "warning",
                        "metric": "queues",
                        "value": queues,
                        "message": f"队列数量过多: {queues}"
                    })

        # 检查内存使用率（MW-17: RabbitMQ内存使用率）
        mem_result = self.client.query(
            f'(rabbitmq_node_mem_used{{instance="{instance}"}} / '
            f'rabbitmq_node_mem_limit{{instance="{instance}"}}) * 100'
        )
        if mem_result.get("status") == "success":
            data = mem_result.get("data", {}).get("result", [])
            if data:
                mem_usage = float(data[0]["value"][1])
                # MW-17 阈值: >80% warning, >90% critical
                if mem_usage > 90:
                    findings.append({
                        "severity": "critical",
                        "metric": "memory_usage",
                        "value": mem_usage,
                        "message": f"内存使用率 {mem_usage:.1f}%"
                    })
                elif mem_usage > 80:
                    findings.append({
                        "severity": "warning",
                        "metric": "memory_usage",
                        "value": mem_usage,
                        "message": f"内存使用率 {mem_usage:.1f}%"
                    })

        # 检查死信队列消息数量（MW-18: RabbitMQ死信队列消息数量）
        dlq_result = self.client.query(
            f'rabbitmq_queue_messages{{instance="{instance}",queue=~".*dlq.*"}}'
        )
        if dlq_result.get("status") == "success":
            data = dlq_result.get("data", {}).get("result", [])
            if data:
                # 累计所有死信队列的消息数
                total_dlq_msgs = sum(int(item["value"][1]) for item in data)
                # MW-18 阈值: >0 warning
                if total_dlq_msgs > 0:
                    findings.append({
                        "severity": "warning",
                        "metric": "dead_letter_queue_messages",
                        "value": total_dlq_msgs,
                        "message": f"死信队列消息数: {total_dlq_msgs}"
                    })

        return findings

    def _check_oracle(self, instance: str) -> List[Dict]:
        """检查 Oracle 实例"""
        findings = []

        # 检查会话数
        session_result = self.client.query(
            f'oracledb_sessions{{instance="{instance}"}}'
        )
        if session_result.get("status") == "success":
            data = session_result.get("data", {}).get("result", [])
            if data:
                sessions = int(data[0]["value"][1])
                if sessions > 500:
                    findings.append({
                        "severity": "warning",
                        "metric": "sessions",
                        "value": sessions,
                        "message": f"会话数偏高: {sessions}"
                    })

        return findings

    def _check_consul(self, instance: str) -> List[Dict]:
        """检查 Consul 实例"""
        findings = []

        # 检查失败的健康检查数量（MW-21: Consul失败的健康检查数量）
        failing_result = self.client.query(
            f'consul_health_checks_failing{{instance="{instance}"}}'
        )
        if failing_result.get("status") == "success":
            data = failing_result.get("data", {}).get("result", [])
            if data:
                failing_count = int(data[0]["value"][1])
                # MW-21 阈值: >0 warning
                if failing_count > 0:
                    findings.append({
                        "severity": "warning",
                        "metric": "failing_health_checks",
                        "value": failing_count,
                        "message": f"失败的健康检查数: {failing_count}"
                    })

        return findings

    def _check_mysql(self, instance: str) -> List[Dict]:
        """检查 MySQL 实例（增强版：包含详细指标）"""
        findings = []

        # 检查连接数
        conn_result = self.client.query(
            f'mysql_global_status_threads_connected{{instance="{instance}"}}'
        )
        if conn_result.get("status") == "success":
            data = conn_result.get("data", {}).get("result", [])
            if data:
                conn = int(data[0]["value"][1])
                if conn > 500:
                    findings.append({
                        "severity": "warning",
                        "metric": "connections",
                        "value": conn,
                        "message": f"连接数偏高: {conn}"
                    })

        # 检查QPS（根据预警策略：>1000ms warning）
        qps_result = self.client.query(
            f'rate(mysql_global_status_questions{{instance="{instance}"}}[5m])'
        )
        if qps_result.get("status") == "success":
            data = qps_result.get("data", {}).get("result", [])
            if data:
                qps = float(data[0]["value"][1])
                # QPS本身不告警，但记录用于展示
                findings.append({
                    "severity": "info",
                    "metric": "qps",
                    "value": round(qps),
                    "message": f"QPS: {round(qps)}"
                })

        # 检查慢查询（自定义阈值：>10条 warning）
        slow_query_result = self.client.query(
            f'rate(mysql_global_status_slow_queries{{instance="{instance}"}}[1h]) * 3600'
        )
        if slow_query_result.get("status") == "success":
            data = slow_query_result.get("data", {}).get("result", [])
            if data:
                slow_per_hour = float(data[0]["value"][1])
                if slow_per_hour > 10:
                    findings.append({
                        "severity": "warning",
                        "metric": "slow_queries",
                        "value": round(slow_per_hour),
                        "message": f"慢查询(1h): {round(slow_per_hour)}条"
                    })

        return findings

    def _check_kafka(self, instance: str) -> List[Dict]:
        """检查 Kafka 实例（增强版：包含详细指标）"""
        findings = []

        # 检查分区数
        partition_result = self.client.query(
            f'kafka_server_brokertopicmetrics_partitions{{instance="{instance}"}}'
        )
        if partition_result.get("status") == "success":
            data = partition_result.get("data", {}).get("result", [])
            if data:
                total_partitions = len(data)
                findings.append({
                    "severity": "info",
                    "metric": "partitions",
                    "value": total_partitions,
                    "message": f"分区数: {total_partitions}"
                })

        # 检查消息速率
        msg_rate_result = self.client.query(
            f'rate(kafka_server_brokertopicmetrics_messages_in_per_sec{{instance="{instance}"}}[5m])'
        )
        if msg_rate_result.get("status") == "success":
            data = msg_rate_result.get("data", {}).get("result", [])
            if data:
                total_rate = sum(float(item["value"][1]) for item in data)
                findings.append({
                    "severity": "info",
                    "metric": "message_rate",
                    "value": round(total_rate),
                    "message": f"消息速率: {round(total_rate)}/s"
                })

        return findings

    def _check_minio(self, instance: str, data: Dict = None) -> List[Dict]:
        """检查 MinIO 实例（MW-26/27/28）

        表: middleware.minio
        检查项:
        - MW-26: 节点状态
        - MW-27: 存储使用率
        - MW-28: 纠删码健康状态

        Args:
            instance: 实例地址
            data: 可选的 InfluxDB 查询结果，如果提供则使用该数据而不重新查询
        """
        findings = []

        if not self.influxdb:
            return findings

        # 如果没有提供 data，则执行查询
        if data is None:
            query = f'SELECT * FROM "middleware.minio" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
            result = self.influxdb.query(query)
            if not result:
                return findings
            data = result[0]

        # MW-26: 节点状态
        node_status = data.get('node_status', data.get('status', 'unknown'))
        if node_status != 'online':
            findings.append({
                "severity": "critical" if node_status == 'offline' else "warning",
                "metric": "minio_node_status",
                "value": node_status,
                "message": f"MinIO 节点状态: {node_status}"
            })

        # MW-27: 存储使用率
        storage_used = data.get('storage_used_gb', 0)
        storage_total = data.get('storage_total_gb', 0)
        if storage_total > 0:
            usage_percent = (storage_used / storage_total) * 100
            if usage_percent > 90:
                findings.append({
                    "severity": "critical",
                    "metric": "minio_storage_usage",
                    "value": usage_percent,
                    "message": f"MinIO 存储使用率 {usage_percent:.1f}% ({storage_used:.1f}GB/{storage_total:.1f}GB)"
                })
            elif usage_percent > 85:
                findings.append({
                    "severity": "warning",
                    "metric": "minio_storage_usage",
                    "value": usage_percent,
                    "message": f"MinIO 存储使用率 {usage_percent:.1f}% ({storage_used:.1f}GB/{storage_total:.1f}GB)"
                })

        # MW-28: 纠删码健康状态
        erasure_health = data.get('erasure_health', data.get('health_status', 'unknown'))
        if erasure_health != 'healthy':
            findings.append({
                "severity": "critical",
                "metric": "minio_erasure_health",
                "value": erasure_health,
                "message": f"MinIO 纠删码状态: {erasure_health}"
            })

        return findings

    def _check_xxljob(self, instance: str) -> List[Dict]:
        """检查 XXL-JOB 实例（MW-29/30/31）

        表: middleware.xxljob, xxljob.fail.task
        检查项:
        - MW-29: 调度中心状态
        - MW-30: 任务执行耗时
        - MW-31: 阻塞任务统计
        """
        findings = []

        if not self.influxdb:
            return findings

        # MW-29: 调度中心状态
        status_query = f'SELECT * FROM "middleware.xxljob" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        status_result = self.influxdb.query(status_query)

        if status_result:
            center_status = status_result[0].get('scheduler_status', 'unknown')
            if center_status != 'running':
                findings.append({
                    "severity": "critical",
                    "metric": "xxljob_scheduler_status",
                    "value": center_status,
                    "message": f"XXL-JOB 调度中心状态: {center_status}"
                })

        # MW-30/31: 失败任务和阻塞任务
        task_query = f'''
            SELECT * FROM "xxljob.fail.task"
            WHERE instance = "{instance}"
            AND time > now() - 24h
            ORDER BY time DESC
        '''
        task_result = self.influxdb.query(task_query)

        if task_result:
            # MW-30: 任务执行耗时
            for task in task_result[:5]:  # Top 5
                handle_time = task.get('handle_time_ms', 0)
                job_id = task.get('job_id', 'unknown')
                if handle_time > 300000:  # 5分钟
                    findings.append({
                        "severity": "warning",
                        "metric": "xxljob_task_duration",
                        "value": handle_time / 1000,
                        "job_id": job_id,
                        "message": f"任务 {job_id} 执行耗时 {handle_time/1000:.1f}秒"
                    })

            # MW-31: 阻塞任务统计
            blocked_tasks = [t for t in task_result if t.get('status') == 'blocked']
            if blocked_tasks:
                findings.append({
                    "severity": "warning",
                    "metric": "xxljob_blocked_tasks",
                    "value": len(blocked_tasks),
                    "message": f"XXL-JOB 阻塞任务数: {len(blocked_tasks)}"
                })

        return findings

    def _check_nginx_extended(self, instance: str) -> List[Dict]:
        """检查 Nginx 错误日志（MW-23）

        表: nginx.access.log
        检查项:
        - MW-23: 5xx 错误日志统计
        """
        findings = []

        if not self.influxdb:
            return findings

        # 查询最近1小时的 5xx 错误
        error_query = f'''
            SELECT status_code, count(*) AS error_count
            FROM "nginx.access.log"
            WHERE instance = "{instance}"
            AND time > now() - 1h
            AND status_code >= 500
            GROUP BY status_code
        '''
        error_result = self.influxdb.query(error_query)

        if error_result:
            total_errors = sum(item.get('error_count', 0) for item in error_result)

            # 查询总请求数计算错误率
            total_query = f'''
                SELECT count(*) AS total_requests
                FROM "nginx.access.log"
                WHERE instance = "{instance}"
                AND time > now() - 1h
            '''
            total_result = self.influxdb.query(total_query)

            if total_result:
                total_requests = total_result[0].get('total_requests', 1)
                error_rate = (total_errors / total_requests) * 100 if total_requests > 0 else 0

                if error_rate > 5:
                    findings.append({
                        "severity": "critical",
                        "metric": "nginx_error_rate",
                        "value": error_rate,
                        "message": f"Nginx 5xx 错误率 {error_rate:.2f}% ({total_errors}/{total_requests})"
                    })
                elif error_rate > 1:
                    findings.append({
                        "severity": "warning",
                        "metric": "nginx_error_rate",
                        "value": error_rate,
                        "message": f"Nginx 5xx 错误率 {error_rate:.2f}% ({total_errors}/{total_requests})"
                    })

                # 列出具体错误类型
                for error in error_result[:3]:
                    status_code = error.get('status_code')
                    count = error.get('error_count')
                    findings.append({
                        "severity": "info",
                        "metric": "nginx_error_by_status",
                        "value": count,
                        "message": f"HTTP {status_code}: {count} 次"
                    })

        return findings

    @staticmethod
    def _status_sort_key(status: str) -> int:
        """状态排序键"""
        order = {"critical": 0, "offline": 1, "warning": 2, "normal": 3}
        return order.get(status, 999)


def create_middleware_scanner(prometheus_client, config=None) -> MiddlewareScanner:
    """
    创建中间件扫描器

    Args:
        prometheus_client: PrometheusClient 实例
        config: 可选配置字典，包含 influxdb 配置

    Returns:
        MiddlewareScanner 实例
    """
    return MiddlewareScanner(prometheus_client, config)
