"""
Configuration management for TMS Backend
"""
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Environment
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = ENVIRONMENT == "development"

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///tms.sqlite")

# JWT
JWT_SECRET = os.getenv("JWT_SECRET", "your_secret_key_here_change_in_production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "12"))

# Server
SERVER_HOST = os.getenv("SERVER_HOST", "localhost")
SERVER_PORT = int(os.getenv("SERVER_PORT", "4000"))
API_PREFIX = "/api/v1"

# CORS
CORS_ORIGINS = ["*"] if DEBUG else os.getenv("CORS_ORIGINS", "localhost").split(",")

# ML Service
ML_SERVICE_BASE_URL = os.getenv("ML_SERVICE_BASE_URL", "http://localhost:5000")
ML_SERVICE_TIMEOUT = int(os.getenv("ML_SERVICE_TIMEOUT", "30"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG" if DEBUG else "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/tms.log")

# Rate limiting
ENABLE_RATE_LIMITING = ENVIRONMENT != "development"
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW", "60"))

# OCR
OCR_ENABLED = os.getenv("OCR_ENABLED", "false").lower() == "true"


def setup_logging():
    """Setup application logging"""
    log_path = Path(LOG_FILE)
    if not log_path.is_absolute():
        log_path = Path(__file__).parent / log_path
    
    log_dir = log_path.parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    resolved_path = str(log_path.resolve())
    
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(resolved_path),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger("tms")


logger = setup_logging()
