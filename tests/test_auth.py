"""
認証APIテスト

ユーザー登録・ログインのテスト。
"""


class TestRegister:
    """ユーザー登録テスト"""

    def test_register_success(self, client):
        """正常にユーザー登録ができること"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "new@example.com",
                "password": "password123",
                "name": "新規ユーザー",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "new@example.com"
        assert data["name"] == "新規ユーザー"
        assert data["is_admin"] is False
        assert "id" in data

    def test_register_duplicate_email(self, client, test_user):
        """重複メールアドレスで登録できないこと"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "test@example.com",
                "password": "password123",
                "name": "別ユーザー",
            },
        )
        assert response.status_code == 400

    def test_register_invalid_email(self, client):
        """不正なメールアドレスでバリデーションエラーになること"""
        response = client.post(
            "/api/v1/auth/register",
            json={
                "email": "invalid",
                "password": "password123",
                "name": "テスト",
            },
        )
        assert response.status_code == 422


class TestLogin:
    """ログインテスト"""

    def test_login_success(self, client, test_user):
        """正常にログインしてトークンを取得できること"""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "password123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, test_user):
        """誤ったパスワードでログインできないこと"""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "wrong"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        """存在しないユーザーでログインできないこと"""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "noone@example.com", "password": "password123"},
        )
        assert response.status_code == 401
