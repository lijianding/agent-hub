"""
5xHIS SQL Server 查询分析模块

功能：
- 安全查询执行（只读、TOP限制、超时控制）
- 数据筛选、聚合统计、字段关联
- 勾稽校验查询
- 差异分析查询
- 结果脱敏处理
"""

import os
import re
import yaml
import logging
import time
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

from db_connection import get_manager, DatabaseConnectionManager


@dataclass
class QueryResult:
    """查询结果"""
    success: bool
    message: str
    rows: List[Dict] = None
    row_count: int = 0
    columns: List[str] = None
    execution_time: float = 0
    query_hash: str = ''


@dataclass
class AnalysisResult:
    """分析结果"""
    success: bool
    message: str
    data: List[Dict] = None
    diff_count: int = 0
    diff_total: float = 0
    diff_samples: List[Dict] = None


class QueryAnalyzer:
    """查询分析器"""
    
    # 禁止的 SQL 操作
    FORBIDDEN_OPERATIONS = [
        'INSERT', 'UPDATE', 'DELETE', 'MERGE', 'TRUNCATE',
        'CREATE', 'ALTER', 'DROP', 'GRANT', 'DENY', 'REVOKE',
        'EXEC', 'EXECUTE', 'xp_cmdshell', 'OPENROWSET', 'OPENDATASOURCE',
        'DBCC', 'BACKUP', 'RESTORE',
    ]
    
    def __init__(self, manager: Optional[DatabaseConnectionManager] = None):
        self.manager = manager or get_manager()
        self.config = self.manager.config
        self._logger = logging.getLogger('query_analyzer')
    
    def validate_query(self, sql: str) -> Tuple[bool, str]:
        """验证查询安全性"""
        sql_upper = sql.upper().strip()
        
        # 检查禁止操作
        for op in self.FORBIDDEN_OPERATIONS:
            if re.search(r'\b' + op + r'\b', sql_upper):
                return False, f"禁止执行 {op} 操作"
        
        # 必须是 SELECT
        if not sql_upper.startswith('SELECT'):
            return False, "仅允许 SELECT 查询"
        
        # 检查 TOP 限制
        if not re.search(r'\bTOP\b', sql_upper):
            return False, f"查询必须包含 TOP 限制（最大 {self.config.max_top})"
        
        # 检查 WHERE 条件
        if not re.search(r'\bWHERE\b', sql_upper):
            return False, "查询必须包含 WHERE 条件"
        
        return True, "查询验证通过"
    
    def _apply_defaults(self, sql: str, top: Optional[int] = None) -> str:
        """应用默认配置"""
        # 添加锁超时设置
        lock_timeout = f"SET LOCK_TIMEOUT {self.config.lock_timeout};"
        
        # 添加隔离级别
        isolation = f"SET TRANSACTION ISOLATION LEVEL {self.config.default_isolation_level};"
        
        # 确保使用 NOLOCK（如果配置要求）
        if 'WITH (NOLOCK)' not in sql.upper() and self.config.default_table_hint:
            # 在表名后添加 WITH (NOLOCK) 提示
            # 注意：这是简化处理，复杂查询可能需要手动添加
            pass
        
        return f"{lock_timeout}\n{isolation}\n{sql}"
    
    def execute_query(
        self,
        sql: str,
        top: Optional[int] = None,
        timeout: Optional[int] = None,
        skip_validation: bool = False,
    ) -> QueryResult:
        """执行查询"""
        
        # 安全验证
        if not skip_validation:
            valid, msg = self.validate_query(sql)
            if not valid:
                return QueryResult(success=False, message=msg)
        
        # 应用默认配置
        full_sql = self._apply_defaults(sql, top)
        
        start_time = time.time()
        
        try:
            with self.manager.connection() as conn:
                cursor = conn.cursor()
                
                # 设置超时
                if timeout:
                    cursor.timeout = timeout
                else:
                    cursor.timeout = self.config.query_timeout
                
                # 执行查询
                cursor.execute(full_sql)
                
                # 获取结果
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = []
                row_count = 0
                
                for row in cursor:
                    row_dict = dict(zip(columns, row))
                    rows.append(row_dict)
                    row_count += 1
                
                execution_time = time.time() - start_time
                
                self._logger.info(f"查询执行成功: rows={row_count}, time={execution_time:.2f}s")
                
                return QueryResult(
                    success=True,
                    message="查询执行成功",
                    rows=rows,
                    row_count=row_count,
                    columns=columns,
                    execution_time=execution_time,
                    query_hash=hash(sql),
                )
                
        except Exception as e:
            execution_time = time.time() - start_time
            self._logger.error(f"查询执行失败: {e}")
            return QueryResult(
                success=False,
                message=f"查询执行失败: {e}",
                execution_time=execution_time,
            )
    
    def execute_safe_query(
        self,
        sql: str,
        require_confirmation: bool = True,
    ) -> QueryResult:
        """执行安全查询（强制用户确认）"""
        
        if require_confirmation and self.config.readonly_only:
            # 输出查询风险评估
            self._print_risk_assessment(sql)
            
            # 等待用户确认（实际执行时需要用户输入）
            # 这里返回提示信息，实际执行由用户决定
            return QueryResult(
                success=False,
                message="等待用户确认执行",
            )
        
        return self.execute_query(sql)
    
    def _print_risk_assessment(self, sql: str) -> None:
        """输出查询风险评估"""
        assessment = self.get_query_risk_assessment(sql)
        print("\n=== 查询风险评估 ===")
        for key, value in assessment.items():
            print(f"{key}: {value}")
        print("\n请在确认风险后手动执行查询。")
    
    def get_query_risk_assessment(self, sql: str) -> Dict[str, str]:
        """获取查询风险评估"""
        sql_upper = sql.upper()
        
        # 检测涉及表
        tables = self._extract_tables(sql)
        
        # 检测是否为大表
        large_tables = self.config.large_tables if hasattr(self.config, 'large_tables') else []
        is_large = any(t.upper() in large_tables for t in tables)
        
        # 检测 JOIN
        has_join = 'JOIN' in sql_upper
        
        # 检测聚合
        has_aggregation = any(kw in sql_upper for kw in ['SUM', 'COUNT', 'GROUP', 'AVG', 'MAX', 'MIN'])
        
        # 检测时间范围
        has_time_range = any(kw in sql_upper for kw in ['BETWEEN', '>=', '<=', 'sfrq', 'jsrq', 'djrq'])
        
        risk_level = "低"
        if is_large and not has_time_range:
            risk_level = "高"
        elif has_join or has_aggregation:
            risk_level = "中"
        
        return {
            "查询目的": "数据分析",
            "涉及表": ", ".join(tables),
            "是否大表": "是" if is_large else "否",
            "是否包含 JOIN": "是" if has_join else "否",
            "是否包含聚合": "是" if has_aggregation else "否",
            "是否有时间范围": "是" if has_time_range else "否",
            "风险等级": risk_level,
            "是否建议执行": "是" if risk_level in ["低", "中"] else "需要DBA审核",
        }
    
    def _extract_tables(self, sql: str) -> List[str]:
        """提取查询涉及的表名"""
        # 简化的表名提取
        tables = []
        
        # FROM 子句
        from_match = re.findall(r'\bFROM\s+(\w+)', sql.upper())
        tables.extend(from_match)
        
        # JOIN 子句
        join_match = re.findall(r'\bJOIN\s+(\w+)', sql.upper())
        tables.extend(join_match)
        
        return tables
    
    def apply_masking(self, rows: List[Dict], columns: List[str]) -> List[Dict]:
        """应用脱敏规则"""
        if not self.config or not hasattr(self.config, 'masking'):
            return rows
        
        # 加载脱敏规则
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'config', 'database.local.yaml'
        )
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                raw = yaml.safe_load(f)
            masking_config = raw.get('masking', {})
        else:
            masking_config = {}
        
        if not masking_config.get('enabled', False):
            return rows
        
        sensitive_fields = masking_config.get('sensitive_fields', [])
        
        for row in rows:
            for col in columns:
                col_lower = col.lower()
                for sensitive in sensitive_fields:
                    if sensitive.replace('_', '') in col_lower.replace('_', '').lower():
                        # 应用脱敏
                        value = str(row.get(col, ''))
                        if len(value) > 8:
                            row[col] = value[:3] + '****' + value[-4:]
        
        return rows
    
    # === 勾稽校验查询 ===
    
    def check_master_detail_mz(
        self,
        start_date: str,
        end_date: str,
        top: int = 100,
    ) -> AnalysisResult:
        """门诊结算主明细勾稽校验"""
        
        sql = f"""
SELECT TOP ({top})
    js.sjh AS 结算收据号,
    js.hzxm AS 患者姓名,
    js.sfrq AS 收费日期,
    js.zje AS 结算总金额,
    mx.mxje AS 明细汇总金额,
    js.zje - mx.mxje AS 差异金额,
    CASE
        WHEN mx.mxje IS NULL THEN '明细缺失'
        WHEN ABS(js.zje - mx.mxje) < 0.02 THEN '舍入差异'
        ELSE '金额不一致'
    END AS 原因判断
FROM
    SF_BRJSK js WITH (NOLOCK)
    LEFT JOIN (
        SELECT sjh, SUM(xmje) AS mxje
        FROM SF_BRJSMXK WITH (NOLOCK)
        GROUP BY sjh
    ) mx ON js.sjh = mx.sjh
WHERE
    js.sfrq BETWEEN '{start_date}' AND '{end_date}'
    AND js.jlzt = 0
    AND ABS(js.zje - mx.mxje) > 0.01
ORDER BY
    ABS(js.zje - mx.mxje) DESC
"""
        
        result = self.execute_query(sql)
        
        if result.success:
            diff_count = result.row_count
            diff_total = sum(abs(r.get('差异金额', 0) or 0) for r in result.rows)
            
            return AnalysisResult(
                success=True,
                message="勾稽校验完成",
                data=result.rows,
                diff_count=diff_count,
                diff_total=diff_total,
                diff_samples=result.rows[:10] if result.rows else [],
            )
        
        return AnalysisResult(
            success=False,
            message=result.message,
        )
    
    def check_master_detail_zy(
        self,
        start_date: str,
        end_date: str,
        top: int = 100,
    ) -> AnalysisResult:
        """住院结算主明细勾稽校验"""
        
        sql = f"""
SELECT TOP ({top})
    js.syxh AS 首页序号,
    js.hzxm AS 患者姓名,
    js.jsrq AS 结算日期,
    js.zje AS 结算总金额,
    fy.fyje AS 费用汇总,
    js.zje - fy.fyje AS 差异金额,
    fy.fy_count AS 费用笔数,
    CASE
        WHEN fy.fy_count = 0 THEN '费用明细缺失'
        WHEN ABS(js.zje - fy.fyje) < 0.02 THEN '舍入差异'
        ELSE '费用金额不一致'
    END AS 原因判断
FROM
    ZY_BRJSK js WITH (NOLOCK)
    LEFT JOIN (
        SELECT syxh, SUM(zje) AS fyje, COUNT(*) AS fy_count
        FROM ZY_BRFYMXK WITH (NOLOCK)
        WHERE jszt = 1 AND jlzt = 0
        GROUP BY syxh
    ) fy ON js.syxh = fy.syxh
WHERE
    js.jsrq BETWEEN '{start_date}' AND '{end_date}'
    AND js.jlzt = 0
    AND ABS(js.zje - fy.fyje) > 0.01
ORDER BY
    ABS(js.zje - fy.fyje) DESC
"""
        
        result = self.execute_query(sql)
        
        if result.success:
            diff_count = result.row_count
            diff_total = sum(abs(r.get('差异金额', 0) or 0) for r in result.rows)
            
            return AnalysisResult(
                success=True,
                message="勾稽校验完成",
                data=result.rows,
                diff_count=diff_count,
                diff_total=diff_total,
                diff_samples=result.rows[:10] if result.rows else [],
            )
        
        return AnalysisResult(
            success=False,
            message=result.message,
        )
    
    def check_his_yibao_mz(
        self,
        start_date: str,
        end_date: str,
        top: int = 100,
    ) -> AnalysisResult:
        """门诊 HIS 与医保金额勾稽"""
        
        sql = f"""
SELECT TOP ({top})
    his.sjh AS HIS结算号,
    yb.mdtrt_id AS 医保就诊ID,
    his.hiszje AS HIS总金额,
    yb.medfee_sumamt AS 医保医疗费总额,
    his.grzhzc AS HIS个人账户,
    yb.acct_pay AS 医保个人账户,
    his.grxjzc AS HIS个人现金,
    yb.psn_cash_pay AS 医保个人现金,
    ABS(his.hiszje - yb.medfee_sumamt) AS 总金额差异,
    ABS(his.grzhzc - yb.acct_pay) AS 账户差异,
    CASE
        WHEN ABS(his.hiszje - yb.medfee_sumamt) > 0.01 THEN '总金额不一致'
        WHEN ABS(his.grzhzc - yb.acct_pay) > 0.01 THEN '账户不一致'
        ELSE '其他差异'
    END AS 主要差异项
FROM
    VW_MZBRJSK his WITH (NOLOCK)
    INNER JOIN VW_GZXYB_MZJSXXJLK yb WITH (NOLOCK)
        ON his.jzid = yb.mdtrt_id AND his.rybh = yb.psn_no
WHERE
    his.sfrq BETWEEN '{start_date}' AND '{end_date}'
    AND his.ybjszt = 2
    AND (ABS(his.hiszje - yb.medfee_sumamt) > 0.01
         OR ABS(his.grzhzc - yb.acct_pay) > 0.01)
ORDER BY
    ABS(his.hiszje - yb.medfee_sumamt) DESC
"""
        
        result = self.execute_query(sql)
        
        if result.success:
            return AnalysisResult(
                success=True,
                message="HIS-医保勾稽完成",
                data=result.rows,
                diff_count=result.row_count,
                diff_samples=result.rows[:10] if result.rows else [],
            )
        
        return AnalysisResult(
            success=False,
            message=result.message,
        )
    
    # === 数据筛选查询 ===
    
    def filter_by_date_range(
        self,
        table: str,
        date_field: str,
        start_date: str,
        end_date: str,
        fields: List[str] = None,
        top: int = 500,
        additional_filter: str = None,
    ) -> QueryResult:
        """按日期范围筛选数据"""
        
        if fields:
            field_list = ", ".join(fields)
        else:
            field_list = "*"
        
        where_clause = f"{date_field} BETWEEN '{start_date}' AND '{end_date}'"
        if additional_filter:
            where_clause += f" AND {additional_filter}"
        
        sql = f"""
SELECT TOP ({top})
    {field_list}
FROM
    {table} WITH (NOLOCK)
WHERE
    {where_clause}
ORDER BY
    {date_field} DESC
"""
        
        return self.execute_query(sql)
    
    def aggregate_by_field(
        self,
        table: str,
        group_field: str,
        sum_field: str,
        start_date: str,
        end_date: str,
        date_field: str,
        top: int = 100,
    ) -> QueryResult:
        """按字段聚合统计"""
        
        sql = f"""
SELECT TOP ({top})
    {group_field} AS 分组字段,
    COUNT(*) AS 记录数,
    SUM({sum_field}) AS 金额合计,
    AVG({sum_field}) AS 平均金额,
    MAX({sum_field}) AS 最大金额,
    MIN({sum_field}) AS 最小金额
FROM
    {table} WITH (NOLOCK)
WHERE
    {date_field} BETWEEN '{start_date}' AND '{end_date}'
GROUP BY
    {group_field}
ORDER BY
    SUM({sum_field}) DESC
"""
        
        return self.execute_query(sql)
    
    def join_tables(
        self,
        table_a: str,
        table_b: str,
        join_field_a: str,
        join_field_b: str,
        fields_a: List[str],
        fields_b: List[str],
        start_date: str,
        end_date: str,
        date_field: str,
        join_type: str = "INNER",
        top: int = 100,
    ) -> QueryResult:
        """关联查询"""
        
        fields_list_a = ", ".join([f"a.{f}" for f in fields_a])
        fields_list_b = ", ".join([f"b.{f}" for f in fields_b])
        
        sql = f"""
SELECT TOP ({top})
    {fields_list_a},
    {fields_list_b}
FROM
    {table_a} a WITH (NOLOCK)
    {join_type} JOIN {table_b} b WITH (NOLOCK)
        ON a.{join_field_a} = b.{join_field_b}
WHERE
    a.{date_field} BETWEEN '{start_date}' AND '{end_date}'
ORDER BY
    a.{date_field} DESC
"""
        
        return self.execute_query(sql)


