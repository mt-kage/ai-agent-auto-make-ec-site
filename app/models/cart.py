"""
カートモデル

ユーザーのショッピングカートを管理するテーブル定義。
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Cart(Base):
    """カートテーブル

    ユーザーごとに1つのカートを持つ（1対1）。

    Attributes:
        id: カートID（主キー）
        user_id: ユーザーID（外部キー、ユニーク）
        created_at: 作成日時
    """

    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )

    # リレーション
    user = relationship("User", back_populates="cart")
    items = relationship(
        "CartItem", back_populates="cart", cascade="all, delete-orphan"
    )


class CartItem(Base):
    """カートアイテムテーブル

    カート内の個々の商品と数量を管理する。

    Attributes:
        id: カートアイテムID（主キー）
        cart_id: カートID（外部キー）
        product_id: 商品ID（外部キー）
        quantity: 数量
    """

    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    cart_id: Mapped[int] = mapped_column(
        ForeignKey("carts.id"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, default=1)

    # リレーション
    cart = relationship("Cart", back_populates="items")
    product = relationship("Product")
