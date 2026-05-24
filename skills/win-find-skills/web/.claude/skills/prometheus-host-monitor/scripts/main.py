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
from pathlib import Path
from typing import List, Optional
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from prometheus_client import create_client
from host_diagnostics import create_diagnostics, load_thresholds, create_scanner
from microservice_scanner import create_microservice_scanner
from middleware_scanner import create_middleware_scanner
from report_generator import create_report_generator
from config_loader import create_config_loader
from exceptions import PrometheusHostMonitorError, ConfigLoadError

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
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
    scan_group.add_argument('--scan-all', action='store_true', help='扫描全部资源（主机+微服务+中间件），生成综合报告')
    scan_group.add_argument('--scan-hosts', action='store_true', help='扫描所有主机 (Linux + Windows)，生成体检报告')
    scan_group.add_argument('--scan-services', action='store_true', help='扫描所有微服务，生成体检报告')
    scan_group.add_argument('--scan-middleware', action='store_true', help='扫描所有中间件，生成体检报告')

    # 配置参数
    parser.add_argument('--hospital-id', help='医院 ID (从运维平台 API 获取配置)')
    parser.add_argument('--config', help='本地配置文件路径 (JSON 或 YAML)')
    parser.add_argument('--ops-api', help='运维平台 API 地址')
    parser.add_argument('--api-key', help='运维平台 API 密钥')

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

    # 自动生成输出路径 - 使用项目根目录的 reports 文件夹
    # 从当前脚本位置向上找到项目根目录
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent.parent.parent  # scripts/skills/prometheus-host-monitor -> project root
    output_dir = project_root / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    # 生成文件名：扫描类型_时间戳.md
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    ext = 'md' if args.format == 'markdown' else 'json'

    if scan_type == "host":
        filename = f"host_report_{timestamp}.{ext}"
    elif scan_type == "services":
        filename = f"services_report_{timestamp}.{ext}"
    elif scan_type == "middleware":
        filename = f"middleware_report_{timestamp}.{ext}"
    elif scan_type == "everything":
        filename = f"comprehensive_report_{timestamp}.{ext}"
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
    else:
        raise ConfigLoadError("必须指定 --hospital-id、--config 或 --prometheus")

    return prometheus_config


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


def scan_everything(
    prometheus_url: str,
    proxy_url: Optional[str],
    thresholds_path: Optional[str],
    output_format: str
) -> str:
    """扫描所有资源（主机+微服务+中间件），生成综合报告"""
    # 创建 Prometheus 客户端
    client = create_client(prometheus_url, proxy_url)

    # 扫描主机
    diagnostics = create_diagnostics(client, thresholds_path)
    host_scanner = create_scanner(client, diagnostics)
    host_result = host_scanner.scan_all_hosts()

    # 扫描微服务
    service_scanner = create_microservice_scanner(client)
    service_result = service_scanner.scan_all()

    # 扫描中间件
    middleware_scanner = create_middleware_scanner(client)
    middleware_result = middleware_scanner.scan_all()

    # 生成综合报告
    report_generator = create_report_generator()

    if output_format == "json":
        # JSON 格式：合并所有结果
        combined_result = {
            "timestamp": host_result["timestamp"],
            "hosts": host_result,
            "microservices": service_result,
            "middleware": middleware_result
        }
        return report_generator.generate_microservice_report(combined_result, "json")
    else:
        # Markdown 格式：拼接三个报告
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

        return "\n".join(lines)


def main():
    """主函数"""
    args = parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    try:
        # 加载 Prometheus 配置
        prometheus_config = load_prometheus_config(args)
        prometheus_url = prometheus_config.get("url")
        proxy_url = prometheus_config.get("proxy_url")

        logger.info(f"Prometheus: {prometheus_url}")
        if proxy_url:
            logger.info(f"代理: {proxy_url}")

        # 判断扫描模式
        if args.scan_all:
            # 扫描全部资源模式（主机+微服务+中间件）
            logger.info("开始扫描全部资源（主机+微服务+中间件）...")
            report = scan_everything(
                prometheus_url,
                proxy_url,
                args.thresholds,
                args.format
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
