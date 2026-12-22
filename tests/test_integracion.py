import pytest
from gestion import (
    update_stock,
    add_product,
    find_product,
    delete_product,
)
from inventario_json import load_products_from_json, save_products
from producto import Product


@pytest.fixture
def ruta(tmp_path):
    return tmp_path / "inventario.json"

@pytest.fixture
def lista_productos():
    return [Product("Raton Logitech", 180, 10, "Gamer"), Product("Teclado Wooting", 220, 5, "Gamer"),
                    Product("Auriculares Audezee", 300, 5, "Audio")]


def test_cargar_operar_guardar_y_recargar_conserva_cambios(ruta, lista_productos):
    save_products(lista_productos, ruta)
    cargados = load_products_from_json(ruta)

    add_product(cargados, Product("USB 32GB", 20, 20, "tecnologia"))

    objeto_por_actualizar = find_product(cargados, "Raton Logitech")
    update_stock(objeto_por_actualizar, 10)
    delete_product(cargados, "Teclado Wooting")

    save_products(cargados, ruta)
    nuevos_cargados = load_products_from_json(ruta)

    esperado = [{"nombre": "Raton Logitech", "precio": 180, "stock": 20, "categoria": "Gamer"},
        {"nombre": "Auriculares Audezee", "precio": 300,"stock": 5, "categoria": "Audio"},
        {"nombre": "USB 32GB", "precio": 20, "stock": 20, "categoria": "tecnologia"}]
    resultado = [item.to_dict() for item in nuevos_cargados]

    assert resultado == esperado

