"""
注文スキーマ

注文関連APIのリクエスト/レスポンススキーマ定義。
"""

from datetime import datetime

from pydantic import BaseModel

from app.models.order import OrderStatus


class OrderCreate(BaseModel):
    """注文作成リクエスト"""

    shipping_address: str


class OrderStatusUpdate(BaseModel):
    """注文ステータス更新リクエスト"""

    status: OrderStatus


class OrderItemResponse(BaseModel):
    """注文明細レスポンス"""

    id: int
    product_id: int
    product_name: str
    quantity: int
    price: float
    subtotal: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    """注文レスポンス"""

    id: int
    status: OrderStatus
    total_amount: float
    shipping_address: str
    items: list[OrderItemResponse]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrderListResponse(BaseModel):
    """注文一覧レスポンス"""

    items: list[OrderResponse]
    total: int
