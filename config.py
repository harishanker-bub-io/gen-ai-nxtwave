from pathlib import Path
import os

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
MAX_RETRIES = 2
MAX_MEMORY_PROMPT_CHARS = 1200
MAX_MEMORY_LESSONS = 3

PROMPTS_DIR = PROJECT_ROOT / "prompts"
MEMORY_PATH = PROJECT_ROOT / "memory" / "memory.json"
LOGS_DIR = PROJECT_ROOT / "logs"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

AUDIENCE = (
    "A 12th-grade graduate from India with limited English vocabulary, "
    "a non-English-medium education, and no prior AI background."
)
