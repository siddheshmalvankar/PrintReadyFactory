"""Configuration management for PrintReady Factory"""

from typing import Literal
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
from functools import lru_cache


class LLMConfig(BaseSettings):
    """LLM Provider Configuration"""
    provider: Literal["openai", "anthropic", "gemini", "ollama", "local"] = "gemini"
    model: str = "gemini-3.5-flash"
    temperature: float = 0.7
    max_tokens: int = 4096
    api_key: str | None = None
    api_base: str | None = None
    timeout: int = 60
    openai_model: str = "gpt-4o-mini"
    anthropic_model: str = "claude-3-5-sonnet-20241022"
    gemini_model: str = "gemini-3.5-flash"
    ollama_model: str = "llama3:8b"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    gemini_api_key: str | None = None

    class Config:
        env_file = ".env"
        env_prefix = "LLM_"
        extra = "ignore"


class StorageConfig(BaseSettings):
    """Storage Configuration"""
    backend: Literal["s3", "r2", "azure", "gcs", "minio", "local"] = "local"
    
    # AWS S3 / Cloudflare R2
    bucket_name: str = "printready-output"
    aws_region: str = "us-east-1"
    aws_access_key: str | None = None
    aws_secret_key: str | None = None
    
    # Azure Blob
    azure_connection_string: str | None = None
    
    # Google Cloud Storage
    gcs_project_id: str | None = None
    gcs_credentials_path: str | None = None
    
    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    
    # Local
    local_path: str = "./output"

    class Config:
        env_file = ".env"
        env_prefix = "STORAGE_"
        extra = "ignore"


class PipelineConfig(BaseSettings):
    """Pipeline Configuration"""
    max_workers: int = 4
    batch_size: int = 10
    retry_attempts: int = 3
    retry_delay: int = 5
    timeout: int = 300
    enable_tracing: bool = True
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    class Config:
        env_file = ".env"
        env_prefix = "PIPELINE_"
        extra = "ignore"


class PDFConfig(BaseSettings):
    """PDF Generation Configuration"""
    dpi: int = 300
    page_size: Literal["A4", "Letter"] = "A4"
    margin_top: float = 0.5  # inches
    margin_bottom: float = 0.5
    margin_left: float = 0.75
    margin_right: float = 0.75
    compression: bool = True
    embed_fonts: bool = True
    quality_threshold: float = 0.85

    class Config:
        env_file = ".env"
        env_prefix = "PDF_"
        extra = "ignore"


class ContentConfig(BaseSettings):
    """Content Generation Configuration"""
    avoid_hallucination: bool = True
    avoid_controversial: bool = True
    avoid_political_religious: bool = True
    min_uniqueness_score: float = 0.85
    enable_fact_checking: bool = False

    class Config:
        env_file = ".env"
        env_prefix = "CONTENT_"
        extra = "ignore"


class Settings(BaseSettings):
    """Main Settings Configuration"""
    app_name: str = "PrintReady AI Factory"
    app_version: str = "0.1.0"
    debug: bool = False
    
    llm: LLMConfig = Field(default_factory=LLMConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    pipeline: PipelineConfig = Field(default_factory=PipelineConfig)
    pdf: PDFConfig = Field(default_factory=PDFConfig)
    content: ContentConfig = Field(default_factory=ContentConfig)

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug_flag(cls, value):
        """Accept common deployment mode strings from ambient DEBUG variables."""
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "prod", "production", "off"}:
                return False
            if normalized in {"debug", "dev", "development", "on"}:
                return True
        return value

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
