# ECサイトAPIシステム構築 実装計画

ECサイトに必要な機能を網羅したREST APIシステムを、Python/FastAPIで構築する。Docker環境でローカル実行可能とし、ユニットテスト・ドキュメントをコード内に整備する。

## 技術選定

| 項目 | 選定技術 | 理由 |
|------|---------|------|
| 言語 | Python 3.12 | 開発効率が高く、型ヒントによる安全性 |
| フレームワーク | FastAPI | 自動OpenAPIドキュメント生成、非同期対応、高速 |
| DB | PostgreSQL 16 | 信頼性の高いRDBMS、JSON型サポート |
| ORM | SQLAlchemy 2.0 + Alembic | 型安全なORM、マイグレーション管理 |
| 認証 | JWT (python-jose) | ステートレス認証 |
| パスワード | bcrypt (passlib) | セキュアなハッシュ化 |
| テスト | pytest + httpx | FastAPI公式推奨のテスト構成 |
| コンテナ | Docker + docker-compose | ローカル環境の再現性 |

## 実装する機能

### 1. ユーザー管理
- ユーザー登録（メール・パスワード）
- ログイン（JWT発行）
- プロフィール取得・更新
- 管理者権限管理

### 2. 商品管理
- 商品CRUD（管理者のみ作成・更新・削除）
- カテゴリ管理
- 商品一覧（ページネーション・フィルタリング・ソート）
- 商品検索（名前・カテゴリ）

### 3. カート管理
- カートへの商品追加
- カート内商品の数量変更・削除
- カート内容取得

### 4. 注文管理
- カートからの注文作成
- 注文履歴一覧
- 注文詳細取得
- 注文ステータス更新（管理者）

### 5. レビュー・評価
- 商品レビュー投稿
- レビュー一覧取得
- レビュー削除

## ディレクトリ構造

```
ai-agent-auto-make-ec-site/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPIアプリ定義
│   ├── config.py               # 環境変数・設定
│   ├── database.py             # DB接続・セッション管理
│   ├── models/                 # SQLAlchemyモデル
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── category.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── review.py
│   ├── schemas/                # Pydanticスキーマ
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── category.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── review.py
│   ├── routers/                # APIエンドポイント
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── products.py
│   │   ├── categories.py
│   │   ├── cart.py
│   │   ├── orders.py
│   │   └── reviews.py
│   ├── services/               # ビジネスロジック
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── category.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   └── review.py
│   └── dependencies.py        # 共通依存関数（認証等）
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # テスト共通設定
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_products.py
│   ├── test_categories.py
│   ├── test_cart.py
│   ├── test_orders.py
│   └── test_reviews.py
├── docs/
│   └── ec_api_system/
│       ├── task.md
│       ├── implementation_plan.md
│       └── walkthrough.md
└── README.md
```

## Proposed Changes

### Docker環境

#### [NEW] [Dockerfile](file:///Dockerfile)
- Python 3.12 slim ベースイメージ
- requirements.txtからの依存パッケージインストール
- uvicorn起動コマンド

#### [NEW] [docker-compose.yml](file:///docker-compose.yml)
- `api`: FastAPIアプリコンテナ（ポート8000）
- `db`: PostgreSQL 16コンテナ（ポート5432）
- ボリュームマウントでデータ永続化

---

### アプリケーション基盤

#### [NEW] [requirements.txt](file:///requirements.txt)
- FastAPI, uvicorn, SQLAlchemy, Alembic, psycopg2-binary, python-jose, passlib, bcrypt, httpx, pytest

#### [NEW] [app/main.py](file:///app/main.py)
- FastAPIアプリ定義、CORSミドルウェア、全ルーター登録

#### [NEW] [app/config.py](file:///app/config.py)
- 環境変数ベースの設定（DB URL、JWT秘密鍵等）

#### [NEW] [app/database.py](file:///app/database.py)
- SQLAlchemy Engine・SessionLocal・Base定義

#### [NEW] [app/dependencies.py](file:///app/dependencies.py)
- DB セッション取得、JWT認証、管理者権限チェック

---

### データモデル（`app/models/`）

各テーブルをSQLAlchemyで定義。主要なリレーション：

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    USER ||--o{ REVIEW : writes
    USER ||--|| CART : has
    CART ||--o{ CART_ITEM : contains
    CART_ITEM }o--|| PRODUCT : references
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER_ITEM }o--|| PRODUCT : references
    PRODUCT }o--|| CATEGORY : belongs_to
    REVIEW }o--|| PRODUCT : reviews
```

---

### APIエンドポイント（`app/routers/`）とビジネスロジック（`app/services/`）

| エンドポイント | メソッド | 説明 | 認証 |
|--------------|---------|------|------|
| `/api/v1/auth/register` | POST | ユーザー登録 | 不要 |
| `/api/v1/auth/login` | POST | ログイン・JWT発行 | 不要 |
| `/api/v1/users/me` | GET/PUT | プロフィール取得・更新 | 要 |
| `/api/v1/categories` | GET/POST | カテゴリ一覧・作成 | GET:不要 / POST:管理者 |
| `/api/v1/categories/{id}` | PUT/DELETE | カテゴリ更新・削除 | 管理者 |
| `/api/v1/products` | GET/POST | 商品一覧・作成 | GET:不要 / POST:管理者 |
| `/api/v1/products/{id}` | GET/PUT/DELETE | 商品詳細・更新・削除 | GET:不要 / 他:管理者 |
| `/api/v1/cart` | GET | カート取得 | 要 |
| `/api/v1/cart/items` | POST | カートに商品追加 | 要 |
| `/api/v1/cart/items/{id}` | PUT/DELETE | 数量変更・削除 | 要 |
| `/api/v1/orders` | GET/POST | 注文一覧・注文作成 | 要 |
| `/api/v1/orders/{id}` | GET/PUT | 注文詳細・ステータス更新 | 要/管理者 |
| `/api/v1/products/{id}/reviews` | GET/POST | レビュー一覧・投稿 | GET:不要 / POST:要 |
| `/api/v1/reviews/{id}` | DELETE | レビュー削除 | 要 |

---

### Pydanticスキーマ（`app/schemas/`）

各機能に対応するリクエスト/レスポンススキーマを定義。

---

### ユニットテスト（`tests/`）

#### [NEW] [tests/conftest.py](file:///tests/conftest.py)
- テスト用SQLiteインメモリDB設定
- テスト用FastAPIクライアント
- テスト用ユーザー・管理者ユーザー・商品などのフィクスチャ

各テストファイルで以下をテスト：
- 正常系（200/201レスポンス）
- 認証エラー（401）
- 権限エラー（403）
- バリデーションエラー（422）
- 存在しないリソース（404）

---

### ドキュメント

#### [NEW] [README.md](file:///README.md)
- プロジェクト概要、技術スタック、セットアップ手順、API一覧、テスト実行方法

## Verification Plan

### 自動テスト

```bash
# Docker環境でテスト実行
docker-compose run --rm api pytest tests/ -v
```

- 各機能のCRUD操作テスト
- 認証・認可フローテスト
- バリデーションテスト
- テスト用SQLiteインメモリDBを使用（PostgreSQL不要）

### 手動検証

1. **Docker起動確認**
   ```bash
   docker-compose up --build -d
   ```
   ブラウザで `http://localhost:8000/docs` にアクセスし、Swagger UIが表示されることを確認

2. **APIエンドポイント動作確認**
   - Swagger UI上でユーザー登録→ログイン→商品操作→カート→注文の一連のフローを実行
