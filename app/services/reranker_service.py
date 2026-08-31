from sentence_transformers import CrossEncoder
from typing import List
from app.core.config import settings
# Load once when the application starts
reranker = CrossEncoder(settings.RERANKER_MODEL)

def rerank(query: str, results: List[dict]):
    """
    Re-rank retrieved chunks using a CrossEncoder.
    """

    pairs = [
        (query, item["chunk"].content)
        for item in results
    ]

    scores = reranker.predict(pairs)

    for item, score in zip(results, scores):
        item["rerank_score"] = float(score)

    results.sort(
        key=lambda x: x["rerank_score"],
        reverse=True,
    )

    return results