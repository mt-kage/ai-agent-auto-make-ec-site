"""
カートルーター

カート操作エンドポイント。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartResponse
from app.services.cart import add_item_to_cart, get_cart, remove_cart_item, update_cart_item

router = APIRouter(prefix="/api/v1/cart", tags=["カート"])


@router.get(
    "",
    response_model=CartResponse,
    summary="カート取得",
    description="ログイン中のユーザーのカート内容を取得する。",
)
def get_my_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """カート取得エンドポイント"""
    return get_cart(db, current_user)


@router.post(
    "/items",
    response_model=CartResponse,
    summary="カートに商品追加",
    description="カートに商品を追加する。同じ商品が既にカートにある場合は数量を加算する。",
)
def add_item(
    data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """カートアイテム追加エンドポイント"""
    return add_item_to_cart(db, current_user, data)


@router.put(
    "/items/{item_id}",
    response_model=CartResponse,
    summary="カートアイテム数量更新",
    description="カート内の商品の数量を更新する。",
)
def update_item(
    item_id: int,
    data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """カートアイテム数量更新エンドポイント"""
    return update_cart_item(db, current_user, item_id, data)


@router.delete(
    "/items/{item_id}",
    response_model=CartResponse,
    summary="カートから商品削除",
    description="カートから商品を削除する。",
)
def remove_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """カートアイテム削除エンドポイント"""
    return remove_cart_item(db, current_user, item_id)
