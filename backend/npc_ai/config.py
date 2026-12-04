"""Paths and tunable settings. Environment variables (or backend/.env) override."""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip('"'))


_load_env_file(BACKEND_DIR / ".env")

NPC_DATA_DIR = BACKEND_DIR / "npc_data"
CONVERSATIONS_DIR = BACKEND_DIR / "conversations"
MODELS_DIR = BACKEND_DIR / "models"

PORT = 5000

LLM_PROVIDER = os.environ.get("SOLACE_LLM", "ollama")  # ollama | local | gemini
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:14b")
GPT4ALL_MODEL = os.environ.get("GPT4ALL_MODEL", "Llama-3.2-3B-Instruct-Q4_0.gguf")
GPT4ALL_DEVICE = os.environ.get("GPT4ALL_DEVICE", "cuda")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")

EPISODE_SIZE = 8        # extract memories every N conversation lines
CONTEXT_LINES = 8       # conversation lines placed in the reply prompt
RETRIEVED_MEMORIES = 5  # memories placed in the reply prompt
MEMORY_DECAY = 0.1      # importance lost by every memory per turn
