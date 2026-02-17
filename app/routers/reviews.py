"""
レビュールーター

商品レビュー投稿・一覧・削除エンドポイント。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewListResponse, ReviewResponse
from app.services.review import create_review, delete_review, get_reviews

router = APIRouter(prefix="/api/v1", tags=["レビュー"])


@router.get(
    "/products/{product_id}/reviews",
    response_model=ReviewListResponse,
    summary="レビュー一覧取得",
    description="指定商品のレビュー一覧を取得する。認証不要。",
)
def list_reviews(product_id: int, db: Session = Depends(get_db)):
    """レビュー一覧エンドポイント"""
    return get_reviews(db, product_id)


@router.post(
    "/products/{product_id}/reviews",
    response_model=ReviewResponse,
    status_code=201,
    summary="レビュー投稿",
    description="指定商品にレビューを投稿する。同一商品への重複投稿不可。",
)
def create(
    product_id: int,
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """レビュー投稿エンドポイント"""
    return create_review(db, current_user, product_id, data)


@router.delete(
    "/reviews/{review_id}",
    status_code=204,
    summary="レビュー削除",
    description="レビューを削除する。自分のレビューのみ削除可能（管理者は全レビュー削除可能）。",
)
def delete(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """レビュー削除エンドポイント"""
    delete_review(db, current_user, review_id)
