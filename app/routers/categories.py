"""
カテゴリルーター

カテゴリCRUDエンドポイント。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_admin_user
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.services.category import (
    create_category,
    delete_category,
    get_categories,
    update_category,
)

router = APIRouter(prefix="/api/v1/categories", tags=["カテゴリ"])


@router.get(
    "",
    response_model=list[CategoryResponse],
    summary="カテゴリ一覧取得",
    description="全カテゴリの一覧を取得する。認証不要。",
)
def list_categories(db: Session = Depends(get_db)):
    """カテゴリ一覧エンドポイント"""
    return get_categories(db)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=201,
    summary="カテゴリ作成",
    description="新規カテゴリを作成する。管理者権限が必要。",
)
def create(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """カテゴリ作成エンドポイント（管理者のみ）"""
    return create_category(db, data)


@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="カテゴリ更新",
    description="カテゴリ情報を更新する。管理者権限が必要。",
)
def update(
    category_id: int,
    data: CategoryUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """カテゴリ更新エンドポイント（管理者のみ）"""
    return update_category(db, category_id, data)


@router.delete(
    "/{category_id}",
    status_code=204,
    summary="カテゴリ削除",
    description="カテゴリを削除する。紐づく商品がある場合は削除不可。管理者権限が必要。",
)
def delete(
    category_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """カテゴリ削除エンドポイント（管理者のみ）"""
    delete_category(db, category_id)
