from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path

# .env 文件绝对路径（相对于项目根目录）
_ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    # 服务器设置
    HOST: str = "0.0.0.0"
    PORT: int = 8001
    DEBUG: bool = True

    # 数据库设置
    DB_SERVER: str = "localhost"
    DB_PORT: int = 1433
    DB_NAME: str = "your_database"
    DB_USER: str = "sa"
    DB_PASSWORD: str = "your_password"
    DB_ENCRYPT: str = "yes"
    DB_TRUST_SERVER_CERTIFICATE: str = "yes"

    # AI 设置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_TEMPERATURE: float = 0.7

    # 文件路径设置
    UPLOAD_DIR: str = "./uploads"

    # SQL 说明头设置
    SQL_HEADER_AUTHOR: str = "dlj"

    # 验证设置
    VALIDATION_THRESHOLD: float = 0.95

    class Config:
        env_file = str(_ENV_FILE)
        case_sensitive = True

settings = Settings()
