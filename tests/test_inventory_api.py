import pytest
from unittest.mock import MagicMock, patch

from inventory_app.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_get_inventory_returns_seed_data(client):
    response = client.get("/inventory")

    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert data[0]["name"] == "Organic Almond Milk"


def test_get_inventory_item_by_id(client):
    response = client.get("/inventory/1")

    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == 1
    assert data["name"] == "Organic Almond Milk"


def test_add_inventory_item(client):
    payload = {
        "name": "Bananas",
        "category": "Produce",
        "price": 1.25,
        "stock": 50,
        "barcode": "123456789012"
    }

    response = client.post("/inventory", json=payload)

    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Bananas"
    assert data["stock"] == 50


def test_patch_inventory_item(client):
    response = client.patch("/inventory/1", json={"price": 4.99, "stock": 18})

    assert response.status_code == 200
    data = response.get_json()
    assert data["price"] == 4.99
    assert data["stock"] == 18


def test_delete_inventory_item(client):
    client.post("/inventory", json={"name": "Test Item", "category": "Test", "price": 2.0, "stock": 5})
    response = client.delete("/inventory/2")

    assert response.status_code == 200
    assert response.get_json()["message"] == "Item deleted successfully"


def test_search_product_details_uses_external_api(client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Filtered water, almonds, cane sugar",
            "nutriscore_grade": "a"
        }
    }

    with patch("inventory_app.app.requests.get", return_value=mock_response):
        response = client.get("/api/products?query=Organic Almond Milk")

    assert response.status_code == 200
    data = response.get_json()
    assert data["product_name"] == "Organic Almond Milk"
    assert data["brands"] == "Silk"


def test_import_product_adds_external_data_to_inventory(client):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "code": "555555555555",
            "product_name": "Imported Oat Milk",
            "brands": "Test Brand",
            "ingredients_text": "Oats, water",
            "nutriscore_grade": "a",
        },
    }

    with patch("inventory_app.app.requests.get", return_value=mock_response):
        response = client.post(
            "/api/products/import",
            json={"query": "Imported Oat Milk", "price": 5.25, "stock": 12},
        )

    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Imported Oat Milk"
    assert data["brands"] == "Test Brand"
    assert client.get("/inventory").get_json()[-1]["id"] == data["id"]


def test_get_missing_item_returns_404(client):
    response = client.get("/inventory/9999")

    assert response.status_code == 404
