
import random

import pytest
from inventory import *
from product import Product

# FIXTURES

@pytest.fixture
def product_list():
    """Create a list of four products to reuse in the tests.
    Each test receives a new list with independent instances.
    """
    return [
        Product("Raton Logitech", 180, 5, "Tecnologia"),
        Product("Teclado Corsair", 250, 10, "Tecnologia"),
        Product("Monitor Samsung", 900, 3, "Pantallas"),
        Product("Auriculares Sony", 150, 8, "Audio")
    ]


@pytest.fixture
def valid_product():
    """Create a valid product for the add and update tests."""
    return Product("Teclado Keychron", 100, 5, "tecnologia")


@pytest.fixture
def existing_product():
    """Create a product whose name matches one in the inventory, except for
    case and whitespace. Used to test duplicate detection.
    """
    return Product(" TeClado CorSAiR  ", 250, 10, "Tecnología")


@pytest.fixture
def random_product(product_list):
    """Pick and return a random instance from the list. Used to check that
    the functions work with references to the original objects.
    """
    return random.choice(product_list)


# ADD_PRODUCT() TESTS

def test_add_appends_product(valid_product, product_list):
    """Check that add_product() adds a valid product and keeps the exact
    instance it received.
    """
    initial_length = len(product_list)

    add_product(product_list, valid_product)

    assert len(product_list) == initial_length + 1
    assert product_list[-1] is valid_product


def test_add_rejects_existing_product(existing_product, product_list):
    """Check that a product whose name already exists cannot be added, even
    if case and whitespace differ.
    """
    initial_length = len(product_list)

    with pytest.raises(ValueError):
        add_product(product_list, existing_product)

    assert len(product_list) == initial_length


def test_add_rejects_non_product(product_list):
    """Check that an object that is not a Product is rejected and the
    inventory stays unchanged.
    """
    original_items = product_list[:]
    product = "Soy un producto"

    with pytest.raises(TypeError):
        add_product(product_list, product)

    assert product_list == original_items


def test_add_rejects_non_list(valid_product):
    """Check that add_product() rejects a container that is not a list."""
    with pytest.raises(TypeError):
        add_product("Esto no es una lista", valid_product)


def test_add_rejects_product_made_invalid(product_list, valid_product):
    """Check that a product whose attributes are no longer valid cannot be
    added to the inventory.
    """
    initial_length = len(product_list)
    valid_product.price = -100

    with pytest.raises(ValueError):
        add_product(product_list, valid_product)

    assert len(product_list) == initial_length
    assert valid_product not in product_list


def test_add_rejects_list_with_invalid_items(product_list, valid_product):
    """Check that a list containing items that are not Product instances is
    rejected and not modified.
    """
    product_list.append("hola")
    original_items = product_list[:]

    with pytest.raises(TypeError):
        add_product(product_list, valid_product)

    for item, original_item in zip(product_list, original_items):
        assert item is original_item

    assert len(product_list) == len(original_items)


def test_add_to_empty_list(valid_product):
    """Check that a product can be added to an empty inventory."""
    products = []

    add_product(products, valid_product)

    assert len(products) == 1
    assert products[0] is valid_product


@pytest.mark.parametrize(
    "value, error",
    [
        (None, TypeError),
        ("  ", ValueError),
        ("", ValueError)
    ]
)
def test_add_keeps_list_when_validation_fails(
    product_list, valid_product, value, error
):
    """Check that invalid names are rejected and the inventory is not
    modified when validation fails.
    """
    valid_product.name = value
    original_items = product_list[:]

    with pytest.raises(error):
        add_product(product_list, valid_product)

    for item, original_item in zip(product_list, original_items):
        assert item is original_item

    assert len(product_list) == len(original_items)

# UPDATE_STOCK() TESTS

@pytest.mark.parametrize("value", [3, -2])
def test_update_stock(valid_product, value):
    """Check that the stock increases or decreases correctly with a valid
    integer quantity.
    """
    initial_stock = valid_product.stock

    update_stock(valid_product, value)

    assert valid_product.stock == initial_stock + value


def test_update_stock_to_0(valid_product):
    """Check that the stock can be reduced to exactly zero."""
    update_stock(valid_product, -valid_product.stock)

    assert valid_product.stock == 0


def test_update_stock_rejects_negative_result(valid_product):
    """Check that the stock cannot go below zero and the original value is
    kept.
    """
    initial_stock = valid_product.stock

    with pytest.raises(ValueError):
        update_stock(valid_product, -valid_product.stock - 2)

    assert valid_product.stock == initial_stock


