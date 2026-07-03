from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from config.settings import DATABASE_URL
from utils.logger import logger

# Base class for SQLAlchemy Models
Base = declarative_base()

# Configure database engine
# pool_pre_ping=True helps reconnect if Neon database goes to sleep
try:
    if DATABASE_URL.startswith("sqlite"):
        engine = create_engine(
            DATABASE_URL, 
            connect_args={"check_same_thread": False}  # Needed for SQLite in multi-threaded Streamlit
        )
    else:
        engine = create_engine(
            DATABASE_URL, 
            pool_pre_ping=True,
            pool_recycle=3600
        )
except Exception as e:
    logger.error(f"Failed to create database engine for URL: {DATABASE_URL}. Error: {e}")
    raise e

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Context manager for database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_connection() -> bool:
    """Check if connection to the database is healthy."""
    try:
        # Run a quick check
        with engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Database connection health check failed: {e}")
        return False

def init_db():
    """Create all tables in the database if they do not exist."""
    try:
        # Import models so they are registered on Base
        import models.analise
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database tables: {e}")
        raise e
