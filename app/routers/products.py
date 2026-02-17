"""
商品ルーター

商品CRUD・検索エンドポイント。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_admin_user
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)
from app.services.product import (
    create_product,
    delete_product,
    get_product,
    get_products,
    update_product,
)

router = APIRouter(prefix="/api/v1/products", tags=["商品"])


@router.get(
    "",
    response_model=ProductListResponse,
    summary="商品一覧取得",
    description="商品一覧を取得する。ページネーション、カテゴリフィルタ、名前検索、ソートに対応。認証不要。",
)
def list_products(
    page: int = Query(1, ge=1, description="ページ番号"),
    per_page: int = Query(20, ge=1, le=100, description="1ページあたりの件数"),
    category_id: int | None = Query(None, description="カテゴリIDでフィルタ"),
    search: str | None = Query(None, description="商品名で検索"),
    sort_by: str = Query("created_at", description="ソート対象（name, price, created_at）"),
    sort_order: str = Query("desc", description="ソート順（asc, desc）"),
    db: Session = Depends(get_db),
):
    """商品一覧エンドポイント"""
    products, total = get_products(
        db, page=page, per_page=per_page,
        category_id=category_id, search=search,
        sort_by=sort_by, sort_order=sort_order,
    )
    return ProductListResponse(
        items=products, total=total, page=page, per_page=per_page
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="商品詳細取得",
    description="指定IDの商品詳細を取得する。認証不要。",
)
def get_product_detail(product_id: int, db: Session = Depends(get_db)):
    """商品詳細エンドポイント"""
    return get_product(db, product_id)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=201,
    summary="商品作成",
    description="新規商品を作成する。管理者権限が必要。",
)
def create(
    data: ProductCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """商品作成エンドポイント（管理者のみ）"""
    return create_product(db, data)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="商品更新",
    description="商品情報を更新する。管理者権限が必要。",
)
def update(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """商品更新エンドポイント（管理者のみ）"""
    return update_product(db, product_id, data)


@router.delete(
    "/{product_id}",
    status_code=204,
    summary="商品削除",
    description="商品を削除する。管理者権限が必要。",
)
def delete(
    product_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """商品削除エンドポイント（管理者のみ）"""
    delete_product(db, product_id)
