from producto import Producto, validar_lista_productos
from validaciones import normalizar_texto, validar_productos

UMBRAL_STOCK_BAJO = 3
        
def buscar_producto(productos, nombre):
    """Busca un producto en el inventario según su nombre.

    La búsqueda ignora mayúsculas y espacios sobrantes, permitiendo
    localizar el producto aunque el texto no coincida exactamente con
    el almacenado. Se devuelve el primer producto cuyo nombre
    normalizado coincida con el nombre buscado.

    Args:
        productos (list[Producto]): Inventario donde se realiza la búsqueda.
        nombre (str): Nombre del producto a buscar.

    Returns:
        Producto | None: El producto encontrado, o None si no existe.

    Raises:
        TypeError: Si productos no es una lista válida o nombre no es texto.
        ValueError: Si nombre está vacío tras normalizarlo.
    """

    validar_lista_productos(productos)
    nombre = normalizar_texto(nombre)
    if nombre== "":
        raise ValueError("El nombre del producto no puede ser una cadena vacia")
    for producto in productos:
        if normalizar_texto(producto.nombre) == nombre:
            return producto


def actualizar_stock(producto, cantidad):
    """Actualiza el stock de un producto sumando una cantidad dada.

    La operación puede incrementar o disminuir el stock, siempre que
    el resultado no sea negativo. Se valida que el producto sea una
    instancia correcta y que la cantidad sea un entero válido.

    Args:
        producto (Producto): Producto cuyo stock será modificado.
        cantidad (int): Cantidad a sumar al stock (puede ser negativa).

    Returns:
        None: El producto se modifica directamente.

    Raises:
        TypeError: Si producto no es un Producto o cantidad no es entero.
        ValueError: Si el stock resultante sería menor que cero.
    """
    if not isinstance(producto, Producto):
        raise TypeError("El producto no es una instancia valida")
    if not isinstance(cantidad, int) or isinstance(cantidad, bool):
        raise TypeError("La cantidad a actualizar debe ser un numero entero")
    stock_nuevo = producto.stock + cantidad
    if stock_nuevo < 0:
        raise ValueError("el Stock no puede ser menor a 0")
    producto.stock = stock_nuevo
    

def filtrar_por_categoria(productos, categoria):
    """Devuelve los productos que pertenecen a una categoría.

    La comparación ignora mayúsculas y espacios sobrantes. El resultado es
    una lista nueva que contiene las mismas instancias del inventario, en
    el mismo orden; la lista original no se modifica.

    Args:
        productos (list[Producto]): Inventario del que se filtran productos.
        categoria (str): Categoría por la que se desea filtrar.

    Returns:
        list[Producto]: Productos de esa categoría; lista vacía si no hay ninguno.

    Raises:
        TypeError: Si productos no es una lista de Producto o categoria no es texto.
        ValueError: Si categoria está vacía tras normalizarla.
    """
    lista_nueva = []
    if not isinstance(productos, list):
        raise TypeError("El parametro productos debe ser una lista de objetos de instancia Producto")
    if not isinstance(categoria, str):
        raise TypeError("El parametro categoria debe ser una cadena de texto")
    categoria = normalizar_texto(categoria)
    if categoria == "":
        raise ValueError("El parametro categoria no puede ser una cadena vacia")
    validar_lista_productos(productos)
    for item in productos:
        if normalizar_texto(item.categoria) == categoria:
            lista_nueva.append(item)    
    return lista_nueva


def agregar_producto(productos, producto):
    """Agrega un producto al inventario si no existe otro con el mismo nombre.

    Se valida que el producto sea una instancia correcta y que cumpla
    con la estructura requerida. Antes de agregarlo, se verifica que no
    exista otro producto cuyo nombre normalizado coincida con el nuevo.
    La lista se modifica directamente.

    Args:
        productos (list[Producto]): Inventario al que se agregará el producto.
        producto (Producto): Producto que se desea agregar.

    Returns:
        None: El inventario se modifica en el sitio.

    Raises:
        TypeError: Si producto no es una instancia válida de Producto.
        ValueError: Si ya existe un producto con el mismo nombre.
    """
    if not isinstance(producto, Producto):
        raise TypeError("El parametro productos debe ser una instancia de Producto")

    validar_lista_productos(productos)
    validar_productos([producto.to_dict()])
    item = buscar_producto(productos, producto.nombre)

    if item is not None:
        raise ValueError(f"Ya existe un producto con  el nombre {item.nombre}")
    productos.append(producto)

def eliminar_producto(productos, nombre):
    """Elimina un producto del inventario buscándolo por su nombre.

    La búsqueda ignora mayúsculas y espacios sobrantes, igual que
    buscar_producto. La lista se modifica en el sitio, y se elimina
    exactamente el objeto encontrado (por identidad), no uno equivalente.

    Args:
        productos (list[Producto]): Inventario del que se elimina el producto.
        nombre (str): Nombre del producto a eliminar.

    Returns:
        Producto: El producto eliminado.

    Raises:
        TypeError: Si productos no es una lista de Producto o nombre no es texto.
        ValueError: Si nombre está vacío o no existe ningún producto con ese nombre.
    """
    validar_lista_productos(productos)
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
    """Devuelve los productos cuyo stock es menor o igual que el umbral.

    El umbral es inclusivo: con el valor por defecto (3), un producto con
    exactamente 3 unidades se considera bajo stock. El resultado es una
    lista nueva con las mismas instancias del inventario, en el mismo
    orden; la lista original no se modifica.

    Args:
        productos (list[Producto]): Inventario que se evalúa.
        umbral (int, optional): Unidades máximas para considerar un producto
            bajo stock. Por defecto, UMBRAL_STOCK_BAJO.

    Returns:
        list[Producto]: Productos con stock bajo; lista vacía si no hay ninguno.

    Raises:
        TypeError: Si productos no es una lista de Producto o umbral no es un entero.
        ValueError: Si umbral es negativo.
    """
    validar_lista_productos(productos)
        
    if not isinstance(umbral, int) or isinstance(umbral, bool):
        raise TypeError("El umbral debe ser un numero entero")

    if umbral < 0:
        raise ValueError("El umbral debe ser mayor o igual a 0")
    
    lista_bajo_stock = [producto for producto in productos if producto.stock <= umbral]
    return lista_bajo_stock

def valor_total_inventario(productos):
    """Calcula el valor total del inventario.

    Suma precio * stock de cada producto. El resultado no se redondea;
    darle formato es responsabilidad de quien lo muestre. Un inventario
    vacío vale 0.

    Args:
        productos (list[Producto]): Inventario que se valora.

    Returns:
        float | int: Valor total del inventario.

    Raises:
        TypeError: Si productos no es una lista de Producto.
    """
    validar_lista_productos(productos)
    return sum(producto.precio * producto.stock for producto in productos)
    
