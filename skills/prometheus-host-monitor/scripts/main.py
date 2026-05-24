#!/usr/bin/env python3
"""
Prometheus 主机监控技能 - 主入口

Python >= 3.9

使用方式:
    python main.py --scan-all --prometheus http://prometheus:9090
    python main.py --scan-hosts --prometheus http://prometheus:9090
    python main.py --scan-services --prometheus http://prometheus:9090
    python main.py --scan-middleware --prometheus http://prometheus:9090
    python main.py --host 10.8.16.24:9100 --prometheus http://prometheus:9090
"""

import argparse
import json
import logging
import sys
import warnings
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

# 抑制第三方库警告
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*urllib3 v2 only supports OpenSSL.*")

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from prometheus_client import create_client
from influxdb_client import create_influxdb_client
from host_diagnostics import create_diagnostics, load_thresholds, create_scanner
from microservice_scanner import create_microservice_scanner
from middleware_scanner import create_middleware_scanner
from database_scanner import create_database_scanner
from healthcare_scanner import create_healthcare_scanner
from report_generator import create_report_generator
from merged_report_generator import create_merged_report_generator
from config_loader_new import create_config_loader
from exceptions import PrometheusHostMonitorError, ConfigLoadError
from tunnel_manager import TunnelManager, TunnelError
from prometheus_scanner import PrometheusScanner
from influxdb_scanner import InfluxDBScanner
from report_assembler import ReportAssembler
from config import get_reports_dir, get_data_dir

# 配置日志 - 输出到文件，避免混入报告
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

