"""
注文モデル

注文情報を管理するテーブル定義。
"""

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class OrderStatus(str, enum.Enum):
    """注文ステータス列挙型"""

    PENDING = "pending"  # 注文確認待ち
    CONFIRMED = "confirmed"  # 注文確定
    SHIPPED = "shipped"  # 発送済み
    DELIVERED = "delivered"  # 配達完了
    CANCELLED = "cancelled"  # キャンセル


class Order(Base):
    """注文テーブル

    Attributes:
        id: 注文ID（主キー）
        user_id: ユーザーID（外部キー）
        status: 注文ステータス
        total_amount: 合計金額
        shipping_address: 配送先住所
        created_at: 注文日時
        updated_at: 更新日時
    """

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus), default=OrderStatus.PENDING
    )
    total_amount: Mapped[float] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    shipping_address: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # リレーション
    user = relationship("User", back_populates="orders")
    items = relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )


class OrderItem(Base):
    """注文明細テーブル

    注文に含まれる個々の商品と数量・価格を管理する。

    Attributes:
        id: 注文明細ID（主キー）
        order_id: 注文ID（外部キー）
        product_id: 商品ID（外部キー）
        quantity: 数量
        price: 注文時の単価
    """

    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)

    # リレーション
    order = relationship("Order", back_populates="items")
    product = relationship("Product")
