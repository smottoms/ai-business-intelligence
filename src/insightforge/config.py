from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

DATA_PATH = Path(os.getenv("INSIGHTFORGE_DATA_PATH", RAW_DATA_DIR / "sample_business_data.csv"))
DATE_COLUMNS = [col.strip() for col in os.getenv("INSIGHTFORGE_DATE_COLUMNS", "").split(",") if col.strip()]
QUESTION = os.getenv(
    "INSIGHTFORGE_QUESTION",
    "What are the main trends, risks, and growth opportunities in this dataset?",
)
CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-4.1-mini")
EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
