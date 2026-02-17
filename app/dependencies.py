"""
共通依存関数モジュール

FastAPIの依存性注入で使用する認証・認可関連の関数を定義する。
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    """JWTトークンから現在のユーザーを取得する

    Args:
        token: JWTアクセストークン
        db: DBセッション

    Returns:
        User: 認証済みユーザーオブジェクト

    Raises:
        HTTPException: トークンが無効またはユーザーが存在しない場合（401）
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="認証情報が無効です",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise credentials_exception
    return user


def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """管理者権限を持つユーザーを取得する

    Args:
        current_user: 認証済みユーザー

    Returns:
        User: 管理者ユーザーオブジェクト

    Raises:
        HTTPException: ユーザーが管理者でない場合（403）
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="管理者権限が必要です",
        )
    return current_user
