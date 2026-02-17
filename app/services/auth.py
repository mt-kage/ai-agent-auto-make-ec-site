"""
認証サービス

パスワードハッシュ化およびJWTトークン生成のロジック。
"""

from datetime import datetime, timedelta, timezone

from jose import jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """パスワードを検証する

    Args:
        plain_password: 平文パスワード
        hashed_password: ハッシュ化済みパスワード

    Returns:
        bool: パスワードが一致する場合True
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """パスワードをハッシュ化する

    Args:
        password: 平文パスワード

    Returns:
        str: ハッシュ化済みパスワード
    """
    return pwd_context.hash(password)


def create_access_token(user_id: int) -> str:
    """JWTアクセストークンを生成する

    Args:
        user_id: ユーザーID

    Returns:
        str: エンコード済みJWTトークン
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    to_encode = {"sub": str(user_id), "exp": expire}
    return jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )
