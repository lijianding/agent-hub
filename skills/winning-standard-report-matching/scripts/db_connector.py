#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库连接模块
提供PostgreSQL数据库连接和查询功能
"""

import psycopg2
from typing import List, Dict, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseConnector:
    """PostgreSQL数据库连接器"""
    
    def __init__(self, config: Dict):
        """
        初始化数据库连接器
        
        Args:
            config: 数据库配置字典
                - host: 主机地址
                - port: 端口号
                - database: 数据库名
                - username: 用户名
                - password: 密码
                - schema: 模式名
        """
        self.config = config
        self.connection = None
        self.cursor = None
        
    def connect(self) -> bool:
        """
        连接数据库
        
        Returns:
            连接是否成功
        """
        try:
            self.connection = psycopg2.connect(
                host=self.config['host'],
                port=self.config['port'],
                database=self.config['database'],
                user=self.config['username'],
                password=self.config['password'],
                options=f"-c search_path={self.config['schema']}"
            )
            self.cursor = self.connection.cursor()
            logger.info("数据库连接成功")
            return True
        except Exception as e:
            logger.error(f"数据库连接失败: {e}")
            return False
    
    def disconnect(self):
        """断开数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        logger.info("数据库连接已关闭")
    
    def execute_query(self, sql: str) -> List[Tuple]:
        """
        执行SQL查询
        
        Args:
            sql: SQL查询语句
            
        Returns:
            查询结果列表
        """
        try:
            self.cursor.execute(sql)
            results = self.cursor.fetchall()
            logger.info(f"查询成功，返回 {len(results)} 条记录")
            return results
        except Exception as e:
            logger.error(f"查询失败: {e}")
            return []
    
    def get_indicators(self) -> List[Tuple]:
        """
        获取所有指标列表
        
        Returns:
            指标列表 [(指标名称, 事实表), ...]
        """
        sql = """
        SELECT DISTINCT
          g.ch_name AS indicator_name,
          a.definition_comment AS fact_table
        FROM fact_summary a
        JOIN indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
        JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
        WHERE a.IS_DEL = 0
        ORDER BY g.ch_name
        """
        return self.execute_query(sql)
    
    def get_dimensions(self) -> List[Tuple]:
        """
        获取所有维度列表
        
        Returns:
            维度列表 [(维度字段, 维度表), ...]
        """
        sql = """
        SELECT DISTINCT
          d.dim_field_name AS dim_field,
          e.dim_table_no AS dim_table
        FROM dim_summary_field d
        JOIN dim_summary e ON d.dim_summary_id = e.dim_summary_id
        WHERE d.IS_DEL = 0
        ORDER BY d.dim_field_name
        """
        return self.execute_query(sql)
    
    def get_indicator_dimension_relations(self) -> List[Tuple]:
        """
        获取指标与维度关系
        
        Returns:
            关系列表 [(指标名称, 事实表, 维度字段, 维度表), ...]
        """
        sql = """
        SELECT DISTINCT
          g.ch_name AS indicator_name,
          a.definition_comment AS fact_table,  
          d.dim_field_name AS dim_field,
          e.dim_table_no AS dim_table
        FROM fact_summary a
        JOIN fact_summary_field b ON a.fact_summary_id = b.fact_summary_id
        JOIN fact_dim_relation c ON b.fact_summary_id = c.fact_summary_id
        JOIN dim_summary_field d ON c.dim_field_oid = d.dim_field_oid
        JOIN dim_summary e ON d.dim_summary_id = e.dim_summary_id
        JOIN indicator_by_atomic f ON a.fact_table_oid = f.fact_table_oid AND f.IS_DEL = 0
        JOIN indicator g ON f.indicator_id = g.indicator_id AND g.IS_DEL = 0
        WHERE a.IS_DEL = 0
          AND b.IS_DEL = 0
          AND c.IS_DEL = 0
          AND d.IS_DEL = 0 
        ORDER BY a.definition_comment, g.ch_name
        """
        return self.execute_query(sql)
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.disconnect()


def get_default_config() -> Dict:
    """
    获取默认数据库配置
    
    Returns:
        数据库配置字典
    """
    return {
        'host': '172.16.7.196',
        'port': 5432,
        'database': 'base_dcp_inex',
        'username': 'readonly_user',
        'password': 'readonly_user',
        'schema': 'inex'
    }
