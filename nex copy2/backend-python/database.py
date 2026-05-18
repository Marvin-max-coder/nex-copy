from sqlalchemy import create_engine, pool, event, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool
from config import settings, logger
import time

# Configure engine with retry logic and better pooling
try:
    logger.info("Connecting to SQLite database")
    
    engine = create_engine(
        settings.database_url,
        echo=settings.db_echo,
        connect_args={"check_same_thread": False}
    )
    
    # Test connection
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        logger.info("Database connection successful")
    
except Exception as e:
    logger.error(f"Failed to connect to database: {str(e)}")
    raise


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """
    Dependency for FastAPI to get database session.
    Ensures proper connection cleanup after request.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()
