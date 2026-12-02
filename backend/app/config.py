import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment configuration
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Model configuration
AI_PROVIDER = os.getenv("AI_PROVIDER", "openai")
AI_MODEL = os.getenv("AI_MODEL", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Agent configuration
AI_DEFAULT_MODE = os.getenv("AI_DEFAULT_MODE", "mentor")