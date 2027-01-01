from database import (
    DuplicateProduct,
    ProductNotFound,
    change_stock,
    delete_product,
    get_all_products,
    get_product,
    insert_product,
    open_database,
    restore_product,
    update_product,
)
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from product import Product
from pydantic import BaseModel


class ProductInput(BaseModel):
    name: str
    price: float
    stock: int
    category: str


class QuantityInput(BaseModel):
    quantity: int


class ProductChanges(BaseModel):
    name: str
    price: float
    category: str


DATABASE = "inventory.db"
app = FastAPI()

@app.exception_handler(ProductNotFound)
def handle_product_not_found(request, error):
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(ValueError)
def handle_value_error(request, error):
    return JSONResponse(status_code=422, content={"detail": str(error)})


@app.exception_handler(DuplicateProduct)
def handle_duplicate_product(request, error):
    return JSONResponse(status_code=409, content={"detail": str(error)})


@app.get("/products")
def get_products():
    connection = open_database(DATABASE)
    try:
        products = get_all_products(connection)
        return products
    finally:
        connection.close()


@app.get("/products/{name:path}")
def get_specific_product(name):
    connection = open_database(DATABASE)
    try:
        product = get_product(connection, name)
        if product is None:
            raise ProductNotFound(f"Product {name!r} not found")
        return product
    finally:
        connection.close()


@app.post("/products", status_code=201)
def add_product(product: ProductInput):
    new_product = Product(product.name, product.price, product.stock, product.category)
    connection = open_database(DATABASE)
    try:
        insert_product(connection, new_product)
        return get_product(connection, new_product.name)
    finally:
        connection.close()


@app.patch("/products/{name:path}/stock")
def update_stock(name, value: QuantityInput):
    connection = open_database(DATABASE)
    try:
        change_stock(connection, name, value.quantity)
        return get_product(connection, name)
    finally:
        connection.close()


# Keep this route after "/stock": {name:path} would also match that address
@app.patch("/products/{name:path}")
def edit_product(name, changes: ProductChanges):
    connection = open_database(DATABASE)
    try:
        return update_product(
            connection, name, changes.name, changes.price, changes.category
        )
    finally:
        connection.close()


@app.delete("/products/{name:path}")
def delete_item(name):
    connection = open_database(DATABASE)
    try:
        deleted = delete_product(connection, name)
        return deleted
    finally:
        connection.close()

@app.post("/products/{name:path}/restore")
def restore_item(name):
    connection = open_database(DATABASE)
    try:
        restored = restore_product(connection, name)
        return restored
    finally:
        connection.close()
        
app.mount("/", StaticFiles(directory="web", html=True), name="web")