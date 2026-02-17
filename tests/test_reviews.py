"""
レビューAPIテスト

レビュー投稿・一覧・削除のテスト。
"""


class TestListReviews:
    """レビュー一覧テスト"""

    def test_list_empty(self, client, test_product):
        """レビューが空の場合空リストが返ること"""
        response = client.get(
            f"/api/v1/products/{test_product.id}/reviews"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["average_rating"] == 0.0

    def test_list_not_found_product(self, client):
        """存在しない商品IDで404が返ること"""
        response = client.get("/api/v1/products/9999/reviews")
        assert response.status_code == 404


class TestCreateReview:
    """レビュー投稿テスト"""

    def test_create_success(self, client, auth_headers, test_product):
        """レビューを投稿できること"""
        response = client.post(
            f"/api/v1/products/{test_product.id}/reviews",
            headers=auth_headers,
            json={"rating": 5, "comment": "素晴らしい商品です"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["rating"] == 5
        assert data["comment"] == "素晴らしい商品です"

    def test_create_duplicate(self, client, auth_headers, test_product):
        """同一商品に重複レビューできないこと"""
        client.post(
            f"/api/v1/products/{test_product.id}/reviews",
            headers=auth_headers,
            json={"rating": 5, "comment": "1回目"},
        )
        response = client.post(
            f"/api/v1/products/{test_product.id}/reviews",
            headers=auth_headers,
            json={"rating": 3, "comment": "2回目"},
        )
        assert response.status_code == 400

    def test_create_invalid_rating(self, client, auth_headers, test_product):
        """不正な評価値でバリデーションエラーになること"""
        response = client.post(
            f"/api/v1/products/{test_product.id}/reviews",
            headers=auth_headers,
            json={"rating": 6},
        )
        assert response.status_code == 422

    def test_create_unauthorized(self, client, test_product):
        """未認証でレビュー投稿できないこと"""
        response = client.post(
            f"/api/v1/products/{test_product.id}/reviews",
            json={"rating": 5},
        )
        assert response.status_code == 401


class TestDeleteReview:
    """レビュー削除テスト"""

    def test_delete_own_review(self, client, auth_headers, test_product):
        """自分のレビューを削除できること"""
        create_res = client.post(
            f"/api/v1/products/{test_product.id}/reviews",
            headers=auth_headers,
            json={"rating": 5},
        )
        review_id = create_res.json()["id"]

        response = client.delete(
            f"/api/v1/reviews/{review_id}", headers=auth_headers
        )
        assert response.status_code == 204

    def test_delete_not_found(self, client, auth_headers):
        """存在しないレビューを削除で404が返ること"""
        response = client.delete(
            "/api/v1/reviews/9999", headers=auth_headers
        )
        assert response.status_code == 404
