import pytest
from inventory import (
    update_stock,
    add_product,
    find_product,
    delete_product,
)
from json_storage import load_products_from_json, save_products
from product import Product


@pytest.fixture
def path(tmp_path):
    return tmp_path / "inventario.json"

@pytest.fixture
def product_list():
    return [Product("Raton Logitech", 180, 10, "Gamer"), Product("Teclado Wooting", 220, 5, "Gamer"),
                    Product("Auriculares Audezee", 300, 5, "Audio")]


def test_load_edit_save_and_reload_keeps_changes(path, product_list):
    save_products(product_list, path)
    loaded = load_products_from_json(path)

    add_product(loaded, Product("USB 32GB", 20, 20, "tecnologia"))

    product_to_update = find_product(loaded, "Raton Logitech")
    update_stock(product_to_update, 10)
    delete_product(loaded, "Teclado Wooting")

    save_products(loaded, path)
    reloaded = load_products_from_json(path)

    expected = [{"nombre": "Raton Logitech", "precio": 180, "stock": 20, "categoria": "Gamer"},
        {"nombre": "Auriculares Audezee", "precio": 300,"stock": 5, "categoria": "Audio"},
        {"nombre": "USB 32GB", "precio": 20, "stock": 20, "categoria": "tecnologia"}]
    result = [item.to_dict() for item in reloaded]

    assert result == expected

