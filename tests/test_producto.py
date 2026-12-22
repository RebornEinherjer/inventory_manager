import pytest
from producto import Product


diccionario ={"nombre": "Raton", "precio": 180, "stock": 10, "categoria": "electronica"}
casos = [
    {k: v for k, v in diccionario.items() if k != clave}
    for clave in diccionario]

@pytest.fixture
def raton():
    return Product("Raton", 180, 10, "electronica")

@pytest.mark.parametrize("campo, valor, error", [("nombre", 123, TypeError), ("precio", -120, ValueError),
    ("stock", True, TypeError), ("categoria", 123, TypeError), ("nombre", "  ", ValueError)])
def test_constructor_rechaza_valores_invalidos(campo, valor, error):
    copia = {**diccionario}
    copia[campo] = valor
    with pytest.raises(error):
        Product(**copia)

def test_validar_producto_a_diccionario(raton):
    
    assert isinstance(raton.to_dict(), dict)

def test_validar_diccionario_correcto(raton):

    assert raton.to_dict() == {"nombre": "Raton", "precio": 180, "stock": 10, "categoria": "electronica"}

@pytest.mark.parametrize("valor", [None, "hola"])
def test_validar_argumentos(valor):
    with pytest.raises(TypeError):
        Product.from_dict(valor)

def test_validar_precio_negativo():
    diccionario = {"nombre": "Raton", "precio": 180, "stock": 10, "categoria": "electronica"}
    diccionario["precio"] = -120
    with pytest.raises(ValueError):
        Product.from_dict(diccionario)


@pytest.mark.parametrize("diccionario", casos)
def test_from_dict_claves_faltantes(diccionario):
    with pytest.raises(ValueError):
        Product.from_dict(diccionario)


def test_validar_atributos_producto_desde_diccionario():
    item = Product.from_dict(diccionario)
    assert item.nombre == "Raton"
    assert item.precio == 180
    assert item.stock == 10
    assert item.categoria =="electronica"


def test_str_producto(raton):

    assert str(raton) == "Product Raton of electronica category: Price: 180. In Stock: 10"

def test_repr_producto(raton):
     assert repr(raton) == "Product(nombre='Raton', precio=180, stock=10, categoria='electronica')"


def test_repr_can_rebuild_product(raton):
    rebuilt = eval(repr(raton))

    assert rebuilt.to_dict() == raton.to_dict()