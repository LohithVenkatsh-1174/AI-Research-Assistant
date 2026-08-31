from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str


class Source(BaseModel):
    document_id: int
    filename: str
    similarity: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]