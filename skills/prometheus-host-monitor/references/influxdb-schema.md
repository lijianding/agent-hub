# InfluxDB 表结构文档

**生成时间**: 2026-02-03 17:20:21
**版本**: InfluxDB 1.x
**地址**: 172.16.7.77:8086
**数据库**: monitor
**表总数**: 162

---

## DM（达梦）数据库监控

| 表名 | 作用 |
|------|------|
| `dm.alarm.block.session` | 阻塞会话告警 |
| `dm.alarm.cache.hit` | 缓存命中率 |
| `dm.alarm.checkpoint.status` | 检查点状态 |
| `dm.alarm.health` | 数据库健康状态 |
| `dm.alarm.longtrans` | 长事务告警 |
| `dm.alarm.response.time` | 响应时间告警 |
| `dm.alarm.tablespace.usage` | 表空间使用率 |
| `dm.alarm.time.diff` | 时间差异常告警 |

## Elasticsearch 监控

| 表名 | 作用 |
|------|------|
| `es.cluster.state` | 集群状态 |
| `es.info` | ES 信息 |
| `es.used.cpu` | CPU 使用率 |
| `es.used.disk` | 磁盘使用率 |
| `es.used.memory` | 内存使用率 |

## Kubernetes 监控

| 表名 | 作用 |
|------|------|
| `k8s.deployment.info` | Deployment 信息 |
| `k8s.node.metric` | Node 指标 |
| `k8s.pod.metric` | Pod 指标 |

## Linux 主机监控

| 表名 | 作用 |
|------|------|
| `linux.alarm.health` | 主机健康状态 |
| `linux.alarm.load.15min.percent` | 15分钟负载占cpu核数百分比告警 |
| `linux.alarm.load.1min.percent` | 1分钟负载占cpu核数百分比告警 |
| `linux.alarm.load.5min.percent` | 5分钟负载占cpu核数百分比告警 |
| `linux.cpu.core` | CPU 核心数 |
| `load.15min` | 15分钟平均负载 |
| `load.1min` | 1分钟平均负载 |
| `load.5min` | 5分钟平均负载 |

## MySQL 数据库监控

| 表名 | 作用 |
|------|------|
| `mysql.alarm.block.duration` | 阻塞时长告警 |
| `mysql.alarm.health` | 数据库健康状态 |
| `mysql.alarm.long.trans` | 长事务告警 |
| `mysql.alarm.response.time` | 响应时间告警 |
| `mysql.alarm.summary` | 告警汇总指标信息 |
| `mysql.alarm.time.diff` | 时间差异常告警 |
| `mysql.monitor.slow.sql` | 慢查询监控 |

## Nginx 中间件监控

| 表名 | 作用 |
|------|------|
| `nginx.access.log` | 访问日志 |
| `nginx.active.connection` | 活跃连接数 |
| `nginx.flow` | 流量统计 |
| `nginx.max.connection` | 最大连接数 |
| `nginx.request.client` | 客户端请求 |

## Oracle 数据库监控

| 表名 | 作用 |
|------|------|
| `oracle.alarm.archivedlog.usage` | 归档日志使用率 |
| `oracle.alarm.connect` | 连接告警 |
| `oracle.alarm.dataguard.overhead` | Data Guard 开销 |
| `oracle.alarm.disk.io.delay` | 磁盘 IO 延迟 |
| `oracle.alarm.health` | 数据库健康状态 |
| `oracle.alarm.memory.thrashing` | 内存抖动告警 |
| `oracle.alarm.performance` | 性能告警 |
| `oracle.alarm.resource.limit.usage` | 资源限制使用率 |
| `oracle.alarm.response.time` | 响应时间告警 |
| `oracle.alarm.rman` | RMAN 备份告警 |
| `oracle.alarm.tablespace.available` | 表空间可用性 |
| `oracle.alarm.time.diff` | 时间差异常告警 |

## PostgreSQL 数据库监控

