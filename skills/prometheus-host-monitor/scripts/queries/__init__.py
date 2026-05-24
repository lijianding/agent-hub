# .claude/skills/prometheus-host-monitor/scripts/queries/__init__.py
"""查询构建器"""

from .base import QueryBuilder
from .prometheus import PrometheusQueryBuilder
from .influxdb import InfluxDBQueryBuilder

__all__ = ['QueryBuilder', 'PrometheusQueryBuilder', 'InfluxDBQueryBuilder']
