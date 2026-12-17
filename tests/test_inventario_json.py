import os
import json
from pathlib import Path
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

def test_guardar_productos_nombres_duplicados(ruta):
    lista = [Producto("raton", 180, 5, "tecnologia"), Producto("  RatoN  ", 100, 10, "tecnologia")]
    with pytest.raises(ValueError, match="duplicado"):
        guardar_productos(lista, ruta)
    assert not ruta.exists()


def test_guardar_conserva_original_si_falla_escritura(monkeypatch, crear_archivo_temporal):
    ruta, _ = crear_archivo_temporal
    original = cargar_productos(ruta)
    ruta_original = Path(ruta)
    ruta_temporal = ruta_original.with_name(ruta_original.name + ".tmp")
    lista_alternativa = [Producto("Botella", 5, 20, "miscelanea")]
    def dump_que_falla(*args, **kwargs):
        raise OSError("Fallo simulado al escribir")
    monkeypatch.setattr(json, "dump", dump_que_falla )
    with pytest.raises(OSError):
        guardar_productos(lista_alternativa, ruta_original)
    assert cargar_productos(ruta_original) == original
    assert not ruta_temporal.exists()

def test_guardar_conserva_original_si_falla_reemplazo(monkeypatch, crear_archivo_temporal):
    ruta, _ = crear_archivo_temporal
    original = cargar_productos(ruta)
    ruta_original = Path(ruta)
    ruta_temporal = ruta_original.with_name(ruta_original.name + ".tmp")
    lista_alternativa = [Producto("Botella", 5, 20, "miscelanea")]
    def replace_que_falla(*args, **kwargs):
        raise PermissionError("Fallo simulado al reemplazar")
    monkeypatch.setattr(os, "replace", replace_que_falla)
    with pytest.raises(PermissionError):
        guardar_productos(lista_alternativa, ruta_original)
    assert cargar_productos(ruta_original) == original
    assert not ruta_temporal.exists()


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

@pytest.mark.parametrize("valor", ["  raton  ", "Raton", "  RATON  "])
def test_cargar_rechaza_nombres_duplicados(ruta, valor):    
    lista_productos = [
        {"nombre": "Raton", "precio": 180, "stock": 5, "categoria": "tecnologia"},
        {"nombre": "raton", "precio": 100, "stock": 10, "categoria": "tecnologia"}
    ]
    lista_productos[0]["nombre"] = valor
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(lista_productos, f, ensure_ascii=False, indent=4)

    with pytest.raises(ValueError, match="duplicado"):
        cargar_productos_obj(ruta)

            

        
        