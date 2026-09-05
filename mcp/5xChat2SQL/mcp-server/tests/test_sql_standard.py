from src.utils.sql_header import inject_sql_header
from src.utils.sql_standard import SQL_DOCUMENTATION_RULES, validate_sql_standard
from src.utils.sql_rules import DEFAULT_DICT_MAPPING_RULE, DEFAULT_QUERY_ROUTING_RULE
from src.api.endpoints.query import QueryRequest, execute_query


def _documented_sql() -> str:
    return """CREATE PROCEDURE dbo.usp_demo
    @flag VARCHAR(1)
AS
BEGIN
    SELECT
        a.id AS [id], -- 主键；字符型(30)；非代码；必填
        CASE WHEN a.flag = '1' THEN '是' ELSE '否' END AS [flag_name] -- 状态名称；字符型(10)；7.241 字典通用标志（dic_flag）；0=否；1=是；代码；必填
    FROM dbo.demo a WITH (NOLOCK);
END"""


def test_header_is_inserted_after_as_and_is_idempotent():
    first = inject_sql_header(
        _documented_sql(),
        name="dbo.usp_demo",
        description="测试过程",
        parameters="@flag varchar(1) -- 状态",
        author="dlj",
    )
    second = inject_sql_header(
        first,
        name="dbo.usp_demo",
        description="测试过程",
        parameters="@flag varchar(1) -- 状态",
        author="dlj",
    )

    assert second.count("[创建时间]") == 1
    assert second.index("AS") < second.index("[创建时间]") < second.index("BEGIN")
    assert "[调用的存储过程] 无" in second
    assert "[调用实例] EXEC dbo.usp_demo @flag" in second


def test_validator_accepts_complete_standard_sql():
    sql = inject_sql_header(
        _documented_sql(),
        name="dbo.usp_demo",
        description="测试过程",
        parameters="@flag varchar(1) -- 状态",
    )
    assert validate_sql_standard(sql) == []


def test_documentation_rules_prefer_direct_simple_sql():
    assert "优先采用最直接、最短、最容易维护的 SQL" in SQL_DOCUMENTATION_RULES
    assert "尽量不使用嵌套查询" in SQL_DOCUMENTATION_RULES
    assert "禁止通过 EXEC/EXECUTE" in SQL_DOCUMENTATION_RULES


def test_default_route_and_dictionary_rules_are_explicit():
    expected_route_fragments = [
        "VW_GHZDK -> VW_MZBRJSK -> VW_MZBRJSMXK",
        "VW_MZBRJSK -> VW_MZCFK -> VW_MZCFMXK",
        "VW_MZBRJSK -> VW_MZJEMXK",
        "ZY_BRJSK -> VW_BRFYMXK",
        "ZY_BRSYK -> ZY_BRZDQK",
        "ZYB_BRYJK -> ZY_BRSYK -> ZY_BQDMK",
        "ZYB_BRYJK.lrrq",
        "jlzt IN (0,1) AND jszt = 0",
        "ROUND(jje,2) - CASE WHEN jje = 0 THEN ROUND(dje,2) ELSE 0 END",
    ]
    for route_fragment in expected_route_fragments:
        assert route_fragment in DEFAULT_QUERY_ROUTING_RULE
    assert "核对对象定义和 sys.columns" in DEFAULT_QUERY_ROUTING_RULE
    assert "在生成 SQL 的注释中说明原因" in DEFAULT_QUERY_ROUTING_RULE
    assert "fun_GetStrDictCode" in DEFAULT_DICT_MAPPING_RULE
    assert "禁止在业务查询中直接 JOIN API_DICT_JCZDDYK/API_DICT_JCZD" in DEFAULT_DICT_MAPPING_RULE


def test_validator_rejects_missing_output_comment():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT a.id AS [id]
        FROM dbo.demo a WITH (NOLOCK)""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("输出字段注释不完整" in error for error in errors)


def test_validator_checks_single_line_view():
    errors = validate_sql_standard("CREATE VIEW dbo.v_demo AS SELECT 1 AS result")
    assert any("标准说明头" in error for error in errors)
    assert any("输出字段注释不完整" in error for error in errors)


def test_validator_rejects_case_without_dictionary_values():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT CASE WHEN a.flag='1' THEN '是' ELSE '否' END AS [flag_name] -- 状态；字符型(10)；dic_flag；代码；必填
        FROM dbo.demo a WITH (NOLOCK)""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("CASE 字典字段缺少值域内容" in error for error in errors)


