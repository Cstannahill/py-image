from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal, Optional


class Settings(BaseSettings):
    """Application configuration with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # Application
    app_name: str = "Image Manipulation API"
    app_version: str = "1.0.0"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Image Processing
    max_file_size_mb: int = 50
    max_file_size_bytes: int = max_file_size_mb * 1024 * 1024

    # Quality Settings (defaults)
    default_jpeg_quality: int = 85
    default_webp_quality: int = 80
    default_avif_quality: int = 75
    api_key: Optional[str] = None

    # Enhancement Settings
    model_dir: Optional[str] = None
    max_enhancement_file_size: int = 10 * 1024 * 1024  # 10MB

    # SVG Conversion
    default_svg_dpi: int = 96
    default_svg_scale: float = 1.0

    # CORS
    # Note: For lists in .env, use comma-separated values: ALLOW_ORIGINS=http://localhost:3000,https://example.com
    # Or use JSON format: ALLOW_ORIGINS=["http://localhost:3000","https://example.com"]
    allow_origins: str = "*"  # Single origin or comma-separated
    allow_credentials: bool = True
    allow_methods: str = "*"  # Single method or comma-separated
    allow_headers: str = "*"  # Single header or comma-separated

    @property
    def cors_origins(self) -> list[str]:
        """Parse CORS origins from string to list."""
        if self.allow_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.allow_origins.split(",")]

    @property
    def cors_methods(self) -> list[str]:
        """Parse CORS methods from string to list."""
        if self.allow_methods == "*":
            return ["*"]
        return [method.strip() for method in self.allow_methods.split(",")]

    @property
    def cors_headers(self) -> list[str]:
        """Parse CORS headers from string to list."""
        if self.allow_headers == "*":
            return ["*"]
        return [header.strip() for header in self.allow_headers.split(",")]

    @property
    def is_development(self) -> bool:
        return self.environment == "development"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


# Global settings instance
settings = Settings()
