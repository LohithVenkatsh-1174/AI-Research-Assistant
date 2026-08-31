from urllib import response
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse

from fastapi.responses import StreamingResponse

from app.services.chat_service import (
    chat_with_documents,
    stream_chat_with_documents,
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    response = await chat_with_documents(
        db=db,
        question=request.question,
    )

    return ChatResponse(
        answer=response["answer"],
        sources=response["sources"],
    )

@router.post("/stream")
def stream_chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    stream = stream_chat_with_documents(
        db=db,
        question=request.question,
    )

    return StreamingResponse(
        stream,
        media_type="text/plain",
    )