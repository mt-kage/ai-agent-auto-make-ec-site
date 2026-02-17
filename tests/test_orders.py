"""
注文APIテスト

注文作成・一覧・詳細・ステータス更新のテスト。
"""


class TestCreateOrder:
    """注文作成テスト"""

    def test_create_order_success(self, client, auth_headers, test_product):
        """カートから注文を作成できること"""
        # カートに商品追加
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 2},
        )
        # 注文作成
        response = client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "pending"
        assert data["total_amount"] == 2000.0
        assert len(data["items"]) == 1
        assert data["shipping_address"] == "東京都渋谷区1-1-1"

    def test_create_order_empty_cart(self, client, auth_headers):
        """カートが空の場合注文できないこと"""
        response = client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        assert response.status_code == 400

    def test_cart_cleared_after_order(self, client, auth_headers, test_product):
        """注文後にカートが空になること"""
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        cart = client.get("/api/v1/cart", headers=auth_headers)
        assert cart.json()["items"] == []


class TestGetOrders:
    """注文一覧・詳細テスト"""

    def test_list_orders(self, client, auth_headers, test_product):
        """注文一覧を取得できること"""
        # 注文作成
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        response = client.get("/api/v1/orders", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["total"] == 1

    def test_get_order_detail(self, client, auth_headers, test_product):
        """注文詳細を取得できること"""
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        order_res = client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        order_id = order_res.json()["id"]

        response = client.get(
            f"/api/v1/orders/{order_id}", headers=auth_headers
        )
        assert response.status_code == 200
        assert response.json()["id"] == order_id


class TestUpdateOrderStatus:
    """注文ステータス更新テスト"""

    def test_update_status(self, client, auth_headers, admin_headers, test_product):
        """管理者が注文ステータスを更新できること"""
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        order_res = client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        order_id = order_res.json()["id"]

        response = client.put(
            f"/api/v1/orders/{order_id}/status",
            headers=admin_headers,
            json={"status": "confirmed"},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "confirmed"

    def test_update_status_unauthorized(self, client, auth_headers, test_product):
        """一般ユーザーがステータス更新できないこと"""
        client.post(
            "/api/v1/cart/items",
            headers=auth_headers,
            json={"product_id": test_product.id, "quantity": 1},
        )
        order_res = client.post(
            "/api/v1/orders",
            headers=auth_headers,
            json={"shipping_address": "東京都渋谷区1-1-1"},
        )
        order_id = order_res.json()["id"]

        response = client.put(
            f"/api/v1/orders/{order_id}/status",
            headers=auth_headers,
            json={"status": "confirmed"},
        )
        assert response.status_code == 403
