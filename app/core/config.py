from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    APP_NAME = os.getenv("APP_NAME")
    APP_VERSION = os.getenv("APP_VERSION")
    DEBUG = os.getenv("DEBUG") == "True"

    DATABASE_URL = os.getenv("DATABASE_URL")

    SECRET_KEY = os.getenv("SECRET_KEY")
    ALGORITHM = os.getenv("ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
    )

    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
    RERANKER_MODEL = os.getenv("RERANKER_MODEL")

    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
    OLLAMA_URL = os.getenv("OLLAMA_URL")

    TOP_K = int(os.getenv("TOP_K", 5))
    FINAL_TOP_K = int(os.getenv("FINAL_TOP_K", 5))

    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100))


settings = Settings()