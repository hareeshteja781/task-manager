import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DATABASE_PATH = os.getenv("DATABASE_PATH", os.path.join(BASE_DIR, "task_manager.db"))
    PER_PAGE = int(os.getenv("PER_PAGE", "6"))
