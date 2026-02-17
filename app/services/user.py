"""
ユーザーサービス

ユーザー関連のビジネスロジック。
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.services.auth import get_password_hash, verify_password, create_access_token


def create_user(db: Session, user_data: UserCreate) -> User:
    """新規ユーザーを作成する

    Args:
        db: DBセッション
        user_data: ユーザー登録データ

    Returns:
        User: 作成されたユーザー

    Raises:
        HTTPException: メールアドレスが既に登録されている場合（400）
    """
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="このメールアドレスは既に登録されています",
        )
    user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        name=user_data.name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> str:
    """ユーザーを認証しJWTトークンを返す

    Args:
        db: DBセッション
        email: メールアドレス
        password: パスワード

    Returns:
        str: JWTアクセストークン

    Raises:
        HTTPException: 認証に失敗した場合（401）
    """
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="メールアドレスまたはパスワードが正しくありません",
        )
    return create_access_token(user.id)


def update_user(db: Session, user: User, user_data: UserUpdate) -> User:
    """ユーザー情報を更新する

    Args:
        db: DBセッション
        user: 更新対象のユーザー
        user_data: 更新データ

    Returns:
        User: 更新されたユーザー
    """
    if user_data.name is not None:
        user.name = user_data.name
    if user_data.email is not None:
        existing = db.query(User).filter(
            User.email == user_data.email, User.id != user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="このメールアドレスは既に使用されています",
            )
        user.email = user_data.email
    db.commit()
    db.refresh(user)
    return user
