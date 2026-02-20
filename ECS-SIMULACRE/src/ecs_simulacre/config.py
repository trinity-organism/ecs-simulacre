from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "change_me"

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "ecs_simulacre_memory"

    research_provider: str = "gemini_cli"
    structure_provider: str = "claude_code_cli"

    gemini_cli_template: str = "gemini -p {prompt}"
    claude_cli_template: str = "claude -p {prompt}"

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""

    log_level: str = "INFO"
    embedding_size: int = 256
    enforce_intent_translation: bool = True
    intent_uncertainty_threshold: float = 0.65


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
