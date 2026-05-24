"""
中间件扫描器 - 扫描所有中间件实例

支持的中间件类型:
- Redis, Elasticsearch, Nginx, RabbitMQ
- Oracle DB, Consul, Kafka, MySQL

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
        }
    }

    def __init__(self, prometheus_client):
        """
        初始化扫描器

        Args:
            prometheus_client: PrometheusClient 实例
        """
        self.client = prometheus_client
        self.excluded_long_term_offline = []
        from recommendation_engine import create_recommendation_engine
        self.rec_engine = create_recommendation_engine()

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
        # 获取所有实例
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

        # Consul 主要检查是否在线和节点数量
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

    @staticmethod
    def _status_sort_key(status: str) -> int:
        """状态排序键"""
        order = {"critical": 0, "offline": 1, "warning": 2, "normal": 3}
        return order.get(status, 999)


def create_middleware_scanner(prometheus_client) -> MiddlewareScanner:
    """
    创建中间件扫描器

    Args:
        prometheus_client: PrometheusClient 实例

    Returns:
        MiddlewareScanner 实例
    """
    return MiddlewareScanner(prometheus_client)
