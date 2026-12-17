import math


def normalizar_texto(texto):
    if not isinstance(texto, str):
        raise TypeError(f"El texto a normalizar debe ser una cadena de texto, se recibió {type(texto).__name__}")
    return " ".join(texto.lower().split())


def validar_productos(datos):
    admitidos = {"nombre", "precio", "stock", "categoria"}

    if not isinstance(datos, list):
        raise TypeError("Los datos deben entrar en forma de lista")

    vistos = set()
    for indice, elemento in enumerate(datos):

        if not isinstance(elemento, dict):
            raise TypeError("Cada elemento de la lista debe ser un diccionario")

        invalidos = elemento.keys() - admitidos
        if invalidos:
            raise ValueError(f"Campo invalido en el indice {indice}")

        faltantes = admitidos - elemento.keys()
        if faltantes:
            raise ValueError(f"Faltan campos obligatorios: {faltantes}")

        # Nombre
        if not isinstance(elemento["nombre"], str):
            raise TypeError("El nombre del producto debe ser una cadena de texto")

        if elemento["nombre"].strip() == "":
            raise ValueError("El nombre no puede ser una cadena vacia")

        # Precio
        if not isinstance(elemento["precio"], (float, int)) or isinstance(elemento["precio"], bool):
            raise TypeError("El precio debe ser un número decimal o entero")
        
        if not math.isfinite(elemento["precio"]):
            raise ValueError("El precio debe ser un número finito")

        if elemento["precio"] <= 0:
            raise ValueError("El precio debe ser mayor a 0")

        # Stock
        if not isinstance(elemento["stock"], int) or isinstance(elemento["stock"], bool):
            raise TypeError("El stock debe ser un número entero")

        if elemento["stock"] < 0:
            raise ValueError("El stock debe ser mayor o igual a 0")

        # Categoria
        if not isinstance(elemento["categoria"], str):
            raise TypeError("La categoria del producto debe ser una cadena de texto")

        if elemento["categoria"].strip() == "":
            raise ValueError("La categoria no puede ser una cadena vacia")

        nombre_normalizado = normalizar_texto(elemento["nombre"])
        if nombre_normalizado in vistos:
            raise ValueError(f"Producto {elemento['nombre']!r} duplicado en el indice {indice}")
        vistos.add(nombre_normalizado)

    return True