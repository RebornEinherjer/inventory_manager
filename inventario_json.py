import json
import os
from producto import Product, validate_product_list
from validaciones import validate_products as validate
from pathlib import Path

def save_products(productos, ruta):
    """
    Guarda una lista de objetos Producto en un archivo JSON.

    Convierte cada instancia de Producto en un diccionario mediante
    to_dict(), valida los datos y los serializa en formato JSON.

    Parámetros:
        productos (list[Producto]): Lista de instancias de Producto.
        ruta (str): Ruta del archivo JSON donde se guardarán los datos.

    Raises:
        TypeError: Si los elementos no son instancias de Producto
                   o contienen tipos de datos incorrectos.
        ValueError: Si los productos contienen valores inválidos.

    Returns:
        None
    """
    lista_guardar = []
    ruta_original = Path(ruta)
    ruta_temporal = ruta_original.with_name(ruta_original.name + ".tmp")
    validate_product_list(productos)
    for producto in productos:
        item = producto.to_dict() 
        lista_guardar.append(item)
    validate(lista_guardar)
    try:
        with open(ruta_temporal, "w", encoding="utf-8") as f:
            json.dump(lista_guardar, f, ensure_ascii=False, indent=4)
        os.replace(ruta_temporal, ruta_original)
    except Exception:
        ruta_temporal.unlink(missing_ok=True)
        raise

def load_products_dicts(ruta):
    with open(ruta, "r", encoding="utf-8") as f:
        contenido = json.load(f)
    validate(contenido)
    return contenido    

def load_products_from_json(ruta):
    productos = load_products_dicts(ruta)
    lista = []
    for item in productos:
        lista.append(Product.from_dict(item))
    return lista
