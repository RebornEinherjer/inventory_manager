import sqlite3

from product import Product
from validation import MAX_STOCK, validate_products
from validation import normalize_text as normalize

LOW_STOCK_THRESHOLD = 3

class ProductNotFound(Exception):
    """Raised when no product matches the given name."""


class DuplicateProduct(Exception):
    """Raised when trying to add an already existing product."""


def create_index(connection):
    connection.execute(
    "CREATE UNIQUE INDEX IF NOT EXISTS active_products"
    " ON products (name_key) WHERE deleted_at is NULL")


def create_tables(connection):
    connection.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name_key TEXT NOT NULL CHECK (name_key <> ''),
        name TEXT NOT NULL,
        price_cents INTEGER NOT NULL CHECK (price_cents > 0),
        stock INTEGER NOT NULL CHECK (stock >= 0),
        category_key TEXT NOT NULL CHECK (category_key <> ''),
        category TEXT NOT NULL, 
        deleted_at TEXT 
    )""")
    create_index(connection)


def price_to_cents(price):
    cents = round(price * 100)
    if cents < 1:
        raise ValueError("Price must be at least 0.01")
    return cents


def insert_product(connection, product):
    # Attributes can change after the product is created, so check them again
    validate_products([product.to_dict()])
    existing = get_product(connection, product.name)
    if existing is not None:
        raise DuplicateProduct(f"A product named {existing.name!r} already exists")
    sql_insert = (
        "INSERT INTO products"
        " (name_key, name, price_cents, stock, category_key, category)"
        " VALUES (?,?,?,?,?,?)"
    )
    with connection:
        connection.execute(
            sql_insert,
            (
                normalize(product.name),
                product.name,
                price_to_cents(product.price),
                product.stock,
                normalize(product.category),
                product.category,
            ),
        )


def row_to_product(row):
    name, price_cents, stock, category = row
    return Product(name, price_cents / 100, stock, category)


def get_all_products(connection):
    rows = connection.execute(
        "SELECT name, price_cents, stock, category from products WHERE deleted_at IS NULL ORDER BY id"
    ).fetchall()
    return [row_to_product(row) for row in rows]


def get_product(connection, name):
    normalized = normalize(name)
    if not normalized:
        raise ValueError("Product name cannot be empty")
    row = connection.execute(
        "Select name, price_cents, stock, category from products WHERE name_key = ? AND deleted_at IS NULL",
        (normalized,),
    ).fetchone()
    if row is None:
        return None
    return row_to_product(row)


def change_stock(connection, name, quantity):
    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise TypeError("Quantity must be an integer")
    to_change = get_product(connection, name)
    if to_change is not None:
        new_stock = to_change.stock + quantity
        if new_stock < 0:
            raise ValueError("The stock cannot be lower than 0")
        if new_stock > MAX_STOCK:
            raise ValueError(F"Stock must be {MAX_STOCK} or less")
        sql_change = "UPDATE products SET stock = stock + ? WHERE name_key = ? AND deleted_at IS NULL"
        with connection:
            connection.execute(sql_change, (quantity, normalize(name)))
    else:
        raise ProductNotFound(f"Product {name!r} not found")


def update_product(connection, name, new_name, price, category):
    to_update = get_product(connection, name)
    if to_update is None:
        raise ProductNotFound(f"Product {name!r} not found")

    # Creating the product validates the new values
    updated = Product(new_name, price, to_update.stock, category)

    if normalize(new_name) != normalize(name):
        existing = get_product(connection, new_name)
        if existing is not None:
            raise DuplicateProduct(f"A product named {existing.name!r} already exists")

    sql_change = (
        "UPDATE products"
        " SET name_key = ?, name = ?, price_cents = ?, category_key = ?, category = ?"
        " WHERE name_key = ? AND deleted_at IS NULL"
    )
    with connection:
        connection.execute(
            sql_change,
            (
                normalize(updated.name),
                updated.name,
                price_to_cents(updated.price),
                normalize(updated.category),
                updated.category,
                normalize(name),
            ),
        )
    return get_product(connection, updated.name)


def delete_product(connection, name):
    to_delete = get_product(connection, name)
    if to_delete is None:
        raise ProductNotFound(f"Product {name!r} not found")

    sql_change = "UPDATE products SET deleted_at = datetime('now') WHERE name_key = ? AND deleted_at IS NULL"
    with connection:
        connection.execute(sql_change, (normalize(to_delete.name),))
    return to_delete


def get_low_stock_products(connection, threshold=LOW_STOCK_THRESHOLD):
    if not isinstance(threshold, int) or isinstance(threshold, bool):
        raise TypeError("Threshold must be an integer")
    if threshold < 0:
        raise ValueError("Threshold must be 0 or greater")
    rows = connection.execute(
        "SELECT name, price_cents, stock, category FROM products"
        " WHERE stock <= ? AND deleted_at IS NULL ORDER BY id",
        (threshold,),
    ).fetchall()
    return [row_to_product(row) for row in rows]


def get_products_by_category(connection, category):
    category_key = normalize(category)
    if not category_key:
        raise ValueError("Category cannot be empty")
    rows = connection.execute(
        "SELECT name, price_cents, stock, category FROM products"
        " WHERE category_key = ? AND deleted_at IS NULL ORDER BY id",
        (category_key,),
    ).fetchall()
    return [row_to_product(row) for row in rows]


def calculate_total_value(connection):
    row = connection.execute(
        "SELECT SUM(price_cents * stock) FROM products WHERE deleted_at IS NULL"
    ).fetchone()
    total_cents = row[0]
    if total_cents is None:
        return 0
    return total_cents / 100


def open_database(path):
    connection = sqlite3.connect(path)
    try:
        create_tables(connection)
    except sqlite3.Error:
        connection.close()
        raise
    return connection


def get_deleted_products(connection):
    rows = connection.execute(
        "SELECT name, price_cents, stock, category from products WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC, id DESC"
    ).fetchall()
    return [row_to_product(row) for row in rows]


def restore_product(connection, name, new_name = None):
    if new_name is None:
        final_name = name
    else:
        final_name = new_name
    existing = get_product(connection, final_name)
    if existing is not None:
        raise DuplicateProduct(f"A product named {existing.name!r} already exists")

    row = connection.execute(
    "Select id FROM products WHERE name_key = ? AND deleted_at IS NOT NULL"
    " ORDER BY deleted_at DESC, id DESC LIMIT 1",
    (normalize(name), ),
    ).fetchone()
    if row is None:
        raise ProductNotFound(f"Product {name!r} not found in the recycle bin")

    with connection:
        if new_name is not None:
            connection.execute(
                "UPDATE products SET name = ?, name_key = ? WHERE id = ?",
                (new_name, normalize(new_name), row[0]),
            )
        connection.execute(
            "UPDATE products SET deleted_at = NULL WHERE id = ?",
            (row[0],),
        )
    return get_product(connection, final_name)