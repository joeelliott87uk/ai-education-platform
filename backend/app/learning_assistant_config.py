import os

# Load existing application configuration
import app.config


# Learning assistant provider
LEARNING_ASSISTANT_PROVIDER = os.getenv(
    "LEARNING_ASSISTANT_PROVIDER",
    "openai",
)


# Learning assistant model
LEARNING_ASSISTANT_MODEL = os.getenv(
    "LEARNING_ASSISTANT_MODEL",
    "gpt-6-luna",
)


# Maximum search attempts per discovery cycle
LEARNING_ASSISTANT_MAX_SEARCH_ATTEMPTS = int(
    os.getenv(
        "LEARNING_ASSISTANT_MAX_SEARCH_ATTEMPTS",
        "5",
    )
)


# Validate configuration
if LEARNING_ASSISTANT_MAX_SEARCH_ATTEMPTS < 1:
    raise ValueError(
        "Learning assistant must permit at least one search attempt."
    )