# === 工具函数 ===

def format_result(result: QueryResult, format_type: str = 'table') -> str:
    """格式化查询结果"""
    if not result.success:
        return f"查询失败: {result.message}"
    
    if format_type == 'table':
        if not result.rows:
            return "无结果"
        
        # 表头
        header = "| " + " | ".join(result.columns) + " |"
        separator = "|" + "|".join(["-" * (len(c) + 2) for c in result.columns]) + "|"
        
        # 数据行
        lines = [header, separator]
        for row in result.rows[:20]:  # 最多显示20行
            values = [str(row.get(c, ''))[:30] for c in result.columns]
            lines.append("| " + " | ".join(values) + " |")
        
        lines.append(f"\n共 {result.row_count} 行，执行时间 {result.execution_time:.2f}s")
        
        return "\n".join(lines)
    
    elif format_type == 'json':
        import json
        return json.dumps({
            'success': result.success,
            'row_count': result.row_count,
            'execution_time': result.execution_time,
            'rows': result.rows[:20] if result.rows else [],
        }, indent=2, ensure_ascii=False)
    
    return str(result.rows[:20] if result.rows else [])


if __name__ == '__main__':
    # 测试查询分析器
    analyzer = QueryAnalyzer()
    
    # 显示风险评估示例
    test_sql = """
    SELECT TOP 100
        js.sjh, js.hzxm, js.zje
    FROM
        SF_BRJSK js WITH (NOLOCK)
    WHERE
        js.sfrq BETWEEN '2026-01-01' AND '2026-01-31'
    """
    
    print(format_result(analyzer.get_query_risk_assessment(test_sql)))
