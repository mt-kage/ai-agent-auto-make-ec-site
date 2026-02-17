"""
レビュースキーマ

レビュー関連APIのリクエスト/レスポンススキーマ定義。
"""

from datetime import datetime

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    """レビュー作成リクエスト"""

    rating: int = Field(ge=1, le=5, description="評価（1-5）")
    comment: str | None = None


class ReviewResponse(BaseModel):
    """レビューレスポンス"""

    id: int
    user_id: int
    user_name: str
    product_id: int
    rating: int
    comment: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ReviewListResponse(BaseModel):
    """レビュー一覧レスポンス"""

    items: list[ReviewResponse]
    average_rating: float
    total: int
