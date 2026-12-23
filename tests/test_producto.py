import pytest
from producto import Product


diccionario ={"nombre": "Raton", "precio": 180, "stock": 10, "categoria": "electronica"}
casos = [
    {k: v for k, v in diccionario.items() if k != clave}
    for clave in diccionario]

@pytest.fixture
def raton():
    return Product("Raton", 180, 10, "electronica")

@pytest.mark.parametrize("campo, valor, error, mensaje", [("name", 123, TypeError, "Name.*must be a string"), ("price", -120, ValueError, "Price.*must be greater than 0"),
    ("stock", True, TypeError, "Stock.*must be an integer"), ("category", 123, TypeError, "Category.*must be a string"), ("name", "  ", ValueError, "Name.*cannot be empty")])
def test_constructor_rechaza_valores_invalidos(campo, valor, error, mensaje):
    new_dict = {"name": "Raton", "price": 180, "stock": 10, "category": "electronica"}
    new_dict[campo] = valor
    with pytest.raises(error, match=mensaje):
        Product(**new_dict)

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
    assert item.name == "Raton"
    assert item.price == 180
    assert item.stock == 10
    assert item.category =="electronica"


def test_str_producto(raton):

    assert str(raton) == "Product Raton of electronica category: Price: 180. In Stock: 10"

def test_repr_producto(raton):
     assert repr(raton) == "Product(name='Raton', price=180, stock=10, category='electronica')"


def test_repr_can_rebuild_product(raton):
    rebuilt = eval(repr(raton))

    assert rebuilt.to_dict() == raton.to_dict()