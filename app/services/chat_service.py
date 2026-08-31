from asyncio.log import logger
from sqlalchemy.orm import Session

from app.services.search_service import semantic_search
from app.services.llm_service import (
    generate_answer,
    generate_stream,
)
from app.services.memory_service import (
    add_message,
    get_history,
)

from app.services.reranker_service import rerank
from app.services.search_service import hybrid_search
from app.core.config import settings

async def chat_with_documents(
    db: Session,
    question: str,
):
    """
    Retrieve relevant chunks and ask the LLM to answer.
    """
    logger.info(f"Question: {question}")
    # Step 1: Retrieve relevant chunks
    chunks = hybrid_search(
    db=db,
    query=question,
    top_k=settings.TOP_K
    )
    chunks = rerank(question, chunks)
    chunks = chunks[:settings.FINAL_TOP_K]

    sources = []

    for item in chunks:
        chunk = item["chunk"]
        filename = item["filename"]

        sources.append(
            {
                "document_id": chunk.document_id,
                "filename": filename,
                "similarity": round(item["semantic_score"], 4),
            }
    )
    history = get_history()

    conversation = ""

    for message in history:
        conversation += (
            f"{message['role'].capitalize()}: "
            f"{message['content']}\n"
        )
    # Step 2: Build the context
    context = "\n\n".join(
    f"Document: {item['filename']}\n\n{item['chunk'].content}"
    for item in chunks
    )   

    # Step 3: Build the RAG prompt
    prompt = f"""
You are an AI Research Assistant.

Use the previous conversation when it is relevant.

Answer ONLY using the provided context.

If the answer is not contained in the context, reply exactly:

"I couldn't find that information in the uploaded documents."

Previous Conversation:
{conversation}

Context:
{context}

Current Question:
{question}

Answer:
"""
    logger.info("Sending prompt to Ollama")

    # Step 4: Generate the answer
    answer = await generate_answer(prompt)
    add_message("user", question)
    add_message("assistant", answer)
    logger.info("Answer generated successfully")
    return {
    "answer": answer,
    "sources": sources,
    }

def stream_chat_with_documents(
    db: Session,
    question: str,
):
    """
    Retrieve relevant chunks and stream the LLM response.
    """

    # Step 1: Retrieve relevant chunks
    chunks = semantic_search(
        db=db,
        query=question,
        top_k=5,
    )

    # Step 2: Build context
    context = "\n\n".join(
        f"Document: {filename}\n\n{chunk.content}"
        for chunk, filename, distance in chunks
    )

    # Step 3: Build prompt
    prompt = f"""
You are an AI Research Assistant.

Answer ONLY using the provided context.

If the answer is not contained in the context, reply exactly:

"I couldn't find that information in the uploaded documents."

Context:
{context}

Question:
{question}

Answer:
"""

    # Step 4: Stream response from Ollama
    return generate_stream(prompt)