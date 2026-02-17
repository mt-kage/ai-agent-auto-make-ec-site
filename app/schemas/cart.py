"""
カートスキーマ

カート関連APIのリクエスト/レスポンススキーマ定義。
"""

from pydantic import BaseModel


class CartItemCreate(BaseModel):
    """カートアイテム追加リクエスト"""

    product_id: int
    quantity: int = 1


class CartItemUpdate(BaseModel):
    """カートアイテム数量更新リクエスト"""

    quantity: int


class CartItemResponse(BaseModel):
    """カートアイテムレスポンス"""

    id: int
    product_id: int
    product_name: str
    product_price: float
    quantity: int
    subtotal: float

    model_config = {"from_attributes": True}


class CartResponse(BaseModel):
    """カートレスポンス"""

    id: int
    items: list[CartItemResponse]
    total: float
