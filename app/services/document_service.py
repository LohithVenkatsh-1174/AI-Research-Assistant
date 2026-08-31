import os
import shutil
import uuid

from fastapi import UploadFile
from app.core.logging import logger

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.document import Document
from app.services.pdf_service import (
    extract_text_from_pdf,
    extract_metadata,
)
from app.models.document_chunk import DocumentChunk
from app.services.chunk_service import chunk_text
from app.services.embedding_service import generate_embeddings
UPLOAD_DIR = "storage/uploads"


def save_uploaded_file(file: UploadFile):
    """
    Save uploaded PDF to disk.
    """

    extension = os.path.splitext(file.filename)[1]

    unique_filename = f"{uuid.uuid4()}{extension}"

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename,
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer,
        )

    return unique_filename, file_path
def create_document(
    db: Session,
    filename: str,
    stored_filename: str,
    file_path: str,
    file_size: int,
    owner_id: int,
):
    logger.info(f"Processing document: {filename}")
    text = extract_text_from_pdf(file_path)
    metadata = extract_metadata(file_path)
    chunks = chunk_text(text)
    logger.info(f"Created {len(chunks)} chunks")
    document = Document(
    filename=filename,
    stored_filename=stored_filename,
    file_path=file_path,
    file_size=file_size,
    owner_id=owner_id,
    content=text,
    title=metadata["title"],
    author=metadata["author"],
    )

    db.add(document)
    db.flush()   # Generates document.id without committing
    logger.info("Document metadata saved")
    save_chunks(
    db=db,
    document_id=document.id,
    chunks=chunks,
    )
    logger.info("Document stored successfully")
    return document

def save_chunks(
    db: Session,
    document_id: int,
    chunks: list[str],
):
    """
    Save all chunks belonging to one document.
    """

    embeddings = generate_embeddings(chunks)

    db_chunks = []

    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):

        db_chunks.append(
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=chunk,
                embedding=embedding,
            )
        )

    db.bulk_save_objects(db_chunks)

    db.commit()

    logger.info(f"Inserted {len(db_chunks)} chunks")

    logger.info("Batch embeddings generated")

def process_document_background(
    filename: str,
    stored_filename: str,
    file_path: str,
    file_size: int,
    owner_id: int,
):
    """
    Background task for processing uploaded documents.
    """

    db = SessionLocal()

    try:
        create_document(
            db=db,
            filename=filename,
            stored_filename=stored_filename,
            file_path=file_path,
            file_size=file_size,
            owner_id=owner_id,
        )
    finally:
        db.close()