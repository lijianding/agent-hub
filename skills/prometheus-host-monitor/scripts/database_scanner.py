"""
数据库扫描器 - 支持 Oracle、PostgreSQL、SQL Server、MySQL、DM 的深度检查

Python >= 3.9
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class DatabaseScanner:
    """数据库扫描器 - 支持 Oracle、PostgreSQL、SQL Server、MySQL、DM"""

    def __init__(self, prometheus_client, influxdb_client: Optional[Any] = None):
        """
        初始化数据库扫描器

        Args:
            prometheus_client: PrometheusClient 实例
            influxdb_client: 可选的 InfluxDBClient 实例（用于深度检查）
        """
        self.prometheus = prometheus_client
        self.influxdb = influxdb_client
        logger.info("DatabaseScanner 初始化完成")

    def scan_all(self) -> Dict[str, Any]:
        """
        扫描所有数据库实例

        Returns:
            {
                "timestamp": "...",
                "summary": {...},
                "databases": {...}  # 按数据库类型分组
            }
        """
        logger.info("开始扫描所有数据库...")

        # 按数据库类型分组扫描
        all_results = {
            "oracle": self._scan_by_type("oracle"),
            "postgresql": self._scan_by_type("postgresql"),
            "sqlserver": self._scan_by_type("sqlserver"),
            "mysql": self._scan_by_type("mysql"),
            "dm": self._scan_by_type("dm")
        }

        # 汇总统计
        summary = self._calculate_summary(all_results)

        logger.info(f"数据库扫描完成: {summary['total_instances']} 个实例")

        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "summary": summary,
            "databases": all_results
        }

    def _scan_by_type(self, db_type: str) -> Dict[str, Any]:
        """
        按数据库类型扫描

        Args:
            db_type: 数据库类型 (oracle/postgresql/sqlserver)

        Returns:
            该类型数据库的扫描结果
        """
        # 获取该类型数据库的所有实例
        instances = self._get_database_instances(db_type)

        results = []
        total = offline = critical = warning = normal = 0

        for instance in instances:
            total += 1
            findings = self.scan_database(db_type, instance)

            if not findings:
                # 无问题
                normal += 1
                results.append({
                    "instance": instance,
                    "status": "normal",
                    "db_type": db_type,
                    "findings": []
                })
            else:
                # 有问题，确定状态
                has_critical = any(f.get("severity") == "critical" for f in findings)
                has_warning = any(f.get("severity") == "warning" for f in findings)

                if has_critical:
                    critical += 1
                    status = "critical"
                elif has_warning:
                    warning += 1
                    status = "warning"
                else:
                    normal += 1
                    status = "normal"

                results.append({
                    "instance": instance,
                    "status": status,
                    "db_type": db_type,
                    "findings": findings
                })

        return {
            "db_type": db_type,
            "total": total,
            "offline": offline,
            "critical": critical,
            "warning": warning,
            "normal": normal,
            "instances": results
        }

    def _get_database_instances(self, db_type: str) -> List[str]:
        """
        获取指定类型的数据库实例列表

        Args:
            db_type: 数据库类型

        Returns:
            实例列表
        """
        # 根据数据库类型使用不同的 Prometheus 查询
        # 注意：使用与 middleware_scanner 一致的 job 名称
        queries = {
            "oracle": 'up{job="oracledb-exporter"}',
            "postgresql": 'up{job="postgres_exporter"}',
            "sqlserver": 'up{job="sqlserver_exporter"}',
            "mysql": 'up{job="mysql_exporter"}',
            "dm": 'up{job="dm_exporter"}'
        }

        promql = queries.get(db_type, "")
        if not promql:
            logger.warning(f"不支持的数据库类型: {db_type}")
            return []

        result = self.prometheus.query(promql)

        instances = []
        if result.get("status") == "success":
            for item in result.get("data", {}).get("result", []):
                instance = item["metric"].get("instance", "")
                if instance:
                    instances.append(instance)

        logger.info(f"{db_type} 发现 {len(instances)} 个实例")
        return instances

    def _calculate_summary(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """计算汇总统计"""
        summary = {
            "total_instances": 0,
            "offline": 0,
            "critical": 0,
            "warning": 0,
            "normal": 0,
            "by_type": {}
        }

        for db_type, result in all_results.items():
            summary["total_instances"] += result["total"]
            summary["offline"] += result["offline"]
            summary["critical"] += result["critical"]
            summary["warning"] += result["warning"]
            summary["normal"] += result["normal"]

            summary["by_type"][db_type] = {
                "total": result["total"],
                "critical": result["critical"],
                "warning": result["warning"],
                "normal": result["normal"]
            }

        return summary

    def scan_database(self, db_type: str, instance: str) -> List[Dict]:
        """
        扫描数据库实例

        Args:
            db_type: 数据库类型 (oracle/postgresql/sqlserver)
            instance: 实例标识

        Returns:
            检查结果列表
        """
        scanners = {
            'oracle': self._scan_oracle,
            'postgresql': self._scan_postgresql,
            'sqlserver': self._scan_sqlserver,
            'mysql': self._scan_mysql,
            'dm': self._scan_dm
        }

        scanner_func = scanners.get(db_type)
        if not scanner_func:
            logger.warning(f"不支持的数据库类型: {db_type}")
            return []

        try:
            findings = scanner_func(instance)
            logger.info(f"{db_type} 数据库 {instance} 扫描完成，发现 {len(findings)} 个问题")
            return findings
        except Exception as e:
            logger.error(f"{db_type} 数据库 {instance} 扫描失败: {e}")
            return []

    # ============ Oracle 扫描方法 ============

    def _scan_oracle(self, instance: str) -> List[Dict]:
        """扫描 Oracle 数据库（7项检查）"""
        findings = []

        # DB-01: 实例状态
        findings.extend(self._check_oracle_health(instance))

        # DB-03: 等待事件
        findings.extend(self._check_oracle_wait_events(instance))

        # DB-12: 表空间
        findings.extend(self._check_oracle_tablespace(instance))

        # DB-13: UNDO表空间
        findings.extend(self._check_oracle_undo_tablespace(instance))

        # DB-14: 归档日志
        findings.extend(self._check_oracle_archivedlog(instance))

        # DB-21: Data Guard
        findings.extend(self._check_oracle_dataguard(instance))

        # DB-22: RMAN备份
        findings.extend(self._check_oracle_rman(instance))

        return findings

    def _check_oracle_health(self, instance: str) -> List[Dict]:
        """DB-01: Oracle 实例状态检查"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.health" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            status = result[0].get('health_status')
            if status != 'healthy':
                return [{
                    "severity": "critical" if status == 'down' else "warning",
                    "metric": "oracle_health_status",
                    "value": status,
                    "message": f"Oracle 实例状态: {status}"
                }]
        return []

    def _check_oracle_wait_events(self, instance: str) -> List[Dict]:
        """DB-03: Oracle 等待事件分析"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.performance" WHERE instance = "{instance}" AND time > now() - 1h ORDER BY time DESC LIMIT 100'
        result = self.influxdb.query(query)

        findings = []
        if result:
            # 按等待时间排序后取 Top 3
            sorted_events = sorted(result, key=lambda x: x.get('wait_time', 0), reverse=True)[:3]
            for event in sorted_events:
                wait_time = event.get('wait_time', 0)
                wait_event = event.get('wait_event', 'unknown')
                if wait_time > 10:  # 阈值: 10%
                    findings.append({
                        "severity": "warning",
                        "metric": "oracle_wait_event",
                        "value": wait_time,
                        "message": f"等待事件 {wait_event}: {wait_time:.1f}%"
                    })
        return findings

    def _check_oracle_tablespace(self, instance: str) -> List[Dict]:
        """DB-12: Oracle 表空间使用率"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.tablespace.available" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for ts in result:
                usage = ts.get('usage_percent', 0)
                ts_name = ts.get('tablespace_name', 'unknown')
                if usage > 85:
                    findings.append({
                        "severity": "critical" if usage > 90 else "warning",
                        "metric": "oracle_tablespace_usage",
                        "value": usage,
                        "tablespace": ts_name,
                        "message": f"表空间 {ts_name} 使用率 {usage:.1f}%"
                    })
        return findings

    def _check_oracle_undo_tablespace(self, instance: str) -> List[Dict]:
        """DB-13: Oracle UNDO表空间使用率"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.tablespace.available" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 100'
        result = self.influxdb.query(query)

        findings = []
        if result:
            # 过滤出 UNDO 表空间
            undo_results = [ts for ts in result if 'UNDO' in ts.get('tablespace_name', '').upper()]
            if undo_results:
                # 取最新的一条
                ts = undo_results[0]
                usage = ts.get('usage_percent', 0)
                if usage > 80:
                    findings.append({
                        "severity": "critical" if usage > 90 else "warning",
                        "metric": "oracle_undo_tablespace_usage",
                        "value": usage,
                        "message": f"UNDO 表空间使用率 {usage:.1f}%"
                    })
        return findings

    def _check_oracle_archivedlog(self, instance: str) -> List[Dict]:
        """DB-14: Oracle 归档日志使用率"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.archivedlog.usage" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            usage = result[0].get('usage_percent', 0)
            rate = result[0].get('archive_rate', 0)
            if usage > 80:
                findings.append({
                    "severity": "critical" if usage > 90 else "warning",
                    "metric": "oracle_archivedlog_usage",
                    "value": usage,
                    "message": f"归档日志使用率 {usage:.1f}%（速率: {rate:.2f}/h）"
                })
        return findings

    def _check_oracle_dataguard(self, instance: str) -> List[Dict]:
        """DB-21: Oracle Data Guard 同步状态"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.dataguard.overhead" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            delay = result[0].get('apply_delay', 0)
            if delay > 5:  # 阈值: 5秒
                findings.append({
                    "severity": "warning",
                    "metric": "oracle_dataguard_delay",
                    "value": delay,
                    "message": f"Data Guard 应用延迟 {delay:.1f}秒"
                })
        return findings

    def _check_oracle_rman(self, instance: str) -> List[Dict]:
        """DB-22: Oracle RMAN 备份状态"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "oracle.alarm.rman" WHERE instance = "{instance}" AND time > now() - 24h ORDER BY time DESC'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for backup in result:
                status = backup.get('backup_status')
                duration = backup.get('backup_duration', 0)
                if status == 'failed':
                    findings.append({
                        "severity": "critical",
                        "metric": "oracle_rman_backup",
                        "value": status,
                        "message": f"RMAN 备份失败: {backup.get('backup_name', 'unknown')}"
                    })
                elif status == 'success' and duration > 3600:  # 超过1小时
                    findings.append({
                        "severity": "warning",
                        "metric": "oracle_rman_backup_duration",
                        "value": duration / 3600,
                        "message": f"RMAN 备份耗时 {duration/3600:.1f}小时"
                    })
        else:
            findings.append({
                "severity": "warning",
                "metric": "oracle_rman_backup",
                "value": "none",
                "message": "最近24小时无 RMAN 备份记录"
            })
        return findings

    # ============ PostgreSQL 扫描方法 ============

    def _scan_postgresql(self, instance: str) -> List[Dict]:
        """扫描 PostgreSQL 数据库（5项检查）"""
        findings = []

        # DB-01: 实例状态
        findings.extend(self._check_pg_health(instance))

        # DB-22: 长事务
        findings.extend(self._check_pg_long_transaction(instance))

        # DB-23: 会话数
        findings.extend(self._check_pg_session(instance))

        # DB-03: 等待事件（慢查询关联）
        findings.extend(self._check_pg_slow_query(instance))

        # DB-21: 锁阻塞（死锁率）
        findings.extend(self._check_pg_deadlock(instance))

        return findings

    def _check_pg_health(self, instance: str) -> List[Dict]:
        """DB-01: PostgreSQL 实例状态"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "pg.alarm.health" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            status = result[0].get('health_status')
            if status != 'healthy':
                return [{
                    "severity": "critical" if status == 'down' else "warning",
                    "metric": "pg_health_status",
                    "value": status,
                    "message": f"PostgreSQL 实例状态: {status}"
                }]
        return []

    def _check_pg_long_transaction(self, instance: str) -> List[Dict]:
        """DB-22: PostgreSQL 长事务"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "pg.alarm.long.transaction" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for tx in result:
                duration = tx.get('duration_minutes', 0)
                if duration > 30:  # 阈值: 30分钟
                    findings.append({
                        "severity": "warning",
                        "metric": "pg_long_transaction",
                        "value": duration,
                        "message": f"长事务运行 {duration:.1f}分钟"
                    })
        return findings

    def _check_pg_session(self, instance: str) -> List[Dict]:
        """DB-23: PostgreSQL 会话数"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "pg.alarm.session" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            current = result[0].get('session_count', 0)
            max_conn = result[0].get('max_connections', 100)
            usage = (current / max_conn) * 100 if max_conn > 0 else 0

            if usage > 80:
                return [{
                    "severity": "warning",
                    "metric": "pg_session_usage",
                    "value": usage,
                    "message": f"会话数 {current}/{max_conn}（{usage:.1f}%）"
                }]
        return []

    def _check_pg_slow_query(self, instance: str) -> List[Dict]:
        """DB-03: PostgreSQL 慢查询（等待事件）"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "pg.alarm.slow.sql" WHERE instance = "{instance}" AND time > now() - 1h ORDER BY time DESC LIMIT 100'
        result = self.influxdb.query(query)

        findings = []
        if result:
            # 按持续时间排序后取 Top 3
            sorted_queries = sorted(result, key=lambda x: x.get('duration', 0), reverse=True)[:3]
            for sq in sorted_queries:
                duration = sq.get('duration', 0)
                query_sql = sq.get('query', 'unknown')[:50]
                if duration > 5000:  # 阈值: 5秒
                    findings.append({
                        "severity": "warning",
                        "metric": "pg_slow_query",
                        "value": duration,
                        "message": f"慢查询: {query_sql}... ({duration/1000:.1f}秒)"
                    })
        return findings

    def _check_pg_deadlock(self, instance: str) -> List[Dict]:
        """DB-21: PostgreSQL 死锁率"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "pg.alarm.table.deadup.ratio" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            ratio = result[0].get('deadlock_ratio', 0)
            if ratio > 0:
                return [{
                    "severity": "warning",
                    "metric": "pg_deadlock_ratio",
                    "value": ratio,
                    "message": f"表死锁率: {ratio:.2%}"
                }]
        return []

    # ============ SQL Server 扫描方法 ============

    def _scan_sqlserver(self, instance: str) -> List[Dict]:
        """扫描 SQL Server 数据库（6项检查）"""
        findings = []

        # DB-01: 实例状态
        findings.extend(self._check_sqlserver_health(instance))

        # DB-22: 长事务
        findings.extend(self._check_sqlserver_long_transaction(instance))

        # DB-23: 会话数
        findings.extend(self._check_sqlserver_session(instance))

        # DB-03: 等待事件
        findings.extend(self._check_sqlserver_wait_events(instance))

        # DB-08: 吞吐量（磁盘IO）
        findings.extend(self._check_sqlserver_throughput(instance))

        # DB-22: 备份状态（作业失败）
        findings.extend(self._check_sqlserver_backup(instance))

        return findings

    def _check_sqlserver_health(self, instance: str) -> List[Dict]:
        """DB-01: SQL Server 实例状态"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "sqlserver.alarm.health" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            status = result[0].get('health_status')
            if status != 'healthy':
                return [{
                    "severity": "critical" if status == 'down' else "warning",
                    "metric": "sqlserver_health_status",
                    "value": status,
                    "message": f"SQL Server 实例状态: {status}"
                }]
        return []

    def _check_sqlserver_long_transaction(self, instance: str) -> List[Dict]:
        """DB-22: SQL Server 长事务"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "sqlserver.alarm.long.trans" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for tx in result:
                duration = tx.get('duration_minutes', 0)
                if duration > 30:
                    findings.append({
                        "severity": "warning",
                        "metric": "sqlserver_long_transaction",
                        "value": duration,
                        "message": f"长事务运行 {duration:.1f}分钟"
                    })
        return findings

    def _check_sqlserver_session(self, instance: str) -> List[Dict]:
        """DB-23: SQL Server 会话数"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "sqlserver.alarm.session" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            current = result[0].get('session_count', 0)
            max_conn = result[0].get('max_connections', 100)
            usage = (current / max_conn) * 100 if max_conn > 0 else 0

            if usage > 80:
                return [{
                    "severity": "warning",
                    "metric": "sqlserver_session_usage",
                    "value": usage,
                    "message": f"会话数 {current}/{max_conn}（{usage:.1f}%）"
                }]
        return []

    def _check_sqlserver_wait_events(self, instance: str) -> List[Dict]:
        """DB-03: SQL Server 等待事件"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "sqlserver.monitor.wait_event_data" WHERE instance = "{instance}" AND time > now() - 1h ORDER BY time DESC LIMIT 100'
        result = self.influxdb.query(query)

        findings = []
        if result:
            # 按等待时间排序后取 Top 3
            sorted_events = sorted(result, key=lambda x: x.get('wait_time_ms', 0), reverse=True)[:3]
            for event in sorted_events:
                wait_time = event.get('wait_time_ms', 0)
                wait_type = event.get('wait_type', 'unknown')
                if wait_time > 10000:  # 阈值: 10秒
                    findings.append({
                        "severity": "warning",
                        "metric": "sqlserver_wait_event",
                        "value": wait_time,
                        "message": f"等待 {wait_type}: {wait_time/1000:.1f}秒"
                    })
        return findings

    def _check_sqlserver_throughput(self, instance: str) -> List[Dict]:
        """DB-08: SQL Server 吞吐量（磁盘IO）"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "sqlserver.monitor.disk.io" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            io_mb = result[0].get('io_mb_per_sec', 0)
            if io_mb < 1:  # 吞吐量异常低
                findings.append({
                    "severity": "warning",
                    "metric": "sqlserver_disk_throughput",
                    "value": io_mb,
                    "message": f"磁盘 IO 吞吐量: {io_mb:.2f} MB/s（偏低）"
                })
        return findings

    def _check_sqlserver_backup(self, instance: str) -> List[Dict]:
        """DB-22: SQL Server 备份状态（作业失败）"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "sqlserver.alarm.job.failure" WHERE instance = "{instance}" AND time > now() - 24h ORDER BY time DESC'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for job in result:
                job_name = job.get('job_name', 'unknown')
                findings.append({
                    "severity": "warning",
                    "metric": "sqlserver_job_failure",
                    "value": job_name,
                    "message": f"作业失败: {job_name}"
                })
        return findings

    # ============ MySQL 扫描方法 ============

    def _scan_mysql(self, instance: str) -> List[Dict]:
        """扫描 MySQL 数据库（5项检查）"""
        findings = []

        # DB-01: 实例状态
        findings.extend(self._check_mysql_health(instance))

        # DB-22: 长事务
        findings.extend(self._check_mysql_long_transaction(instance))

        # DB-23: 会话数
        findings.extend(self._check_mysql_session(instance))

        # DB-03: 慢查询
        findings.extend(self._check_mysql_slow_query(instance))

        # DB-12: 主从延迟
        findings.extend(self._check_mysql_replication(instance))

        return findings

    def _check_mysql_health(self, instance: str) -> List[Dict]:
        """DB-01: MySQL 实例状态"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "mysql.alarm.health" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            status = result[0].get('health_status')
            if status != 'healthy':
                return [{
                    "severity": "critical" if status == 'down' else "warning",
                    "metric": "mysql_health_status",
                    "value": status,
                    "message": f"MySQL 实例状态: {status}"
                }]
        return []

    def _check_mysql_long_transaction(self, instance: str) -> List[Dict]:
        """DB-22: MySQL 长事务"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "mysql.alarm.long.trans" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for tx in result:
                duration = tx.get('duration_minutes', 0)
                if duration > 30:
                    findings.append({
                        "severity": "warning",
                        "metric": "mysql_long_transaction",
                        "value": duration,
                        "message": f"长事务运行 {duration:.1f}分钟"
                    })
        return findings

    def _check_mysql_session(self, instance: str) -> List[Dict]:
        """DB-23: MySQL 会话数"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "mysql.alarm.session" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            current = result[0].get('session_count', 0)
            max_conn = result[0].get('max_connections', 151)
            usage = (current / max_conn) * 100 if max_conn > 0 else 0

            if usage > 80:
                return [{
                    "severity": "warning",
                    "metric": "mysql_session_usage",
                    "value": usage,
                    "message": f"会话数 {current}/{max_conn}（{usage:.1f}%）"
                }]
        return []

    def _check_mysql_slow_query(self, instance: str) -> List[Dict]:
        """DB-03: MySQL 慢查询"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "mysql.monitor.slow.sql" WHERE instance = "{instance}" AND time > now() - 1h ORDER BY time DESC LIMIT 100'
        result = self.influxdb.query(query)

        findings = []
        if result:
            sorted_queries = sorted(result, key=lambda x: x.get('query_time', 0), reverse=True)[:3]
            for sq in sorted_queries:
                query_time = sq.get('query_time', 0)
                sql = sq.get('sql_statement', 'unknown')[:50]
                if query_time > 5:  # 阈值: 5秒
                    findings.append({
                        "severity": "warning",
                        "metric": "mysql_slow_query",
                        "value": query_time,
                        "message": f"慢查询: {sql}... ({query_time:.1f}秒)"
                    })
        return findings

    def _check_mysql_replication(self, instance: str) -> List[Dict]:
        """DB-12: MySQL 主从延迟"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "mysql.alarm.replication" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            delay = result[0].get('seconds_behind_master', 0)
            if delay > 10:  # 阈值: 10秒
                return [{
                    "severity": "warning",
                    "metric": "mysql_replication_delay",
                    "value": delay,
                    "message": f"主从延迟 {delay:.1f}秒"
                }]
        return []

    # ============ DM (达梦) 扫描方法 ============

    def _scan_dm(self, instance: str) -> List[Dict]:
        """扫描 DM 数据库（4项检查）"""
        findings = []

        # DB-01: 实例状态
        findings.extend(self._check_dm_health(instance))

        # DB-22: 长事务
        findings.extend(self._check_dm_long_transaction(instance))

        # DB-12: 表空间
        findings.extend(self._check_dm_tablespace(instance))

        # DB-23: 会话数
        findings.extend(self._check_dm_session(instance))

        return findings

    def _check_dm_health(self, instance: str) -> List[Dict]:
        """DB-01: DM 实例状态"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "dm.alarm.health" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            status = result[0].get('health_status')
            if status != 'healthy':
                return [{
                    "severity": "critical" if status == 'down' else "warning",
                    "metric": "dm_health_status",
                    "value": status,
                    "message": f"DM 实例状态: {status}"
                }]
        return []

    def _check_dm_long_transaction(self, instance: str) -> List[Dict]:
        """DB-22: DM 长事务"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "dm.alarm.longtrans" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for tx in result:
                duration = tx.get('duration_minutes', 0)
                if duration > 30:
                    findings.append({
                        "severity": "warning",
                        "metric": "dm_long_transaction",
                        "value": duration,
                        "message": f"长事务运行 {duration:.1f}分钟"
                    })
        return findings

    def _check_dm_tablespace(self, instance: str) -> List[Dict]:
        """DB-12: DM 表空间使用率"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "dm.alarm.tablespace.usage" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        findings = []
        if result:
            for ts in result:
                usage = ts.get('usage_percent', 0)
                ts_name = ts.get('tablespace_name', 'unknown')
                if usage > 85:
                    findings.append({
                        "severity": "critical" if usage > 90 else "warning",
                        "metric": "dm_tablespace_usage",
                        "value": usage,
                        "tablespace": ts_name,
                        "message": f"表空间 {ts_name} 使用率 {usage:.1f}%"
                    })
        return findings

    def _check_dm_session(self, instance: str) -> List[Dict]:
        """DB-23: DM 会话数"""
        if not self.influxdb:
            return []

        query = f'SELECT * FROM "dm.alarm.session" WHERE instance = "{instance}" ORDER BY time DESC LIMIT 1'
        result = self.influxdb.query(query)

        if result:
            current = result[0].get('session_count', 0)
            max_conn = result[0].get('max_sessions', 100)
            usage = (current / max_conn) * 100 if max_conn > 0 else 0

            if usage > 80:
                return [{
                    "severity": "warning",
                    "metric": "dm_session_usage",
                    "value": usage,
                    "message": f"会话数 {current}/{max_conn}（{usage:.1f}%）"
                }]
        return []


def create_database_scanner(prometheus_client, influxdb_client: Optional[Any] = None) -> DatabaseScanner:
    """
    创建数据库扫描器

    Args:
        prometheus_client: PrometheusClient 实例
        influxdb_client: 可选的 InfluxDBClient 实例

    Returns:
        DatabaseScanner 实例
    """
    return DatabaseScanner(prometheus_client, influxdb_client)