# 同时配置控制台和文件日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler(sys.stderr)  # 日志输出到 stderr，报告输出到 stdout
    ]
)
logger = logging.getLogger(__name__)


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='Prometheus 主机监控技能',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 扫描全部资源（主机+微服务+中间件）
  python main.py --scan-all --prometheus http://prometheus:9090

  # 扫描所有主机
  python main.py --scan-hosts --prometheus http://prometheus:9090

  # 扫描所有微服务
  python main.py --scan-services --prometheus http://prometheus:9090

  # 扫描所有中间件
  python main.py --scan-middleware --prometheus http://prometheus:9090

  # 诊断单台主机
  python main.py --host 10.8.16.24:9100 --prometheus http://prometheus:9090

  # 从运维平台获取配置并诊断
  python main.py --hospital-id hospital-001 --ops-api http://ops-api/internal

  # 使用代理
  python main.py --scan-all --prometheus http://prometheus:9090 --proxy http://wxp-client:8080

  # 指定输出文件
  python main.py --scan-all --prometheus http://prometheus:9090 -o /path/to/report.md
        '''
    )

    # 扫描模式参数
    scan_group = parser.add_mutually_exclusive_group(required=False)
    scan_group.add_argument('--host', help='单台主机地址 (如: 10.8.16.24:9100)')
    scan_group.add_argument('--hosts', help='多台主机地址，逗号分隔 (如: 10.8.16.24:9100,10.8.16.25:9100)')
    scan_group.add_argument('--scan-all', action='store_true', help='扫描全部资源（主机+微服务+中间件+数据库），生成综合报告')
    scan_group.add_argument('--scan-hosts', action='store_true', help='扫描所有主机 (Linux + Windows)，生成体检报告')
    scan_group.add_argument('--use-new-architecture', action='store_true', help='使用新架构扫描（数据源无关，支持 Prometheus/InfluxDB）')
    scan_group.add_argument('--scan-services', action='store_true', help='扫描所有微服务，生成体检报告')
    scan_group.add_argument('--scan-middleware', action='store_true', help='扫描所有中间件，生成体检报告')
    scan_group.add_argument('--scan-databases', action='store_true', help='扫描所有数据库，生成体检报告')
    scan_group.add_argument('--scan-faults', action='store_true', help='扫描所有故障定位（主机/服务/中间件），生成故障报告')
    scan_group.add_argument('--scan-merged', action='store_true', help='生成融合综合报告（整合 Prometheus + InfluxDB 数据，数据完全融合）')
    scan_group.add_argument('--scan-healthcare', action='store_true', help='扫描医疗业务服务，生成体检报告')
    scan_group.add_argument('--analyze-trends', action='store_true', help='分析趋势和容量预测（需要 InfluxDB）')

    # 配置参数
    parser.add_argument('--tenant-code', help='租户代码（用于 wxp-tunnel 建立隧道）')
    parser.add_argument('--hospital-id', help='医院 ID (从运维平台 API 获取配置)')
    parser.add_argument('--config', help='本地配置文件路径 (JSON 或 YAML)')
    parser.add_argument('--ops-api', help='运维平台 API 地址')
    parser.add_argument('--api-key', help='运维平台 API 密钥')

    # InfluxDB 参数
    parser.add_argument('--influxdb', help='InfluxDB 地址（用于数据库深度检查）')
    parser.add_argument('--influxdb-database', default='monitor', help='InfluxDB 数据库名称')
    parser.add_argument('--influxdb-username', help='InfluxDB 用户名')
    parser.add_argument('--influxdb-password', help='InfluxDB 密码')

    # Prometheus 参数
    parser.add_argument('--prometheus', help='Prometheus 地址')
    parser.add_argument('--proxy', help='代理地址')

    # 输出参数
    parser.add_argument('--format', choices=['json', 'markdown'], default='markdown',
                        help='输出格式 (默认: markdown)')
    parser.add_argument('--output', '-o', help='输出文件路径 (默认: ./reports/目录下自动生成文件名)')
    parser.add_argument('--output-dir', default='./reports', help='报告输出目录 (默认: ./reports)')
    parser.add_argument('--thresholds', help='阈值配置文件路径')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')

    return parser.parse_args()


def get_output_path(args, scan_type: str = "host") -> Optional[str]:
    """
    生成报告输出路径

    Args:
        args: 命令行参数
        scan_type: 扫描类型 (host/services/middleware/everything)

    Returns:
        输出文件路径，如果不需要输出到文件则返回 None
    """
    if args.output:
        # 用户指定了输出路径
        return args.output

    # 使用统一配置的报告目录: .claude/reports/prometheus-host-monitor/
    output_dir = get_reports_dir()

    # 生成文件名：扫描类型_时间戳.md
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    ext = 'md' if args.format == 'markdown' else 'json'

    if scan_type == "host":
        filename = f"host_report_{timestamp}.{ext}"
    elif scan_type == "services":
        filename = f"services_report_{timestamp}.{ext}"
    elif scan_type == "middleware":
        filename = f"middleware_report_{timestamp}.{ext}"
    elif scan_type == "databases":
        filename = f"database_report_{timestamp}.{ext}"
    elif scan_type == "faults":
        filename = f"fault_report_{timestamp}.{ext}"
    elif scan_type == "everything":
        filename = f"comprehensive_report_{timestamp}.{ext}"
    elif scan_type == "merged":
        filename = f"merged_report_{timestamp}.{ext}"
    elif scan_type == "healthcare":
        filename = f"healthcare_report_{timestamp}.{ext}"
    elif scan_type == "trends":
        filename = f"trend_report_{timestamp}.{ext}"
    else:
        filename = f"report_{timestamp}.{ext}"

    return str(output_dir / filename)


def load_prometheus_config(args):
    """加载 Prometheus 配置"""
    config_loader = create_config_loader(args.ops_api, args.api_key)

    if args.hospital_id:
        # 从运维平台加载
        prometheus_config = config_loader.load_prometheus_config(hospital_id=args.hospital_id)
    elif args.config:
        # 从本地文件加载
        prometheus_config = config_loader.load_prometheus_config(config_path=args.config)
    elif args.prometheus:
        # 使用命令行参数
        prometheus_config = {
            "url": args.prometheus,
            "proxy_url": args.proxy
        }
        # 尝试从默认配置文件读取认证信息
        default_config_path = Path(__file__).parent.parent / "config" / "config.ini"
        if default_config_path.exists():
            try:
                default_config = config_loader.load_prometheus_config(config_path=str(default_config_path))
                # 添加认证信息
                if default_config.get("username"):
                    prometheus_config["username"] = default_config["username"]
                if default_config.get("password"):
                    prometheus_config["password"] = default_config["password"]
                if default_config.get("path_prefix"):
                    prometheus_config["path_prefix"] = default_config["path_prefix"]
            except Exception:
                pass  # 忽略加载失败，使用无认证模式
    else:
        raise ConfigLoadError("必须指定 --hospital-id、--config 或 --prometheus")

    return prometheus_config


def load_influxdb_config(args, prometheus_config: Optional[Dict] = None) -> Optional[Dict]:
    """加载 InfluxDB 配置"""
    # 优先从配置文件直接加载
    if hasattr(args, 'config') and args.config:
        from config_loader_new import ConfigLoader
        loader = ConfigLoader()
        full_config = loader.load_from_file(args.config)

        # 检查是否有 influxdb.default section
        if 'influxdb.default' in full_config:
            influxdb_section = full_config.get('influxdb.default', {})
            data_sources = influxdb_section.get('data_sources', {})
            influxdb_ds = data_sources.get('influxdb', {})

            config = {
                'host': influxdb_ds.get('host', '172.16.9.87'),
                'port': int(influxdb_ds.get('port', '8086')),
                'database': influxdb_ds.get('database', 'monitor'),
                'username': influxdb_section.get('username', 'admin'),
                'password': influxdb_section.get('password', 'admin'),
                'timeout': int(influxdb_ds.get('timeout', '10'))
            }
            logger.info(f"从配置文件加载 InfluxDB: {config['host']}:{config['port']}/{config['database']}")
            return config

    # 如果有命令行参数，解析 InfluxDB URL
    if args.influxdb:
        from urllib.parse import urlparse
        parsed = urlparse(args.influxdb)

        config = {
            "host": parsed.hostname or "localhost",
            "port": parsed.port or 8086,
            "database": args.influxdb_database,
            "username": args.influxdb_username,
            "password": args.influxdb_password,
            "timeout": 30
        }

        # 尝试从默认配置文件读取认证信息（如果没有提供）
        # 优先检查是否有租户特定配置
        if not config["username"] or not config["password"]:
            default_config_path = Path(__file__).parent.parent / "config" / "config.ini"
            if default_config_path.exists():
                try:
                    from config_loader_new import ConfigLoader
                    loader = ConfigLoader()
                    full_config = loader.load_from_file(str(default_config_path))

                    # 优先使用租户特定配置（如果有租户代码）
                    tenant_config_key = None
                    if hasattr(args, 'tenant_code') and args.tenant_code:
                        tenant_config_key = f'influxdb.{args.tenant_code}'

                    # 检查租户配置
                    if tenant_config_key and tenant_config_key in full_config:
                        influxdb_section = full_config.get(tenant_config_key, {})
                        if not config["username"]:
                            config["username"] = influxdb_section.get('username', 'admin')
                        if not config["password"]:
                            config["password"] = influxdb_section.get('password', 'admin')
                    # 回退到默认配置
                    elif 'influxdb.default' in full_config:
                        influxdb_section = full_config.get('influxdb.default', {})
                        if not config["username"]:
                            config["username"] = influxdb_section.get('username', 'admin')
                        if not config["password"]:
                            config["password"] = influxdb_section.get('password', 'admin')
                except Exception:
                    pass  # 忽略加载失败

        return config

    return None


def establish_tunnel_if_needed(args) -> Optional[Dict[str, str]]:
    """
    如果提供了租户代码，建立监控服务隧道

    Args:
        args: 命令行参数

    Returns:
        包含 prometheus, influxdb, ops 地址的字典，或 None
    """
    if not args.tenant_code:
        return None

    try:
        manager = TunnelManager()
        logger.info(f"正在为租户 {args.tenant_code} 建立监控服务隧道...")

        services = manager.open_services(args.tenant_code)

        logger.info("隧道建立成功:")
        logger.info(f"  - Prometheus: {services['prometheus']}")
        if services.get('influxdb'):
            logger.info(f"  - InfluxDB: {services['influxdb']}")
        if services.get('ops'):
            logger.info(f"  - 运维平台: {services['ops']}")

        return services

    except TunnelError as e:
        logger.error(f"隧道建立失败: {e}")
        raise


def get_hosts_list(args, config_loader):
    """获取主机列表"""
    if args.host:
        return [args.host]
    elif args.hosts:
        return args.hosts.split(',')
    elif args.hospital_id or args.config:
        # 从配置获取主机列表
        return config_loader.get_hosts_list(
            hospital_id=args.hospital_id,
            config_path=args.config
        )
    else:
        raise PrometheusHostMonitorError("必须指定 --host、--hosts 或配置来源")


def diagnose_hosts(
    hosts: List[str],
    prometheus_url: str,
    proxy_url: Optional[str],
    thresholds_path: Optional[str],
    output_format: str
) -> List[str]:
    """诊断多台主机"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 创建诊断器
    diagnostics = create_diagnostics(client, thresholds_path)

    # 创建报告生成器
    report_generator = create_report_generator()

    results = []
    for host in hosts:
        logger.info(f"开始诊断主机: {host}")
        try:
            result = diagnostics.diagnose_host(host)
            report = report_generator.generate(result, output_format)
            results.append(report)
        except Exception as e:
            logger.error(f"诊断主机 {host} 失败: {e}")
            results.append(f"# 诊断失败: {host}\n错误: {e}")

    return results


def scan_all_hosts(
    prometheus_url: str,
    proxy_url: Optional[str],
    thresholds_path: Optional[str],
    output_format: str
) -> str:
    """扫描所有主机，生成体检报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 创建诊断器
    diagnostics = create_diagnostics(client, thresholds_path)

    # 创建扫描器
    scanner = create_scanner(client, diagnostics)

    # 执行扫描
    result = scanner.scan_all_hosts()

    # 创建报告生成器
    report_generator = create_report_generator()
    return report_generator.generate(result, output_format)


def scan_microservices(
    prometheus_url: str,
    proxy_url: Optional[str],
    output_format: str
) -> str:
    """扫描所有微服务，生成体检报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 创建微服务扫描器
    scanner = create_microservice_scanner(client)

    # 执行扫描
    result = scanner.scan_all()

    # 创建报告生成器
    report_generator = create_report_generator()
    return report_generator.generate_microservice_report(result, output_format)


def scan_middleware(
    prometheus_url: str,
    proxy_url: Optional[str],
    output_format: str
) -> str:
    """扫描所有中间件，生成体检报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 创建中间件扫描器
    scanner = create_middleware_scanner(client)

    # 执行扫描
    result = scanner.scan_all()

    # 创建报告生成器
    report_generator = create_report_generator()
    return report_generator.generate_middleware_report(result, output_format)


def scan_databases(
    prometheus_url: str,
    proxy_url: Optional[str],
    influxdb_config: Optional[Dict],
    output_format: str
) -> str:
    """扫描所有数据库，生成体检报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 创建 InfluxDB 客户端（如果配置了）
    influxdb_client = None
    if influxdb_config:
        influxdb_client = create_influxdb_client(influxdb_config)
        if influxdb_client:
            logger.info(f"InfluxDB 客户端已启用: {influxdb_config.get('host')}:{influxdb_config.get('port')}")
        else:
            logger.warning("InfluxDB 连接失败，仅进行基础检查")

    # 创建数据库扫描器
    scanner = create_database_scanner(client, influxdb_client)

    # 执行扫描
    result = scanner.scan_all()

    # 创建报告生成器
    report_generator = create_report_generator()
    return report_generator.generate_database_report(result, output_format)


def scan_faults(
    prometheus_url: str,
    proxy_url: Optional[str],
    influxdb_config: Optional[Dict],
    output_format: str
) -> str:
    """扫描所有故障定位（主机/服务/中间件），生成故障报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 创建 InfluxDB 客户端（必须）
    if not influxdb_config:
        error_msg = "故障定位扫描需要 InfluxDB 配置，请使用 --influxdb 参数"
        logger.error(error_msg)
        return error_msg

    influxdb_client = create_influxdb_client(influxdb_config)
    if not influxdb_client:
        error_msg = "无法连接到 InfluxDB"
        logger.error(error_msg)
        return error_msg

    logger.info(f"InfluxDB 客户端已启用: {influxdb_config.get('host')}:{influxdb_config.get('port')}")

    # 导入故障定位器
    from fault_locator import create_fault_locator

    # 创建故障定位器
    locator = create_fault_locator(influxdb_client)

    # 执行扫描
    result = {
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "total": 0,
            "by_type": {}
        },
        "faults": []
    }

    # 扫描主机故障
    host_faults = locator.get_host_faults(limit=100)
    result["faults"].extend(host_faults)
    result["summary"]["by_type"]["host"] = len(host_faults)

    # 扫描服务故障
    service_faults = locator.get_service_faults(limit=100)
    result["faults"].extend(service_faults)
    result["summary"]["by_type"]["service"] = len(service_faults)

    # 扫描慢接口
    slow_interfaces = locator.get_slow_interfaces(limit=100)
    result["faults"].extend(slow_interfaces)
    result["summary"]["by_type"]["slow_interface"] = len(slow_interfaces)

    result["summary"]["total"] = len(result["faults"])

    # 创建报告生成器
    report_generator = create_report_generator()
    return report_generator.generate_fault_report(result, output_format)


def scan_merged(
    prometheus_url: str,
    proxy_url: Optional[str],
    influxdb_config: Optional[Dict],
    output_path: str,
    username: Optional[str] = None,
    password: Optional[str] = None,
    path_prefix: str = ""
) -> str:
    """生成融合综合报告 - 数据级整合版本"""
    logger.info("开始生成融合综合报告（数据级整合）...")

    # 使用统一配置的数据目录: .claude/reports/prometheus-host-monitor/data/
    data_dir = get_data_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prom_json_path = data_dir / f"prometheus_scan_{timestamp}.json"
    influx_json_path = data_dir / f"influxdb_scan_{timestamp}.json"

    # 异步并行扫描
    from concurrent.futures import ThreadPoolExecutor, as_completed

    with ThreadPoolExecutor(max_workers=2) as executor:
        # 提交扫描任务
        futures = {}

        # Prometheus 扫描
        prom_future = executor.submit(
            _run_prometheus_scan,
            prometheus_url,
            proxy_url,
            str(prom_json_path),
            username,
            password,
            path_prefix
        )
        futures["prometheus"] = prom_future

        # InfluxDB 扫描
        influx_future = executor.submit(
            _run_influxdb_scan,
            influxdb_config,
            str(influx_json_path)
        )
        futures["influxdb"] = influx_future

        # 等待完成
        for name, future in futures.items():
            try:
                result = future.result(timeout=300)  # 5分钟超时
                logger.info(f"{name} 扫描完成: {result}")
            except Exception as e:
                logger.error(f"{name} 扫描失败: {e}")

    # 报告组装
    assembler = ReportAssembler()
    report_path = assembler.generate_from_json(
        str(prom_json_path),
        str(influx_json_path),
        output_path
    )

    return report_path


def _run_prometheus_scan(
    prometheus_url: str,
    proxy_url: Optional[str],
    output_path: str,
    username: Optional[str] = None,
    password: Optional[str] = None,
    path_prefix: str = ""
) -> str:
    """运行 Prometheus 扫描"""
    scanner = PrometheusScanner(prometheus_url, proxy_url, username, password, path_prefix)
    return scanner.scan_and_save(output_path)


def _run_influxdb_scan(influxdb_config: Optional[Dict], output_path: str) -> str:
    """运行 InfluxDB 扫描"""
    scanner = InfluxDBScanner(influxdb_config)
    return scanner.scan_and_save(output_path)


def scan_healthcare_services(
    prometheus_url: str,
    proxy_url: Optional[str],
    influxdb_config: Optional[Dict]
) -> str:
    """扫描医疗业务服务"""
    from datetime import datetime

    # 创建 Prometheus 客户端
    prometheus_client = create_client(prometheus_url, proxy_url)

    # 创建 InfluxDB 客户端（如果配置了）
    influxdb_client = None
    if influxdb_config:
        influxdb_client = create_influxdb_client(influxdb_config)
        if influxdb_client:
            logger.info(f"InfluxDB 客户端已启用: {influxdb_config.get('host')}:{influxdb_config.get('port')}")
        else:
            logger.warning("InfluxDB 连接失败，仅进行基础检查")

    # 创建医疗业务扫描器
    scanner = create_healthcare_scanner(prometheus_client, influxdb_client)

    # 执行扫描
    findings = scanner.scan_healthcare_services()

    # 生成报告
    lines = [
        "# 医疗业务专项检查报告",
        "",
        f"**检查时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "---",
        "",
        "## 检查结果",
        ""
    ]

    if findings:
        lines.extend([
            f"发现 **{len(findings)}** 个问题：",
            ""
        ])
        for finding in findings:
            severity = finding['severity']
            message = finding['message']
            emoji = "🔴" if severity == "critical" else "⚠️"
            lines.extend([
                f"{emoji} **{severity.upper()}**: {message}",
                f"  - 指标: {finding.get('metric', 'N/A')}",
                f"  - 队列: {finding.get('queue', 'N/A')}",
                f"  - 当前值: {finding.get('value', 'N/A')}",
                ""
            ])
    else:
        lines.extend([
            "✅ 未发现异常",
            ""
        ])

    # HIS 表分析
    his_analysis = scanner.get_his_table_analysis()
    lines.extend([
        "---",
        "",
        "## HIS 表分析",
        "",
        f"- **表存在**: {'是' if his_analysis.get('table_exists', False) else '否'}",
        f"- **字段数量**: {len(his_analysis.get('fields', []))}",
        f"- **样本数据**: {his_analysis.get('sample_count', 0)} 条",
        ""
    ])

    if his_analysis.get('fields'):
        lines.extend([
            "### 可用字段",
            "",
            f"{', '.join(his_analysis['fields'][:10])}",
            ""
        ])

    if his_analysis.get('sample_data'):
        lines.extend([
            "### 样本数据（前5条）",
            ""
        ])
        for i, sample in enumerate(his_analysis['sample_data'][:5], 1):
            lines.append(f"{i}. {sample}")
        lines.append("")

    return "\\n".join(lines)



def analyze_trends(
    influxdb_config: Optional[Dict],
    output_format: str
) -> str:
    """分析趋势和容量预测"""
    from trend_analyzer import TrendAnalyzer

    if not influxdb_config:
        error_msg = "趋势分析需要 InfluxDB 配置，请使用 --influxdb 参数"
        logger.error(error_msg)
        return error_msg

    # 创建 InfluxDB 客户端
    influxdb_client = create_influxdb_client(influxdb_config)
    if not influxdb_client:
        error_msg = "无法连接到 InfluxDB"
        logger.error(error_msg)
        return error_msg

    analyzer = TrendAnalyzer(influxdb_client)

    # 分析几个关键指标（示例）
    metrics_to_analyze = [
        ("linux.alarm.health", "test-host", "health_status"),
        ("oracle.alarm.tablespace.available", "test-oracle", "usage_percent"),
    ]

    lines = [
        "# 趋势分析报告",
        "",
        f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 历史趋势对比（PM-03）",
        ""
    ]

    for measurement, instance, field in metrics_to_analyze:
        lines.extend([
            f"### {measurement}",
            ""
        ])

        # 基线对比
        comparison = analyzer.compare_with_baseline(measurement, instance, field)
        if "error" not in comparison:
            lines.extend([
                f"- **基线对比**: {comparison['trend']} ({comparison['change_rate']:.1f}%)",
                f"  - 基线平均值: {comparison['baseline_avg']}",
                f"  - 当前平均值: {comparison['current_avg']}",
                f"  - 严重程度: {comparison['severity']}",
                ""
            ])
        else:
            lines.extend([
                f"- **错误**: {comparison.get('error', '未知错误')}",
                ""
            ])

        # 容量预测
        prediction = analyzer.predict_capacity(measurement, instance, field)
        if "error" not in prediction:
            lines.extend([
                f"- **容量预测**: {prediction['recommended_action']}",
                f"  - 当前值: {prediction['current_value']}",
                f"  - 预测峰值: {prediction['predicted_peak']}",
                f"  - 增长率: {prediction['growth_rate']:.1f}%",
                f"  - 预测天数: {prediction['forecast_days']} 天",
                f"  - 超过阈值: {'是' if prediction['will_exceed_threshold'] else '否'}",
                ""
            ])
        else:
            lines.extend([
                f"- **错误**: {prediction.get('error', '未知错误')}",
                ""
            ])

        # 异常检测
        anomalies = analyzer.detect_anomalies(measurement, instance, field)
        if anomalies:
            lines.extend([
                "- **异常检测**:",
                ""
            ])
            for anomaly in anomalies:
                lines.extend([
                    f"  - {anomaly['message']}",
                    f"    - 严重程度: {anomaly['severity']}",
                    f"    - Z-score: {anomaly['z_score']}",
                    ""
                ])
        else:
            lines.extend([
                "- **异常检测**: 无异常",
                ""
            ])

        lines.append("---")
        lines.append("")

    if output_format == "json":
        # 返回 JSON 格式
        import json
        return json.dumps({
            "timestamp": datetime.now().isoformat(),
            "type": "trend_analysis",
            "metrics": metrics_to_analyze
        }, indent=2, ensure_ascii=False)

    return "\n".join(lines)


def scan_everything(
    prometheus_url: str,
    proxy_url: Optional[str],
    thresholds_path: Optional[str],
    influxdb_config: Optional[Dict],
    output_format: str,
    username: Optional[str] = None,
    password: Optional[str] = None,
    path_prefix: str = ""
) -> str:
    """扫描所有资源（主机+微服务+中间件+数据库），生成综合报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url, username, password, path_prefix)

    # 扫描主机
    diagnostics = create_diagnostics(client, thresholds_path)
    host_scanner = create_scanner(client, diagnostics)
    host_result = host_scanner.scan_all_hosts()

    # 扫描微服务
    service_scanner = create_microservice_scanner(client)
    service_result = service_scanner.scan_all()

    # 创建 InfluxDB 客户端（用于中间件和数据库扫描）
    influxdb_client = None
    if influxdb_config:
        influxdb_client = create_influxdb_client(influxdb_config)

    # 扫描中间件（传递 InfluxDB 配置）
    middleware_config = {"influxdb": influxdb_config} if influxdb_config else None
    middleware_scanner = create_middleware_scanner(client, middleware_config)
    middleware_result = middleware_scanner.scan_all()

    # 扫描数据库
    database_scanner_obj = create_database_scanner(client, influxdb_client)
    database_result = database_scanner_obj.scan_all()

    # 生成综合报告
    report_generator = create_report_generator()

    if output_format == "json":
        # JSON 格式：合并所有结果
        combined_result = {
            "timestamp": host_result["timestamp"],
            "hosts": host_result,
            "microservices": service_result,
            "middleware": middleware_result,
            "databases": database_result
        }
        return report_generator.generate_microservice_report(combined_result, "json")
    else:
        # Markdown 格式：拼接四个报告
        lines = [
            "# 综合监控体检报告",
            "",
            f"**诊断时间**: {host_result['timestamp']}",
            "",
            "---",
            "",
            "## 📊 总体概要",
            "",
            f"| 类别 | 总数 | 离线 | 严重 | 警告 | 正常 |",
            f"|------|------|------|------|------|------|"
        ]

        # 主机汇总
        hs = host_result["summary"]
        lines.append(f"| 主机 | {hs['total_hosts']} | {hs.get('offline', 0)} | {hs.get('critical', 0)} | {hs.get('warning', 0)} | {hs.get('normal', 0)} |")

        # 微服务汇总
        ss = service_result["summary"]
        lines.append(f"| 微服务 | {ss['total_instances']} | {ss.get('offline', 0)} | {ss.get('critical', 0)} | {ss.get('warning', 0)} | {ss.get('normal', 0)} |")

        # 中间件汇总
        ms = middleware_result["summary"]
        lines.append(f"| 中间件 | {ms['total_instances']} | {ms.get('offline', 0)} | {ms.get('critical', 0)} | {ms.get('warning', 0)} | {ms.get('normal', 0)} |")

        # 数据库汇总
        ds = database_result["summary"]
        lines.append(f"| 数据库 | {ds['total_instances']} | {ds.get('offline', 0)} | {ds.get('critical', 0)} | {ds.get('warning', 0)} | {ds.get('normal', 0)} |")

        # 拼接详细报告
        lines.extend([
            "",
            "---",
            "",
            "## 一、主机监控详情",
            ""
        ])
        host_report = report_generator.generate(host_result, "markdown")
        lines.append(host_report)

        lines.extend([
            "",
            "---",
            "",
            "## 二、微服务监控详情",
            ""
        ])
        service_report = report_generator.generate_microservice_report(service_result, "markdown")
        lines.append(service_report)

        lines.extend([
            "",
            "---",
            "",
            "## 三、中间件监控详情",
            ""
        ])
        middleware_report = report_generator.generate_middleware_report(middleware_result, "markdown")
        lines.append(middleware_report)

        lines.extend([
            "",
            "---",
            "",
            "## 四、数据库监控详情",
            ""
        ])
        database_report = report_generator.generate_database_report(database_result, "markdown")
        lines.append(database_report)

        return "\n".join(lines)


def scan_with_new_architecture(
    prometheus_url: str,
    proxy_url: Optional[str] = None,
    influxdb_config: Optional[Dict] = None,
    format: str = "markdown"
) -> str:
    """
    使用新架构执行主机扫描

    新架构特点:
    - 数据源无关: 支持 Prometheus 和 InfluxDB
    - 统一抽象: 使用 DataSource 协议
    - 查询构建器: 封装 PromQL/Flux 差异

    Args:
        prometheus_url: Prometheus 地址
        proxy_url: 可选代理地址
        influxdb_config: 可选 InfluxDB 配置
        format: 输出格式

    Returns:
        Markdown 格式的扫描报告
    """
    from datasources.factory import DataSourceFactory
    from scanners.factory import ScannerFactory
    from datetime import datetime

    logger.info("使用新架构执行扫描...")

    # 创建数据源配置
    if prometheus_url:
        ds_config = {
            "type": "prometheus",
            "url": prometheus_url,
            "proxy": proxy_url,
            "timeout": 30
        }
    elif influxdb_config:
        ds_config = {
            "type": "influxdb",
            "url": f"http://{influxdb_config['host']}:{influxdb_config['port']}",
            "token": influxdb_config.get("token", ""),
            "org": influxdb_config.get("org", ""),
            "bucket": influxdb_config.get("database", "monitor")
        }
    else:
        raise PrometheusHostMonitorError("需要提供 Prometheus 或 InfluxDB 配置")

    # 创建数据源
    datasource = DataSourceFactory.create(ds_config)
    logger.info(f"数据源: {datasource.__class__.__name__}")

    # 创建扫描器
    scanner = ScannerFactory.create_host_scanner(datasource)

    # 执行扫描
    results = scanner.scan_all()

    # 生成报告
    lines = [
        f"# 主机扫描报告 (新架构)",
        f"",
        f"**扫描时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**数据源**: {datasource.__class__.__name__}",
        f"",
        f"## 扫描摘要",
        f"",
        f"- **扫描主机数**: {results['summary']['total_hosts']}",
        f"- **严重**: {results['summary']['critical']}",
        f"- **警告**: {results['summary']['warning']}",
        f"- **正常**: {results['summary']['normal']}",
        f"- **离线**: {results['summary']['offline']}",
        f"",
        f"## 扫描结果",
        f"",
    ]

    # 按状态分组
    critical_hosts = [r for r in results['results'] if r.status == 'critical']
    warning_hosts = [r for r in results['results'] if r.status == 'warning']
    offline_hosts = [r for r in results['results'] if r.status == 'offline']

    if critical_hosts:
        lines.append("### 严重 (Critical)")
        lines.append("")
        for result in critical_hosts:
            lines.append(f"#### {result.target}")
            lines.append(f"- **状态**: {result.status}")
            for finding in result.findings:
                lines.append(f"- **{finding.category}**: {finding.message} (值: {finding.value})")
        lines.append("")

    if warning_hosts:
        lines.append("### 警告 (Warning)")
        lines.append("")
        for result in warning_hosts:
            lines.append(f"#### {result.target}")
            lines.append(f"- **状态**: {result.status}")
            for finding in result.findings:
                lines.append(f"- **{finding.category}**: {finding.message} (值: {finding.value})")
        lines.append("")

    if offline_hosts:
        lines.append("### 离线 (Offline)")
        lines.append("")
        for result in offline_hosts:
            lines.append(f"- **{result.target}**: 主机离线")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("*本报告由新架构生成，支持数据源无缝切换*")

    return "\n".join(lines)


def main():
    """主函数"""
    args = parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    try:
        # 新增：如果提供了租户代码，先建立隧道
        tunnel_services = None
        if args.tenant_code:
            tunnel_services = establish_tunnel_if_needed(args)
            # 隧道地址覆盖命令行参数
            if tunnel_services.get('prometheus'):
                args.prometheus = tunnel_services['prometheus']
            if tunnel_services.get('influxdb'):
                args.influxdb = tunnel_services['influxdb']
            if tunnel_services.get('ops') and not args.ops_api:
                args.ops_api = tunnel_services['ops']

        # 加载 Prometheus 配置
        prometheus_config = load_prometheus_config(args)
        prometheus_url = prometheus_config.get("url")
        proxy_url = prometheus_config.get("proxy_url")
        username = prometheus_config.get("username")
        password = prometheus_config.get("password")
        path_prefix = prometheus_config.get("path_prefix", "")

        # 加载 InfluxDB 配置（传递 prometheus_config 以支持从配置文件读取）
        influxdb_config = load_influxdb_config(args, prometheus_config)

        logger.info(f"Prometheus: {prometheus_url}")
        if proxy_url:
            logger.info(f"代理: {proxy_url}")
        if influxdb_config:
            logger.info(f"InfluxDB: {influxdb_config['host']}:{influxdb_config['port']}")

        # 判断扫描模式
        if args.use_new_architecture:
            # 使用新架构扫描模式
            logger.info("使用新架构扫描主机...")
            report = scan_with_new_architecture(
                prometheus_url,
                proxy_url,
                influxdb_config,
                args.format
            )
            output_path = get_output_path(args, "new_arch")

        elif args.scan_all:
            # 扫描全部资源模式（主机+微服务+中间件+数据库）
            logger.info("开始扫描全部资源（主机+微服务+中间件+数据库）...")
            report = scan_everything(
                prometheus_url,
                proxy_url,
                args.thresholds,
                influxdb_config,
                args.format,
                username,
                password,
                path_prefix
            )
            output_path = get_output_path(args, "everything")

        elif args.scan_hosts:
            # 扫描所有主机模式
            logger.info("开始扫描所有主机...")
            report = scan_all_hosts(
                prometheus_url,
                proxy_url,
                args.thresholds,
                args.format
            )
            output_path = get_output_path(args, "host")

        elif args.scan_services:
            # 扫描所有微服务模式
            logger.info("开始扫描所有微服务...")
            report = scan_microservices(
                prometheus_url,
                proxy_url,
                args.format
            )
            output_path = get_output_path(args, "services")

        elif args.scan_middleware:
            # 扫描所有中间件模式
            logger.info("开始扫描所有中间件...")
            report = scan_middleware(
                prometheus_url,
                proxy_url,
                args.format
            )
            output_path = get_output_path(args, "middleware")

        elif args.scan_databases:
            # 扫描所有数据库模式
            logger.info("开始扫描所有数据库...")
            report = scan_databases(
                prometheus_url,
                proxy_url,
                influxdb_config,
                args.format
            )
            output_path = get_output_path(args, "databases")

        elif args.scan_faults:
            # 扫描故障定位模式
            logger.info("开始扫描故障定位...")
            report = scan_faults(
                prometheus_url,
                proxy_url,
                influxdb_config,
                args.format
            )
            output_path = get_output_path(args, "faults")

        elif args.scan_merged:
            # 融合综合报告模式
            logger.info("开始生成融合综合报告...")
            output_path = get_output_path(args, "merged")
            report_path = scan_merged(
                prometheus_url,
                proxy_url,
                influxdb_config,
                output_path,
                username,
                password,
                path_prefix
            )
            # 读取生成的报告内容
            with open(report_path, 'r', encoding='utf-8') as f:
                report = f.read()

        elif args.scan_healthcare:
            # 扫描医疗业务服务模式
            logger.info("开始扫描医疗业务服务...")
            report = scan_healthcare_services(
                prometheus_url,
                proxy_url,
                influxdb_config
            )
            output_path = get_output_path(args, "healthcare")

        elif args.analyze_trends:
            # 分析趋势和容量预测模式
            logger.info("开始分析趋势和容量预测...")
            if not influxdb_config:
                logger.error("趋势分析需要 InfluxDB 配置，请使用 --influxdb 参数")
                return 1
            report = analyze_trends(
                influxdb_config,
                args.format
            )
            output_path = get_output_path(args, "trends")

        else:
            # 单台/多台主机诊断模式
            config_loader = create_config_loader(args.ops_api, args.api_key)

            # 获取主机列表
            hosts = get_hosts_list(args, config_loader)
            logger.info(f"待诊断主机: {hosts}")

            # 诊断主机
            reports = diagnose_hosts(
                hosts,
                prometheus_url,
                proxy_url,
                args.thresholds,
                args.format
            )

            # 获取输出路径
            output_path = get_output_path(args, "host")

            # 输出结果
            if output_path:
                # 保存到文件
                output_file = Path(output_path)
                output_file.parent.mkdir(parents=True, exist_ok=True)
                with open(output_file, 'w', encoding='utf-8') as f:
                    for report in reports:
                        f.write(report)
                        f.write('\n' + '=' * 80 + '\n')
                logger.info(f"报告已保存到: {output_file}")
                # 同时打印到控制台
                for report in reports:
                    print(report)
                    print('=' * 80)
            else:
                # 输出到标准输出
                for report in reports:
                    print(report)
                    print('=' * 80)

            return 0

        # 输出扫描报告
        if output_path:
            # 保存到文件
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            logger.info(f"报告已保存到: {output_file}")
            # 同时打印到控制台（便于查看）
            print(report)
        else:
            # 输出到标准输出
            print(report)

        return 0

    except ConfigLoadError as e:
        logger.error(f"配置加载失败: {e}")
        return 1
    except PrometheusHostMonitorError as e:
        logger.error(f"诊断失败: {e}")
        return 1
    except KeyboardInterrupt:
        logger.info("用户中断")
        return 130
    except Exception as e:
        logger.exception(f"未预期的错误: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
