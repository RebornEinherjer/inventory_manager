from fastapi import FastAPI
from database import open_database, get_all_products 

DATABASE = "inventory.db"
app = FastAPI()


@app.get("/products")
def get_products():
    connection = open_database(DATABASE)
    try:
        products = get_all_products(connection)
        return products
    finally:
        connection.close()
    