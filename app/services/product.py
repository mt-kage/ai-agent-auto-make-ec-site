"""
商品サービス

商品関連のビジネスロジック。
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def get_products(
    db: Session,
    page: int = 1,
    per_page: int = 20,
    category_id: int | None = None,
    search: str | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
) -> tuple[list[Product], int]:
    """商品一覧を取得する（ページネーション・フィルタ・ソート対応）

    Args:
        db: DBセッション
        page: ページ番号（1始まり）
        per_page: 1ページあたりの件数
        category_id: カテゴリIDによるフィルタ
        search: 商品名による検索
        sort_by: ソート対象カラム（name, price, created_at）
        sort_order: ソート順（asc, desc）

    Returns:
        tuple: (商品リスト, 全件数)
    """
    query = db.query(Product).options(joinedload(Product.category))

    # フィルタリング
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    # 全件数取得
    total = query.count()

    # ソート
    sort_column = getattr(Product, sort_by, Product.created_at)
    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # ページネーション
    offset = (page - 1) * per_page
    products = query.offset(offset).limit(per_page).all()

    return products, total


def get_product(db: Session, product_id: int) -> Product:
    """IDで商品を取得する

    Args:
        db: DBセッション
        product_id: 商品ID

    Returns:
        Product: 商品オブジェクト

    Raises:
        HTTPException: 商品が存在しない場合（404）
    """
    product = (
        db.query(Product)
        .options(joinedload(Product.category))
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品が見つかりません",
        )
    return product


def create_product(db: Session, data: ProductCreate) -> Product:
    """商品を作成する

    Args:
        db: DBセッション
        data: 商品作成データ

    Returns:
        Product: 作成された商品
    """
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    # カテゴリも含めて取得し直す
    return get_product(db, product.id)


def update_product(
    db: Session, product_id: int, data: ProductUpdate
) -> Product:
    """商品を更新する

    Args:
        db: DBセッション
        product_id: 商品ID
        data: 更新データ

    Returns:
        Product: 更新された商品
    """
    product = get_product(db, product_id)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return get_product(db, product.id)


def delete_product(db: Session, product_id: int) -> None:
    """商品を削除する

    Args:
        db: DBセッション
        product_id: 商品ID
    """
    product = get_product(db, product_id)
    db.delete(product)
    db.commit()
