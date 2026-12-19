from app.models.base import Base
from sqlalchemy import INTEGER, String, DateTime, func
from sqlalchemy.orm import mapped_column, Mapped
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id:Mapped[int] = mapped_column(INTEGER, primary_key=True, index=True)
    email:Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    hashed_password:Mapped[str] = mapped_column(String(100), nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)    