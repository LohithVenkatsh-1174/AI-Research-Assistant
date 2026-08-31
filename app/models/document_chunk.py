from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import Text

from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from app.db.database import Base
from alembic import op
import sqlalchemy as sa

from sqlalchemy import Computed
from sqlalchemy.dialects.postgresql import TSVECTOR

from pgvector.sqlalchemy import Vector

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=False,
    )

    chunk_index = Column(
        Integer,
        nullable=False,
    )

    content = Column(
        Text,
        nullable=False,
    )

    embedding = Column(
    Vector(384),
    nullable=True,
    )

    search_vector = Column(
    TSVECTOR,
    Computed(
        "to_tsvector('english', content)",
        persisted=True,
    ),
    )   

    document = relationship(
        "Document",
        back_populates="chunks",
    )