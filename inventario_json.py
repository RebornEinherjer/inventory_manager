import json

from producto import Producto
from validaciones import validar_productos as validar


def guardar_productos(productos, ruta):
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
        
    for items in productos:
        if not isinstance(items, Producto):
            raise TypeError("Todos los elementos deben ser instancias de Producto")
        item = items.to_dict() 
        lista_guardar.append(item)
    if validar(lista_guardar):
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(lista_guardar, f, ensure_ascii=False, indent=4)

def cargar_productos(ruta):
    with open(ruta, "r", encoding="utf-8") as f:
        contenido = json.load(f)
    validar(contenido)
    return contenido    

def cargar_productos_obj(ruta):
    productos = cargar_productos(ruta)
    lista = []
    for item in productos:
        lista.append(Producto.from_dict(item))
    return lista
