"""
商品スキーマ

商品関連APIのリクエスト/レスポンススキーマ定義。
"""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.category import CategoryResponse


class ProductCreate(BaseModel):
    """商品作成リクエスト"""

    name: str
    description: str | None = None
    price: float
    stock: int = 0
    category_id: int
    image_url: str | None = None


class ProductUpdate(BaseModel):
    """商品更新リクエスト"""

    name: str | None = None
    description: str | None = None
    price: float | None = None
    stock: int | None = None
    category_id: int | None = None
    image_url: str | None = None


class ProductResponse(BaseModel):
    """商品レスポンス"""

    id: int
    name: str
    description: str | None
    price: float
    stock: int
    category_id: int
    category: CategoryResponse
    image_url: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    """商品一覧レスポンス（ページネーション付き）"""

    items: list[ProductResponse]
    total: int
    page: int
    per_page: int
