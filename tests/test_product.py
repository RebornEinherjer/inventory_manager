import pytest
from product import Product


product_data ={"nombre": "Mouse", "precio": 180, "stock": 10, "categoria": "electronics"}
incomplete_cases = [
    {k: v for k, v in product_data.items() if k != missing_key}
    for missing_key in product_data]

@pytest.fixture
def mouse():
    return Product("Mouse", 180, 10, "electronics")

@pytest.mark.parametrize("field, value, error, message", [("name", 123, TypeError, "Name.*must be a string"), ("price", -120, ValueError, "Price.*must be greater than 0"),
    ("stock", True, TypeError, "Stock.*must be an integer"), ("category", 123, TypeError, "Category.*must be a string"), ("name", "  ", ValueError, "Name.*cannot be empty")])
def test_constructor_rejects_invalid_values(field, value, error, message):
    arguments = {"name": "Mouse", "price": 180, "stock": 10, "category": "electronics"}
    arguments[field] = value
    with pytest.raises(error, match=message):
        Product(**arguments)

def test_to_dict_returns_dictionary(mouse):
    
    assert isinstance(mouse.to_dict(), dict)

def test_to_dict_has_expected_content(mouse):

    assert mouse.to_dict() == {"nombre": "Mouse", "precio": 180, "stock": 10, "categoria": "electronics"}

@pytest.mark.parametrize("value", [None, "hello"])
def test_from_dict_rejects_non_dictionaries(value):
    with pytest.raises(TypeError):
        Product.from_dict(value)

def test_from_dict_rejects_negative_price():
    product_data = {"nombre": "Mouse", "precio": 180, "stock": 10, "categoria": "electronics"}
    product_data["precio"] = -120
    with pytest.raises(ValueError):
        Product.from_dict(product_data)


@pytest.mark.parametrize("product_data", incomplete_cases)
def test_from_dict_rejects_missing_keys(product_data):
    with pytest.raises(ValueError):
        Product.from_dict(product_data)


def test_from_dict_sets_attributes():
    item = Product.from_dict(product_data)
    assert item.name == "Mouse"
    assert item.price == 180
    assert item.stock == 10
    assert item.category =="electronics"


def test_product_str(mouse):

    assert str(mouse) == "Product Mouse of electronics category: Price: 180. In Stock: 10"

def test_product_repr(mouse):
     assert repr(mouse) == "Product(name='Mouse', price=180, stock=10, category='electronics')"


def test_repr_can_rebuild_product(mouse):
    rebuilt = eval(repr(mouse))

    assert rebuilt.to_dict() == mouse.to_dict()