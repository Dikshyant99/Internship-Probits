from functools import lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
# The model always returns this many numbers. The database column must match.
DIMENSIONS = 384


@lru_cache(maxsize=1)
# Decorator: "load the model once, then reuse it for every later call."
def get_model() -> SentenceTransformer:
    # Imported here because it is slow, and tests never need it.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def embed(text: str) -> list[float]:
    """Turn a text into 384 numbers that capture its meaning."""
    vector: list[float] = get_model().encode(text).tolist()
    return vector
