"""Runtime configuration for cleaner logs and stable local execution."""

import logging
import os
import warnings


def configure_runtime() -> None:
    """Configure environment and log filters used across the app."""
    os.environ.setdefault("CHROMA_TELEMETRY_ENABLED", "FALSE")
    os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")

    # Silence noisy internal telemetry failures from Chroma/PostHog.
    logging.getLogger("chromadb.telemetry").setLevel(logging.CRITICAL)
    logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)
    logging.getLogger("chromadb.telemetry.product").setLevel(logging.CRITICAL)

    # Silence retry noise from LLM client internals.
    logging.getLogger("langchain_google_genai.chat_models").setLevel(logging.ERROR)
    logging.getLogger("tenacity").setLevel(logging.ERROR)

    # Keep console clean from non-actionable deprecation chatter.
    warnings.filterwarnings(
        "ignore",
        message=r".*The class `Chroma` was deprecated in LangChain.*",
    )
