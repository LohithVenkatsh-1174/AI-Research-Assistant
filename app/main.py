from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import generic_exception_handler

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)
app.add_exception_handler(
    Exception,
    generic_exception_handler
)

app.include_router(api_router)