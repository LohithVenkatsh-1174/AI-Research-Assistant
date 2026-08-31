from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.services.embedding_service import generate_embedding
from app.models.document import Document

from sqlalchemy import func
from app.core.cache import search_cache
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.embedding_service import generate_embedding
import logging
from functools import lru_cache
logger = logging.getLogger(__name__)

@lru_cache(maxsize=512)
def cached_query_embedding(query: str):
    return generate_embedding(query)

def semantic_search(
    db: Session,
    query: str,
    top_k: int = 5,
):
    """
    Perform semantic search using pgvector cosine distance.
    """
    logger.info(f"Searching for: {query}")
    # Generate embedding for the user's query
    query_embedding = list(cached_query_embedding(query))

    # Cosine distance expression
    distance = DocumentChunk.embedding.cosine_distance(query_embedding)

    # Retrieve chunks along with their distance
    results = (
    db.query(
        DocumentChunk,
        Document.filename,
        DocumentChunk.embedding.cosine_distance(query_embedding).label("distance"),
    )
    .join(Document, Document.id == DocumentChunk.document_id)
    .order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
    .limit(top_k)
    .all()
    )
    logger.info(f"Retrieved {len(results)} chunks")
    return results

def keyword_search(
    db: Session,
    query: str,
    top_k: int = 5,
):
    """
    Perform PostgreSQL Full-Text Search.
    """

    ts_query = func.plainto_tsquery("english", query)

    results = (
        db.query(
            DocumentChunk,
            Document.filename,
            func.ts_rank(
                DocumentChunk.search_vector,
                ts_query,
            ).label("rank"),
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .filter(
            DocumentChunk.search_vector.op("@@")(ts_query)
        )
        .order_by(
            func.ts_rank(
                DocumentChunk.search_vector,
                ts_query,
            ).desc()
        )
        .limit(top_k)
        .all()
    )

    return results

def hybrid_search(
    db: Session,
    query: str,
    top_k: int = 5,
):
    """
    Combine semantic search and keyword search.
    """
    cache_key = f"{query}_{top_k}"

    if cache_key in search_cache:
        logger.info("Returning search results from cache")
        return search_cache[cache_key]
    semantic_results = semantic_search(
        db=db,
        query=query,
        top_k=top_k,
    )

    keyword_results = keyword_search(
        db=db,
        query=query,
        top_k=top_k,
    )

    combined = {}

    # Semantic search results
    for chunk, filename, distance in semantic_results:
        combined[chunk.id] = {
            "chunk": chunk,
            "filename": filename,
            "semantic_score": 1 - float(distance),
            "keyword_score": 0.0,
        }

    # Keyword search results
    for chunk, filename, rank in keyword_results:

        if chunk.id in combined:
            combined[chunk.id]["keyword_score"] = float(rank)

        else:
            combined[chunk.id] = {
                "chunk": chunk,
                "filename": filename,
                "semantic_score": 0.0,
                "keyword_score": float(rank),
            }

    results = sorted(
        combined.values(),
        key=lambda x: (
            x["semantic_score"] +
            x["keyword_score"]
        ),
        reverse=True,
    )

    final_results = results[:top_k]

    search_cache[cache_key] = final_results

    return final_results