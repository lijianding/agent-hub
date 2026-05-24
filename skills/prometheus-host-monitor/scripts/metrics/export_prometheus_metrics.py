#!/usr/bin/env python3
"""
Prometheus 指标元数据导出 CLI 工具

从 Prometheus 获取指标元数据并导出为 JSON/Markdown 文档。

Python >= 3.9
"""

import argparse
import logging
import sys
from pathlib import Path

# 添加 scripts 目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from scripts.prometheus_client import create_client
from scripts.metrics.config_loader import MetricsConfigLoader
from scripts.metrics.exporter import MetricsExporter, create_exporter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def get_credentials_interactive() -> tuple:
    """
    交互式获取用户凭据

    Returns:
        (username, password) 元组
    """
    import getpass
    username = input("请输入 Prometheus 用户名: ").strip()
    password = getpass.getpass("请输入 Prometheus 密码: ").strip()
    return username, password


def parse_args():
    """解析命令行参数"""
    skill_dir = Path(__file__).parent.parent.parent

    parser = argparse.ArgumentParser(description="导出 Prometheus 指标元数据")
    parser.add_argument("--url", help="Prometheus 地址")
    parser.add_argument("--path-prefix", default="/cluster/prometheus", help="API 路径前缀")
    parser.add_argument("--username", help="用户名")
    parser.add_argument("--password", help="密码")
    parser.add_argument("--hospital", help="医院名称")
    parser.add_argument("--config", default=str(skill_dir / "config" / "config.ini"), help="配置文件路径")
    parser.add_argument("--output-dir", default="references", help="输出目录")
    parser.add_argument("--format", choices=["json", "markdown", "all"], default="all",
                        help="输出格式")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="详细输出")
    return parser.parse_args()


def main():
    """主函数"""
    args = parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # 初始化配置加载器
    config_loader = MetricsConfigLoader(args.config)

    # 从参数或配置中获取连接信息
    url, path_prefix, username, password = args.url, args.path_prefix, args.username, args.password

    if args.hospital:
        hospital_config = config_loader.get_hospital_config(args.hospital)
        if hospital_config:
            url = url or hospital_config.get("url")
            path_prefix = path_prefix or hospital_config.get("path_prefix", "")
            username = username or hospital_config.get("username")
            password = password or hospital_config.get("password")

    if not url:
        default_config = config_loader.get_default_config()
        if default_config:
            url = default_config.get("url")
            path_prefix = path_prefix or default_config.get("path_prefix", "")

    if not url:
        logger.error("未指定 Prometheus 地址，请使用 --url 参数或在配置文件中设置默认值")
        return 1

    # 如果没有提供凭据，交互式获取
    if not username and not password:
        print(f"连接到: {url}")
        username, password = get_credentials_interactive()

    # 创建 Prometheus 客户端
    client = create_client(
        prometheus_url=url,
        proxy_url=None,
        username=username,
        password=password,
        path_prefix=path_prefix
    )

    # 测试连接并获取元数据
    metadata = client.get_metadata()
    if not metadata:
        logger.error("连接失败或无数据返回")
        return 1

    logger.info(f"成功获取 {len(metadata)} 个指标的元数据")

    # 设置输出目录
    skill_dir = Path(__file__).parent.parent.parent
    output_dir = skill_dir / args.output_dir
    exporter = create_exporter(client, str(output_dir))

    # 导出数据
    if args.format in ("json", "all"):
        exporter.export_json()
    if args.format in ("markdown", "all"):
        exporter.export_markdown()

    logger.info(f"导出完成，输出目录: {output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
