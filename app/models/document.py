from app.models.base import Base

from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import INTEGER, String, func, DateTime, ForeignKey, Enum

from datetime import datetime
import enum 

class DocumentStatus(str, enum.Enum):
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"

class Document(Base):
    __tablename__ = "documents"

    id:Mapped[int] = mapped_column(INTEGER, primary_key=True, index=True)
    user_id:Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename:Mapped[str] = mapped_column(String(100), nullable=False)
    filepath:Mapped[str] = mapped_column(String(500), nullable=False)
    status:Mapped[DocumentStatus] = mapped_column(Enum(DocumentStatus, name="document_status"), default=DocumentStatus.PROCESSING, nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)    