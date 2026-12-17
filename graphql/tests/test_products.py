import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def catalog(client: TestClient) -> None:
    client.post("/api/categories", json={"name": "Electronics"})
    client.post("/api/categories", json={"name": "Books"})
    client.post("/api/products", json={"name": "Laptop", "price": 55000, "stock": 5, "category_id": 1})
    client.post("/api/products", json={"name": "Mouse", "price": 499, "stock": 50, "category_id": 1})
    client.post("/api/products", json={"name": "Keyboard", "price": 1500, "stock": 20, "category_id": 1})
    client.post("/api/products", json={"name": "Python Book", "price": 799, "stock": 10, "category_id": 2})


def test_create_product_returns_201_with_category(client: TestClient, category: dict) -> None:
    response = client.post(
        "/api/products",
        json={"name": "Mouse", "price": 499, "stock": 50, "category_id": category["id"]},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Mouse"
    assert body["price"] == 499
    assert body["stock"] == 50
    assert body["category"] == {"id": 1, "name": "Electronics", "description": "Gadgets"}


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("price", 0),
        ("price", -5),
        ("stock", -1),
        ("price", "abc"),
    ],
)
def test_create_product_with_invalid_data_returns_422(
    client: TestClient, category: dict, field: str, bad_value: object
) -> None:
    data = {"name": "Mouse", "price": 499, "stock": 50, "category_id": category["id"]}
    data[field] = bad_value

    response = client.post("/api/products", json=data)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_get_unknown_product_returns_404(client: TestClient) -> None:
    response = client.get("/api/products/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Product with id 999 not found"}


def test_create_product_with_unknown_category_returns_404(client: TestClient) -> None:
    response = client.post(
        "/api/products",
        json={"name": "Mouse", "price": 499, "stock": 50, "category_id": 999},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Category with id 999 not found"}


@pytest.mark.parametrize(
    "params, expected_names",
    [
        ({}, ["Laptop", "Mouse", "Keyboard", "Python Book"]),
        ({"category_id": 2}, ["Python Book"]),
        ({"min_price": 500, "max_price": 2000}, ["Keyboard", "Python Book"]),
        ({"search": "key"}, ["Keyboard"]),
        ({"skip": 1, "limit": 2}, ["Mouse", "Keyboard"]),
    ],
)
def test_list_products_with_filters(
    client: TestClient, catalog: None, params: dict, expected_names: list[str]
) -> None:
    response = client.get("/api/products", params=params)

    assert response.status_code == 200
    assert [product["name"] for product in response.json()] == expected_names


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"skip": -1}])
def test_list_products_with_bad_query_params_returns_422(client: TestClient, params: dict) -> None:
    response = client.get("/api/products", params=params)

    assert response.status_code == 422


def test_update_product_returns_new_values(client: TestClient, product: dict) -> None:
    response = client.put(
        f"/api/products/{product['id']}",
        json={"name": "Gaming Laptop", "price": 75000, "stock": 2, "category_id": product["category_id"]},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Gaming Laptop"
    assert body["price"] == 75000
    assert body["stock"] == 2
    assert body["created_at"] == product["created_at"]


def test_delete_product_returns_204_and_product_is_gone(client: TestClient, product: dict) -> None:
    delete_response = client.delete(f"/api/products/{product['id']}")
    get_response = client.get(f"/api/products/{product['id']}")

    assert delete_response.status_code == 204
    assert get_response.status_code == 404
