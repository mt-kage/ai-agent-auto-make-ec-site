# ai-agent-auto-make-ec-site

このリポジトリは、AIエージェント（Google Antigravity）に要件含めてすべてECサイトを作成してもらったデモプロジェクトです。

## 所要時間

| フェーズ | 所要時間 |
|---------|---------|
| 計画フェーズ（技術選定・設計・計画書作成） | 約2分 |
| 実装フェーズ（全コード・テスト・Docker環境・README） | 約12分 |
| 検証フェーズ（依存パッケージインストール + pytest 51テスト実行） | 約2分 |
| **合計（AIの実作業時間）** | **約15分** |

- **作成ファイル数**: 約40ファイル
- **テストケース数**: 51件（全パス）

----

# EC Site API

ECサイト用のREST APIシステムです。Python/FastAPIで構築し、Docker環境でローカル実行できます。

## 技術スタック

- **言語**: Python 3.12
- **フレームワーク**: FastAPI
- **データベース**: PostgreSQL 16
- **ORM**: SQLAlchemy 2.0
- **マイグレーション**: Alembic
- **認証**: JWT (python-jose + passlib/bcrypt)
- **テスト**: pytest + httpx
- **コンテナ**: Docker + docker-compose

## 機能一覧

| 機能 | 説明 |
|------|------|
| ユーザー管理 | 登録・ログイン（JWT）・プロフィール更新 |
| 商品管理 | CRUD・カテゴリ・ページネーション・検索・ソート |
| カート管理 | 商品追加・数量変更・削除・在庫チェック |
| 注文管理 | カートから注文作成・履歴・ステータス更新 |
| レビュー | 商品レビュー投稿・一覧・削除 |

## セットアップ

### Docker起動

```bash
docker-compose up --build -d
```

APIサーバーが `http://localhost:8000` で起動します。

### APIドキュメント

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API エンドポイント一覧

### 認証
| メソッド | パス | 説明 |
|---------|------|------|
| POST | `/api/v1/auth/register` | ユーザー登録 |
| POST | `/api/v1/auth/login` | ログイン・JWT発行 |

### ユーザー
| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/v1/users/me` | プロフィール取得 |
| PUT | `/api/v1/users/me` | プロフィール更新 |

### カテゴリ
| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/v1/categories` | カテゴリ一覧 |
| POST | `/api/v1/categories` | カテゴリ作成（管理者） |
| PUT | `/api/v1/categories/{id}` | カテゴリ更新（管理者） |
| DELETE | `/api/v1/categories/{id}` | カテゴリ削除（管理者） |

### 商品
| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/v1/products` | 商品一覧（検索・ページネーション対応） |
| GET | `/api/v1/products/{id}` | 商品詳細 |
| POST | `/api/v1/products` | 商品作成（管理者） |
| PUT | `/api/v1/products/{id}` | 商品更新（管理者） |
| DELETE | `/api/v1/products/{id}` | 商品削除（管理者） |

### カート
| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/v1/cart` | カート取得 |
| POST | `/api/v1/cart/items` | カートに商品追加 |
| PUT | `/api/v1/cart/items/{id}` | 数量更新 |
| DELETE | `/api/v1/cart/items/{id}` | カートから削除 |

### 注文
| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/v1/orders` | 注文一覧 |
| POST | `/api/v1/orders` | 注文作成 |
| GET | `/api/v1/orders/{id}` | 注文詳細 |
| PUT | `/api/v1/orders/{id}/status` | ステータス更新（管理者） |

### レビュー
| メソッド | パス | 説明 |
|---------|------|------|
| GET | `/api/v1/products/{id}/reviews` | レビュー一覧 |
| POST | `/api/v1/products/{id}/reviews` | レビュー投稿 |
| DELETE | `/api/v1/reviews/{id}` | レビュー削除 |

## テスト実行

### ローカルで実行（SQLiteインメモリDB使用）
```bash
pip install -r requirements.txt
pytest tests/ -v
```

### Docker内で実行
```bash
docker-compose run --rm api pytest tests/ -v
```

## プロジェクト構成

```
├── app/
│   ├── main.py              # FastAPIアプリ定義
│   ├── config.py            # 環境変数設定
│   ├── database.py          # DB接続管理
│   ├── dependencies.py      # 認証・認可
│   ├── models/              # SQLAlchemyモデル
│   ├── schemas/             # Pydanticスキーマ
│   ├── routers/             # APIエンドポイント
│   └── services/            # ビジネスロジック
├── tests/                   # ユニットテスト
├── alembic/                 # DBマイグレーション
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```
