"""
カートサービス

カート関連のビジネスロジック。
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.models.user import User
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartItemResponse, CartResponse


def _get_or_create_cart(db: Session, user: User) -> Cart:
    """ユーザーのカートを取得（なければ作成）する

    Args:
        db: DBセッション
        user: ユーザー

    Returns:
        Cart: カートオブジェクト
    """
    cart = db.query(Cart).filter(Cart.user_id == user.id).first()
    if not cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def get_cart(db: Session, user: User) -> CartResponse:
    """カートの内容を取得する

    Args:
        db: DBセッション
        user: ユーザー

    Returns:
        CartResponse: カート情報
    """
    cart = _get_or_create_cart(db, user)
    items = []
    total = 0.0
    for item in cart.items:
        subtotal = float(item.product.price) * item.quantity
        total += subtotal
        items.append(
            CartItemResponse(
                id=item.id,
                product_id=item.product_id,
                product_name=item.product.name,
                product_price=float(item.product.price),
                quantity=item.quantity,
                subtotal=subtotal,
            )
        )
    return CartResponse(id=cart.id, items=items, total=total)


def add_item_to_cart(
    db: Session, user: User, data: CartItemCreate
) -> CartResponse:
    """カートに商品を追加する

    同じ商品が既にカートにある場合は数量を加算する。

    Args:
        db: DBセッション
        user: ユーザー
        data: カートアイテム追加データ

    Returns:
        CartResponse: 更新後のカート情報

    Raises:
        HTTPException: 商品が存在しない場合（404）
        HTTPException: 在庫不足の場合（400）
    """
    # 商品の存在確認
    product = db.query(Product).filter(Product.id == data.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品が見つかりません",
        )

    cart = _get_or_create_cart(db, user)

    # 既にカートにある場合は数量加算
    existing_item = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id, CartItem.product_id == data.product_id)
        .first()
    )
    if existing_item:
        new_quantity = existing_item.quantity + data.quantity
        if new_quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"在庫不足です（在庫: {product.stock}）",
            )
        existing_item.quantity = new_quantity
    else:
        if data.quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"在庫不足です（在庫: {product.stock}）",
            )
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=data.product_id,
            quantity=data.quantity,
        )
        db.add(cart_item)

    db.commit()
    return get_cart(db, user)


def update_cart_item(
    db: Session, user: User, item_id: int, data: CartItemUpdate
) -> CartResponse:
    """カートアイテムの数量を更新する

    Args:
        db: DBセッション
        user: ユーザー
        item_id: カートアイテムID
        data: 更新データ

    Returns:
        CartResponse: 更新後のカート情報

    Raises:
        HTTPException: カートアイテムが存在しない場合（404）
        HTTPException: 在庫不足の場合（400）
    """
    cart = _get_or_create_cart(db, user)
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.cart_id == cart.id)
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="カートアイテムが見つかりません",
        )

    product = db.query(Product).filter(Product.id == item.product_id).first()
    if data.quantity > product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"在庫不足です（在庫: {product.stock}）",
        )

    item.quantity = data.quantity
    db.commit()
    return get_cart(db, user)


def remove_cart_item(db: Session, user: User, item_id: int) -> CartResponse:
    """カートから商品を削除する

    Args:
        db: DBセッション
        user: ユーザー
        item_id: カートアイテムID

    Returns:
        CartResponse: 更新後のカート情報

    Raises:
        HTTPException: カートアイテムが存在しない場合（404）
    """
    cart = _get_or_create_cart(db, user)
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.cart_id == cart.id)
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="カートアイテムが見つかりません",
        )
    db.delete(item)
    db.commit()
    return get_cart(db, user)
