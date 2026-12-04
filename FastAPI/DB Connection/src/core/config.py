from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_DB_PATH = BASE_DIR / "practice.db"


def get_db_path() -> str:
    return os.getenv("DB_PATH", str(DEFAULT_DB_PATH))
