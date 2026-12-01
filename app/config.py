import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./offredestage.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-this-secret-key")
APP_ENV = os.getenv("APP_ENV", "development")

INITIAL_ACCOUNT_NAME = os.getenv("INITIAL_ACCOUNT_NAME", "")
INITIAL_ACCOUNT_EMAIL = os.getenv("INITIAL_ACCOUNT_EMAIL", "")
INITIAL_ACCOUNT_PASSWORD = os.getenv("INITIAL_ACCOUNT_PASSWORD", "")
