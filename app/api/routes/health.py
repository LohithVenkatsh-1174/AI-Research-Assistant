from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.db.session import get_db

router = APIRouter(tags=["Health"])


@router.get("/")
def home():
    logger.info("Home endpoint called")
    return {
        "message": "Welcome to AI Research Assistant 🚀"
    }


@router.get("/health")
def health():
    logger.info("Health endpoint called")
    return {
        "status": "healthy"
    }


@router.get("/db-health")
def db_health(db: Session = Depends(get_db)):
    logger.info("Database health endpoint called")

    db.execute(text("SELECT 1"))

    return {
        "database": "connected"
    }