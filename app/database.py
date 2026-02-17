"""
データベース接続モジュール

SQLAlchemy EngineおよびSessionの設定を管理する。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """SQLAlchemy Declarative Base クラス

    全モデルがこのクラスを継承する。
    """

    pass


def get_db():
    """DBセッションを生成するジェネレータ

    FastAPIの依存性注入で使用する。
    リクエスト終了時にセッションを自動クローズする。

    Yields:
        Session: SQLAlchemy DBセッション
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
