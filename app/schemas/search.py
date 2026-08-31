from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    chunk_id: int
    document_id: int
    filename: str
    content: str
    similarity: float


class SearchResponse(BaseModel):
    results: list[SearchResult]