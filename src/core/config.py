from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "Ingénierie Publique - Assistant Agentique"
    app_version: str = "0.1.0"
    debug: bool = True

    openrouter_api_key: str = Field(default="", alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    model_code: str = "anthropic/claude-3.5-sonnet"
    model_text: str = "openai/gpt-4o"
    model_vision: str = "openai/gpt-4o"

    tesseract_cmd: Optional[str] = None

    data_dir: Path = Path("./data")
    upload_dir: Path = Path("./data/uploads")
    output_dir: Path = Path("./data/outputs")

    class Config:
        env_file = "config/.env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()

settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.output_dir.mkdir(parents=True, exist_ok=True)