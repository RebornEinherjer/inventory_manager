from database import get_all_products, open_database, get_product, ProductNotFound
from fastapi import FastAPI
from fastapi.responses import JSONResponse

DATABASE = "inventory.db"
app = FastAPI()


@app.exception_handler(ProductNotFound)
def handle_product_not_found(request, error):
    return JSONResponse(status_code=404, content={"detail" : str(error)})


@app.get("/products")
def get_products():
    connection = open_database(DATABASE)
    try:
        products = get_all_products(connection)
        return products
    finally:
        connection.close()


@app.get("/products/{name}")
def get_specific_product(name):
    connection = open_database(DATABASE)
    try:
        product = get_product(connection, name)
        if product is None:
            raise ProductNotFound(f"Product {name!r} not found")
        return product
    finally:
        connection.close()