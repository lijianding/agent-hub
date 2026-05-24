"""
主机诊断单元测试

Python >= 3.9

运行方式:
    python -m pytest tests/
    python -m pytest tests/test_host_diagnostics.py -v
"""

import unittest
from unittest.mock import Mock, MagicMock, patch

import sys
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from host_diagnostics import HostDiagnostics
from report_generator import ReportGenerator


class TestPrometheusClient(unittest.TestCase):
    """Prometheus 客户端测试"""

    def setUp(self):
        """设置测试环境"""
        from prometheus_client import PrometheusClient
        self.client = PrometheusClient("http://prometheus:9090")

    @patch('prometheus_client.requests.Session.get')
    def test_query_success(self, mock_get):
        """测试查询成功"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "success",
            "data": {
                "resultType": "vector",
                "result": [
                    {
                        "metric": {"instance": "10.8.16.24:9100"},
                        "value": [1234567890, "25.3"]
                    }
                ]
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        result = self.client.query('rate(node_cpu_seconds_total{mode="steal"}[5m]) * 100')
        self.assertEqual(result["status"], "success")

    @patch('prometheus_client.requests.Session.get')
    def test_query_with_proxy(self, mock_get):
        """测试通过代理查询"""
        client = PrometheusClient("http://prometheus:9090", proxy_url="http://proxy:8080")
        mock_response = Mock()
        mock_response.json.return_value = {"status": "success", "data": {"result": []}}
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        client.query('up')

        # 验证使用了代理
        mock_get.assert_called_once()
        call_kwargs = mock_get.call_args[1]
        self.assertEqual(call_kwargs["proxies"]["http"], "http://proxy:8080")


class TestHostDiagnostics(unittest.TestCase):
    """主机诊断测试"""

    def setUp(self):
        """设置测试环境"""
        self.mock_client = Mock()
        self.diagnostics = HostDiagnostics(self.mock_client)

    def test_check_cpu_steal_critical(self):
        """测试 CPU Steal 严重检测"""
        self.mock_client.get_metric_value.return_value = 25.3

        self.diagnostics._check_cpu_steal("10.8.16.24:9100")

        self.assertEqual(len(self.diagnostics.findings), 1)
        self.assertEqual(self.diagnostics.findings[0]["severity"], "critical")
        self.assertEqual(self.diagnostics.findings[0]["value"], 25.3)

    def test_check_cpu_steal_normal(self):
        """测试 CPU Steal 正常"""
        self.mock_client.get_metric_value.return_value = 5.0

        self.diagnostics._check_cpu_steal("10.8.16.24:9100")

        self.assertEqual(len(self.diagnostics.findings), 0)

    def test_check_memory_usage_warning(self):
        """测试内存使用率警告"""
        self.mock_client.get_metric_value.return_value = 85.0

        self.diagnostics._check_memory_usage("10.8.16.24:9100")

        self.assertEqual(len(self.diagnostics.findings), 1)
        self.assertEqual(self.diagnostics.findings[0]["severity"], "warning")

    def test_check_disk_usage_multiple_mountpoints(self):
        """测试多个挂载点检测"""
        self.mock_client.query.return_value = {
            "status": "success",
            "data": {
                "result": [
                    {
                        "metric": {"mountpoint": "/"},
                        "value": [1234567890, "85.5"]
                    },
                    {
                        "metric": {"mountpoint": "/data"},
                        "value": [1234567890, "92.0"]
                    }
                ]
            }
        }

        self.diagnostics._check_disk_usage("10.8.16.24:9100")

        self.assertEqual(len(self.diagnostics.findings), 2)

    def test_determine_status_critical(self):
        """测试状态判定 - 严重"""
        self.diagnostics.findings = [
            {"severity": "critical", "metric": "cpu_steal"},
            {"severity": "warning", "metric": "memory_usage"}
        ]
        self.assertEqual(self.diagnostics._determine_status(), "critical")

    def test_determine_status_warning(self):
        """测试状态判定 - 警告"""
        self.diagnostics.findings = [
            {"severity": "warning", "metric": "memory_usage"}
        ]
        self.assertEqual(self.diagnostics._determine_status(), "warning")

    def test_determine_status_normal(self):
        """测试状态判定 - 正常"""
        self.diagnostics.findings = []
        self.assertEqual(self.diagnostics._determine_status(), "normal")

    def test_generate_recommendations_cpu_steal(self):
        """测试 CPU Steal 建议生成"""
        self.diagnostics.findings = [
            {"category": "cpu", "metric": "cpu_steal", "severity": "critical", "value": 25.3}
        ]

        recommendations = self.diagnostics._generate_recommendations()

        self.assertEqual(len(recommendations), 1)
        self.assertEqual(recommendations[0]["priority"], "high")
        self.assertIn("宿主机", recommendations[0]["details"])

    @patch.object(HostDiagnostics, '_check_cpu_steal')
    @patch.object(HostDiagnostics, '_check_cpu_load')
    @patch.object(HostDiagnostics, '_check_memory_usage')
    @patch.object(HostDiagnostics, '_check_swap_usage')
    @patch.object(HostDiagnostics, '_check_disk_usage')
    @patch.object(HostDiagnostics, '_check_disk_io')
    @patch.object(HostDiagnostics, '_check_network_errors')
    def test_diagnose_host_full_checks(
        self,
        mock_network, mock_disk_io, mock_disk, mock_swap, mock_memory,
        mock_load, mock_steal
    ):
        """测试完整诊断流程"""
        result = self.diagnostics.diagnose_host("10.8.16.24:9100")

        self.assertIn("host", result)
        self.assertIn("timestamp", result)
        self.assertIn("status", result)
        self.assertIn("findings", result)
        self.assertIn("recommendations", result)

        # 验证所有检测方法都被调用
        mock_steal.assert_called_once()
        mock_load.assert_called_once()
        mock_memory.assert_called_once()


class TestReportGenerator(unittest.TestCase):
    """报告生成器测试"""

    def setUp(self):
        """设置测试环境"""
        self.generator = ReportGenerator()

    def test_generate_json(self):
        """测试 JSON 报告生成"""
        diagnostics_result = {
            "host": "10.8.16.24:9100",
            "timestamp": "2025-02-03T11:30:00Z",
            "status": "critical",
            "findings": [
                {
                    "category": "cpu",
                    "metric": "cpu_steal",
                    "severity": "critical",
                    "value": 25.3,
                    "threshold": 20,
                    "message": "CPU Steal 达 25.3%，宿主机资源争用"
                }
            ],
            "recommendations": [
                {
                    "priority": "high",
                    "action": "联系云厂商检查宿主机负载",
                    "details": "当前虚拟机 CPU Steal 达 25.3%，建议迁移到负载较低的宿主机"
                }
            ]
        }

        report = self.generator.generate(diagnostics_result, "json")

        self.assertIn("skill_id", report)
        self.assertIn("RCA-005", report)
        self.assertIn("cpu_steal", report)

    def test_generate_markdown(self):
        """测试 Markdown 报告生成"""
        diagnostics_result = {
            "host": "10.8.16.24:9100",
            "timestamp": "2025-02-03T11:30:00Z",
            "status": "critical",
            "findings": [
                {
                    "category": "cpu",
                    "metric": "cpu_steal",
                    "severity": "critical",
                    "value": 25.3,
                    "threshold": 20,
                    "message": "CPU Steal 达 25.3%，宿主机资源争用"
                }
            ],
            "recommendations": [
                {
                    "priority": "high",
                    "action": "联系云厂商检查宿主机负载",
                    "details": "当前虚拟机 CPU Steal 达 25.3%，建议迁移到负载较低的宿主机"
                }
            ]
        }

        report = self.generator.generate(diagnostics_result, "markdown")

        self.assertIn("# 主机诊断报告", report)
        self.assertIn("10.8.16.24:9100", report)
        self.assertIn("🔴", report)
        self.assertIn("CPU Steal", report)

    def test_generate_unsupported_format(self):
        """测试不支持的格式"""
        with self.assertRaises(ValueError):
            self.generator.generate({}, "xml")


class TestThresholds(unittest.TestCase):
    """阈值配置测试"""

    def test_default_thresholds(self):
        """测试默认阈值"""
        diagnostics = HostDiagnostics(Mock())

        self.assertEqual(diagnostics.thresholds["cpu"]["steal"]["warning"], 10)
        self.assertEqual(diagnostics.thresholds["cpu"]["steal"]["critical"], 20)
        self.assertEqual(diagnostics.thresholds["memory"]["usage"]["warning"], 80)
        self.assertEqual(diagnostics.thresholds["memory"]["usage"]["critical"], 90)

    def test_custom_thresholds(self):
        """测试自定义阈值"""
        custom_thresholds = {
            "cpu": {
                "steal": {"warning": 5, "critical": 10}
            }
        }
        diagnostics = HostDiagnostics(Mock(), thresholds=custom_thresholds)

        self.assertEqual(diagnostics.thresholds["cpu"]["steal"]["warning"], 5)
        self.assertEqual(diagnostics.thresholds["cpu"]["steal"]["critical"], 10)


if __name__ == '__main__':
    unittest.main()
