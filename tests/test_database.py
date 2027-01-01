import sqlite3

import pytest
from database import (
    DuplicateProduct,
    ProductNotFound,
    calculate_total_value,
    change_stock,
    create_tables,
    delete_product,
    get_all_products,
    get_deleted_products,
    get_low_stock_products,
    get_product,
    get_products_by_category,
    insert_product,
    open_database,
    price_to_cents,
    restore_product,
    row_to_product,
    update_product,
)
from product import Product


@pytest.fixture
def connection():
    c = sqlite3.connect(":memory:")
    create_tables(c)
    return c


@pytest.fixture
def two_products():
    products = [
        Product("Razer Keyboard", 180, 8, "Gamer"),
        Product("Logitech Mouse", 150, 5, "Gamer"),
    ]
    return products


@pytest.fixture
def add_two_products(connection, two_products):
    for product in two_products:
        insert_product(connection, product)


def test_new_table_is_empty(connection):
    content = connection.execute("SELECT * from products")
    assert content.fetchall() == []


def test_duplicate_name_is_rejected(connection):
    sql_insert = "INSERT INTO products (name, name_key, price_cents, stock, category, category_key) VALUES (?,?,?,?,?,?)"
    connection.execute(
        sql_insert, ("Logitech Mouse", "logitech mouse", 15000, 5, "Gamer", "gamer")
    )
    with pytest.raises(sqlite3.IntegrityError, match="products.name_key"):
        connection.execute(
            sql_insert,
            (" Logitech mouse ", "logitech mouse", 15000, 5, "Gamer", "gamer"),
        )
    content = connection.execute("SELECT * from products")
    assert len(content.fetchall()) == 1


@pytest.mark.parametrize(
    "price_cents, stock, message",
    [(0, 5, "price_cents > 0"), (15000, -1, "stock >= 0")],
)
def test_invalid_numbers_are_rejected(connection, price_cents, stock, message):
    sql_insert = "INSERT INTO products (name, name_key, price_cents, stock, category, category_key) VALUES (?,?,?,?,?,?)"
    with pytest.raises(sqlite3.IntegrityError, match=message):
        connection.execute(
            sql_insert,
            ("Logitech Mouse", "logitech mouse", price_cents, stock, "Gamer", "gamer"),
        )


def test_empty_name_is_rejected(connection):
    sql_insert = "INSERT INTO products (name, name_key, price_cents, stock, category, category_key) VALUES (?,?,?,?,?,?)"
    with pytest.raises(sqlite3.IntegrityError, match="name_key <> ''"):
        connection.execute(sql_insert, ("", "", 1500, 5, "Health", "health"))


@pytest.mark.parametrize("value, expected", [(19.99, 1999), (15.5, 1550), (180, 18000)])
def test_price_to_cents(value, expected):
    cents = price_to_cents(value)
    assert cents == expected


def test_insert_product(connection):
    insert_product(connection, Product("Logitech Mouse", 150, 5, "Gamer"))
    rows = connection.execute(
        "SELECT name, name_key, price_cents, stock, category FROM products"
    ).fetchall()
    assert rows == [("Logitech Mouse", "logitech mouse", 15000, 5, "Gamer")]


def test_row_to_product():
    row = ("Logitech Mouse", 1999, 5, "Gamer")
    product = row_to_product(row)
    assert product.to_dict() == {
        "nombre": "Logitech Mouse",
        "precio": 19.99,
        "stock": 5,
        "categoria": "Gamer",
    }


def test_get_all_products(connection, add_two_products):
    objects = get_all_products(connection)
    assert [item.to_dict() for item in objects] == [
        {"nombre": "Razer Keyboard", "precio": 180, "stock": 8, "categoria": "Gamer"},
        {"nombre": "Logitech Mouse", "precio": 150, "stock": 5, "categoria": "Gamer"},
    ]


def test_get_product_ignores_case_and_spaces(connection, add_two_products):
    wanted = get_product(connection, "  LOGITECH  mouse ")

    assert wanted is not None
    assert wanted.to_dict() == {
        "nombre": "Logitech Mouse",
        "precio": 150,
        "stock": 5,
        "categoria": "Gamer",
    }


def test_get_missing_product_returns_none(connection, add_two_products):
    wanted = get_product(connection, "Monitor")

    assert wanted is None


@pytest.mark.parametrize("name", ["", " "])
def test_get_product_rejects_empty_name(connection, name):
    with pytest.raises(ValueError, match="name cannot"):
        get_product(connection, name)


