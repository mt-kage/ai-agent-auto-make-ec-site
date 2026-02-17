"""
カートAPIテスト

カート操作のテスト。
"""


class TestGetCart:
    """カート取得テスト"""

    def test_get_empty_cart(self, client, auth_headers):
        """空のカートを取得できること"""
        response = client.get("/api/v1/cart", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0.0

    def test_get_cart_unauthorized(self, client):
        """未認証でカートを取得できないこと"""
        response = client.get("/api/v1/cart")
        assert response.status_code == 401


class TestAddToCart:
    """カートに商品追加テスト"""

    def test_add_item_success(self, client, auth_headers, test_product):
        """カートに商品を追加できること"""
        response = client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2},
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 2
        assert data["total"] == 2000.0

    def test_add_item_accumulate(self, client, auth_headers, test_product):
        """同じ商品を追加すると数量が加算されること"""
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2},
        )
        response = client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 3},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["items"][0]["quantity"] == 5

    def test_add_item_out_of_stock(self, client, auth_headers, test_product):
        """在庫超過で追加できないこと"""
        response = client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 99},
        )
        assert response.status_code == 400

    def test_add_nonexistent_product(self, client, auth_headers):
        """存在しない商品を追加できないこと"""
        response = client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": 9999, "quantity": 1},
        )
        assert response.status_code == 404


class TestUpdateCartItem:
    """カートアイテム更新テスト"""

    def test_update_quantity(self, client, auth_headers, test_product):
        """カートアイテムの数量を更新できること"""
        add_res = client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        item_id = add_res.json()["items"][0]["id"]

        response = client.put(
            f"/api/v1/cart/items/{item_id}",
            headers=auth_headers,
            json={"quantity": 5},
        )
        assert response.status_code == 200
        assert response.json()["items"][0]["quantity"] == 5


class TestRemoveCartItem:
    """カートアイテム削除テスト"""

    def test_remove_item(self, client, auth_headers, test_product):
        """カートからアイテムを削除できること"""
        add_res = client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        item_id = add_res.json()["items"][0]["id"]

        response = client.delete(
            f"/api/v1/cart/items/{item_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["items"] == []
