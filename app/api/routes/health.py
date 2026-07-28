from fastapi import APIRouter
from app.core.logging import logger

router = APIRouter(tags=["Health"])


@router.get("/")
def home():
    return {
        "message": "Welcome to AI Research Assistant 🚀"
    }


@router.get("/health")
def health():
    logger.info("Health endpoint called")
    return {
        "status": "healthy"
    }