"""Runtime settings, read from environment variables (prefix ``SDC_``) or a local ``.env``.

Never put secrets in this file or in the repo. In AWS, use IAM roles and Secrets Manager.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SDC_", env_file=".env", extra="ignore")

    aws_region: str = "us-east-1"
    bedrock_model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0"
    # Illustrative USD prices per 1K tokens, used for cost-per-call logging (increment 2.1).
    price_input_per_1k: float = 0.001
    price_output_per_1k: float = 0.005

    knowledge_base_id: str | None = None
    data_dir: Path = PROJECT_ROOT / "data"

    # Agent controls (increment 2.6)
    agent_step_budget: int = 20
    escalation_confidence_threshold: float = 0.6

    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
