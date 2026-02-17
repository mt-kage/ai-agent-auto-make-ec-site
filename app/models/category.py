"""
カテゴリモデル

商品カテゴリを管理するテーブル定義。
"""

from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    """カテゴリテーブル

    Attributes:
        id: カテゴリID（主キー）
        name: カテゴリ名（ユニーク）
        description: カテゴリ説明
        created_at: 作成日時
    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    description: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # リレーション
    products = relationship("Product", back_populates="category")