def test_update_stock_rejects_non_product():
    """Check that update_stock() rejects an object that is not a Product."""
    with pytest.raises(TypeError):
        update_stock("algo", 2)


@pytest.mark.parametrize("value", [2.5, True, False, "hola"])
def test_update_stock_rejects_invalid_quantity(valid_product, value):
    """Check that quantities that are not valid integers are rejected and
    the stock is not modified.
    """
    initial_stock = valid_product.stock

    with pytest.raises(TypeError):
        update_stock(valid_product, value)

    assert valid_product.stock == initial_stock

# FILTER_BY_CATEGORY() TESTS

def test_filter_returns_new_list(product_list):
    """Check that filter_by_category() returns a new list containing the
    original instances.
    """
    filtered = filter_by_category(product_list, "tecnologia")

    for filtered_item in filtered:
        assert any(filtered_item is item for item in product_list)

    assert filtered is not product_list


def test_changing_filtered_product_changes_original(product_list):
    """Check that modifying a product obtained from the filter also modifies
    the matching object in the original inventory.
    """
    filtered = filter_by_category(product_list, "Tecnologia")
    item = filtered[0]
    item.stock = 1

    assert any(
        stored_product is item and stored_product.stock == 1
        for stored_product in product_list
    )


def test_filter_unknown_category(product_list):
    """Check that a category with no matches returns an empty list."""
    filtered = filter_by_category(product_list, "Jardineria")

    assert filtered == []


@pytest.mark.parametrize(
    "value, exception",
    [
        (123, TypeError),
        ("", ValueError),
        ("  ", ValueError)
    ])
def test_filter_rejects_invalid_category(product_list, value, exception):
    """Check that categories with the wrong type or empty values are rejected."""
    with pytest.raises(exception):
        filter_by_category(product_list, value)


def test_filter_rejects_non_list():
    """Check that the function rejects a container that is not a list."""
    with pytest.raises(TypeError):
        filter_by_category("algo", "Tecnologia")


def test_filter_rejects_list_with_invalid_items():
    """Check that the function rejects lists containing items that are not
    Product instances.
    """
    with pytest.raises(TypeError):
        filter_by_category([1, 2], "Tecnologia")


def test_filter_returns_all_matches(product_list):
    """Check that the filter returns every product whose category matches."""
    result = filter_by_category(product_list, "Tecnologia")

    expected = []

    for item in product_list:
        if item.category.strip().lower() == "tecnologia":
            expected.append(item)

    assert result == expected

def test_filter_ignores_repeated_spaces():
    products = [
            Product("Raton  Logitech", 180, 5, "Tecnologia"),
            Product("Teclado Corsair", 250, 10, "Teclado  gamer")]
    filtered = filter_by_category(products,"Teclado gamer")
    assert len(filtered) == 1
    assert filtered[0] is products[1]

# FIND_PRODUCT() TESTS

def test_find_returns_original_instance(product_list, random_product):
    """Check that find_product() returns the original instance and that
    modifying it affects the inventory.
    """
    product = find_product(product_list,random_product.name)
    assert product is random_product
    product.stock = 15
    assert any(stored_product is product and stored_product.stock == 15 for stored_product in product_list)

def test_find_missing_product(product_list):
    """Check that find_product() returns None when the name is not found."""
    product = find_product(product_list, "hola")

    assert product is None

def test_find_rejects_non_list(random_product):
    with pytest.raises(TypeError):
        find_product("no soy una lista", random_product.name)

@pytest.mark.parametrize("value, error", [(123, TypeError), ("", ValueError), ("  ", ValueError), (True, TypeError)])
def test_find_rejects_invalid_names(value, error, product_list):
    with pytest.raises(error):
        find_product(product_list, value)

def test_find_normalizes_name(product_list, existing_product):
    item = find_product(product_list, existing_product.name)
    matches = [product for product in product_list if product.name.strip().lower() == "teclado corsair"]
    assert len(matches) == 1
    assert item is matches[0]

@pytest.mark.parametrize("products", [[1], ["string"], [Product("Raton Logitech", 180, 5, "Tecnologia"),
Product("Teclado Corsair", 250, 10, "Tecnologia"), 1]])
def test_find_rejects_list_with_invalid_items(products, valid_product):
    with pytest.raises(TypeError):
        find_product(products, valid_product.name)


