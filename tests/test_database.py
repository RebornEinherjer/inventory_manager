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