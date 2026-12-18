from validaciones import validar_productos

def validar_lista_productos(productos):
    if not isinstance(productos, list):
            raise TypeError("El parametro productos debe ser una lista de productos")
    for indice, item in enumerate(productos):
        if not isinstance(item, Producto):
            raise TypeError(f"El producto en el indice {indice} no es una instancia de producto")

class Producto:
    """Representa un producto con nombre, precio, stock y categoría."""
    def __init__(self, nombre, precio, stock, categoria):
        """
        Inicializa un nuevo producto.

        Parámetros:
            nombre (str): Nombre del producto.
            precio (float): Precio unitario del producto.
            stock (int): Cantidad disponible en inventario.
            categoria (str): Categoría a la que pertenece el producto.
        """
        diccionario = {"nombre": nombre, "precio": precio, "stock": stock, "categoria": categoria}
        validar_productos([diccionario])
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria


    def __repr__(self):
        """
    Devuelve una representación detallada y no ambigua del objeto.

    Esta representación está pensada para desarrolladores y depuración,
    mostrando los valores internos del producto de forma precisa. Idealmente,
    permite reconstruir la instancia a partir de la cadena resultante.

    Returns:
        str: Cadena formal con los atributos del producto usando repr().
    """

        return (f"Producto(nombre={self.nombre!r}, "
                f"precio={self.precio!r}, "
                f"stock={self.stock!r}, "
                f"categoria={self.categoria!r})")

    def __str__(self):
        """
        Devuelve una representación legible del producto.

        Returns:
            str: Cadena descriptiva del producto, pensada para el usuario.
        """
        return f"Producto {self.nombre} de la categoria {self.categoria}: Precio: {self.precio}. Hay en stock: {self.stock}"

    def to_dict(self):
        """
        Convierte el producto en un diccionario.

        Returns:
            dict: Diccionario con los atributos del producto.
        """
        return {"nombre": self.nombre, "precio": self.precio, "stock": self.stock, "categoria": self.categoria}

    @classmethod
    def from_dict(cls, diccionario):
        """
        Crea un producto a partir de un diccionario.

        Parámetros:
            diccionario (dict): Diccionario con las claves 'nombre',
                                'precio', 'stock' y 'categoria'.

        Returns:
            Producto: Una nueva instancia creada con los valores del diccionario.
        """
        if not isinstance(diccionario, dict):
            raise TypeError("Los datos deben ser un diccionario")

        validar_productos([diccionario])
        return cls(diccionario["nombre"], diccionario["precio"], diccionario["stock"], diccionario["categoria"])