def test_find_in_empty_list():
    item = find_product([], "Raton Logitech")
    assert item is None

def test_find_rejects_invalid_item_after_match():
    products = [
        Product("Raton Logitech", 180, 5, "Tecnologia"),
        Product("Teclado Corsair", 250, 10, "Tecnologia"),1]

    with pytest.raises(TypeError):
        find_product(products, "Raton Logitech")

def test_find_ignores_repeated_spaces():
    products = [
        Product("Raton  Logitech", 180, 5, "Tecnologia"),
        Product("Teclado Corsair", 250, 10, "Tecnologia")]
    assert find_product(products, "Raton Logitech") is products[0]

@pytest.mark.parametrize("original_name, unformatted_name", [("Raton Logitech",  "RAton Logitech"), ("Teclado Corsair", " Teclado  Corsair"),
    ("Monitor Samsung", "monitor  Samsung "), ("Auriculares Sony", "  auriculares  Sony  ")])
def test_delete_removes_correct_product(product_list, original_name, unformatted_name):
    original_items = product_list[:]
    product_to_delete = find_product(product_list, original_name)
    deleted_product = delete_product(product_list,unformatted_name)
    assert product_to_delete not in product_list
    assert product_to_delete is deleted_product
    assert len(original_items) == len(product_list) + 1

def test_delete_missing_product_keeps_list(product_list):
    original_items = product_list[:]
    with pytest.raises(ValueError):
        delete_product(product_list, "Gato")
    assert original_items == product_list

@pytest.mark.parametrize("value, error", [(123, TypeError), ("", ValueError), (" ", ValueError), (None, TypeError)])
def test_delete_rejects_invalid_names(value, error, product_list):
    with pytest.raises(error):
        delete_product(product_list, value)

def test_delete_rejects_non_list():
    with pytest.raises(TypeError):
        delete_product("hola", "raton logitech")


def test_low_stock_default_threshold(product_list):
    original_items = product_list[:]
    low_stock = get_low_stock_products(product_list)
    assert product_list == original_items
    assert low_stock[0] is product_list[2]
    assert len(low_stock) == 1
    
    
@pytest.mark.parametrize("value, error", [(-2, ValueError), (True, TypeError), (2.2, TypeError), ("hola", TypeError)])
def test_low_stock_rejects_invalid_threshold(product_list, value, error):
    original_items = product_list[:]
    with pytest.raises(error):
        get_low_stock_products(product_list, threshold=value)
    assert product_list == original_items
def test_low_stock_rejects_non_list():
    with pytest.raises(TypeError):
        get_low_stock_products("algo")


@pytest.mark.parametrize("threshold, positions", [
    (0, []),
    (3, [2]),
    (5, [0, 2]),
    (10, [0, 1, 2, 3]),
])
def test_low_stock_custom_threshold(product_list, threshold, positions):
    original_items = product_list[:]
    items = get_low_stock_products(product_list, threshold=threshold)
    expected_items = [product_list[position] for position in positions]
    assert product_list == original_items
    assert len(expected_items) == len(items)
    for product, expected  in zip(items, expected_items):
        assert product is expected

def test_low_stock_empty_list():
    products = get_low_stock_products([])
    assert products == []

def test_total_value(product_list):
    total = calculate_total_value(product_list)
    assert total == 7300

def test_total_value_with_decimals():
    products = [
    Product("Mouse Logitech MX", 189.5, 5, "Tecnologia"),
    Product("Monitor Samsung 27\"", 899.75, 3, "Pantallas"),
    Product("Auriculares Sony WH‑CH720", 159.40, 8, "Audio")]
    total = calculate_total_value(products)
    assert total == pytest.approx(4921.95)

def test_total_value_empty_list():
    total = calculate_total_value([])
    assert total == 0

def test_total_value_with_zero_stock():
    products = [
    Product("Impresora HP DeskJet", 350, 2, "Tecnologia"),
    Product("Tablet Lenovo M10", 600, 0, "Tecnologia"),   
    Product("Barra de sonido LG", 420, 4, "Audio")]
    total = calculate_total_value(products)
    assert total == 2380

@pytest.mark.parametrize("value, error", [(["hola"], TypeError), ("hola", TypeError), (True, TypeError)])
def test_total_value_rejects_invalid_list(value, error):
    with pytest.raises(error):
        calculate_total_value(value)



    