| 表名 | 作用 |
|------|------|
| `pg.alarm.health` | 数据库健康状态 |
| `pg.alarm.long.transaction` | 长事务告警 |
| `pg.alarm.qps` | QPS 监控 |
| `pg.alarm.response.time` | 响应时间告警 |
| `pg.alarm.session` | 会话告警 |
| `pg.alarm.slow.sql` | 慢查询告警 |
| `pg.alarm.summary` | 告警汇总 |
| `pg.alarm.table.deadup.ratio` | 表死锁率 |
| `pg.alarm.time.diff` | 时间差异常告警 |

## Redis 中间件监控

| 表名 | 作用 |
|------|------|
| `redis.cluster.state` | 集群状态 |
| `redis.info` | Redis 信息 |
| `redis.slow.log.time` | 慢查询耗时 |
| `redis.used.client.percent` | 客户端连接使用率 |

## SQL Server 数据库监控

| 表名 | 作用 |
|------|------|
| `sqlserver.alarm.abnormal.session` | 异常会话告警 |
| `sqlserver.alarm.cpu.core.percent` | CPU 核心使用率 |
| `sqlserver.alarm.cpu.usage` | CPU 使用率 |
| `sqlserver.alarm.db.performance` | 数据库性能 |
| `sqlserver.alarm.disk.usage` | 磁盘使用率 |
| `sqlserver.alarm.health` | 数据库健康状态 |
| `sqlserver.alarm.job.failure` | 作业失败告警 |
| `sqlserver.alarm.long.trans` | 长事务告警 |
| `sqlserver.alarm.memory` | 内存告警 |
| `sqlserver.alarm.session` | 会话告警 |
| `sqlserver.alarm.slow.sql` | 慢查询告警 |
| `sqlserver.alarm.tempdb` | tempdb 告警 |
| `sqlserver.alarm.time.diff` | 时间差异常告警 |
| `sqlserver.alarm.version` | 版本信息 |
| `sqlserver.monitor.db.storage` | 数据库存储监控 |
| `sqlserver.monitor.dbauth.trace` | 数据库认证追踪 |
| `sqlserver.monitor.dbfile.trace` | 数据库文件追踪 |
| `sqlserver.monitor.dbobj.trace` | 数据库对象追踪 |
| `sqlserver.monitor.disk.io` | 磁盘 IO 监控 |
| `sqlserver.monitor.request` | 请求监控 |
| `sqlserver.monitor.wait_event_data` | 等待事件数据 |

## TDSQL 数据库监控

| 表名 | 作用 |
|------|------|
| `tdsql.lock.num` | 锁数量 |
| `tdsql.longtrans.num` | 长事务数量 |
| `tdsql.performance` | 性能指标 |
| `tdsql.session` | 会话信息 |
| `tdsql.tablespace` | 表空间 |
| `tdsql.waitevent` | 等待事件 |
| `tdsql.wal.num` | WAL 数量 |

## Windows 主机/应用监控

| 表名 | 作用 |
|------|------|
| `win.alarm.health` | Windows 主机健康状态 |
| `winapp.check.health` | Windows 应用健康检查 |
| `winapp.risk.operate` | 风险操作监控 |

## 中间件状态监控

| 表名 | 作用 |
|------|------|
| `middleware.consul` | Consul 状态 |
| `middleware.elasticsearch` | Elasticsearch 状态 |
| `middleware.mariadb` | MariaDB 状态 |
| `middleware.minio` | MinIO 状态 |
| `middleware.nacos` | Nacos 状态 |
| `middleware.neo4j` | Neo4j 状态 |
| `middleware.nginx` | Nginx 状态 |
| `middleware.rabbit` | RabbitMQ 状态 |
| `middleware.redis` | Redis 状态 |
| `middleware.rocketmq` | RocketMQ 状态 |
| `middleware.xxljob` | XXL-Job 状态 |

## 其他监控