def test_change_stock(connection, add_two_products):
    change_stock(connection, "Logitech Mouse", 2)
    changed = get_product(connection, "Logitech Mouse")
    assert changed is not None
    assert changed.stock == 7
    unchanged = get_product(connection, "Razer Keyboard")
    assert unchanged is not None
    assert unchanged.stock == 8


def test_change_stock_rejects_negative_result(connection, add_two_products):
    with pytest.raises(ValueError, match="cannot be lower than 0"):
        change_stock(connection, "Logitech Mouse", -6)

    unchanged = get_product(connection, "Logitech Mouse")
    assert unchanged is not None
    assert unchanged.stock == 5


@pytest.mark.parametrize(
    "name, value, message, error",
    [
        ("Monitor", 5, "not found", ProductNotFound),
        ("Logitech Mouse", 2.5, "Quantity must be an integer", TypeError),
        ("Logitech Mouse", True, "Quantity must be", TypeError),
    ],
)
def test_change_stock_rejects_invalid_input(
    connection, add_two_products, name, value, message, error
):
    with pytest.raises(error, match=message):
        change_stock(connection, name, value)

def test_delete_missing_product_is_rejected(connection, add_two_products):
    with pytest.raises(ProductNotFound, match="'Monitor' not found"):
        delete_product(connection, "Monitor")

@pytest.mark.parametrize("name, deleted_name, remaining", [
    ("  LOGITECH  mouse ", "Logitech Mouse", "Razer Keyboard"),
    ("Razer Keyboard", "Razer Keyboard", "Logitech Mouse"),
])
def test_delete_product(connection, add_two_products, name, deleted_name, remaining):
    deleted = delete_product(connection, name)
    products = get_all_products(connection)

    assert deleted.name == deleted_name
    assert [product.name for product in products] == [remaining]

def test_products_survive_reopening(tmp_path):
    path = tmp_path / "products.db"
    connection = open_database(path)
    insert_product(connection, Product("Logitech Mouse", 150, 5, "Gamer"))
    connection.close()
    connection = open_database(path)
    products = get_all_products(connection)
    connection.close()
    assert [product.name for product in products] == ["Logitech Mouse"]

    
def test_insert_product_rejects_duplicate(connection, add_two_products):
    with pytest.raises(DuplicateProduct, match="already exists"):
        insert_product(connection, Product("  LOGITECH  MOUSE  ", 150, 5, "Gamer"))


@pytest.mark.parametrize("threshold, expected", [
    (4, []),
    (5, ["Logitech Mouse"]),
    (8, ["Razer Keyboard", "Logitech Mouse"]),
])
def test_get_low_stock_products(connection, add_two_products, threshold, expected):
    products = get_low_stock_products(connection, threshold)

    assert [product.name for product in products] == expected


@pytest.mark.parametrize("threshold, error, message", [
    (-1, ValueError, "0 or greater"),
    (2.5, TypeError, "must be an integer"),
    (True, TypeError, "must be an integer"),
])
def test_get_low_stock_products_rejects_invalid_threshold(
    connection, threshold, error, message
):
    with pytest.raises(error, match=message):
        get_low_stock_products(connection, threshold)


def test_calculate_total_value(connection, add_two_products):
    assert calculate_total_value(connection) == 2190


def test_calculate_total_value_is_exact(connection):
    insert_product(connection, Product("Sticker", 0.10, 3, "Paper"))

    assert calculate_total_value(connection) == 0.30


def test_total_value_of_empty_inventory_is_zero(connection):
    assert calculate_total_value(connection) == 0


def test_get_products_by_category_ignores_case_and_spaces(connection, add_two_products):
    insert_product(connection, Product("Coffee Grinder", 40, 2, "CAFÉ  Supplies"))

    products = get_products_by_category(connection, " café supplies ")

    assert [product.name for product in products] == ["Coffee Grinder"]


def test_get_products_by_unknown_category_is_empty(connection, add_two_products):
    assert get_products_by_category(connection, "Kitchen") == []


@pytest.mark.parametrize("category", ["", "   "])
def test_get_products_by_category_rejects_empty_category(connection, category):
    with pytest.raises(ValueError, match="Category cannot be empty"):
        get_products_by_category(connection, category)


def test_price_below_one_cent_is_rejected():
    with pytest.raises(ValueError, match="at least 0.01"):
        price_to_cents(0.001)


