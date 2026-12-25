"""Central configuration for DocuMind AI."""
import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB per request
MAX_DOCUMENTS = 5
MAX_HISTORY = 12
EMBEDDING_MODEL_NAME = os.environ.get("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:1b")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
CHUNK_SIZE = 750
CHUNK_OVERLAP = 130
AI_MODE = os.getenv("DOCUMIND_AI") == "1"