| 表名 | 作用 |
|------|------|
| `agent.alive` | Agent 存活状态 |
| `ai.assist.train.data` | AI 辅助训练数据 |
| `consul.cluster.state` | Consul 集群状态 |
| `consul.register.critical` | Consul 关键服务注册 |
| `consul.register.critical.env` | Consul 关键服务环境 |
| `ecc.check.charge.log` | ECC 充值检查日志 |
| `env.enable.log` | 环境启用日志 |
| `his.biz.statistic` | 历史业务统计 |
| `host.port.alive` | 主机端口存活状态 |
| `mob.errorLogs` | 移动端错误日志 |
| `mob.status` | 移动端状态 |
| `monitor_datas` | 监控数据 |
| `mq.stackedmessages` | 消息队列堆积消息 |
| `net.port.listen` | 网络端口监听状态 |
| `resource.status.update.log` | 资源状态更新日志 |
| `xxljob.fail.task` | XXL-Job 失败任务 |

## 微服务 JVM 监控

| 表名 | 作用 |
|------|------|
| `gc.count` | GC 次数统计 |
| `gc.detail` | GC 详细信息 |
| `gc.throughput` | GC 吞吐量 |
| `jvm.fgc.count` | Full GC 次数统计 |
| `jvm.fgc.time` | Full GC 耗时统计 |
| `jvm.heap.usage` | 堆内存使用率 |
| `jvm.metaspace.usage` | 元空间使用率 |
| `jvm.thread.block.num` | 阻塞线程数量 |
| `jvm.thread.cpu.usage` | 线程 CPU 使用率 |
| `jvm.thread.deadlock.num` | 死锁线程数量 |
| `jvm.thread.new.num` | 新建线程数量 |
| `jvm.thread.running.num` | 运行中线程数量 |
| `jvm.thread.total.num` | 线程总数 |
| `jvm.thread.waiting.num` | 等待线程数量 |
| `jvm.ygc.count` | Young GC 次数统计 |
| `jvm.ygc.time` | Young GC 耗时统计 |

## 微服务监控

| 表名 | 作用 |
|------|------|
| `microservice.jvm.usage` | 微服务 JVM 使用率 |
| `microservice.memory` | 微服务内存使用 |

## 故障定位相关

| 表名 | 作用 |
|------|------|
| `location.fault.database` | 数据库故障定位 |
| `location.fault.database.list` | 数据库故障列表 |
| `location.fault.gc.log` | GC 日志故障定位 |
| `location.fault.host` | 主机故障定位 |
| `location.fault.host.cpuload` | 主机 CPU 负载故障 |
| `location.fault.host.cpuusage` | 主机 CPU 使用率故障 |
| `location.fault.host.diskusage` | 主机磁盘使用率故障 |
| `location.fault.host.freemem` | 主机内存故障 |
| `location.fault.host.iotime` | 主机 IO 时间故障 |
| `location.fault.host.list` | 主机故障列表 |
| `location.fault.host.memusage` | 主机内存使用率故障 |
| `location.fault.host.receivebytes` | 主机接收字节故障 |
| `location.fault.host.receivenum` | 主机接收包数故障 |
| `location.fault.host.receiverrenum` | 主机接收错误包数故障 |
| `location.fault.host.sendbytes` | 主机发送字节故障 |
| `location.fault.host.senderrnum` | 主机发送错误包数故障 |
| `location.fault.host.sendnum` | 主机发送包数故障 |
| `location.fault.middleware` | 中间件故障定位 |
| `location.fault.middleware.list` | 中间件故障列表 |
| `location.fault.network` | 网络故障定位 |
| `location.fault.network.list` | 网络故障列表 |
| `location.fault.service` | 服务故障定位 |
| `location.fault.service.list` | 服务故障列表 |
| `location.fault.slowinterface` | 慢接口故障定位 |
| `location.fault.slowinterface.list` | 慢接口故障列表 |
