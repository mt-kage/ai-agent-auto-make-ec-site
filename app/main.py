"""
ECサイトAPI メインアプリケーション

FastAPIアプリケーションの定義、ルーター登録、起動時処理を行う。
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import auth, cart, categories, orders, products, reviews, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    """アプリケーションのライフスパンイベントハンドラ

    起動時にDBテーブルを自動作成する。
    """
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "ECサイト用REST APIシステム。"
        "ユーザー管理、商品管理、カート、注文、レビュー機能を提供します。"
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORSミドルウェア
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ルーター登録
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(reviews.router)


@app.get("/", tags=["ヘルスチェック"])
def root():
    """ヘルスチェックエンドポイント"""
    return {
        "message": "EC Site API is running",
        "version": "1.0.0",
        "docs": "/docs",
    }
