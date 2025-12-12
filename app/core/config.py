"""Core configuration management for FinDocExtract."""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "FinDocMind"
    app_version: str = "1.0.0"
    debug: bool = Field(default=True, alias="DEBUG")
    log_level: str = "INFO"
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./findocmind.db"
    
    # AI Configuration
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    agentic_model_name: str = Field(default="openai:gpt-4o-mini", alias="AGENTIC_MODEL_NAME")
    
    # Security
    secret_key: str = Field(default="dev-secret-key-change-in-production", alias="SECRET_KEY")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # File Upload
    max_file_size_mb: int = 50
    allowed_extensions: str = "pdf,csv,xlsx,xls"
    upload_dir: str = "./data/uploads"
    temp_dir: str = "./data/temp"
    
    # Processing
    max_concurrent_documents: int = 5
    default_field_count: int = 10
    enable_auto_field_generation: bool = True
    
    # Optional Services
    jina_api_key: Optional[str] = None
    storage_type: str = "local"
    s3_bucket: Optional[str] = None
    s3_region: Optional[str] = None
    s3_access_key: Optional[str] = None
    s3_secret_key: Optional[str] = None
    logfire_token: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def allowed_extensions_list(self) -> list:
        """Get allowed file extensions as a list."""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024
    
    def ensure_directories(self):
        """Ensure upload and temp directories exist."""
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)


# Global settings instance
settings = Settings()
settings.ensure_directories()
