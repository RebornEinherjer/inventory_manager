import copy

import pytest
from validaciones import normalize_text as normalize
from validaciones import validate_products as validate

productos_validos = [
    {
        "nombre": "Raton",
        "precio": 180,
        "stock": 10,
        "categoria": "electronica"
    },
    {
        "nombre": "Teclado",
        "precio": 250,
        "stock": 5,
        "categoria": "electronica"
    },
    {
        "nombre": "Cuaderno",
        "precio": 15.50,
        "stock": 0,
        "categoria": "papeleria"
    }
]


@pytest.fixture
def copia():
    return copy.deepcopy(productos_validos)

# 1. General validation

def test_validar_todo_correcto(copia):
    assert validate(copia) is True

@pytest.mark.parametrize("valor", [None, {"Hola": "si"}, "hola", 1])
def test_validar_rechaza_invalidos(valor):
    with pytest.raises(TypeError):
        validate(valor)


# 2. Data structure

def test_algun_item_no_es_diccionario(copia):
    copia[1] = ["Teclado", 250, 5, "electronica"]

    with pytest.raises(TypeError):
        validate(copia)


@pytest.mark.parametrize("campo, excepcion", [
    ("marca", ValueError),
    ("peso", ValueError)
])
def test_alguna_clave_invalida(copia, campo, excepcion):
    copia[2][campo] = "HP"

    with pytest.raises(excepcion):
        validate(copia)


@pytest.mark.parametrize("campo", ["nombre", "stock", "precio", "categoria"])
def test_falta_un_campo(copia, campo):
    del copia[1][campo]

    with pytest.raises(ValueError):
        validate(copia)


# 3. Name validation

@pytest.mark.parametrize("valor, excepcion", [
    ("", ValueError),
    ("   ", ValueError),
    (123, TypeError)
])
def test_nombre_invalido(copia, valor, excepcion):
    copia[0]["nombre"] = valor

    with pytest.raises(excepcion):
        validate(copia)


# 4. Category validation

@pytest.mark.parametrize("valor, excepcion", [
    ("", ValueError),
    ("   ", ValueError),
    (123, TypeError)
])
def test_categoria_invalida(copia, valor, excepcion):
    copia[2]["categoria"] = valor

    with pytest.raises(excepcion):
        validate(copia)


# 5. Price validation

@pytest.mark.parametrize("valor, excepcion", [
    ("1", TypeError),
    (True, TypeError),
    (-12, ValueError),
    (0, ValueError)
])
def test_precio_invalido(copia, valor, excepcion):
    copia[0]["precio"] = valor

    with pytest.raises(excepcion):
        validate(copia)

@pytest.mark.parametrize("precio", [
    float("nan"),
    float("inf"),
    float("-inf")
])
def test_precio_invalido_casos_limite(copia, precio):
    copia[0]["precio"] = precio

    with pytest.raises(ValueError):
        validate(copia)

# 6. Stock validation

@pytest.mark.parametrize("valor, excepcion", [
    ("", TypeError),
    (True, TypeError),
    (5.5, TypeError),
    (-1, ValueError)])
def test_stock_invalido(copia, valor, excepcion):
    copia[2]["stock"] = valor

    with pytest.raises(excepcion):
        validate(copia)

# 7. Text normalization

@pytest.mark.parametrize("texto, esperado", [("RATON", "raton"), ("  TeClaDO", "teclado"), ("casa", "casa"), (" Perro ", "perro" ),
("Raton   Logitech", "raton logitech")])                                         
def test_normalizar_texto(texto, esperado):
    normalizado = normalize(texto)
    assert normalizado == esperado

@pytest.mark.parametrize("valor", [123, True, None, b"RATON"])
def test_normalizar_no_es_string(valor):
    with pytest.raises(TypeError):
        normalize(valor)