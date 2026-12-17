import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.engine import Engine


def create_products_in_different_categories(client: TestClient, count: int) -> None:
    for number in range(count):
        category = client.post("/api/categories", json={"name": f"Category {number}"}).json()
        client.post(
            "/api/products",
            json={"name": f"Product {number}", "price": 10, "stock": 1, "category_id": category["id"]},
        )


def count_sql_queries(client: TestClient, engine: Engine, query: str) -> int:
    statements = []

    def remember_statement(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", remember_statement)
    client.post("/graphql", json={"query": query})
    event.remove(engine, "before_cursor_execute", remember_statement)
    return len(statements)


@pytest.mark.parametrize("product_count", [5, 50])
def test_products_query_runs_one_sql_query(client: TestClient, engine: Engine, product_count: int) -> None:
    create_products_in_different_categories(client, product_count)

    query_count = count_sql_queries(client, engine, "{ products { name category { name } } }")

    assert query_count == 1
