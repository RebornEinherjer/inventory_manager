from producto import Producto
from validaciones import validar_productos


def buscar_producto(productos, nombre):
    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista de productos")
    for indice, producto in enumerate(productos):
        if not isinstance(producto, Producto):
            raise TypeError(f"El producto en el indice: {indice}  No es una instancia valida")
    if not isinstance(nombre, str):
        raise TypeError("El parametro 'nombre' debe recibir una cadena de texto")
    nombre = nombre.strip().lower()
    if nombre== "":
        raise ValueError("El nombre del producto no puede ser una cadena vacia")
    for producto in productos:
        if producto.nombre.lower().strip() == nombre:
            return producto


def actualizar_stock(producto, cantidad):
    if not isinstance(producto, Producto):
        raise TypeError("El producto no es una instancia valida")
    if not isinstance(cantidad, int) or isinstance(cantidad, bool):
        raise TypeError("La cantidad a actualizar debe ser un numero entero")
    stock_nuevo = producto.stock + cantidad
    if stock_nuevo < 0:
        raise ValueError("el Stock no puede ser menor a 0")
    producto.stock = stock_nuevo
    

def filtrar_por_categoria(productos, categoria):
    lista_nueva = []
    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista de objetos de instancia Producto")
    if not isinstance(categoria, str):
        raise TypeError("El parametro categoria debe ser una cadena de texto")
    categoria = categoria.strip().lower()
    if categoria == "":
        raise ValueError("El parametro categoria no puede ser una cadena vacia")
    for indice, item in enumerate(productos):
        if not isinstance(item, Producto):
            raise TypeError(f"Cada objeto de la lista debe ser una instancia de la clase Producto. El indice {indice} no es")
        if item.categoria.strip().lower() == categoria:
            lista_nueva.append(item)    
    return lista_nueva


def agregar_producto(productos, producto):
    
    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista")
    
    if not isinstance(producto, Producto):
        raise TypeError("El parametro productos debe ser una instancia de Producto")

    for indice, item in enumerate(productos):
        if not isinstance(item, Producto):
            raise TypeError(f"El producto en el indice {indice} no es una instancia de producto")

    validar_productos([producto.to_dict()])
    item = buscar_producto(productos, producto.nombre)

    if item is not None:
        raise ValueError(f"Ya existe un producto con  el nombre {item.nombre}")
    productos.append(producto)