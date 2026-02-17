"""
ユーザーAPIテスト

プロフィール取得・更新のテスト。
"""


class TestGetProfile:
    """プロフィール取得テスト"""

    def test_get_profile_success(self, client, auth_headers):
        """認証済みユーザーがプロフィールを取得できること"""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["name"] == "テストユーザー"

    def test_get_profile_unauthorized(self, client):
        """未認証でプロフィール取得できないこと"""
        response = client.get("/api/v1/users/me")
        assert response.status_code == 401


class TestUpdateProfile:
    """プロフィール更新テスト"""

    def test_update_name(self, client, auth_headers):
        """名前を更新できること"""
        response = client.put(
            "/api/v1/users/me",
            headers=auth_headers,
            json={"name": "更新後ユーザー"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "更新後ユーザー"

    def test_update_email(self, client, auth_headers):
        """メールアドレスを更新できること"""
        response = client.put(
            "/api/v1/users/me",
            headers=auth_headers,
            json={"email": "updated@example.com"},
        )
        assert response.status_code == 200
        assert response.json()["email"] == "updated@example.com"
