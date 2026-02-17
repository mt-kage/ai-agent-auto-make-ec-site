"""
カテゴリAPIテスト

カテゴリCRUDのテスト。
"""


class TestListCategories:
    """カテゴリ一覧テスト"""

    def test_list_empty(self, client):
        """カテゴリが空の場合空リストが返ること"""
        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_with_data(self, client, test_category):
        """カテゴリが存在する場合一覧が返ること"""
        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "テストカテゴリ"


class TestCreateCategory:
    """カテゴリ作成テスト"""

    def test_create_success(self, client, admin_headers):
        """管理者がカテゴリを作成できること"""
        response = client.post(
            "/api/v1/categories",
            headers=admin_headers,
            json={"name": "新カテゴリ", "description": "説明"},
        )
        assert response.status_code == 201
        assert response.json()["name"] == "新カテゴリ"

    def test_create_unauthorized(self, client, auth_headers):
        """一般ユーザーがカテゴリを作成できないこと"""
        response = client.post(
            "/api/v1/categories",
            headers=auth_headers,
            json={"name": "新カテゴリ"},
        )
        assert response.status_code == 403

    def test_create_duplicate(self, client, admin_headers, test_category):
        """同名カテゴリを作成できないこと"""
        response = client.post(
            "/api/v1/categories",
            headers=admin_headers,
            json={"name": "テストカテゴリ"},
        )
        assert response.status_code == 400


class TestUpdateCategory:
    """カテゴリ更新テスト"""

    def test_update_success(self, client, admin_headers, test_category):
        """管理者がカテゴリを更新できること"""
        response = client.put(
            f"/api/v1/categories/{test_category.id}",
            headers=admin_headers,
            json={"name": "更新カテゴリ"},
        )
        assert response.status_code == 200
        assert response.json()["name"] == "更新カテゴリ"


class TestDeleteCategory:
    """カテゴリ削除テスト"""

    def test_delete_success(self, client, admin_headers, test_category):
        """管理者がカテゴリを削除できること"""
        response = client.delete(
            f"/api/v1/categories/{test_category.id}",
            headers=admin_headers,
        )
        assert response.status_code == 204

    def test_delete_with_products(self, client, admin_headers, test_product):
        """商品が紐づくカテゴリを削除できないこと"""
        response = client.delete(
            f"/api/v1/categories/{test_product.category_id}",
            headers=admin_headers,
        )
        assert response.status_code == 400
