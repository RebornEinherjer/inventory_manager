import math

def normalizar_texto(texto):
    if not isinstance(texto, str):
        raise TypeError(f"Text to normalize must be a string, got {type(texto).__name__}")
    return " ".join(texto.lower().split())


def validar_productos(datos):
    admitidos = {"nombre", "precio", "stock", "categoria"}

    if not isinstance(datos, list):
        raise TypeError("Product data must be a list")

    vistos = set()
    for indice, elemento in enumerate(datos):

        if not isinstance(elemento, dict):
            raise TypeError("Each item in the list must be a dictionary")

        invalidos = elemento.keys() - admitidos
        if invalidos:
            raise ValueError(f"Unknown field(s) {invalidos} at index {indice}")

        faltantes = admitidos - elemento.keys()
        if faltantes:
            raise ValueError(f"Missing required field(s) {faltantes} at index {indice}")

        # Nombre
        if not isinstance(elemento["nombre"], str):
            raise TypeError(f"Name at index {indice} must be a string")

        if elemento["nombre"].strip() == "":
            raise ValueError(f"Name at index {indice} cannot be empty")

        # Precio
        if not isinstance(elemento["precio"], (float, int)) or isinstance(elemento["precio"], bool):
            raise TypeError(f"Price at index {indice} must be a number")
        
        if not math.isfinite(elemento["precio"]):
            raise ValueError(f"Price at index {indice} must be a finite number")

        if elemento["precio"] <= 0:
            raise ValueError(f"Price at index {indice} must be greater than 0")

        # Stock
        if not isinstance(elemento["stock"], int) or isinstance(elemento["stock"], bool):
            raise TypeError(f"Stock at index {indice} must be an integer")

        if elemento["stock"] < 0:
            raise ValueError(f"Stock at index {indice} must be 0 or greater")

        # Categoria
        if not isinstance(elemento["categoria"], str):
            raise TypeError(f"Category at index {indice} must be a string")

        if elemento["categoria"].strip() == "":
            raise ValueError(f"Category at index {indice} cannot be empty")

        nombre_normalizado = normalizar_texto(elemento["nombre"])
        if nombre_normalizado in vistos:
            raise ValueError(f"Duplicate product {elemento['nombre']!r} at index {indice}")
        vistos.add(nombre_normalizado)

    return True