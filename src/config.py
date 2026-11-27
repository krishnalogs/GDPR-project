import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
os.environ.setdefault("OLLAMA_HOST", OLLAMA_HOST)

EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")

try:
    TOP_K = int(os.getenv("TOP_K", "4"))
except ValueError as exc:
    raise ValueError("TOP_K must be an integer") from exc

DATA_DIR = ROOT_DIR / "data"
GDPR_DIR = DATA_DIR / "gdpr"
INDEX_VECTORS_PATH = DATA_DIR / "index_vectors.npy"
INDEX_CHUNKS_PATH = DATA_DIR / "index_chunks.json"
CHECKLIST_PATH = DATA_DIR / "checklist.json"
REPORTS_DIR = DATA_DIR / "reports"