def test_validator_accepts_calculated_case_without_value_domain():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT CASE WHEN a.score >= 60 THEN '通过' ELSE '未通过' END AS [result] -- 计算结果；字符型(10)；非代码；非必填
        FROM dbo.demo a WITH (NOLOCK)""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    assert validate_sql_standard(sql) == []


def test_called_procedure_is_discovered_automatically():
    sql = inject_sql_header(
        """CREATE PROCEDURE dbo.usp_parent AS
        BEGIN
            -- 嵌套调用依据：保留原逻辑
            EXEC dbo.usp_child @id = 1;
            SELECT 1 AS [ok] -- 成功标志；数值型；非代码；必填
        END""",
        name="dbo.usp_parent",
        description="父过程",
        parameters="无",
    )
    assert "[调用的存储过程] dbo.usp_child" in sql


def test_validator_rejects_legacy_source_or_constant_tag():
    for tag in ("[业务表直查:dbo.demo] ", "[dbo.demo.id] ", "[常量] "):
        sql = inject_sql_header(
            f"""CREATE VIEW dbo.v_demo AS
            SELECT NULL AS [memo] -- {tag}备注；字符型(100)；非代码；非必填""",
            name="dbo.v_demo",
            obj_type="视图",
            description="测试视图",
            parameters="无",
        )
        errors = validate_sql_standard(sql)
        assert any("禁止添加来源、统计口径、计算字段或常量标签" in error for error in errors)


def test_validator_rejects_labeled_output_comment():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT NULL AS [memo] -- 字段含义：备注；数据类型：字符型(100)；值域名称：无；非代码；非必填""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("禁止写字段含义、数据类型、值域名称等标签" in error for error in errors)


def test_validator_rejects_empty_value_domain_placeholder():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT NULL AS [memo] -- 备注；字符型(100)；无；非代码；非必填""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("必须省略值域项" in error for error in errors)


def test_validator_accepts_explicit_constant_output_without_tag():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT
            NULL AS [memo], -- 备注；字符型(100)；非代码；非必填
            '' AS [code] -- 代码；字符型(10)；代码；非必填""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    assert validate_sql_standard(sql) == []


def test_validator_rejects_nested_procedure_without_basis_marker():
    sql = inject_sql_header(
        """CREATE PROCEDURE dbo.usp_parent AS
        BEGIN
            EXEC dbo.usp_child @id = 1;
            SELECT 1 AS [ok] -- 成功标志；数值型；非代码；必填
        END""",
        name="dbo.usp_parent",
        description="父过程",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("默认禁止嵌套调用" in error for error in errors)


def test_validator_accepts_nested_procedure_with_explicit_basis_marker():
    sql = inject_sql_header(
        """CREATE PROCEDURE dbo.usp_parent AS
        BEGIN
            -- 嵌套调用依据：明确要求
            INSERT INTO #result EXEC dbo.usp_child @id = 1;
            SELECT 1 AS [ok] -- 成功标志；数值型；非代码；必填
        END""",
        name="dbo.usp_parent",
        description="父过程",
        parameters="无",
    )
    assert validate_sql_standard(sql) == []


def test_validator_rejects_lowercase_sql_tokens():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        select NULL AS [memo] -- 备注；字符型(100)；非代码；非必填""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("必须大写" in error and "select" in error for error in errors)


def test_validator_rejects_lowercase_standard_function_and_datepart():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
        SELECT datediff(year, a.birth_date, GETDATE()) AS [age] -- 年龄；数值型；非代码；非必填
        FROM dbo.demo a WITH (NOLOCK)""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("datediff" in error and "year" in error for error in errors)


def test_validator_rejects_tabs_nonstandard_indent_and_trailing_spaces():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS
\tSELECT
  NULL AS [memo] -- 备注；字符型(100)；非代码；非必填  """,
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("禁止使用 Tab" in error for error in errors)
    assert any("4 个空格的整数倍" in error for error in errors)
    assert any("行尾空格" in error for error in errors)


def test_validator_rejects_consecutive_blank_lines():
    sql = inject_sql_header(
        """CREATE VIEW dbo.v_demo AS


        SELECT NULL AS [memo] -- 备注；字符型(100)；非代码；非必填""",
        name="dbo.v_demo",
        obj_type="视图",
        description="测试视图",
        parameters="无",
    )
    errors = validate_sql_standard(sql)
    assert any("连续空行" in error for error in errors)


def test_query_endpoint_rejects_nonstandard_ddl_before_database_access():
    response = execute_query(
        QueryRequest(sql="CREATE VIEW dbo.v_demo AS SELECT 1 AS result")
    )
    assert response.success is False
    assert "未执行" in response.message
    assert "标准说明头" in response.error
