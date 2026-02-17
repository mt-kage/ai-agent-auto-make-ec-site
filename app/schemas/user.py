"""
ユーザースキーマ

ユーザー関連APIのリクエスト/レスポンススキーマ定義。
"""

from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """ユーザー登録リクエスト"""

    email: EmailStr
    password: str
    name: str


class UserUpdate(BaseModel):
    """ユーザー情報更新リクエスト"""

    name: str | None = None
    email: EmailStr | None = None


class UserResponse(BaseModel):
    """ユーザーレスポンス"""

    id: int
    email: str
    name: str
    is_admin: bool
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    """JWTトークンレスポンス"""

    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """ログインリクエスト"""

    email: EmailStr
    password: str
