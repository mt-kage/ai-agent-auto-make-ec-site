"""
注文サービス

注文関連のビジネスロジック。
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.cart import Cart, CartItem
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.models.user import User
from app.schemas.order import OrderCreate, OrderItemResponse, OrderResponse, OrderStatusUpdate


def create_order(db: Session, user: User, data: OrderCreate) -> OrderResponse:
    """カートの内容から注文を作成する

    カート内の商品の在庫を減らし、カートを空にする。

    Args:
        db: DBセッション
        user: ユーザー
        data: 注文作成データ

    Returns:
        OrderResponse: 作成された注文

    Raises:
        HTTPException: カートが空の場合（400）
        HTTPException: 在庫不足の場合（400）
    """
    cart = db.query(Cart).filter(Cart.user_id == user.id).first()
    if not cart or not cart.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="カートが空です",
        )

    # 在庫確認と注文明細作成
    order_items = []
    total_amount = 0.0

    for cart_item in cart.items:
        product = db.query(Product).filter(Product.id == cart_item.product_id).first()
        if product.stock < cart_item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"「{product.name}」の在庫が不足しています（在庫: {product.stock}, 要求: {cart_item.quantity}）",
            )
        subtotal = float(product.price) * cart_item.quantity
        total_amount += subtotal
        order_items.append(
            OrderItem(
                product_id=product.id,
                quantity=cart_item.quantity,
                price=float(product.price),
            )
        )
        # 在庫を減らす
        product.stock -= cart_item.quantity

    # 注文作成
    order = Order(
        user_id=user.id,
        total_amount=total_amount,
        shipping_address=data.shipping_address,
        items=order_items,
    )
    db.add(order)

    # カートを空にする
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()

    db.commit()
    db.refresh(order)

    return _build_order_response(order)


def get_orders(db: Session, user: User) -> list[OrderResponse]:
    """ユーザーの注文一覧を取得する

    Args:
        db: DBセッション
        user: ユーザー

    Returns:
        list[OrderResponse]: 注文一覧
    """
    orders = (
        db.query(Order)
        .filter(Order.user_id == user.id)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .order_by(Order.created_at.desc())
        .all()
    )
    return [_build_order_response(order) for order in orders]


def get_order(db: Session, user: User, order_id: int) -> OrderResponse:
    """注文詳細を取得する

    Args:
        db: DBセッション
        user: ユーザー
        order_id: 注文ID

    Returns:
        OrderResponse: 注文詳細

    Raises:
        HTTPException: 注文が存在しない場合（404）
    """
    order = (
        db.query(Order)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .filter(Order.id == order_id, Order.user_id == user.id)
        .first()
    )
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="注文が見つかりません",
        )
    return _build_order_response(order)


def update_order_status(
    db: Session, order_id: int, data: OrderStatusUpdate
) -> OrderResponse:
    """注文ステータスを更新する（管理者用）

    Args:
        db: DBセッション
        order_id: 注文ID
        data: ステータス更新データ

    Returns:
        OrderResponse: 更新された注文

    Raises:
        HTTPException: 注文が存在しない場合（404）
    """
    order = (
        db.query(Order)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="注文が見つかりません",
        )
    order.status = data.status
    db.commit()
    db.refresh(order)
    return _build_order_response(order)


def _build_order_response(order: Order) -> OrderResponse:
    """注文モデルからレスポンスを構築する

    Args:
        order: 注文モデル

    Returns:
        OrderResponse: 注文レスポンス
    """
    items = [
        OrderItemResponse(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name,
            quantity=item.quantity,
            price=float(item.price),
            subtotal=float(item.price) * item.quantity,
        )
        for item in order.items
    ]
    return OrderResponse(
        id=order.id,
        status=order.status,
        total_amount=float(order.total_amount),
        shipping_address=order.shipping_address,
        items=items,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )
