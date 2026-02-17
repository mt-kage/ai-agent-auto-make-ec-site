"""
レビューサービス

レビュー関連のビジネスロジック。
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.review import Review
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewListResponse, ReviewResponse


def get_reviews(db: Session, product_id: int) -> ReviewListResponse:
    """商品のレビュー一覧を取得する

    Args:
        db: DBセッション
        product_id: 商品ID

    Returns:
        ReviewListResponse: レビュー一覧（平均評価含む）

    Raises:
        HTTPException: 商品が存在しない場合（404）
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品が見つかりません",
        )

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc())
        .all()
    )

    items = [
        ReviewResponse(
            id=r.id,
            user_id=r.user_id,
            user_name=r.user.name,
            product_id=r.product_id,
            rating=r.rating,
            comment=r.comment,
            created_at=r.created_at,
        )
        for r in reviews
    ]

    avg_rating = sum(r.rating for r in reviews) / len(reviews) if reviews else 0.0

    return ReviewListResponse(
        items=items,
        average_rating=round(avg_rating, 1),
        total=len(reviews),
    )


def create_review(
    db: Session, user: User, product_id: int, data: ReviewCreate
) -> ReviewResponse:
    """商品レビューを投稿する

    同一ユーザーが同一商品に対して複数レビューを投稿することはできない。

    Args:
        db: DBセッション
        user: ユーザー
        product_id: 商品ID
        data: レビュー作成データ

    Returns:
        ReviewResponse: 作成されたレビュー

    Raises:
        HTTPException: 商品が存在しない場合（404）
        HTTPException: 既にレビュー済みの場合（400）
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品が見つかりません",
        )

    existing = (
        db.query(Review)
        .filter(Review.user_id == user.id, Review.product_id == product_id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="この商品には既にレビューを投稿しています",
        )

    review = Review(
        user_id=user.id,
        product_id=product_id,
        rating=data.rating,
        comment=data.comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    return ReviewResponse(
        id=review.id,
        user_id=review.user_id,
        user_name=user.name,
        product_id=review.product_id,
        rating=review.rating,
        comment=review.comment,
        created_at=review.created_at,
    )


def delete_review(db: Session, user: User, review_id: int) -> None:
    """レビューを削除する

    自分のレビューのみ削除可能（管理者は全レビュー削除可能）。

    Args:
        db: DBセッション
        user: ユーザー
        review_id: レビューID

    Raises:
        HTTPException: レビューが存在しない場合（404）
        HTTPException: 他人のレビューを削除しようとした場合（403）
    """
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="レビューが見つかりません",
        )
    if review.user_id != user.id and not user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="このレビューを削除する権限がありません",
        )
    db.delete(review)
    db.commit()
