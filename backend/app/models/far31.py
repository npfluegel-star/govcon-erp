from datetime import datetime
from sqlalchemy import String, Boolean, Text, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class FAR31UnallowableCode(Base):
    __tablename__ = "far31_unallowable_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    far_citation: Mapped[str] = mapped_column(String(50), nullable=False)
    category_name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_always_unallowable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    conditions: Mapped[str | None] = mapped_column(Text, nullable=True)
    account_number_suggestion: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
