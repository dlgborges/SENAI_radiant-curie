import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent

# Database configuration
# If DATABASE_URL is not set, use local SQLite database
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL or DATABASE_URL.strip() == "":
    # Local SQLite database file in the project root
    DATABASE_URL = f"sqlite:///{BASE_DIR}/local_analises.db"

# Handle SQLAlchemy dialect compatibility if Neon/Render gives postgres:// instead of postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Upload directory
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "data/uploads")
UPLOAD_DIR = BASE_DIR / UPLOAD_FOLDER
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Application Secret Key
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-12345")

# Application Settings
APP_NAME = "Computer Vision & Speech Analyzer"
LOG_FILE_PATH = BASE_DIR / "logs" / "app.log"
LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
