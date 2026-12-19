import pytest
from gestion import (
    actualizar_stock,
    agregar_producto,
    buscar_producto,
    eliminar_producto,
)
from inventario_json import cargar_productos_obj, guardar_productos
from producto import Producto


@pytest.fixture
def ruta(tmp_path):
    return tmp_path / "inventario.json"

@pytest.fixture
def lista_productos():
    return [Producto("Raton Logitech", 180, 10, "Gamer"), Producto("Teclado Wooting", 220, 5, "Gamer"),
                    Producto("Auriculares Audezee", 300, 5, "Audio")]


def test_cargar_operar_guardar_y_recargar_conserva_cambios(ruta, lista_productos):
    guardar_productos(lista_productos, ruta)
    cargados = cargar_productos_obj(ruta)

    agregar_producto(cargados, Producto("USB 32GB", 20, 20, "tecnologia"))

    objeto_por_actualizar = buscar_producto(cargados, "Raton Logitech")
    actualizar_stock(objeto_por_actualizar, 10)
    eliminar_producto(cargados, "Teclado Wooting")

    guardar_productos(cargados, ruta)
    nuevos_cargados = cargar_productos_obj(ruta)

    esperado = [{"nombre": "Raton Logitech", "precio": 180, "stock": 20, "categoria": "Gamer"},
        {"nombre": "Auriculares Audezee", "precio": 300,"stock": 5, "categoria": "Audio"},
        {"nombre": "USB 32GB", "precio": 20, "stock": 20, "categoria": "tecnologia"}]
    resultado = [item.to_dict() for item in nuevos_cargados]

    assert resultado == esperado

