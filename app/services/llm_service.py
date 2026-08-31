from asyncio.log import logger
import requests
from app.core.config import settings
OLLAMA_URL = settings.OLLAMA_URL

model=settings.OLLAMA_MODEL
import logging
import httpx

from app.core.config import settings
client = httpx.AsyncClient(timeout=120)
logger = logging.getLogger(__name__)


async def generate_answer(prompt: str):
    """
    Generate a response from Ollama.
    Raises a clear exception if Ollama returns an error.
    """
    response = await client.post(
    f"{settings.OLLAMA_URL}/api/generate",
    json={
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    },
    )
    

    # HTTP error?
    response.raise_for_status()

    try:
        data = response.json()

    except ValueError:
        logger.error("Invalid response from Ollama:")
        logger.error(response.text)
        raise RuntimeError(
            "Ollama returned an invalid response."
        )

    if "response" not in data:
        logger.error(data)
        raise RuntimeError(
            "Ollama response does not contain 'response'."
        )

    return data["response"]


def generate_stream(prompt: str):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": settings.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": True,
        },
        stream=True,
    )

    for line in response.iter_lines():
        if line:
            yield line.decode("utf-8")