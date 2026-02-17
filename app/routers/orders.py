"""
注文ルーター

注文作成・一覧・詳細・ステータス更新エンドポイント。
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_admin_user, get_current_user
from app.models.user import User
from app.schemas.order import OrderCreate, OrderListResponse, OrderResponse, OrderStatusUpdate
from app.services.order import create_order, get_order, get_orders, update_order_status

router = APIRouter(prefix="/api/v1/orders", tags=["注文"])


@router.get(
    "",
    response_model=OrderListResponse,
    summary="注文一覧取得",
    description="ログイン中のユーザーの注文履歴を取得する。",
)
def list_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """注文一覧エンドポイント"""
    orders = get_orders(db, current_user)
    return OrderListResponse(items=orders, total=len(orders))


@router.post(
    "",
    response_model=OrderResponse,
    status_code=201,
    summary="注文作成",
    description="カートの内容から注文を作成する。カートは注文後に空になる。",
)
def create(
    data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """注文作成エンドポイント"""
    return create_order(db, current_user, data)


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="注文詳細取得",
    description="指定IDの注文詳細を取得する。自分の注文のみ取得可能。",
)
def get_detail(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """注文詳細エンドポイント"""
    return get_order(db, current_user, order_id)


@router.put(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="注文ステータス更新",
    description="注文のステータスを更新する。管理者権限が必要。",
)
def update_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin_user),
):
    """注文ステータス更新エンドポイント（管理者のみ）"""
    return update_order_status(db, order_id, data)
