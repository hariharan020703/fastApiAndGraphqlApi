from fastapi.testclient import TestClient
from httpx import Response

CREATE_PRODUCT = """
mutation CreateProduct($input: ProductInput!) {
  createProduct(input: $input) {
    name
    price
    category {
      name
    }
  }
}
"""


def run_graphql(client: TestClient, query: str, variables: dict | None = None) -> Response:
    return client.post("/graphql", json={"query": query, "variables": variables})


def test_products_query_returns_products_with_category(client: TestClient, product: dict) -> None:
    response = run_graphql(client, "{ products { name price category { name } } }")

    assert response.status_code == 200
    assert response.json() == {
        "data": {
            "products": [
                {"name": "Laptop", "price": 55000.0, "category": {"name": "Electronics"}},
            ]
        }
    }


def test_create_product_mutation_creates_product(client: TestClient, category: dict) -> None:
    variables = {"input": {"name": "Mouse", "price": 499, "stock": 50, "categoryId": category["id"]}}

    response = run_graphql(client, CREATE_PRODUCT, variables)

    assert response.json() == {
        "data": {
            "createProduct": {"name": "Mouse", "price": 499.0, "category": {"name": "Electronics"}},
        }
    }


def test_create_product_mutation_with_negative_price_returns_error(client: TestClient, category: dict) -> None:
    variables = {"input": {"name": "Mouse", "price": -5, "stock": 50, "categoryId": category["id"]}}

    response = run_graphql(client, CREATE_PRODUCT, variables)

    assert response.status_code == 200
    body = response.json()
    assert body["data"] is None
    assert "Input should be greater than 0" in body["errors"][0]["message"]


def test_product_query_with_unknown_id_returns_error(client: TestClient) -> None:
    response = run_graphql(client, "{ product(id: 999) { name } }")

    body = response.json()
    assert body["data"] == {"product": None}
    assert body["errors"][0]["message"] == "Product with id 999 not found"


def test_product_created_with_graphql_is_visible_in_rest(client: TestClient, category: dict) -> None:
    variables = {"input": {"name": "Mouse", "price": 499, "stock": 50, "categoryId": category["id"]}}
    run_graphql(client, CREATE_PRODUCT, variables)

    response = client.get("/api/products")

    assert [product["name"] for product in response.json()] == ["Mouse"]
