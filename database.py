from validation import normalize_text as normalize
from product import Product

def create_tables(connection):
    connection.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name_key TEXT NOT NULL UNIQUE CHECK (name_key <> ''),
        name TEXT NOT NULL,
        price_cents INTEGER NOT NULL CHECK (price_cents > 0),
        stock INTEGER NOT NULL CHECK (stock >= 0),
        category TEXT NOT NULL
    )
""")

def price_to_cents(price):
    return round(price * 100)

def insert_product(connection, product):
    sql_insert = "INSERT INTO products (name_key, name, price_cents, stock, category) VALUES (?,?,?,?,?)"
    with connection:
        connection.execute(sql_insert, (normalize(product.name), product.name,
        price_to_cents(product.price),product.stock, product.category))


def row_to_product(row):
    name, price_cents, stock, category = row
    return Product(name, price_cents / 100, stock, category)


def get_all_products(connection):
    rows = connection.execute("SELECT name, price_cents, stock, category from products ORDER BY id").fetchall()
    return [row_to_product(row) for row in rows]


def get_product(connection, name):
    row = connection.execute("Select name, price_cents, stock, category from products WHERE name_key = ?", (normalize(name),)).fetchone()
    if row is None:
        return None
    return row_to_product(row)