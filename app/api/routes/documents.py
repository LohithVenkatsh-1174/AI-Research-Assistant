from fastapi import APIRouter, Depends, File, UploadFile, BackgroundTasks
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.document_service import (
    save_uploaded_file,
    process_document_background,
)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

@router.post("/upload")
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed",
        )

    stored_filename, file_path = save_uploaded_file(file)

    background_tasks.add_task(
    process_document_background,
    filename=file.filename,
    stored_filename=stored_filename,
    file_path=file_path,
    file_size=file.size,
    owner_id=current_user.id,
    )

    return {
    "message": "Document uploaded successfully. Processing has started in the background."
    }