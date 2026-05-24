"""
微服务扫描器 - 扫描所有 JVM 微服务实例

支持的微服务类型:
- Spring Boot, Jetty, Tomcat, 通用 JVM 应用

Python >= 3.9
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class MicroServiceScanner:
    """微服务扫描器"""

    # 离线过滤天数阈值
    OFFLINE_DAYS_THRESHOLD = 7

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
                from influxdb_client import InfluxDBClient
                influxdb_config = config['influxdb']
                self.influxdb = InfluxDBClient(
                    host=influxdb_config.get('host', '127.0.0.1'),
                    port=influxdb_config.get('port', 8101),
                    username=influxdb_config.get('username', 'admin'),
                    password=influxdb_config.get('password', 'admin'),
                    database=influxdb_config.get('database', 'monitor')
                )
                logger.info(f"InfluxDB 客户端初始化成功: {influxdb_config.get('host')}:{influxdb_config.get('port')}")
            except Exception as e:
                logger.error(f"InfluxDB 客户端初始化失败: {e}")

    def scan_all(self) -> Dict[str, Any]:
        """
        扫描所有微服务实例
        离线超过 3 天的实例不纳入统计

        Returns:
            {
                "timestamp": "...",
                "summary": {...},
                "services": [...],  # 按服务类型分组
                "excluded_long_term_offline": [...]
            }
        """
        logger.info("开始扫描所有微服务...")
        self.excluded_long_term_offline = []

        # 获取所有 JVM job
        jobs_result = self.client.query('count by (job,instance) (jvm_info)')

        services_by_job = {}
        summary = {
            "total_instances": 0,
            "offline": 0,
            "critical": 0,
            "warning": 0,
            "normal": 0,
            "excluded_long_term_offline": 0,
            "by_job": {}
        }

        if jobs_result.get("status") == "success":
            # 收集所有 job 和实例
            job_instances = {}
            for item in jobs_result.get("data", {}).get("result", []):
                job = item["metric"].get("job", "")
                instance = item["metric"].get("instance", "")
                if job and instance:
                    if job not in job_instances:
                        job_instances[job] = []
                    job_instances[job].append(instance)

            # 扫描每个 job 的实例
            for job, instances in sorted(job_instances.items()):
                logger.info(f"扫描微服务: {job} ({len(instances)} 个实例)")
                job_result = self._scan_job_services(job, instances)
                services_by_job[job] = job_result

                # 更新汇总
                summary["total_instances"] += job_result["total"]
                summary["offline"] += job_result["offline"]
                summary["critical"] += job_result["critical"]
                summary["warning"] += job_result["warning"]
                summary["normal"] += job_result["normal"]
                summary["excluded_long_term_offline"] += job_result.get("excluded", 0)
                summary["by_job"][job] = {
                    "total": job_result["total"],
                    "offline": job_result["offline"],
                    "critical": job_result["critical"],
                    "warning": job_result["warning"],
                    "normal": job_result["normal"]
                }

        excluded_count = len(self.excluded_long_term_offline)
        logger.info(f"微服务扫描完成: {summary['total_instances']} 个实例, {excluded_count} 个长期离线已排除")

        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "summary": summary,
            "services": services_by_job,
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

    def _scan_job_services(self, job: str, instances: List[str]) -> Dict[str, Any]:
        """
        扫描特定 job 的所有实例

        Args:
            job: Job 名称
            instances: 实例列表

        Returns:
            {
                "job": "xxx",
                "total": 10,
                "offline": 1,
                "critical": 2,
                "warning": 3,
                "normal": 4,
                "excluded": 1,  # 长期离线被排除的
                "instances": [...]
            }
        """
        service_instances = []
        total = offline = critical = warning = normal = excluded = 0

        for instance in instances:
            total += 1

            # 检查是否在线
            up_result = self.client.query(f'up{{instance="{instance}"}}')
            is_up = False

            if up_result.get("status") == "success":
                data = up_result.get("data", {}).get("result", [])
                if data and data[0]["value"][1] == "1":
                    is_up = True

            if not is_up:
                # 离线实例，检查是否长期离线
                if self._is_long_term_offline(instance):
                    # 长期离线，排除并记录
                    excluded += 1
                    self.excluded_long_term_offline.append({
                        "instance": instance,
                        "job": job,
                        "reason": f"离线超过 {self.OFFLINE_DAYS_THRESHOLD} 天"
                    })
                    logger.info(f"排除长期离线微服务实例: {instance} ({job})")
                    continue

                offline += 1
                service_instances.append({
                    "instance": instance,
                    "status": "offline",
                    "job": job,
                    "findings": [{"severity": "critical", "message": "实例离线"}]
                })
            else:
                # 在线实例，检查健康状态
                instance_info = self._check_service_health(job, instance)
                service_instances.append(instance_info)

                if instance_info["status"] == "critical":
                    critical += 1
                elif instance_info["status"] == "warning":
                    warning += 1
                else:
                    normal += 1

        # 按状态排序
        service_instances.sort(key=lambda x: self._status_sort_key(x["status"]))

        return {
            "job": job,
            "total": total,
            "offline": offline,
            "critical": critical,
            "warning": warning,
            "normal": normal,
            "excluded": excluded,
            "instances": service_instances
        }

    def _check_service_health(self, job: str, instance: str) -> Dict[str, Any]:
        """
        检查单个微服务实例的健康状况（增强版：包含详细JVM指标和24h趋势）

        Args:
            job: Job 名称
            instance: 实例地址

        Returns:
            实例信息字典，包含JVM配置、GC统计、线程趋势等
        """
        findings = []

        # 1. 检查堆内存使用率
        findings.extend(self._check_heap_memory(instance))

        # 2. 检查 GC 情况（增强版：分离YGC和FGC）
        findings.extend(self._check_ygc(instance))
        findings.extend(self._check_fgc(instance))
        findings.extend(self._check_gc_max_pause(instance))

        # 3. 检查线程数（增强版：包含阻塞线程）
        findings.extend(self._check_threads(instance))

        # 4. 检查 Metaspace
        findings.extend(self._check_metaspace(instance))

        # 5. 检查类加载情况（APP-09）
        findings.extend(self._check_class_loading(instance))

        # 6. 检查堆外内存
        findings.extend(self._check_offheap_memory(instance))

        # 7. 检查接口错误率（APP-10）
        findings.extend(self._check_interface_errors(instance))

        # 8. 检查 QPS 统计与趋势（APP-11/12）
        findings.extend(self._check_qps_statistics(instance))

        # 9. 检查 ERROR 日志统计（APP-14）
        findings.extend(self._check_error_logs(instance))

        # 确定状态
        status = "normal"
        if any(f["severity"] == "critical" for f in findings):
            status = "critical"
        elif any(f["severity"] == "warning" for f in findings):
            status = "warning"

        # 提取端口
        port = instance.split(":")[-1] if ":" in instance else "unknown"

        # 获取JVM配置
        jvm_config = self._get_jvm_config(instance)

        # 获取24h趋势指标
        metrics_24h = self._get_jvm_metrics_24h(instance)

        return {
            "instance": instance,
            "status": status,
            "job": job,
            "port": port,
            "jvm_config": jvm_config,
            "metrics_24h": metrics_24h,
            "findings": findings,
            "recommendations": self.rec_engine.generate(findings)
        }

    def _get_jvm_config(self, instance: str) -> Dict[str, Any]:
        """获取JVM配置参数"""
        config = {}

        # Xmx (堆内存最大值) - 使用正确的指标名称
        promql = f'jvm_memory_bytes_max{{area="heap",instance="{instance}"}} / 1024 / 1024 / 1024'
        result = self.client.query(promql)
        if result.get("status") == "success":
            data = result.get("data", {}).get("result", [])
            if data:
                config["xmx_gb"] = round(float(data[0]["value"][1]), 1)

        # MaxMetaspaceSize
        promql = f'jvm_memory_bytes_max{{area="nonheap",id="Metaspace",instance="{instance}"}} / 1024 / 1024'
        result = self.client.query(promql)
        if result.get("status") == "success":
            data = result.get("data", {}).get("result", [])
            if data:
                config["max_metaspace_mb"] = round(float(data[0]["value"][1]))

        # MaxDirectMemorySize (从直接内存缓冲区估算)
        promql = f'jvm_buffer_pool_capacity_bytes{{id="direct",instance="{instance}"}} / 1024 / 1024'
        result = self.client.query(promql)
        if result.get("status") == "success":
            data = result.get("data", {}).get("result", [])
            if data:
                total_capacity = sum(float(item["value"][1]) for item in data)
                config["max_direct_memory_mb"] = round(total_capacity)

        return config

    def _get_jvm_metrics_24h(self, instance: str) -> Dict[str, Any]:
        """获取JVM指标24小时趋势"""
        metrics = {}

        now = datetime.utcnow()
        start_time = now - timedelta(hours=24)

        # 堆内存使用率趋势 - 使用正确的指标名称
        heap_promql = f'(jvm_memory_bytes_used{{area="heap",instance="{instance}"}} / jvm_memory_bytes_max{{area="heap",instance="{instance}"}}) * 100'
        metrics["heap_memory"] = self._calculate_percentiles(heap_promql, start_time, now)

        # 线程数趋势
        thread_promql = f'jvm_threads_current{{instance="{instance}"}}'
        metrics["threads"] = self._calculate_percentiles(thread_promql, start_time, now)

        # 阻塞线程数趋势
        blocked_promql = f'jvm_threads_blocked{{instance="{instance}"}}'
        metrics["threads_blocked"] = self._calculate_percentiles(blocked_promql, start_time, now)

        return metrics

    def _calculate_percentiles(self, promql: str, start: datetime, end: datetime) -> Dict[str, Any]:
        """计算P99/P90百分位数"""
        result = {
            "current": None,
            "p99": None,
            "p90": None,
            "min": None,
            "max": None
        }

        query_result = self.client.query_range(
            promql,
            start=int(start.timestamp()),
            end=int(end.timestamp()),
            step="1m"
        )

        if query_result.get("status") == "success":
            data = query_result.get("data", {}).get("result", [])
            if data:
                values = data[0].get("values", [])
                if values:
                    numeric_values = [float(v[1]) for v in values if v[1] != "None"]

                    if numeric_values:
                        numeric_values.sort()
                        count = len(numeric_values)

                        result["current"] = numeric_values[-1]
                        result["min"] = numeric_values[0]
                        result["max"] = numeric_values[-1]

                        p90_idx = int(count * 0.90)
                        p99_idx = int(count * 0.99)
                        result["p90"] = numeric_values[p90_idx] if p90_idx < count else numeric_values[-1]
                        result["p99"] = numeric_values[p99_idx] if p99_idx < count else numeric_values[-1]

        return result

    def _check_ygc(self, instance: str) -> List[Dict]:
        """检查YGC（Young GC）详细统计"""
        findings = []

        # YGC频率（每秒次数）
        ygc_rate_result = self.client.query(
            f'rate(jvm_gc_collection_seconds_count{{gc=~".*Young.*",instance="{instance}"}}[5m])'
        )

        if ygc_rate_result.get("status") == "success":
            data = ygc_rate_result.get("data", {}).get("result", [])
            if data:
                rate = float(data[0]["value"][1])

                # 计算间隔
                interval = 1.0 / rate if rate > 0 else 0

                # YGC频率告警
                if rate > 0.5:
                    findings.append({
                        "severity": "critical",
                        "metric": "ygc_rate",
                        "value": rate,
                        "message": f"YGC频率过高: {rate:.2f}次/秒"
                    })
                elif rate > 0.2:
                    findings.append({
                        "severity": "warning",
                        "metric": "ygc_rate",
                        "value": rate,
                        "message": f"YGC频率偏高: {rate:.2f}次/秒"
                    })

                # 保存频率和间隔供表格展示
                findings.append({
                    "severity": "info",
                    "metric": "ygc_interval",
                    "value": round(interval, 1),
                    "message": f"YGC间隔: {interval:.1f}秒"
                })

        # YGC耗时P99（最近10分钟）
        ygc_time_result = self.client.query(
            f'histogram_quantile(0.99, sum(rate(jvm_gc_collection_seconds_bucket{{gc=~".*Young.*",instance="{instance}"}}[10m])) by (le)) * 1000'
        )

        if ygc_time_result.get("status") == "success":
            data = ygc_time_result.get("data", {}).get("result", [])
            if data:
                p99_time = float(data[0]["value"][1])

                if p99_time > 500:
                    findings.append({
                        "severity": "critical",
                        "metric": "ygc_duration_p99",
                        "value": p99_time,
                        "message": f"YGC耗时P99: {p99_time:.0f}ms"
                    })
                elif p99_time > 200:
                    findings.append({
                        "severity": "warning",
                        "metric": "ygc_duration_p99",
                        "value": p99_time,
                        "message": f"YGC耗时P99: {p99_time:.0f}ms"
                    })

        # YGC次数（最近10分钟）
        ygc_count_result = self.client.query(
            f'increase(jvm_gc_collection_seconds_count{{gc=~".*Young.*",instance="{instance}"}}[10m])'
        )

        if ygc_count_result.get("status") == "success":
            data = ygc_count_result.get("data", {}).get("result", [])
            if data:
                count = int(float(data[0]["value"][1]))
                findings.append({
                    "severity": "info",
                    "metric": "ygc_count_10m",
                    "value": count,
                    "message": f"YGC(10分): {count}次"
                })

        return findings

    def _check_fgc(self, instance: str) -> List[Dict]:
        """检查FGC（Full GC）详细统计"""
        findings = []

        # FGC次数（30分钟）
        fgc_30m_result = self.client.query(
            f'increase(jvm_gc_collection_seconds_count{{gc=~".*Old.*",instance="{instance}"}}[30m])'
        )

        if fgc_30m_result.get("status") == "success":
            data = fgc_30m_result.get("data", {}).get("result", [])
            if data:
                count_30m = int(float(data[0]["value"][1]))

                if count_30m > 50:
                    findings.append({
                        "severity": "critical",
                        "metric": "fgc_count_30m",
                        "value": count_30m,
                        "message": f"FGC(30分): {count_30m}次"
                    })
                elif count_30m > 15:
                    findings.append({
                        "severity": "warning",
                        "metric": "fgc_count_30m",
                        "value": count_30m,
                        "message": f"FGC(30分): {count_30m}次"
                    })

        # FGC次数（24小时）
        fgc_24h_result = self.client.query(
            f'increase(jvm_gc_collection_seconds_count{{gc=~".*Old.*",instance="{instance}"}}[24h])'
        )

        if fgc_24h_result.get("status") == "success":
            data = fgc_24h_result.get("data", {}).get("result", [])
            if data:
                count_24h = int(float(data[0]["value"][1]))

                if count_24h > 50:
                    findings.append({
                        "severity": "critical",
                        "metric": "fgc_count_24h",
                        "value": count_24h,
                        "message": f"FGC(24h): {count_24h}次"
                    })

        # FGC耗时P99（24小时）
        fgc_time_result = self.client.query(
            f'histogram_quantile(0.99, sum(rate(jvm_gc_collection_seconds_bucket{{gc=~".*Old.*",instance="{instance}"}}[24h])) by (le))'
        )

        if fgc_time_result.get("status") == "success":
            data = fgc_time_result.get("data", {}).get("result", [])
            if data:
                p99_time = float(data[0]["value"][1])

                if p99_time > 5:
                    findings.append({
                        "severity": "critical",
                        "metric": "fgc_duration_p99",
                        "value": p99_time,
                        "message": f"FGC耗时P99: {p99_time:.1f}秒"
                    })
                elif p99_time > 3:
                    findings.append({
                        "severity": "warning",
                        "metric": "fgc_duration_p99",
                        "value": p99_time,
                        "message": f"FGC耗时P99: {p99_time:.1f}秒"
                    })

        return findings

    def _check_gc_max_pause(self, instance: str) -> List[Dict]:
        """检查GC最大暂停时间（APP-07: GC最大暂停时间）

        数据来源: InfluxDB
        - jvm.fgc.time: Full GC 时间（毫秒）
        - jvm.ygc.time: Young GC 时间（毫秒）
        """
        findings = []

        if not self.influxdb:
            # Fallback: 尝试从 Prometheus 查询
            max_pause_result = self.client.query(
                f'max_over_time(jvm_gc_pause_seconds_max{{instance="{instance}"}}[5m])'
            )
            if max_pause_result.get("status") == "success":
                data = max_pause_result.get("data", {}).get("result", [])
                if data:
                    max_pause = float(data[0]["value"][1])
                    if max_pause > 5:
                        findings.append({
                            "severity": "critical",
                            "metric": "gc_max_pause",
                            "value": max_pause,
                            "message": f"GC最大暂停时间 {max_pause:.1f}秒"
                        })
                    elif max_pause > 1:
                        findings.append({
                            "severity": "warning",
                            "metric": "gc_max_pause",
                            "value": max_pause,
                            "message": f"GC最大暂停时间 {max_pause:.1f}秒"
                        })
            return findings

        # 从 InfluxDB 查询 GC 时间数据
        # 注意: instance 格式为 "ip:port"，需要提取 IP
        ip = instance.split(":")[0] if ":" in instance else instance

        # 查询 FGC 时间（最近5分钟）
        fgc_query = f'''
            SELECT last(value) AS fgc_time_ms
            FROM "jvm.fgc.time"
            WHERE endpoint = '{ip}'
            AND time > now() - 5m
        '''
        fgc_result = self.influxdb.query(fgc_query)

        # 查询 YGC 时间（最近5分钟）
        ygc_query = f'''
            SELECT last(value) AS ygc_time_ms
            FROM "jvm.ygc.time"
            WHERE endpoint = '{ip}'
            AND time > now() - 5m
        '''
        ygc_result = self.influxdb.query(ygc_query)

        # 处理 FGC 结果
        if fgc_result:
            fgc_time_ms = fgc_result[0].get('fgc_time_ms', 0)
            if fgc_time_ms > 5000:  # > 5秒
                findings.append({
                    "severity": "critical",
                    "metric": "gc_fgc_pause",
                    "value": fgc_time_ms / 1000,
                    "message": f"Full GC 暂停时间 {fgc_time_ms/1000:.1f}秒"
                })
            elif fgc_time_ms > 1000:  # > 1秒
                findings.append({
                    "severity": "warning",
                    "metric": "gc_fgc_pause",
                    "value": fgc_time_ms / 1000,
                    "message": f"Full GC 暂停时间 {fgc_time_ms/1000:.1f}秒"
                })

        # 处理 YGC 结果
        if ygc_result:
            ygc_time_ms = ygc_result[0].get('ygc_time_ms', 0)
            if ygc_time_ms > 1000:  # > 1秒
                findings.append({
                    "severity": "warning",
                    "metric": "gc_ygc_pause",
                    "value": ygc_time_ms / 1000,
                    "message": f"Young GC 暂停时间 {ygc_time_ms/1000:.1f}秒"
                })

        return findings

    def _check_offheap_memory(self, instance: str) -> List[Dict]:
        """检查堆外内存使用情况"""
        findings = []

        # 直接内存使用
        promql = f'jvm_buffer_pool_used_bytes{{id="direct",instance="{instance}"}} / 1024 / 1024'
        result = self.client.query(promql)

        if result.get("status") == "success":
            data = result.get("data", {}).get("result", [])
            if data:
                used_mb = sum(float(item["value"][1]) for item in data)
                findings.append({
                    "severity": "info",
                    "metric": "offheap_memory_used",
                    "value": round(used_mb),
                    "message": f"堆外内存使用: {round(used_mb)}M"
                })

        return findings

    def _check_heap_memory(self, instance: str) -> List[Dict]:
        """检查堆内存使用率"""
        findings = []

        heap_result = self.client.query(
            f'(jvm_memory_bytes_used{{area="heap",instance="{instance}"}} / '
            f'jvm_memory_bytes_max{{area="heap",instance="{instance}"}}) * 100'
        )

        if heap_result.get("status") == "success":
            data = heap_result.get("data", {}).get("result", [])
            if data:
                usage = float(data[0]["value"][1])
                if usage > 90:
                    findings.append({
                        "severity": "critical",
                        "metric": "heap_memory_usage",
                        "value": usage,
                        "message": f"堆内存使用率 {usage:.1f}%"
                    })
                elif usage > 80:
                    findings.append({
                        "severity": "warning",
                        "metric": "heap_memory_usage",
                        "value": usage,
                        "message": f"堆内存使用率 {usage:.1f}%"
                    })

        return findings

    def _check_class_loading(self, instance: str) -> List[Dict]:
        """检查类加载情况（APP-09: 类加载数统计）

        数据来源: Prometheus jvm_classes_currently_loaded
        """
        findings = []

        # 查询当前加载的类数量
        classes_result = self.client.query(
            f'jvm_classes_currently_loaded{{instance="{instance}"}}'
        )

        if classes_result.get("status") == "success":
            data = classes_result.get("data", {}).get("result", [])
            if data:
                classes_loaded = int(data[0]["value"][1])
                findings.append({
                    "severity": "info",
                    "metric": "classes_loaded",
                    "value": classes_loaded,
                    "message": f"当前加载类数: {classes_loaded}"
                })

                # 查询总加载和卸载数（用于检测类泄漏）
                total_result = self.client.query(
                    f'jvm_classes_loaded_total{{instance="{instance}"}}'
                )
                unloaded_result = self.client.query(
                    f'jvm_classes_unloaded_total{{instance="{instance}"}}'
                )

                if (total_result.get("status") == "success" and
                    unloaded_result.get("status") == "success"):
                    total_data = total_result.get("data", {}).get("result", [])
                    unloaded_data = unloaded_result.get("data", {}).get("result", [])

                    if total_data and unloaded_data:
                        total_loaded = int(total_data[0]["value"][1])
                        total_unloaded = int(unloaded_data[0]["value"][1])
                        active_ratio = (total_loaded - total_unloaded) / total_loaded * 100 if total_loaded > 0 else 0

                        if active_ratio > 95:
                            findings.append({
                                "severity": "warning",
                                "metric": "class_leak_indicator",
                                "value": active_ratio,
                                "message": f"类泄漏指标: {active_ratio:.1f}% (加载{total_loaded}, 卸载{total_unloaded}, 当前{classes_loaded})"
                            })

        return findings

    def _check_gc(self, instance: str) -> List[Dict]:
        """检查 GC 情况"""
        findings = []

        # 检查 GC 时间占比
        gc_time_result = self.client.query(
            f'rate(jvm_gc_collection_seconds_sum{{instance="{instance}"}}[5m]) * 100'
        )

        if gc_time_result.get("status") == "success":
            data = gc_time_result.get("data", {}).get("result", [])
            if data:
                # 累计所有 GC 的时间占比
                total_time = sum(float(item["value"][1]) for item in data)
                if total_time > 10:  # GC 时间占比超过 10%
                    findings.append({
                        "severity": "critical",
                        "metric": "gc_time_percent",
                        "value": total_time,
                        "message": f"GC 时间占比 {total_time:.1f}%"
                    })
                elif total_time > 5:
                    findings.append({
                        "severity": "warning",
                        "metric": "gc_time_percent",
                        "value": total_time,
                        "message": f"GC 时间占比 {total_time:.1f}%"
                    })

        # 检查 GC 频率
        gc_count_result = self.client.query(
            f'rate(jvm_gc_collection_seconds_count{{instance="{instance}"}}[5m])'
        )

        if gc_count_result.get("status") == "success":
            data = gc_count_result.get("data", {}).get("result", [])
            if data:
                # 每秒 GC 次数
                total_count = sum(float(item["value"][1]) for item in data)
                if total_count > 10:  # 每秒超过 10 次 GC
                    findings.append({
                        "severity": "critical",
                        "metric": "gc_rate",
                        "value": total_count,
                        "message": f"GC 频率过高: {total_count:.1f} 次/秒"
                    })
                elif total_count > 5:
                    findings.append({
                        "severity": "warning",
                        "metric": "gc_rate",
                        "value": total_count,
                        "message": f"GC 频率偏高: {total_count:.1f} 次/秒"
                    })

        return findings

    def _check_threads(self, instance: str) -> List[Dict]:
        """检查线程数"""
        findings = []

        thread_result = self.client.query(
            f'jvm_threads_current{{instance="{instance}"}}'
        )

        if thread_result.get("status") == "success":
            data = thread_result.get("data", {}).get("result", [])
            if data:
                threads = int(data[0]["value"][1])
                if threads > 4500:
                    findings.append({
                        "severity": "critical",
                        "metric": "thread_count",
                        "value": threads,
                        "message": f"线程数过高: {threads}"
                    })
                elif threads > 3500:
                    findings.append({
                        "severity": "warning",
                        "metric": "thread_count",
                        "value": threads,
                        "message": f"线程数偏高: {threads}"
                    })

        # 检查死锁线程
        deadlock_result = self.client.query(
            f'jvm_threads_deadlocked{{instance="{instance}"}}'
        )

        if deadlock_result.get("status") == "success":
            data = deadlock_result.get("data", {}).get("result", [])
            if data:
                deadlocked = int(data[0]["value"][1])
                if deadlocked > 0:
                    findings.append({
                        "severity": "critical",
                        "metric": "deadlocked_threads",
                        "value": deadlocked,
                        "message": f"死锁线程: {deadlocked} 个"
                    })

        return findings

    def _check_metaspace(self, instance: str) -> List[Dict]:
        """检查 Metaspace 使用情况"""
        findings = []

        metaspace_result = self.client.query(
            f'(jvm_memory_bytes_used{{area="nonheap",id="Metaspace",instance="{instance}"}} / '
            f'jvm_memory_bytes_max{{area="nonheap",id="Metaspace",instance="{instance}"}}) * 100'
        )

        if metaspace_result.get("status") == "success":
            data = metaspace_result.get("data", {}).get("result", [])
            if data:
                usage = float(data[0]["value"][1])
                if usage > 95:
                    findings.append({
                        "severity": "critical",
                        "metric": "metaspace_usage",
                        "value": usage,
                        "message": f"Metaspace 使用率 {usage:.1f}%"
                    })
                elif usage > 90:
                    findings.append({
                        "severity": "warning",
                        "metric": "metaspace_usage",
                        "value": usage,
                        "message": f"Metaspace 使用率 {usage:.1f}%"
                    })

        return findings

    # ============ 接口错误率检查（APP-10）============

    def _check_interface_errors(self, instance: str) -> List[Dict]:
        """检查接口错误率（APP-10）

        数据来源: InfluxDB location.fault.slowinterface.list
        - 使用 code 字段（HTTP状态码）来计算错误率
        - 按 endpoint（IP地址）过滤
        """
        findings = []

        if not self.influxdb:
            return findings

        # 提取 IP 地址
        ip = instance.split(":")[0] if ":" in instance else instance

        # 查询最近1小时的4xx/5xx错误（简化查询，避免复杂JOIN）
        query = f'''
            SELECT code, uri, requestCnt
            FROM "location.fault.slowinterface.list"
            WHERE endpoint = '{ip}'
            AND time > now() - 1h
            AND (code >= '400' AND code < '600')
            ORDER BY time DESC
            LIMIT 50
        '''
        result = self.influxdb.query(query)

        if result and len(result) > 0:
            # 统计错误类型和数量
            error_stats = {}
            total_requests = 0

            for item in result:
                code = item.get('code', '')
                uri = item.get('uri', 'unknown')
                count = item.get('requestCnt', 0)
                total_requests += count

                key = f"{uri} (HTTP {code})"
                error_stats[key] = error_stats.get(key, 0) + count

            # 按错误数量排序
            sorted_errors = sorted(error_stats.items(), key=lambda x: x[1], reverse=True)

            for error_uri, error_count in sorted_errors[:5]:
                findings.append({
                    "severity": "info",
                    "metric": "interface_error_count",
                    "interface": error_uri,
                    "value": error_count,
                    "message": f"接口错误: {error_uri}, 次数: {error_count}"
                })

        return findings

    # ============ QPS 统计与趋势（APP-11/12）============

    def _check_qps_statistics(self, instance: str) -> List[Dict]:
        """检查 QPS 统计与趋势（APP-11/12）

        数据来源: InfluxDB location.fault.slowinterface.list
        - 使用 endpoint（IP地址）过滤
        - requestCnt 字段包含请求计数
        """
        findings = []

        if not self.influxdb:
            return findings

        # 提取 IP 地址
        ip = instance.split(":")[0] if ":" in instance else instance

        # APP-11: QPS 统计（当前 QPS）
        # 查询最近5分钟的接口请求量（简化查询）
        current_query = f'''
            SELECT uri, requestCnt
            FROM "location.fault.slowinterface.list"
            WHERE endpoint = '{ip}'
            AND time > now() - 5m
            ORDER BY time DESC
            LIMIT 100
        '''
        current_result = self.influxdb.query(current_query)

        if current_result:
            # 统计每个接口的请求量
            interface_stats = {}
            total_requests = 0

            for item in current_result:
                uri = item.get('uri', 'unknown')
                count = item.get('requestCnt', 0)
                interface_stats[uri] = interface_stats.get(uri, 0) + count
                total_requests += count

            # 按请求数量排序
            sorted_interfaces = sorted(interface_stats.items(), key=lambda x: x[1], reverse=True)

            if total_requests > 0:
                findings.append({
                    "severity": "info",
                    "metric": "qps_total",
                    "value": total_requests,
                    "message": f"最近5分钟总请求: {total_requests} 次"
                })

            # 添加 Top 3 接口
            for uri, count in sorted_interfaces[:3]:
                findings.append({
                    "severity": "info",
                    "metric": "qps_top_interface",
                    "interface": uri[:50],
                    "value": count,
                    "message": f"Top 接口: {uri[:50]}, 请求: {count} 次"
                })

        # APP-12: QPS 趋势（检测突增/突降）
        # 按时间聚合统计请求量
        trend_query = f'''
            SELECT requestCnt
            FROM "location.fault.slowinterface.list"
            WHERE endpoint = '{ip}'
            AND time > now() - 1h
            ORDER BY time DESC
            LIMIT 100
        '''
        trend_result = self.influxdb.query(trend_query)

        if trend_result and len(trend_result) >= 10:
            # 将数据按时间分成前后两半，比较请求量
            mid = len(trend_result) // 2
            recent_sum = sum(r.get('requestCnt', 0) for r in trend_result[:mid])
            previous_sum = sum(r.get('requestCnt', 0) for r in trend_result[mid:])

            if previous_sum > 0:
                change_rate = (recent_sum - previous_sum) / previous_sum * 100

                if change_rate > 50:
                    findings.append({
                        "severity": "warning",
                        "metric": "qps_surge",
                        "value": change_rate,
                        "message": f"QPS 突增 {change_rate:.1f}%（{previous_sum} → {recent_sum}）"
                    })
                elif change_rate < -30:
                    findings.append({
                        "severity": "warning",
                        "metric": "qps_drop",
                        "value": change_rate,
                        "message": f"QPS 突降 {abs(change_rate):.1f}%（{previous_sum} → {recent_sum}）"
                    })

        return findings

    # ============ ERROR 日志统计（APP-14）============

    def _check_error_logs(self, instance: str) -> List[Dict]:
        """检查 ERROR 日志统计（APP-14）

        表: location.fault.service.list
        """
        findings = []

        if not self.influxdb:
            return findings

        query = f'''
            SELECT service_name, log_level, count(*) AS error_count
            FROM "location.fault.service.list"
            WHERE instance = '{instance}'
            AND time > now() - 1h
            AND log_level = 'ERROR'
            GROUP BY service_name
            ORDER BY error_count DESC
            LIMIT 10
        '''
        result = self.influxdb.query(query)

        if result:
            total_errors = sum(item.get('error_count', 0) for item in result)

            if total_errors > 500:
                findings.append({
                    "severity": "critical",
                    "metric": "error_log_count",
                    "value": total_errors,
                    "message": f"最近1小时 ERROR 日志: {total_errors} 条"
                })
            elif total_errors > 100:
                findings.append({
                    "severity": "warning",
                    "metric": "error_log_count",
                    "value": total_errors,
                    "message": f"最近1小时 ERROR 日志: {total_errors} 条"
                })

            # 列出错误最多的服务
            top_errors = result[:3]
            for error in top_errors:
                findings.append({
                    "severity": "info",
                    "metric": "error_log_by_service",
                    "service": error.get('service_name', 'unknown'),
                    "value": error.get('error_count', 0),
                    "message": f"{error.get('service_name')}: {error.get('error_count')} 条 ERROR"
                })

        return findings

    @staticmethod
    def _status_sort_key(status: str) -> int:
        """状态排序键"""
        order = {"critical": 0, "offline": 1, "warning": 2, "normal": 3}
        return order.get(status, 999)


def create_microservice_scanner(prometheus_client, config=None) -> MicroServiceScanner:
    """
    创建微服务扫描器

    Args:
        prometheus_client: PrometheusClient 实例
        config: 配置字典，可选包含 influxdb 配置

    Returns:
        MicroServiceScanner 实例
    """
    return MicroServiceScanner(prometheus_client, config)
