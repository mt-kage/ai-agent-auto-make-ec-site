"""
商品APIテスト

商品CRUD・検索のテスト。
"""


class TestListProducts:
    """商品一覧テスト"""

    def test_list_empty(self, client):
        """商品が空の場合空リストが返ること"""
        response = client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0

    def test_list_with_data(self, client, test_product):
        """商品が存在する場合一覧が返ること"""
        response = client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["total"] == 1

    def test_list_with_search(self, client, test_product):
        """商品名で検索できること"""
        response = client.get("/api/v1/products?search=テスト")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1

    def test_list_search_no_match(self, client, test_product):
        """マッチしない検索で空リストが返ること"""
        response = client.get("/api/v1/products?search=存在しない商品")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 0


class TestGetProduct:
    """商品詳細テスト"""

    def test_get_success(self, client, test_product):
        """商品詳細を取得できること"""
        response = client.get(f"/api/v1/products/{test_product.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "テスト商品"
        assert data["price"] == 1000.0

    def test_get_not_found(self, client):
        """存在しない商品IDで404が返ること"""
        response = client.get("/api/v1/products/9999")
        assert response.status_code == 404


class TestCreateProduct:
    """商品作成テスト"""

    def test_create_success(self, client, admin_headers, test_category):
        """管理者が商品を作成できること"""
        response = client.post(
            "/api/v1/products",
            headers=admin_headers,
            json={
                "name": "新商品",
                "description": "説明",
                "price": 2000.0,
                "stock": 5,
                "category_id": test_category.id,
            },
        )
        assert response.status_code == 201
        assert response.json()["name"] == "新商品"

    def test_create_unauthorized(self, client, auth_headers, test_category):
        """一般ユーザーが商品を作成できないこと"""
        response = client.post(
            "/api/v1/products",
            headers=auth_headers,
            json={
                "name": "新商品",
                "price": 2000.0,
                "stock": 5,
                "category_id": test_category.id,
            },
        )
        assert response.status_code == 403


class TestUpdateProduct:
    """商品更新テスト"""

    def test_update_success(self, client, admin_headers, test_product):
        """管理者が商品を更新できること"""
        response = client.put(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers,
            json={"name": "更新商品", "price": 1500.0},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "更新商品"
        assert data["price"] == 1500.0


class TestDeleteProduct:
    """商品削除テスト"""

    def test_delete_success(self, client, admin_headers, test_product):
        """管理者が商品を削除できること"""
        response = client.delete(
            f"/api/v1/products/{test_product.id}",
            headers=admin_headers,
        )
        assert response.status_code == 204