@pytest.mark.parametrize("attribute, value, error, message", [
    ("price", -100, ValueError, "Price must be greater than 0"),
    ("stock", 2.5, TypeError, "Stock must be an integer"),
    ("stock", -5, ValueError, "Stock must be 0 or greater"),
    ("name", "", ValueError, "Name cannot be empty"),
])
def test_insert_product_rejects_product_made_invalid(
    connection, attribute, value, error, message
):
    product = Product("Mouse", 10, 1, "Gamer")
    setattr(product, attribute, value)

    with pytest.raises(error, match=message):
        insert_product(connection, product)

    assert get_all_products(connection) == []


def test_low_stock_default_threshold_is_three(connection):
    insert_product(connection, Product("Mouse", 10, 3, "Gamer"))
    insert_product(connection, Product("Monitor", 10, 4, "Gamer"))

    products = get_low_stock_products(connection)

    assert [product.name for product in products] == ["Mouse"]


def test_deleted_name_can_be_reused(connection):
    sql_insert = (
        "INSERT INTO products"
        " (name, name_key, price_cents, stock, category, category_key, deleted_at)"
        " VALUES (?,?,?,?,?,?,?)"
    )
    in_trash = ("Mouse", "mouse", 15000, 5, "Gamer", "gamer", "2026-12-25")
    active = ("Mouse", "mouse", 18000, 3, "Gamer", "gamer", None)

    connection.execute(sql_insert, in_trash)
    connection.execute(sql_insert, active)

    rows = connection.execute("SELECT deleted_at FROM products ORDER BY id").fetchall()
    assert rows == [("2026-12-25",), (None,)]

def test_deleted_products_are_ignored(connection):
    insert_product(connection, Product("Mouse", 150, 5, "Gamer"))
    with connection:
        connection.execute("UPDATE products SET deleted_at = '2026-12-25'")

    assert get_all_products(connection) == []
    assert get_product(connection, "Mouse") is None
    assert get_low_stock_products(connection, 10) == []
    assert get_products_by_category(connection, "Gamer") == []
    assert calculate_total_value(connection) == 0


def test_change_stock_does_not_touch_deleted_products(connection):
    insert_product(connection, Product("Mouse", 150, 5, "Gamer"))
    with connection:
        connection.execute("UPDATE products SET deleted_at = '2026-12-25'")
    insert_product(connection, Product("Mouse", 180, 1, "Gamer"))

    change_stock(connection, "Mouse", 2)

    rows = connection.execute("SELECT stock FROM products ORDER BY id").fetchall()
    assert rows == [(5,), (3,)]


def test_delete_keeps_the_row_in_the_table(connection):
    insert_product(connection, Product("Mouse", 150, 5, "Gamer"))
    delete_product(connection, "Mouse")
    row = connection.execute("SELECT name, deleted_at FROM products").fetchone()
    name, deleted_at = row
    assert name == "Mouse"
    assert deleted_at is not None

def test_delete_does_not_change_older_deleted_products(connection):
    insert_product(connection, Product("Mouse", 150, 5, "Gamer"))
    with connection:
        connection.execute("UPDATE products SET deleted_at = '2026-11-25'")
    insert_product(connection, Product("Mouse", 180, 1, "Gamer"))

    delete_product(connection, "Mouse")

    row = connection.execute("SELECT deleted_at FROM products ORDER BY id").fetchone()
    assert row == ("2026-11-25",)


def test_show_all_deleted_products(connection, add_two_products):
    delete_product(connection, "Logitech Mouse")
    products = get_deleted_products(connection)
    assert [product.name for product in products] == ["Logitech Mouse"]


def test_get_deleted_products_newest_first(connection, add_two_products):
    sql_change = "UPDATE products SET deleted_at = ? WHERE name_key = ?"
    connection.execute(sql_change, ("2026-12-24", "logitech mouse"))
    connection.execute(sql_change, ("2026-12-25", "razer keyboard"))

    products = get_deleted_products(connection)

    assert [product.name for product in products] == ["Razer Keyboard", "Logitech Mouse"]


def test_restore_recovers_the_last_deleted(connection):
    sql_change = "UPDATE products SET deleted_at = ? WHERE deleted_at IS NULL"
    insert_product(connection, Product("Mouse", 20, 1, "Gamer"))
    connection.execute(sql_change, ("2026-12-25",))
    insert_product(connection, Product("Mouse", 10, 1, "Gamer"))
    connection.execute(sql_change, ("2026-12-24",))

    restored = restore_product(connection, "Mouse")

    assert restored is not None
    assert restored.price == 20
    assert len(get_deleted_products(connection)) == 1


