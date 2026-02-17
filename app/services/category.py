"""
カテゴリサービス

カテゴリ関連のビジネスロジック。
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


def get_categories(db: Session) -> list[Category]:
    """全カテゴリを取得する

    Args:
        db: DBセッション

    Returns:
        list[Category]: カテゴリ一覧
    """
    return db.query(Category).all()


def get_category(db: Session, category_id: int) -> Category:
    """IDでカテゴリを取得する

    Args:
        db: DBセッション
        category_id: カテゴリID

    Returns:
        Category: カテゴリオブジェクト

    Raises:
        HTTPException: カテゴリが存在しない場合（404）
    """
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="カテゴリが見つかりません",
        )
    return category


def create_category(db: Session, data: CategoryCreate) -> Category:
    """カテゴリを作成する

    Args:
        db: DBセッション
        data: カテゴリ作成データ

    Returns:
        Category: 作成されたカテゴリ

    Raises:
        HTTPException: 同名のカテゴリが既に存在する場合（400）
    """
    existing = db.query(Category).filter(Category.name == data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="同じ名前のカテゴリが既に存在します",
        )
    category = Category(name=data.name, description=data.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(
    db: Session, category_id: int, data: CategoryUpdate
) -> Category:
    """カテゴリを更新する

    Args:
        db: DBセッション
        category_id: カテゴリID
        data: 更新データ

    Returns:
        Category: 更新されたカテゴリ
    """
    category = get_category(db, category_id)
    if data.name is not None:
        existing = db.query(Category).filter(
            Category.name == data.name, Category.id != category_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="同じ名前のカテゴリが既に存在します",
            )
        category.name = data.name
    if data.description is not None:
        category.description = data.description
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    """カテゴリを削除する

    Args:
        db: DBセッション
        category_id: カテゴリID

    Raises:
        HTTPException: カテゴリに紐づく商品がある場合（400）
    """
    category = get_category(db, category_id)
    if category.products:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="このカテゴリに紐づく商品が存在するため削除できません",
        )
    db.delete(category)
    db.commit()
