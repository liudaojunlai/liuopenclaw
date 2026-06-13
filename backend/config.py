from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).parent.resolve()


class Settings(BaseSettings):
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com/v1"
    llm_model: str = "deepseek-chat"
    embedding_api_key: str = ""
    embedding_base_url: str = "https://api.deepseek.com/v1"
    embedding_model: str = "text-embedding-3-small"
    api_port: int = 8002
    api_host: str = "0.0.0.0"
    api_secret_key: str = "dev-secret-key"
    enable_auth: bool = False
    max_shell_timeout: int = 30
    max_python_timeout: int = 60
    memory_compact_threshold: int = 2500
    memory_keep_days: int = 7
    memory_expiry_days: int = 30
    memory_summary_max_tokens: int = 500

    class Config:
        env_file = str(BASE_DIR / ".env")


settings = Settings()
