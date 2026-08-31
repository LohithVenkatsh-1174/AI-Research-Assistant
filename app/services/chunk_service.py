from typing import List
from app.models.document_chunk import DocumentChunk
from app.core.config import settings
def chunk_text(
    text: str,
    chunk_size: int = settings.CHUNK_SIZE,
    overlap: int = settings.CHUNK_OVERLAP,
) -> List[str]:
    """
    Split text into overlapping chunks.
    """

    chunks = []

    start = 0

    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end]

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks

def save_chunks(
    db,
    document_id,
    chunks,
):
    for index, chunk in enumerate(chunks):

        db_chunk = DocumentChunk(
            document_id=document_id,
            chunk_index=index,
            content=chunk,
        )

        db.add(db_chunk)

    db.commit()