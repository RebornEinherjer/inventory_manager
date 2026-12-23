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