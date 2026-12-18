from producto import Producto
from validaciones import normalizar_texto, validar_productos

UMBRAL_STOCK_BAJO = 3
def buscar_producto(productos, nombre):
    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista de productos")
    for indice, producto in enumerate(productos):
        if not isinstance(producto, Producto):
            raise TypeError(f"El producto en el indice: {indice}  No es una instancia valida")
    nombre = normalizar_texto(nombre)
    if nombre== "":
        raise ValueError("El nombre del producto no puede ser una cadena vacia")
    for producto in productos:
        if normalizar_texto(producto.nombre) == nombre:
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
    categoria = normalizar_texto(categoria)
    if categoria == "":
        raise ValueError("El parametro categoria no puede ser una cadena vacia")
    for indice, item in enumerate(productos):
        if not isinstance(item, Producto):
            raise TypeError(f"Cada objeto de la lista debe ser una instancia de la clase Producto. El indice {indice} no es")
        if normalizar_texto(item.categoria) == categoria:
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

def eliminar_producto(productos, nombre):

    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista")
    if not isinstance(nombre, str):
        raise TypeError(f"El parametro nombre debe ser una string. Se recibió {type(nombre).__name__}")
    nombre = normalizar_texto(nombre)
    if nombre == "":
        raise ValueError("El parametro nombre no puede ser una cadena vacia")
    producto = buscar_producto(productos, nombre)
    if producto is None:
        raise ValueError("El producto ingresado no se encuentra en la lista")
    indice_eliminar = next(indice for indice, elemento in enumerate(productos) if elemento is producto)
    del productos[indice_eliminar]

    return producto

def productos_bajo_stock(productos, umbral=UMBRAL_STOCK_BAJO):

    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista")
    
    for indice, item in enumerate(productos):
        if not isinstance(item, Producto):
            raise TypeError(f"El producto en el indice {indice} no es una instancia de producto")
        
    if not isinstance(umbral, int) or isinstance(umbral, bool):
        raise TypeError("El umbral debe ser un numero entero")

    if umbral < 0:
        raise ValueError("El umbral debe ser mayor o igual a 0")
    
    lista_bajo_stock = [producto for producto in productos if producto.stock <= umbral]
    return lista_bajo_stock
