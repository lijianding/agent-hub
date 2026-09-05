from typing import Optional
import openai

from src.config.settings import settings
from src.utils.data_sanitizer import assert_safe_for_ai, sanitize_for_ai
from src.utils.sql_rules import DEFAULT_TABLE_HINT_RULE

class AIService:
    def __init__(self):
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
        else:
            print("Warning: OpenAI API key not configured. Using fallback method.")

    def generate_sql(self, prompt: str) -> str:
        """使用 AI 生成 SQL 代码"""
        # All prompt content passes through this single external-AI boundary.
        safe_prompt = sanitize_for_ai(prompt)
        assert_safe_for_ai(safe_prompt)
        try:
            if not settings.OPENAI_API_KEY:
                #  fallback 方法
                return self._fallback_sql_generation(safe_prompt)
            
            # 使用 OpenAI API
            response = openai.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a SQL Server expert. Generate only valid SQL code without any additional explanation."},
                    {"role": "user", "content": safe_prompt}
                ],
                temperature=settings.OPENAI_TEMPERATURE,
                max_tokens=2000
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating SQL with AI: {e}")
            # 回退到 fallback 方法
            return self._fallback_sql_generation(safe_prompt)

    def _fallback_sql_generation(self, prompt: str) -> str:
        """fallback 方法，生成简单的 SQL 代码"""
        # 这里可以实现一个简单的 SQL 生成逻辑
        # 作为示例，返回一个基本的 SELECT 语句
        return """
        CREATE VIEW dbo.SampleView AS
        SELECT * FROM dbo.SampleTable WITH (NOLOCK)
        WHERE 1=1
        """
