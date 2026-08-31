from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.search import (
    SearchRequest,
    SearchResponse,
    SearchResult,
)
from app.services.search_service import semantic_search

router = APIRouter(prefix="/search", tags=["Semantic Search"])


@router.post("/", response_model=SearchResponse)
def search(
    request: SearchRequest,
    db: Session = Depends(get_db),
):
    results = semantic_search(
        db=db,
        query=request.query,
        top_k=request.top_k,
    )

    response = []

    for chunk, filename, distance in results:
        response.append(
            SearchResult(
                chunk_id=chunk.id,
                document_id=chunk.document_id,
                filename=filename,
                content=chunk.content,
                similarity=round(1 - float(distance), 4),
            )
        )

    return SearchResponse(results=response)