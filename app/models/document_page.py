from app.models.base import Base

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import INTEGER, ForeignKey, Text, UniqueConstraint


class DocumentPage(Base):
    __tablename__ = "document_pages"
    __table_args__ = (
    UniqueConstraint("document_id", "page_number"),
    )

    id:Mapped[int] = mapped_column(INTEGER, primary_key=True, index=True)
    document_id:Mapped[int] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    page_number:Mapped[int] = mapped_column(INTEGER, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)