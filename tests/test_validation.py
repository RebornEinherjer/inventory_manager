import copy

import pytest
from validation import normalize_text as normalize
from validation import validate_products as validate

valid_products = [
    {
        "nombre": "Mouse",
        "precio": 180,
        "stock": 10,
        "categoria": "electronics"
    },
    {
        "nombre": "Keyboard",
        "precio": 250,
        "stock": 5,
        "categoria": "electronics"
    },
    {
        "nombre": "Notebook",
        "precio": 15.50,
        "stock": 0,
        "categoria": "stationery"
    }
]


@pytest.fixture
def products_copy():
    return copy.deepcopy(valid_products)

# 1. General validation

def test_validate_accepts_valid_products(products_copy):
    assert validate(products_copy) is True

@pytest.mark.parametrize("value", [None, {"Hello": "yes"}, "hello", 1])
def test_validate_rejects_invalid_containers(value):
    with pytest.raises(TypeError):
        validate(value)


# 2. Data structure

def test_validate_rejects_non_dictionary_item(products_copy):
    products_copy[1] = ["Keyboard", 250, 5, "electronics"]

    with pytest.raises(TypeError):
        validate(products_copy)


@pytest.mark.parametrize("field, exception", [
    ("brand", ValueError),
    ("weight", ValueError)
])
def test_validate_rejects_unknown_key(products_copy, field, exception):
    products_copy[2][field] = "HP"

    with pytest.raises(exception):
        validate(products_copy)


@pytest.mark.parametrize("field", ["nombre", "stock", "precio", "categoria"])
def test_validate_rejects_missing_field(products_copy, field):
    del products_copy[1][field]

    with pytest.raises(ValueError):
        validate(products_copy)


# 3. Name validation

@pytest.mark.parametrize("value, exception", [
    ("", ValueError),
    ("   ", ValueError),
    (123, TypeError)
])
def test_invalid_name(products_copy, value, exception):
    products_copy[0]["nombre"] = value

    with pytest.raises(exception):
        validate(products_copy)


# 4. Category validation

@pytest.mark.parametrize("value, exception", [
    ("", ValueError),
    ("   ", ValueError),
    (123, TypeError)
])
def test_invalid_category(products_copy, value, exception):
    products_copy[2]["categoria"] = value

    with pytest.raises(exception):
        validate(products_copy)


# 5. Price validation

@pytest.mark.parametrize("value, exception", [
    ("1", TypeError),
    (True, TypeError),
    (-12, ValueError),
    (0, ValueError)
])
def test_invalid_price(products_copy, value, exception):
    products_copy[0]["precio"] = value

    with pytest.raises(exception):
        validate(products_copy)

@pytest.mark.parametrize("price", [
    float("nan"),
    float("inf"),
    float("-inf")
])
def test_non_finite_price(products_copy, price):
    products_copy[0]["precio"] = price

    with pytest.raises(ValueError):
        validate(products_copy)

# 6. Stock validation

@pytest.mark.parametrize("value, exception", [
    ("", TypeError),
    (True, TypeError),
    (5.5, TypeError),
    (-1, ValueError)])
def test_invalid_stock(products_copy, value, exception):
    products_copy[2]["stock"] = value

    with pytest.raises(exception):
        validate(products_copy)

# 7. Text normalization

@pytest.mark.parametrize("text, expected", [("MOUSE", "mouse"), ("  KeYbOaRD", "keyboard"), ("house", "house"), (" Dog ", "dog" ),
("Logitech   Mouse", "logitech mouse")])                                         
def test_normalize_text(text, expected):
    normalized = normalize(text)
    assert normalized == expected

@pytest.mark.parametrize("value", [123, True, None, b"MOUSE"])
def test_normalize_rejects_non_strings(value):
    with pytest.raises(TypeError):
        normalize(value)


INVALID_PRODUCT = {"nombre": "Mouse", "precio": -1, "stock": 1, "categoria": "Gamer"}
VALID_PRODUCT = {"nombre": "Pan", "precio": 10, "stock": 1, "categoria": "Kitchen"}


def test_error_for_a_single_product_has_no_index():
    with pytest.raises(ValueError, match="^Price must be greater than 0$"):
        validate([INVALID_PRODUCT])


def test_error_for_several_products_has_the_index():
    with pytest.raises(ValueError, match="Price at index 1 must be"):
        validate([VALID_PRODUCT, INVALID_PRODUCT])


@pytest.mark.parametrize("field, value, message", [("precio", 1_000_000_000.01, "Price at index 1 must be 1000000000 or less" ), ("stock", 1_000_001, "Stock at index 1 must be 1000000 or less")])
def test_beyond_max_values_rejected(products_copy, field, value, message):
    products_copy[1][field] = value
    with pytest.raises(ValueError, match=message):
        validate(products_copy)


@pytest.mark.parametrize("field, value", [("precio", 1_000_000_000), ("stock", 1_000_000)])
def test_accepts_max_values(products_copy, field, value):
    products_copy[1][field] = value
    output = validate(products_copy)
    assert output