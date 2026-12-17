from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.exceptions import NotFoundError
from app.models import Product
from app.services import product_service


def test_get_product_raises_not_found_when_database_returns_none() -> None:
    fake_db = MagicMock()
    fake_db.get.return_value = None

    with pytest.raises(NotFoundError, match="Product with id 5 not found"):
        product_service.get_product(fake_db, 5)

    fake_db.get.assert_called_once_with(Product, 5)


def test_get_product_route_returns_404_when_service_raises_not_found(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake_get_product(db, product_id):
        raise NotFoundError("Fake product is missing")

    monkeypatch.setattr(product_service, "get_product", fake_get_product)

    response = client.get("/api/products/7")

    assert response.status_code == 404
    assert response.json() == {"detail": "Fake product is missing"}
