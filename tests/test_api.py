import pytest
from api import app
from database import insert_product, open_database
from fastapi.testclient import TestClient
from product import Product

client = TestClient(app)


@pytest.fixture
def database_path(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setattr("api.DATABASE", path)
    return path


def test_list_products_when_inventory_is_empty(database_path):
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


def test_list_products_returns_saved_products(database_path):
    connection = open_database(database_path)
    product = Product("Logitech Mouse", 150.99, 5, "Gaming")
    insert_product(connection, product)
    connection.close()
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == [
        {"name": "Logitech Mouse", "price": 150.99, "stock": 5, "category": "Gaming"}
    ]


def test_get_product_by_name(database_path):
    connection = open_database(database_path)
    insert_product(connection, Product("Logitech Mouse", 150.99, 5, "Gaming"))
    connection.close()
    response = client.get("/products/Logitech Mouse")
    assert response.status_code == 200
    assert response.json() == {
        "name": "Logitech Mouse",
        "price": 150.99,
        "stock": 5,
        "category": "Gaming",
    }


def test_get_missing_product(database_path):
    response = client.get("/products/Monitor")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product 'Monitor' not found"}


def test_api_saves_products(database_path):
    response = client.post(
        "/products",
        json={
            "name": "Logitech Mouse",
            "price": 150.99,
            "stock": 5,
            "category": "Gaming",
        },
    )
    assert response.status_code == 201
    assert response.json() == {
        "name": "Logitech Mouse",
        "price": 150.99,
        "stock": 5,
        "category": "Gaming",
    }
    new_response = client.get("/products/Logitech Mouse")
    assert new_response.status_code == 200
    assert new_response.json() == {
        "name": "Logitech Mouse",
        "price": 150.99,
        "stock": 5,
        "category": "Gaming",
    }


def test_api_rejects_invalid_values(database_path):
    response = client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": -5, "stock": 5, "category": "Gaming"},
    )
    assert response.status_code == 422
    assert response.json() == {"detail": "Price must be greater than 0"}


def test_add_duplicate_product_returns_409(database_path):
    response = client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 10, "stock": 5, "category": "Gaming"},
    )
    assert response.status_code == 201
    response = client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 10, "stock": 5, "category": "Gaming"},
    )
    assert response.status_code == 409
    assert response.json() == {
        "detail": "A product named 'Logitech Mouse' already exists"
    }


def test_change_stock_returns_updated_product(database_path):
    response = client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 5, "stock": 5, "category": "Gaming"},
    )
    response = client.patch("/products/Logitech Mouse/stock", json={"quantity": -2})
    assert response.status_code == 200
    assert response.json() == {
        "name": "Logitech Mouse",
        "price": 5,
        "stock": 3,
        "category": "Gaming",
    }
    response = client.get("/products/Logitech Mouse")
    assert response.json() == {
        "name": "Logitech Mouse",
        "price": 5,
        "stock": 3,
        "category": "Gaming",
    }


@pytest.mark.parametrize(
    "quantity, code, route, detail",
    [
        (5, 404, "/products/Monitor/stock", "Product 'Monitor' not found"),
        (-6, 422, "/products/Logitech Mouse/stock", "The stock cannot be lower than 0"),
        (
            999_996,
            422,
            "/products/Logitech Mouse/stock",
            "Stock must be 1000000 or less",
        ),
    ],
)
def test_change_stock_rejects_invalid_requests(
    database_path, quantity, code, route, detail
):
    response = client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 5, "stock": 5, "category": "Gaming"},
    )
    response = client.patch(route, json={"quantity": quantity})
    assert response.status_code == code
    assert response.json() == {"detail": detail}


def test_delete_product_returns_deleted_product(database_path):
    response = client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 5, "stock": 5, "category": "Gaming"},
    )
    response = client.delete("/products/Logitech Mouse")
    assert response.status_code == 200
    assert response.json() == {
        "name": "Logitech Mouse",
        "price": 5,
        "stock": 5,
        "category": "Gaming",
    }
    response = client.get("/products/Logitech Mouse")
    assert response.status_code == 404


