import json

import pytest
from inventario_json import cargar_productos, cargar_productos_obj, guardar_productos
from producto import Producto


@pytest.fixture
def ruta(tmp_path):
    return tmp_path / "productos.json"


@pytest.fixture
def lista_productos():
    return [
        Producto("raton", 180, 5, "tecnologia"),
        Producto("teclado", 100, 10, "tecnologia")
    ]


@pytest.fixture
def crear_archivo_temporal(ruta, lista_productos):
    lista = []
    with open(ruta, "w", encoding="utf-8") as f:
        for item in lista_productos:
            lista.append(item.to_dict())
        json.dump(lista, f, ensure_ascii=False, indent=4)

    return ruta, lista


def test_guardar_productos_crea_archivo(ruta, lista_productos):
    guardar_productos(lista_productos, ruta)

    with open(ruta, "r", encoding="utf-8") as f:
        contenido = json.load(f)

    assert contenido == [item.to_dict() for item in lista_productos]


def test_cargar_productos(crear_archivo_temporal):
    ruta, esperado = crear_archivo_temporal
    contenido = cargar_productos(ruta)

    assert contenido == esperado


def test_cargar_productos_obj(crear_archivo_temporal):
    lista = []
    ruta, esperado = crear_archivo_temporal
    contenido = cargar_productos_obj(ruta)

    for diccionario in contenido:
        lista.append(diccionario.to_dict())

    assert esperado == lista


def test_cargar_productos_obj_devuelve_productos(crear_archivo_temporal):
    ruta, _ = crear_archivo_temporal
    contenido = cargar_productos_obj(ruta)

    for item in contenido:
        assert isinstance(item, Producto)


def test_cargar_productos_archivo_inexistente(ruta):
    with pytest.raises(FileNotFoundError):
        cargar_productos(ruta)


def test_cargar_productos_gestiona_json_invalido(ruta):
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("hola")

    with pytest.raises(json.JSONDecodeError):
        cargar_productos(ruta)
