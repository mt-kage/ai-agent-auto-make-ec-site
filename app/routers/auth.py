"""
認証ルーター

ユーザー登録・ログインエンドポイント。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import LoginRequest, Token, UserCreate, UserResponse
from app.services.user import authenticate_user, create_user

router = APIRouter(prefix="/api/v1/auth", tags=["認証"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
    summary="ユーザー登録",
    description="新規ユーザーを登録する。メールアドレスは一意である必要がある。",
)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """新規ユーザー登録エンドポイント"""
    return create_user(db, user_data)


@router.post(
    "/login",
    response_model=Token,
    summary="ログイン",
    description="メールアドレスとパスワードで認証し、JWTトークンを取得する。",
)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """ログインエンドポイント"""
    access_token = authenticate_user(db, login_data.email, login_data.password)
    return Token(access_token=access_token)
