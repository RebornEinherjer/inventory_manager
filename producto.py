from validaciones import validate_products

def validate_product_list(products):
    if not isinstance(products, list):
        raise TypeError("products must be a list of Product instances")
    for index, item in enumerate(products):
        if not isinstance(item, Product):
            raise TypeError(f"Item at index {index} is not a Product instance")

class Product:
    """Represents a product with a name, price, stock and category."""
    def __init__(self, nombre, precio, stock, categoria):
        """Create a new product, validating its data.

        Args:
            nombre (str): Product name.
            precio (float): Unit price.
            stock (int): Quantity available in the inventory.
            categoria (str): Category the product belongs to.

        Raises:
            TypeError: If any value has the wrong type.
            ValueError: If any value is not allowed (e.g. empty name, negative stock).
        """
        data = {"nombre": nombre, "precio": precio, "stock": stock, "categoria": categoria}
        validate_products([data])
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria


    def __repr__(self):
        """Return an unambiguous representation of the product.

        Intended for developers and debugging: it shows the internal values
        and, ideally, can be used to rebuild the instance.

        Returns:
            str: Formal string with the product attributes, using repr().
        """

        return (f"Producto(nombre={self.nombre!r}, "
                f"precio={self.precio!r}, "
                f"stock={self.stock!r}, "
                f"categoria={self.categoria!r})")

    def __str__(self):
        """Return a readable representation of the product.

        Returns:
            str: Description of the product, intended for the user.
        """
        return f"Producto {self.nombre} de la categoria {self.categoria}: Precio: {self.precio}. Hay en stock: {self.stock}"

    def to_dict(self):
        """Convert the product to a dictionary.

        Returns:
            dict: Dictionary with the product attributes.
        """
        return {"nombre": self.nombre, "precio": self.precio, "stock": self.stock, "categoria": self.categoria}

    @classmethod
    def from_dict(cls, data):
        """Create a product from a dictionary.

        Args:
            data (dict): Dictionary with the keys 'nombre', 'precio',
                'stock' and 'categoria'.

        Returns:
            Product: A new instance with the values of the dictionary.

        Raises:
            TypeError: If data is not a dictionary or a value has the wrong type.
            ValueError: If keys are missing or unknown, or a value is not allowed.
        """
        if not isinstance(data, dict):
            raise TypeError("Product data must be a dictionary")

        validate_products([data])
        return cls(data["nombre"], data["precio"], data["stock"], data["categoria"])