#!/usr/bin/env python3
"""
Configuration for the Project Context Builder
"""

from pathlib import Path

###########################################################################
# Repository
###########################################################################

PROJECT_ROOT = Path(__file__).resolve().parent

AI_DIR = PROJECT_ROOT / ".ai"
SNAPSHOT_DIR = AI_DIR / "snapshot"

###########################################################################
# LLM
###########################################################################

LLAMA_SERVER = "http://192.168.20.116:8080"

CHAT_ENDPOINT = f"{LLAMA_SERVER}/v1/chat/completions"
MODELS_ENDPOINT = f"{LLAMA_SERVER}/v1/models"
HEALTH_ENDPOINT = f"{LLAMA_SERVER}/health"

MODEL_NAME = None          # Auto detect

TEMPERATURE = 0.1
MAX_TOKENS = 4000

###########################################################################
# Token budget
###########################################################################

TARGET_CONTEXT = 120000
TARGET_PROMPT = 8000

###########################################################################
# Repository scanning
###########################################################################

IGNORE_DIRS = {
    ".git",
    ".ai",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "venv",
    ".venv",
    "node_modules",
    ".idea",
    ".vscode",
    "dist",
    "build",
    "logs",
}

IGNORE_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".pdf",
    ".zip",
    ".gz",
    ".db",
    ".sqlite",
    ".sqlite3",
}

IMPORTANT_FILES = [
    "README.md",
    "compose.yml",
    "docker-compose.yml",
    "requirements.txt",
]

SOURCE_EXTENSIONS = {
    ".py",
    ".sh",
    ".yaml",
    ".yml",
    ".json",
    ".md",
}

###########################################################################
# Git
###########################################################################

MAX_COMMITS = 20
MAX_DIFF_LINES = 500

###########################################################################
# Output
###########################################################################

PROJECT_CONTEXT = AI_DIR / "PROJECT_CONTEXT.md"
PROJECT_STATE = AI_DIR / "PROJECT_STATE.md"
SESSION = AI_DIR / "SESSION.md"
LOGFILE = AI_DIR / "context_builder.log"

###########################################################################
# System prompt
###########################################################################

SYSTEM_PROMPT = """
You are an expert software architect.

Compress the supplied repository into a concise but complete
working context.

Output:

1. Architecture
2. Current project status
3. Recent work
4. Current task
5. Outstanding bugs
6. Important files
7. Development rules
8. Next coding task

Do NOT redesign the project.
Do NOT rename files.
Keep the response under 3500 tokens.
"""
