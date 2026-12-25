"""Sentence Transformer embeddings, loaded only when first needed."""
from functools import lru_cache
import numpy as np
from config import EMBEDDING_MODEL_NAME


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load and cache the embedding model."""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def embed_texts(texts):
    """Convert a list of strings to normalized float32 vectors."""
    if not texts:
        return np.empty((0, 0), dtype=np.float32)
    vectors = get_embedding_model().encode(texts, normalize_embeddings=True)
    return np.asarray(vectors, dtype=np.float32)
