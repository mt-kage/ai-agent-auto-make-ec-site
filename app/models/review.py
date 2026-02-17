"""
レビューモデル

商品レビュー・評価を管理するテーブル定義。
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Review(Base):
    """レビューテーブル

    Attributes:
        id: レビューID（主キー）
        user_id: ユーザーID（外部キー）
        product_id: 商品ID（外部キー）
        rating: 評価（1-5）
        comment: レビューコメント
        created_at: 投稿日時
    """

    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), nullable=False
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # リレーション
    user = relationship("User", back_populates="reviews")
    product = relationship("Product", back_populates="reviews")