def test_restore_product(connection, add_two_products):
    delete_product(connection, "Logitech Mouse")
    restored = restore_product(connection, "Logitech Mouse")
    assert restored is not None
    assert restored.name == "Logitech Mouse"
    assert get_product(connection, "Logitech Mouse") is not None
    assert get_deleted_products(connection) == []


def test_restore_rejects_missing_product(connection):
    with pytest.raises(ProductNotFound, match="recycle bin"):
        restore_product(connection, "Monitor")


def test_restore_rejects_name_in_use(connection, add_two_products):
    delete_product(connection, "Logitech Mouse")
    insert_product(connection, Product("Logitech Mouse", 150, 20, "Gamer"))
    with pytest.raises(DuplicateProduct, match="already exists"):
        restore_product(connection, "Logitech Mouse")
    deleted = get_deleted_products(connection)
    assert [product.name for product in deleted] == ["Logitech Mouse"]
    

def test_restore_with_new_name(connection, add_two_products):
    delete_product(connection, "Logitech Mouse")
    insert_product(connection, Product("Logitech Mouse", 150, 20, "Gamer"))
    restore_product(connection, "Logitech Mouse", "Logitech G Pro X2 Mouse")
    products = get_all_products(connection)
    assert [product.name for product in products if "Mouse" in product.name] == ["Logitech G Pro X2 Mouse", "Logitech Mouse" ]


def test_beyond_the_max_values_are_rejected(connection, add_two_products):
    with pytest.raises(ValueError, match="Stock must be 1000000 or less"):
        change_stock(connection,"Logitech Mouse", 999_996)
    product = get_product(connection,"Logitech Mouse" )
    assert product is not None
    assert product.stock == 5

def test_max_values_are_allowed(connection, add_two_products):
    change_stock(connection,"Logitech Mouse", 999_995)
    product = get_product(connection,"Logitech Mouse" )
    assert product is not None
    assert product.stock == 1000000


def test_update_product_changes_everything_but_the_stock(connection, add_two_products):
    updated = update_product(connection, "Logitech Mouse", "G Pro Mouse", 99.5, "Office")
    assert updated.to_dict() == {
        "nombre": "G Pro Mouse", "precio": 99.5, "stock": 5, "categoria": "Office"
    }
    assert get_product(connection, "Logitech Mouse") is None
    untouched = get_product(connection, "Razer Keyboard")
    assert untouched is not None
    assert untouched.price == 180


def test_update_product_can_fix_only_the_capital_letters(connection, add_two_products):
    updated = update_product(connection, "Logitech Mouse", "LOGITECH mouse", 150, "Gamer")
    assert updated.name == "LOGITECH mouse"


def test_update_product_also_changes_the_category_filter(connection, add_two_products):
    update_product(connection, "Logitech Mouse", "Logitech Mouse", 150, "Office")
    found = get_products_by_category(connection, "office")
    assert [product.name for product in found] == ["Logitech Mouse"]


@pytest.mark.parametrize(
    "name, new_name, price, message, error",
    [
        ("Monitor", "Screen", 100, "'Monitor' not found", ProductNotFound),
        ("Logitech Mouse", "razer  KEYBOARD", 100, "already exists", DuplicateProduct),
        ("Logitech Mouse", "   ", 100, "cannot be empty", ValueError),
        ("Logitech Mouse", "Logitech Mouse", -1, "(?i)price", ValueError),
        ("Logitech Mouse", "Logitech Mouse", 0.001, "at least 0.01", ValueError),
    ],
)
def test_update_product_rejects_invalid_changes(
    connection, add_two_products, name, new_name, price, message, error
):
    with pytest.raises(error, match=message):
        update_product(connection, name, new_name, price, "Gamer")

    unchanged = get_product(connection, "Logitech Mouse")
    assert unchanged is not None
    assert unchanged.price == 150


def test_update_product_does_not_touch_deleted_products(connection):
    insert_product(connection, Product("Mouse", 150, 5, "Gamer"))
    delete_product(connection, "Mouse")
    insert_product(connection, Product("Mouse", 180, 1, "Gamer"))

    update_product(connection, "Mouse", "New Mouse", 200, "Gamer")

    deleted = get_deleted_products(connection)
    assert len(deleted) == 1
    assert restore_product(connection, "Mouse").price == 150