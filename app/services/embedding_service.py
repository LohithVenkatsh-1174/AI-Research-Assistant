from sentence_transformers import SentenceTransformer
from app.core.logging import logger
from app.core.config import settings
from functools import lru_cache

@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(settings.EMBEDDING_MODEL)



@lru_cache(maxsize=1000)
def generate_embedding(text: str):
    logger.info("Generating embedding")

    model = get_embedding_model()

    embedding = model.encode(text)

    return embedding.tolist()

def generate_embeddings(texts: list[str]):
    """
    Generate embeddings for multiple texts in one batch.
    """

    logger.info(f"Generating embeddings for {len(texts)} chunks")

    model = get_embedding_model()

    embeddings = model.encode(texts)

    return embeddings.tolist()
