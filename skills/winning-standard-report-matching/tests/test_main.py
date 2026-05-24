#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单元测试
测试WinNing标准报表匹配分析器的核心功能
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from db_connector import DatabaseConnector, get_default_config
from utils import (
    IndicatorDimensionMatcher,
    build_indicator_dimension_map
)


class TestDatabaseConnector(unittest.TestCase):
    """测试数据库连接器"""
    
    def setUp(self):
        """测试前准备"""
        self.config = get_default_config()
        self.db = DatabaseConnector(self.config)
    
    def tearDown(self):
        """测试后清理"""
        if self.db.connection:
            self.db.disconnect()
    
    def test_connect(self):
        """测试数据库连接"""
        result = self.db.connect()
        self.assertTrue(result)
        self.assertIsNotNone(self.db.connection)
        self.assertIsNotNone(self.db.cursor)
    
    def test_disconnect(self):
        """测试断开连接"""
        self.db.connect()
        self.db.disconnect()
        self.assertIsNone(self.db.cursor)
        self.assertIsNone(self.db.connection)
    
    def test_get_indicators(self):
        """测试获取指标列表"""
        self.db.connect()
        indicators = self.db.get_indicators()
        self.assertIsInstance(indicators, list)
        self.assertGreater(len(indicators), 0)
        self.assertEqual(len(indicators[0]), 2)
    
    def test_get_dimensions(self):
        """测试获取维度列表"""
        self.db.connect()
        dimensions = self.db.get_dimensions()
        self.assertIsInstance(dimensions, list)
        self.assertGreater(len(dimensions), 0)
        self.assertEqual(len(dimensions[0]), 2)
    
    def test_get_indicator_dimension_relations(self):
        """测试获取指标维度关系"""
        self.db.connect()
        relations = self.db.get_indicator_dimension_relations()
        self.assertIsInstance(relations, list)
        self.assertGreater(len(relations), 0)
        self.assertEqual(len(relations[0]), 4)
    
    def test_context_manager(self):
        """测试上下文管理器"""
        with DatabaseConnector(self.config) as db:
            self.assertIsNotNone(db.connection)
            self.assertIsNotNone(db.cursor)
        
        self.assertIsNone(db.cursor)
        self.assertIsNone(db.connection)


class TestIndicatorDimensionMatcher(unittest.TestCase):
    """测试指标维度匹配器"""
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        config = get_default_config()
        db = DatabaseConnector(config)
        db.connect()
        relations = db.get_indicator_dimension_relations()
        cls.indicator_dim_map = build_indicator_dimension_map(relations)
        db.disconnect()
        
        cls.matcher = IndicatorDimensionMatcher(cls.indicator_dim_map)
    
    def test_find_indicator_exists(self):
        """测试查找存在的指标"""
        std_ind, fact_table, supported = self.matcher.find_indicator("有效挂号人次")
        self.assertTrue(supported)
        self.assertIsNotNone(std_ind)
        self.assertIsNotNone(fact_table)
    
    def test_find_indicator_not_exists(self):
        """测试查找不存在的指标"""
        std_ind, fact_table, supported = self.matcher.find_indicator("不存在的指标")
        self.assertFalse(supported)
        self.assertIsNone(std_ind)
        self.assertIsNone(fact_table)
    
    def test_find_indicator_mapping(self):
        """测试指标映射"""
        std_ind, fact_table, supported = self.matcher.find_indicator("全院发药零售金额")
        self.assertTrue(supported)
        self.assertIn(std_ind, ["住院发药零售金额", "发药零售金额", "药品科室发药零售金额"])
    
    def test_find_dimension_exists(self):
        """测试查找存在的维度"""
        std_dim, supported = self.matcher.find_dimension("挂号科室")
        self.assertTrue(supported)
        self.assertIsNotNone(std_dim)
    
    def test_find_dimension_not_exists(self):
        """测试查找不存在的维度"""
        std_dim, supported = self.matcher.find_dimension("不存在的维度")
        self.assertFalse(supported)
        self.assertIsNone(std_dim)
    
    def test_check_indicator_dimension_relation_supported(self):
        """测试支持的指标维度关系"""
        std_ind, fact_table, ind_supported = self.matcher.find_indicator("有效挂号人次")
        std_dim, dim_supported = self.matcher.find_dimension("科室")
        
        if ind_supported and dim_supported:
            relation_supported = self.matcher.check_indicator_dimension_relation(std_ind, std_dim)
            self.assertIsInstance(relation_supported, bool)
    
    def test_check_indicator_dimension_relation_not_supported(self):
        """测试不支持的指标维度关系"""
        std_ind, fact_table, ind_supported = self.matcher.find_indicator("有效挂号人次")
        std_dim, dim_supported = self.matcher.find_dimension("药品编码")
        
        if ind_supported and dim_supported:
            relation_supported = self.matcher.check_indicator_dimension_relation(std_ind, std_dim)
            self.assertFalse(relation_supported)


class TestBuildIndicatorDimensionMap(unittest.TestCase):
    """测试构建指标维度关系字典"""
    
    def test_build_map(self):
        """测试构建关系字典"""
        relations = [
            ("指标1", "事实表1", "维度1", "维度表1"),
            ("指标1", "事实表1", "维度2", "维度表2"),
            ("指标2", "事实表2", "维度1", "维度表1")
        ]
        
        indicator_dim_map = build_indicator_dimension_map(relations)
        
        self.assertIsInstance(indicator_dim_map, dict)
        self.assertEqual(len(indicator_dim_map), 2)
        self.assertIn("指标1", indicator_dim_map)
        self.assertIn("指标2", indicator_dim_map)
        self.assertEqual(indicator_dim_map["指标1"]["fact_table"], "事实表1")
        self.assertEqual(len(indicator_dim_map["指标1"]["dimensions"]), 2)


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def test_full_workflow(self):
        """测试完整工作流程"""
        config = get_default_config()
        
        with DatabaseConnector(config) as db:
            relations = db.get_indicator_dimension_relations()
            indicator_dim_map = build_indicator_dimension_map(relations)
            matcher = IndicatorDimensionMatcher(indicator_dim_map)
            
            std_ind, fact_table, ind_supported = matcher.find_indicator("有效挂号人次")
            self.assertTrue(ind_supported)
            
            std_dim, dim_supported = matcher.find_dimension("科室")
            self.assertTrue(dim_supported)


def run_tests():
    """运行测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseConnector))
    suite.addTests(loader.loadTestsFromTestCase(TestIndicatorDimensionMatcher))
    suite.addTests(loader.loadTestsFromTestCase(TestBuildIndicatorDimensionMap))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
