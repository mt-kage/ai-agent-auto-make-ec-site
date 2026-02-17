"""
テスト共通設定

テスト用のSQLiteインメモリDB、FastAPIテストクライアント、
共通フィクスチャを定義する。
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.services.auth import get_password_hash

# テスト用SQLiteインメモリDB
SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """テスト用DBセッション"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    """各テスト前にテーブルを再作成する"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """FastAPIテストクライアント"""
    return TestClient(app)


@pytest.fixture
def db():
    """テスト用DBセッション"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def test_user(db):
    """テスト用一般ユーザー"""
    from app.models.user import User

    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("password123"),
        name="テストユーザー",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_admin(db):
    """テスト用管理者ユーザー"""
    from app.models.user import User

    admin = User(
        email="admin@example.com",
        hashed_password=get_password_hash("admin123"),
        name="管理者",
        is_admin=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture
def user_token(client, test_user):
    """一般ユーザーのJWTトークン"""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "test@example.com", "password": "password123"},
    )
    return response.json()["access_token"]


@pytest.fixture
def admin_token(client, test_admin):
    """管理者のJWTトークン"""
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(user_token):
    """一般ユーザー認証ヘッダー"""
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture
def admin_headers(admin_token):
    """管理者認証ヘッダー"""
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def test_category(db):
    """テスト用カテゴリ"""
    from app.models.category import Category

    category = Category(name="テストカテゴリ", description="テスト用のカテゴリです")
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@pytest.fixture
def test_product(db, test_category):
    """テスト用商品"""
    from app.models.product import Product

    product = Product(
        name="テスト商品",
        description="テスト用の商品です",
        price=1000.00,
        stock=10,
        category_id=test_category.id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
