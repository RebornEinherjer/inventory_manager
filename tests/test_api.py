import pytest
from api import app
from fastapi.testclient import TestClient
import sqlite3
from product import Product
from database import create_tables, insert_product, open_database

client = TestClient(app)

@pytest.fixture
def database_path(tmp_path, monkeypatch):
    path = tmp_path/"test.db"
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
    assert response.json() == [{"name": "Logitech Mouse", "price": 150.99, "stock": 5, "category": "Gaming"}]