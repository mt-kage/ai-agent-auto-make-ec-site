"""
ユーザールーター

プロフィール取得・更新エンドポイント。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.services.user import update_user

router = APIRouter(prefix="/api/v1/users", tags=["ユーザー"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="プロフィール取得",
    description="ログイン中のユーザーのプロフィール情報を取得する。",
)
def get_me(current_user: User = Depends(get_current_user)):
    """自分のプロフィール取得エンドポイント"""
    return current_user


@router.put(
    "/me",
    response_model=UserResponse,
    summary="プロフィール更新",
    description="ログイン中のユーザーのプロフィール情報を更新する。",
)
def update_me(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """自分のプロフィール更新エンドポイント"""
    return update_user(db, current_user, user_data)
