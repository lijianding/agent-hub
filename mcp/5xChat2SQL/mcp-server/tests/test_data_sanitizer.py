from src.utils.data_sanitizer import assert_safe_for_ai, sanitize_for_ai
from src.services.ai_service import AIService


def test_sanitizes_personal_data_and_credentials():
    raw = (
        "姓名：张三，手机：13812345678，邮箱：person@example.com，"
        "地址：某省某市某区1号，密码=Secret123，服务器=192.168.1.10:1433"
    )
    safe = sanitize_for_ai(raw)
    assert "张三" not in safe
    assert "13812345678" not in safe
    assert "person@example.com" not in safe
    assert "Secret123" not in safe
    assert "192.168.1.10" not in safe
    assert_safe_for_ai(safe)


def test_preserves_schema_names():
    safe = sanitize_for_ai("SELECT * FROM ZY_BRSYK WHERE syxh = @syxh")
    assert "ZY_BRSYK" in safe
    assert_safe_for_ai(safe)


def test_fallback_sql_uses_nolock_for_read_only_table_access():
    sql = AIService()._fallback_sql_generation("生成只读视图")

    assert "FROM dbo.SampleTable WITH (NOLOCK)" in sql
