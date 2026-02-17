"""
アプリケーション設定モジュール

環境変数からアプリケーション設定を読み込む。
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """アプリケーション設定クラス

    環境変数から設定値を読み込み、アプリ全体で利用する。

    Attributes:
        app_name: アプリケーション名
        database_url: データベース接続URL
        secret_key: JWT署名鍵
        algorithm: JWTアルゴリズム
        access_token_expire_minutes: アクセストークンの有効期間（分）
    """

    app_name: str = "EC Site API"
    database_url: str = "postgresql://ecsite:ecsite_password@db:5432/ecsite_db"
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"


settings = Settings()
