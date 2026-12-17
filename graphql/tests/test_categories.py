from fastapi.testclient import TestClient


def test_create_category_returns_201(client: TestClient) -> None:
    response = client.post("/api/categories", json={"name": "Books", "description": "Reading"})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Books", "description": "Reading"}


def test_list_categories_returns_all_categories(client: TestClient, category: dict) -> None:
    client.post("/api/categories", json={"name": "Books"})

    response = client.get("/api/categories")

    assert response.status_code == 200
    assert [item["name"] for item in response.json()] == ["Electronics", "Books"]


def test_update_category_returns_new_values(client: TestClient, category: dict) -> None:
    response = client.put(
        f"/api/categories/{category['id']}",
        json={"name": "Devices", "description": "All devices"},
    )

    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Devices", "description": "All devices"}


def test_delete_empty_category_returns_204_and_category_is_gone(client: TestClient, category: dict) -> None:
    delete_response = client.delete(f"/api/categories/{category['id']}")
    get_response = client.get(f"/api/categories/{category['id']}")

    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_create_category_with_duplicate_name_returns_409(client: TestClient, category: dict) -> None:
    response = client.post("/api/categories", json={"name": "Electronics"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Category with name 'Electronics' already exists"}


def test_create_category_with_empty_name_returns_422(client: TestClient) -> None:
    response = client.post("/api/categories", json={"name": ""})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "name"]


def test_delete_category_with_products_returns_409(client: TestClient, product: dict) -> None:
    response = client.delete(f"/api/categories/{product['category_id']}")

    assert response.status_code == 409
    assert response.json() == {"detail": "Category with id 1 has products, so it cannot be deleted"}