def test_delete_missing_product_returns_404(database_path):
    response = client.delete("/products/Monitor")
    assert response.status_code == 404
    assert response.json() == {"detail": "Product 'Monitor' not found"}


def test_get_product_with_slash_in_name(database_path):
    client.post(
        "/products",
        json={"name": "A/B cable", "price": 5, "stock": 5, "category": "Audio"},
    )
    response = client.get("/products/A/B cable")
    assert response.status_code == 200
    assert response.json() == {
        "name": "A/B cable",
        "price": 5,
        "stock": 5,
        "category": "Audio",
    }


def test_large_decimal_are_rounded_in_api(database_path):
    response = client.post(
        "/products",
        json={"name": "A/B cable", "price": 10.999, "stock": 5, "category": "Audio"},
    )
    assert response.status_code == 201
    assert response.json() == {
        "name": "A/B cable",
        "price": 11.0,
        "stock": 5,
        "category": "Audio",
    }


def test_products_page_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "Inventory Manager" in response.text


def test_restore_product_brings_it_back(database_path):
    client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 5, "stock": 5, "category": "Gaming"},
    )
    response = client.delete("/products/Logitech Mouse")
    assert response.status_code == 200
    restore_restores = client.post("/products/Logitech Mouse/restore")
    assert restore_restores.status_code == 200
    assert restore_restores.json() == {"name": "Logitech Mouse", "price": 5, "stock": 5, "category": "Gaming"}
    restored = client.get("/products/Logitech Mouse")
    assert restored.status_code == 200


def test_restore_product_not_in_bin_fails(database_path):
    restore = client.post("/products/Logitech Mouse/restore")
    assert restore.status_code == 404


def test_restore_and_add_deleted_product_fails(database_path):
    client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 5, "stock": 5, "category": "Gaming"},
    )
    client.delete("/products/Logitech Mouse")
    client.post(
        "/products",
        json={"name": "Logitech Mouse", "price": 150, "stock": 10, "category": "Gaming"},
    )
    restore = client.post("/products/Logitech Mouse/restore")
    assert restore.status_code == 409
    stored = client.get("/products/Logitech Mouse")
    assert stored.json() == {"name": "Logitech Mouse", "price": 150, "stock": 10, "category": "Gaming"}


def add_mouse(name="Logitech Mouse"):
    product = {"name": name, "price": 150, "stock": 5, "category": "Gaming"}
    response = client.post("/products", json=product)
    assert response.status_code == 201


def test_edit_product_returns_the_updated_product(database_path):
    add_mouse()
    response = client.patch(
        "/products/Logitech Mouse",
        json={"name": "G Pro Mouse", "price": 99.5, "category": "Office"},
    )
    assert response.status_code == 200
    expected = {"name": "G Pro Mouse", "price": 99.5, "stock": 5, "category": "Office"}
    assert response.json() == expected
    assert client.get("/products").json() == [expected]


@pytest.mark.parametrize(
    "address, new_name, price, status",
    [
        ("/products/Monitor", "Screen", 10, 404),
        ("/products/Logitech Mouse", "razer keyboard", 10, 409),
        ("/products/Logitech Mouse", " ", 10, 422),
        ("/products/Logitech Mouse", "Logitech Mouse", -1, 422),
    ],
)
def test_edit_product_rejects_invalid_requests(
    database_path, address, new_name, price, status
):
    add_mouse()
    add_mouse("Razer Keyboard")
    response = client.patch(
        address, json={"name": new_name, "price": price, "category": "Gaming"}
    )
    assert response.status_code == status
    assert client.get("/products/Logitech Mouse").json()["price"] == 150


def test_edit_product_with_slash_in_name(database_path):
    add_mouse("A/B cable")
    response = client.patch(
        "/products/A/B cable",
        json={"name": "A/B cable", "price": 3, "category": "Audio"},
    )
    assert response.status_code == 200
    assert response.json()["price"] == 3