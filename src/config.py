import os
from pathlib import Path
from urllib.parse import quote_plus
from dotenv import load_dotenv


# Project root directory detector
BASE_DIR = Path(__file__).resolve().parent.parent


# .env file loader
load_dotenv(BASE_DIR / ".env")


class Config:
    # Paths
    DATA_DIR = BASE_DIR / "data"
    OUTPUT_DIR = BASE_DIR / "output"
    RAW_CSV_PATH = DATA_DIR / "salaries.csv"
    LOG_DIR = BASE_DIR / "logs"
    LOG_FILE_PATH = LOG_DIR / "etl.log"

    # Database config
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASS = quote_plus(os.getenv("DB_PASS", ""))
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "salary_db")

    ROOT_DB_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}"
    DB_URL = f"{ROOT_DB_URL}/{DB_NAME}"