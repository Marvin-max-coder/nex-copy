import os
import logging
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Literal
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get environment
_environment = os.getenv("ENVIRONMENT", "development")


class Settings(BaseSettings):
    """Application configuration with environment-based settings"""
    
    # Environment
    environment: Literal["development", "testing", "production"] = _environment
    
    # Database - SQLite
    db_echo: bool = os.getenv("DB_ECHO", "false").lower() == "true"
    
    @property
    def database_url(self) -> str:
        """Generate SQLite connection URL"""
        db_path = Path(__file__).parent / "tms.sqlite"
        return f"sqlite:///{db_path.resolve()}"
    
    # JWT
    jwt_secret: str = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_hours: int = int(os.getenv("JWT_EXPIRATION_HOURS", "12"))
    jwt_refresh_token_expire_days: int = int(os.getenv("JWT_REFRESH_EXPIRATION_DAYS", "7"))
    
    # Server
    debug: bool = _environment == "development"
    host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    port: int = int(os.getenv("SERVER_PORT", "3000"))
    api_prefix: str = "/api/v1"
    
    # Security
    algorithm: str = "bcrypt"
    
    # ML Service
    ml_service_base_url: str = os.getenv("ML_SERVICE_BASE_URL", "http://localhost:8000")
    ml_service_timeout: int = int(os.getenv("ML_SERVICE_TIMEOUT", "30"))
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO" if _environment == "production" else "DEBUG")
    log_file: str = os.getenv("LOG_FILE", "logs/tms.log")
    
    # Rate limiting
    enable_rate_limiting: bool = _environment != "development"
    rate_limit_requests: int = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    rate_limit_window_seconds: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))
    
    @property
    def cors_origins(self) -> list:
        """Get CORS origins from environment"""
        if self.environment == "development":
            return ["*"]
        origins = os.getenv("CORS_ORIGINS", "localhost")
        return [s.strip() for s in origins.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


# Initialize settings
settings = Settings()

# Configure logging
def setup_logging():
    """Setup application logging"""
    log_path = Path(settings.log_file)
    if not log_path.is_absolute():
        log_path = Path(__file__).parent / log_path
        
    log_dir = log_path.parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    resolved_path = str(log_path.resolve())
    
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(resolved_path),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger("tms")


logger = setup_logging()
