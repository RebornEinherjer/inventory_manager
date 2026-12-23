import pytest
import sqlite3
from database import create_tables

@pytest.fixture
def connection():
    c = sqlite3.connect(":memory:")
    create_tables(c)
    return c

def test_new_table_is_empty(connection):
    content = connection.execute("SELECT * from products")
    assert content.fetchall() == []

def test_duplicate_name_is_rejected(connection):
    sql_insert = "INSERT INTO products (name, name_key, price_cents, stock, category) VALUES (?,?,?,?,?)"
    connection.execute(sql_insert, ("Raton Logitech", "raton logitech", 15000, 5, "Gamer"))
    with pytest.raises(sqlite3.IntegrityError, match="products.name_key"):
        connection.execute(sql_insert, (" Raton logitech ", "raton logitech", 15000, 5, "Gamer"))
    content = connection.execute("SELECT * from products")
    assert len(content.fetchall()) == 1


@pytest.mark.parametrize("price_cents, stock, message", [(0, 5, "price_cents > 0"), (15000, -1, "stock >= 0")])
def test_invalid_numbers_are_rejected(connection, price_cents, stock, message):
    sql_insert = "INSERT INTO products (name, name_key, price_cents, stock, category) VALUES (?,?,?,?,?)"
    with pytest.raises(sqlite3.IntegrityError, match=message):
        connection.execute(sql_insert, ("Raton Logitech", "raton logitech", price_cents, stock, "Gamer"))

def test_empty_name_is_rejected(connection):
    sql_insert = "INSERT INTO products (name, name_key, price_cents, stock, category) VALUES (?,?,?,?,?)"
    with pytest.raises(sqlite3.IntegrityError, match="name_key <> ''"): 
        connection.execute(sql_insert, ("", "", 1500, 5, "health")) 