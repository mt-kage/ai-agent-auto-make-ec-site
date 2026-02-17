"""
カテゴリスキーマ

カテゴリ関連APIのリクエスト/レスポンススキーマ定義。
"""

from datetime import datetime

from pydantic import BaseModel


class CategoryCreate(BaseModel):
    """カテゴリ作成リクエスト"""

    name: str
    description: str | None = None


class CategoryUpdate(BaseModel):
    """カテゴリ更新リクエスト"""

    name: str | None = None
    description: str | None = None


class CategoryResponse(BaseModel):
    """カテゴリレスポンス"""

    id: int
    name: str
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
