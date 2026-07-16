import os
from pathlib import Path

from dotenv import load_dotenv


BACKEND_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=True)


def read_env_value_manually(key_name: str) -> str | None:
    """
    Backup reader in case python-dotenv does not parse the .env file correctly.
    """
    if not ENV_FILE.exists():
        return None

    with open(ENV_FILE, "r", encoding="utf-8-sig") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if line.startswith(f"{key_name}="):
                return line.split("=", 1)[1].strip()

    return None


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or read_env_value_manually("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or read_env_value_manually("GEMINI_MODEL") or "gemini-2.5-flash"