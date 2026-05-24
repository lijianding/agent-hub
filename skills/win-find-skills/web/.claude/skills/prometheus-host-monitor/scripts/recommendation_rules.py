"""
修复建议规则定义

根据检测结果生成具体的修复建议和排查步骤
"""

# 按严重程度排序的优先级
PRIORITY_ORDER = {
    "critical": 0,
    "high": 1,
    "medium": 2,
    "low": 3
}

# 建议规则定义
RECOMMENDATION_RULES = {
    # ===== JVM 相关 =====
    "heap_memory_critical": {
        "priority": "high",
        "action": "排查堆内存溢出风险",
        "condition": {
            "category": "jvm",
            "metric": "heap_memory",
            "severity": "critical"
        },
        "steps": [
            "1. 使用 jmap -histo:live <pid> 分析堆对象分布",
            "2. 导出堆转储: jmap -dump:format=b,file=heap.hprof <pid>",
            "3. 使用 MAT/JVisualVM 分析 dump 文件",
            "4. 检查是否有缓存未清理、集合对象无限增长",
            "5. 考虑增加 -Xmx 或优化代码内存使用"
        ]
    },

    "heap_memory_warning": {
        "priority": "medium",
        "action": "堆内存使用率偏高",
        "condition": {
            "category": "jvm",
            "metric": "heap_memory",
            "severity": "warning"
        },
        "steps": [
            "1. 监控堆内存趋势，确认是否持续增长",
            "2. 检查应用缓存策略，考虑设置过期时间",
            "3. 分析是否有大对象频繁创建",
            "4. 考虑增加堆内存或优化代码"
        ]
    },

    "fgc_frequent": {
        "priority": "high",
        "action": "Full GC 频繁，可能有内存泄漏",
        "condition": {
            "category": "jvm",
            "metric": "fgc_count_30m",
            "severity": "critical"
        },
        "steps": [
            "1. 检查老年代配置是否合理 (-XX:NewRatio)",
            "2. 查看是否有大对象直接进入老年代",
            "3. 分析 GC 日志: -XX:+PrintGCDetails -XX:+PrintGCTimeStamps",
            "4. 排查是否有长期存活的静态对象",
            "5. 考虑使用 G1GC: -XX:+UseG1GC"
        ]
    },

    "ygc_duration_high": {
        "priority": "medium",
        "action": "Young GC 耗时过长",
        "condition": {
            "category": "jvm",
            "metric": "ygc_duration_p99",
            "severity": "warning"
        },
        "steps": [
            "1. 检查新生代大小是否过小 (-Xmn, -XX:NewRatio)",
            "2. 分析存活对象是否过多",
            "3. 检查是否有对象晋升年龄过低",
            "4. 考虑调整 -XX:MaxTenuringThreshold"
        ]
    },

    "thread_count_high": {
        "priority": "medium",
        "action": "线程数过高，检查线程泄漏",
        "condition": {
            "category": "jvm",
            "metric": "threads_current",
            "severity": "warning"
        },
        "steps": [
            "1. 使用 jstack <pid> > thread.dump 导出线程栈",
            "2. 分析线程状态分布 (RUNNABLE/WAITING/BLOCKED)",
            "3. 检查线程池配置是否合理",
            "4. 排查是否有线程未正确关闭 (如 ExecutorService 未 shutdown)",
            "5. 检查是否有死锁: jstack -l <pid>"
        ]
    },

    "thread_blocked": {
        "priority": "medium",
        "action": "存在阻塞线程，可能有锁竞争",
        "condition": {
            "category": "jvm",
            "metric": "threads_blocked",
            "severity": "warning"
        },
        "steps": [
            "1. 使用 jstack 分析阻塞线程堆栈",
            "2. 查找等待锁的线程和持锁线程",
            "3. 检查是否有死锁或长时间持锁",
            "4. 考虑优化锁粒度或使用读写锁"
        ]
    },

    "metaspace_warning": {
        "priority": "low",
        "action": "Metaspace 使用率偏高",
        "condition": {
            "category": "jvm",
            "metric": "metaspace_usage",
            "severity": "warning"
        },
        "steps": [
            "1. 检查是否有大量动态类生成 (如反射、JSP、框架)",
            "2. 分析是否有类加载器泄漏",
            "3. 考虑调整 -XX:MaxMetaspaceSize",
            "4. 检查是否有重复部署导致类未卸载"
        ]
    },

    # ===== 主机相关 =====
    "cpu_steal_critical": {
        "priority": "high",
        "action": "宿主机资源争用严重",
        "condition": {
            "category": "cpu",
            "metric": "cpu_steal",
            "severity": "critical"
        },
        "steps": [
            "1. 联系云厂商检查宿主机负载情况",
            "2. 查看同宿主机其他虚拟机负载",
            "3. 考虑迁移到负载较低的宿主机",
            "4. 评估是否需要升级 CPU 规格",
            "5. 检查是否有 CPU 限流 (cpu.cfs_quota_us)"
        ]
    },

    "cpu_steal_warning": {
        "priority": "medium",
        "action": "宿主机存在资源争用",
        "condition": {
            "category": "cpu",
            "metric": "cpu_steal",
            "severity": "warning"
        },
        "steps": [
            "1. 观察持续时间和频率",
            "2. 检查应用是否有突发负载导致其他 VM 受影响",
            "3. 考虑迁移到独占主机或负载较低的主机"
        ]
    },

    "system_load_high": {
        "priority": "medium",
        "action": "系统负载过高",
        "condition": {
            "category": "cpu",
            "metric": "system_load",
            "severity": "warning"
        },
        "steps": [
            "1. 使用 top 查看高 CPU 占用进程",
            "2. 检查是否有 IO 密集型进程 (iowait 高)",
            "3. 分析是否需要扩容或优化应用",
            "4. 考虑使用负载均衡分散压力"
        ]
    },

    "swap_usage_warning": {
        "priority": "medium",
        "action": "Swap 使用率高，物理内存不足",
        "condition": {
            "category": "memory",
            "metric": "swap_usage",
            "severity": "warning"
        },
        "steps": [
            "1. 使用 top/htop 查看内存占用进程: top -o %MEM",
            "2. 检查 Java 进程: ps -eo pid,vsz,rss,comm --sort=-rss",
            "3. 分析是否有内存泄漏或配置不合理",
            "4. 考虑增加物理内存或优化应用",
            "5. 调整 swappiness: sysctl vm.swappiness=10"
        ]
    },

    "swap_usage_critical": {
        "priority": "high",
        "action": "Swap 耗尽，系统可能崩溃",
        "condition": {
            "category": "memory",
            "metric": "swap_usage",
            "severity": "critical"
        },
        "steps": [
            "1. 立即释放内存: 清理缓存、重启高内存进程",
            "2. 检查是否有 OOM 进程: dmesg | grep -i 'out of memory'",
            "3. 紧急增加 Swap 空间或物理内存",
            "4. 考虑配置 OOM Killer: vm.panic_on_oom=1"
        ]
    },

    "disk_usage_warning": {
        "priority": "medium",
        "action": "磁盘空间不足",
        "condition": {
            "category": "disk",
            "metric": "disk_usage",
            "severity": "warning"
        },
        "steps": [
            "1. 查找大文件: find / -type f -size +1G -exec ls -lh {} \\; 2>/dev/null",
            "2. 清理日志: find /var/log -name '*.log' -mtime +30 -delete",
            "3. 清理临时文件: find /tmp -type f -mtime +7 -delete",
            "4. 检查是否有备份文件占用大量空间",
            "5. 考虑扩容磁盘或清理不必要数据"
        ]
    },

    "disk_io_high": {
        "priority": "medium",
        "action": "磁盘 I/O 等待过高",
        "condition": {
            "category": "disk",
            "metric": "disk_io",
            "severity": "warning"
        },
        "steps": [
            "1. 使用 iotop 查看高 IO 进程",
            "2. 检查是否有大量读写操作",
            "3. 考虑使用 SSD 替换 HDD",
            "4. 优化数据库或应用的 IO 策略"
        ]
    },

    # ===== 中间件相关 =====
    "redis_no_maxmemory": {
        "priority": "medium",
        "action": "Redis 未配置内存上限",
        "condition": {
            "category": "middleware",
            "type": "redis",
            "metric": "max_memory_not_configured"
        },
        "steps": [
            "1. 检查当前配置: redis-cli CONFIG GET maxmemory",
            "2. 设置内存上限: redis-cli CONFIG SET maxmemory 4GB",
            "3. 配置淘汰策略: CONFIG SET maxmemory-policy allkeys-lru",
            "4. 持久化配置: CONFIG SET save '900 1 300 10 60 10000'",
            "5. 写入 redis.conf 使配置永久生效"
        ]
    },

    "redis_connections_high": {
        "priority": "medium",
        "action": "Redis 连接数偏高",
        "condition": {
            "category": "middleware",
            "type": "redis",
            "metric": "connections",
            "severity": "warning"
        },
        "steps": [
            "1. 检查当前连接: redis-cli CLIENT LIST",
            "2. 查看连接来源: redis-cli CLIENT LIST | awk -F= '{print $2}'",
            "3. 检查应用连接池配置",
            "4. 调整 maxclients 配置",
            "5. 检查是否有连接泄漏"
        ]
    },

    "es_cluster_red": {
        "priority": "critical",
        "action": "Elasticsearch 集群状态 RED",
        "condition": {
            "category": "middleware",
            "type": "elasticsearch",
            "metric": "cluster_health",
            "value": "red"
        },
        "steps": [
            "1. 查看分片分配状态: GET _cat/shards?v&h=index,shard,prirep,state,node",
            "2. 查看未分配分片: GET _cluster/allocation/explain",
            "3. 检查磁盘空间: df -h (ES 要求 <85%)",
            "4. 手动分配分片: POST /_cluster/reroute?retry_failed=true",
            "5. 检查节点健康: GET _cat/nodes?v&h=name,health,disk.used_percent"
        ]
    },

    "es_cluster_yellow": {
        "priority": "medium",
        "action": "Elasticsearch 集群状态 YELLOW",
        "condition": {
            "category": "middleware",
            "type": "elasticsearch",
            "metric": "cluster_health",
            "value": "yellow"
        },
        "steps": [
            "1. 检查副本分片未分配原因",
            "2. 确认节点数量是否足够",
            "3. 检查磁盘空间是否充足",
            "4. 考虑增加副本或节点"
        ]
    },

    "es_unassigned_shards": {
        "priority": "low",
        "action": "Elasticsearch 存在未分配分片",
        "condition": {
            "category": "middleware",
            "type": "elasticsearch",
            "metric": "unassigned_shards"
        },
        "steps": [
            "1. 查看未分配分片详情: GET _cluster/allocation/explain",
            "2. 检查磁盘空间是否充足",
            "3. 检查节点健康状态",
            "4. 尝试手动分配: POST /_cluster/reroute?retry_failed=true"
        ]
    },

    "es_heap_high": {
        "priority": "medium",
        "action": "Elasticsearch JVM 堆内存使用率高",
        "condition": {
            "category": "middleware",
            "type": "elasticsearch",
            "metric": "heap_memory",
            "severity": "warning"
        },
        "steps": [
            "1. 检查堆内存配置: -Xms -Xmx (建议不超过 31GB)",
            "2. 分析是否有大量查询或索引操作",
            "3. 检查 fielddata 是否过大",
            "4. 考虑增加节点或优化查询"
        ]
    },

    "mysql_connections_high": {
        "priority": "medium",
        "action": "MySQL 连接数偏高",
        "condition": {
            "category": "middleware",
            "type": "mysql",
            "metric": "connections",
            "severity": "warning"
        },
        "steps": [
            "1. 查看当前连接: SHOW PROCESSLIST",
            "2. 查看连接来源: SELECT host, db, command, COUNT(*) FROM information_schema.processlist GROUP BY host, db",
            "3. 检查 wait/locked 状态的查询",
            "4. 优化慢查询，减少连接持有时间",
            "5. 调整 max_connections 配置"
        ]
    },

    "mysql_slow_queries": {
        "priority": "medium",
        "action": "MySQL 存在慢查询",
        "condition": {
            "category": "middleware",
            "type": "mysql",
            "metric": "slow_queries"
        },
        "steps": [
            "1. 查看慢查询日志: tail -f /var/log/mysql/slow.log",
            "2. 分析慢查询: EXPLAIN SELECT ...",
            "3. 检查是否缺少索引: SHOW INDEX FROM table",
            "4. 优化 SQL 语句或添加索引",
            "5. 调整慢查询阈值: long_query_time = 2"
        ]
    }
}
