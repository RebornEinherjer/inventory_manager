
import random

import pytest
from gestion import *
from producto import Product

# FIXTURES

@pytest.fixture
def lista_productos():
    """Create a list of four products to reuse in the tests.
    Each test receives a new list with independent instances.
    """
    return [
        Product("Raton Logitech", 180, 5, "Tecnologia"),
        Product("Teclado Corsair", 250, 10, "Tecnologia"),
        Product("Monitor Samsung", 900, 3, "Pantallas"),
        Product("Auriculares Sony", 150, 8, "Audio")
    ]


@pytest.fixture
def producto_valido():
    """Create a valid product for the add and update tests."""
    return Product("Teclado Keychron", 100, 5, "tecnologia")


@pytest.fixture
def producto_existente():
    """Create a product whose name matches one in the inventory, except for
    case and whitespace. Used to test duplicate detection.
    """
    return Product(" TeClado CorSAiR  ", 250, 10, "Tecnología")


@pytest.fixture
def producto_aleatorio_lista(lista_productos):
    """Pick and return a random instance from the list. Used to check that
    the functions work with references to the original objects.
    """
    return random.choice(lista_productos)


# ADD_PRODUCT() TESTS

def test_añadir_modifica_lista(producto_valido, lista_productos):
    """Check that add_product() adds a valid product and keeps the exact
    instance it received.
    """
    longitud_inicial = len(lista_productos)

    add_product(lista_productos, producto_valido)

    assert len(lista_productos) == longitud_inicial + 1
    assert lista_productos[-1] is producto_valido


def test_añadir_producto_existente(producto_existente, lista_productos):
    """Check that a product whose name already exists cannot be added, even
    if case and whitespace differ.
    """
    longitud_inicial = len(lista_productos)

    with pytest.raises(ValueError):
        add_product(lista_productos, producto_existente)

    assert len(lista_productos) == longitud_inicial


def test_añadir_producto_invalido(lista_productos):
    """Check that an object that is not a Product is rejected and the
    inventory stays unchanged.
    """
    copia = lista_productos[:]
    producto = "Soy un producto"

    with pytest.raises(TypeError):
        add_product(lista_productos, producto)

    assert lista_productos == copia


def test_añadir_contenedor_invalido(producto_valido):
    """Check that add_product() rejects a container that is not a list."""
    with pytest.raises(TypeError):
        add_product("Esto no es una lista", producto_valido)


def test_rechazar_objeto_modificado_invalido(lista_productos, producto_valido):
    """Check that a product whose attributes are no longer valid cannot be
    added to the inventory.
    """
    longitud_inicial = len(lista_productos)
    producto_valido.precio = -100

    with pytest.raises(ValueError):
        add_product(lista_productos, producto_valido)

    assert len(lista_productos) == longitud_inicial
    assert producto_valido not in lista_productos


def test_añadir_elemento_invalido(lista_productos, producto_valido):
    """Check that a list containing items that are not Product instances is
    rejected and not modified.
    """
    lista_productos.append("hola")
    copia = lista_productos[:]

    with pytest.raises(TypeError):
        add_product(lista_productos, producto_valido)

    for original, elemento_copia in zip(lista_productos, copia):
        assert original is elemento_copia

    assert len(lista_productos) == len(copia)


def test_añadir_a_lista_vacia(producto_valido):
    """Check that a product can be added to an empty inventory."""
    lista = []

    add_product(lista, producto_valido)

    assert len(lista) == 1
    assert lista[0] is producto_valido


@pytest.mark.parametrize(
    "valor, error",
    [
        (None, TypeError),
        ("  ", ValueError),
        ("", ValueError)
    ]
)
def test_añadir_no_modifica_por_fallo_validacion(
    lista_productos, producto_valido, valor, error
):
    """Check that invalid names are rejected and the inventory is not
    modified when validation fails.
    """
    producto_valido.nombre = valor
    copia = lista_productos[:]

    with pytest.raises(error):
        add_product(lista_productos, producto_valido)

    for original, elemento_copia in zip(lista_productos, copia):
        assert original is elemento_copia

    assert len(lista_productos) == len(copia)

# UPDATE_STOCK() TESTS

@pytest.mark.parametrize("valor", [3, -2])
def test_actualizar_stock(producto_valido, valor):
    """Check that the stock increases or decreases correctly with a valid
    integer quantity.
    """
    stock_inicial = producto_valido.stock

    update_stock(producto_valido, valor)

    assert producto_valido.stock == stock_inicial + valor


def test_actualizar_stock_0(producto_valido):
    """Check that the stock can be reduced to exactly zero."""
    update_stock(producto_valido, -producto_valido.stock)

    assert producto_valido.stock == 0


def test_actualizar_stock_negativo(producto_valido):
    """Check that the stock cannot go below zero and the original value is
    kept.
    """
    stock_inicial = producto_valido.stock

    with pytest.raises(ValueError):
        update_stock(producto_valido, -producto_valido.stock - 2)

    assert producto_valido.stock == stock_inicial


def test_actualizar_stock_tipo_invalido():
    """Check that update_stock() rejects an object that is not a Product."""
    with pytest.raises(TypeError):
        update_stock("algo", 2)


@pytest.mark.parametrize("valor", [2.5, True, False, "hola"])
def test_actualizar_stock_cantidad_invalida(producto_valido, valor):
    """Check that quantities that are not valid integers are rejected and
    the stock is not modified.
    """
    stock_inicial = producto_valido.stock

    with pytest.raises(TypeError):
        update_stock(producto_valido, valor)

    assert producto_valido.stock == stock_inicial

# FILTER_BY_CATEGORY() TESTS

def test_filtrar_devuelve_nueva_lista(lista_productos):
    """Check that filter_by_category() returns a new list containing the
    original instances.
    """
    nueva_lista = filter_by_category(lista_productos, "tecnologia")

    for elemento in nueva_lista:
        assert any(elemento is original for original in lista_productos)

    assert nueva_lista is not lista_productos


def test_modificar_lista_filtrada_modifica_original(lista_productos):
    """Check that modifying a product obtained from the filter also modifies
    the matching object in the original inventory.
    """
    nueva_lista = filter_by_category(lista_productos, "Tecnologia")
    item = nueva_lista[0]
    item.stock = 1

    assert any(
        objeto is item and objeto.stock == 1
        for objeto in lista_productos
    )


def test_filtrar_categoria_inexistente(lista_productos):
    """Check that a category with no matches returns an empty list."""
    nueva_lista = filter_by_category(lista_productos, "Jardineria")

    assert nueva_lista == []


@pytest.mark.parametrize(
    "valor, excepcion",
    [
        (123, TypeError),
        ("", ValueError),
        ("  ", ValueError)
    ])
def test_filtrar_categoria_invalida(lista_productos, valor, excepcion):
    """Check that categories with the wrong type or empty values are rejected."""
    with pytest.raises(excepcion):
        filter_by_category(lista_productos, valor)


def test_filtrar_no_recibe_lista():
    """Check that the function rejects a container that is not a list."""
    with pytest.raises(TypeError):
        filter_by_category("algo", "Tecnologia")


def test_filtrar_no_recibe_lista_con_productos():
    """Check that the function rejects lists containing items that are not
    Product instances.
    """
    with pytest.raises(TypeError):
        filter_by_category([1, 2], "Tecnologia")


def test_filtrar_devuelve_todas_las_coincidencias(lista_productos):
    """Check that the filter returns every product whose category matches."""
    contenido = filter_by_category(lista_productos, "Tecnologia")

    lista_validada = []

    for item in lista_productos:
        if item.categoria.strip().lower() == "tecnologia":
            lista_validada.append(item)

    assert contenido == lista_validada

def test_filtra_item_con_2_espacios():
    lista = [
            Product("Raton  Logitech", 180, 5, "Tecnologia"),
            Product("Teclado Corsair", 250, 10, "Teclado  gamer")]
    lista_filtrada = filter_by_category(lista,"Teclado gamer")
    assert len(lista_filtrada) == 1
    assert lista_filtrada[0] is lista[1]

# FIND_PRODUCT() TESTS

def test_buscar_producto_modifica_original(lista_productos, producto_aleatorio_lista):
    """Check that find_product() returns the original instance and that
    modifying it affects the inventory.
    """
    producto = find_product(lista_productos,producto_aleatorio_lista.nombre)
    assert producto is producto_aleatorio_lista
    producto.stock = 15
    assert any(objeto is producto and objeto.stock == 15 for objeto in lista_productos)

def test_buscar_producto_inexistente(lista_productos):
    """Check that find_product() returns None when the name is not found."""
    producto = find_product(lista_productos, "hola")

    assert producto is None

def test_buscar_rechaza_primer_argumento_invalido(producto_aleatorio_lista):
    with pytest.raises(TypeError):
        find_product("no soy una lista", producto_aleatorio_lista.nombre)

@pytest.mark.parametrize("valor, error", [(123, TypeError), ("", ValueError), ("  ", ValueError), (True, TypeError)])
def test_buscar_rechaza_nombres_invalidos(valor, error, lista_productos):
    with pytest.raises(error):
        find_product(lista_productos, valor)

def test_buscar_nombre_normalizar(lista_productos, producto_existente):
    item = find_product(lista_productos, producto_existente.nombre)
    coincidencias = [producto for producto in lista_productos if producto.nombre.strip().lower() == "teclado corsair"]
    assert len(coincidencias) == 1
    assert item is coincidencias[0]

@pytest.mark.parametrize("lista", [[1], ["string"], [Product("Raton Logitech", 180, 5, "Tecnologia"),
Product("Teclado Corsair", 250, 10, "Tecnologia"), 1]])
def test_buscar_rechaza_lista_con_invalidos(lista, producto_valido):
    with pytest.raises(TypeError):
        find_product(lista, producto_valido.nombre)


def test_buscar_lista_vacia():
    item = find_product([], "Raton Logitech")
    assert item is None

def test_buscar_falla_si_hay_item_invalido():
    lista = [
        Product("Raton Logitech", 180, 5, "Tecnologia"),
        Product("Teclado Corsair", 250, 10, "Tecnologia"),1]

    with pytest.raises(TypeError):
        find_product(lista, "Raton Logitech")

def test_buscar_nombre_con_2_espacios():
    lista = [
        Product("Raton  Logitech", 180, 5, "Tecnologia"),
        Product("Teclado Corsair", 250, 10, "Tecnologia")]
    assert find_product(lista, "Raton Logitech") is lista[0]

@pytest.mark.parametrize("nombre_original, nombre_sin_formato", [("Raton Logitech",  "RAton Logitech"), ("Teclado Corsair", " Teclado  Corsair"),
    ("Monitor Samsung", "monitor  Samsung "), ("Auriculares Sony", "  auriculares  Sony  ")])
def test_eliminar_producto_elimina_item_correcto(lista_productos, nombre_original, nombre_sin_formato):
    lista_original = lista_productos[:]
    item_por_eliminar = find_product(lista_productos, nombre_original)
    item_eliminado = delete_product(lista_productos,nombre_sin_formato)
    assert item_por_eliminar not in lista_productos
    assert item_por_eliminar is item_eliminado
    assert len(lista_original) == len(lista_productos) + 1

def test_eliminar_producto_no_modifica_recibiendo_nombre_invalido(lista_productos):
    lista_original = lista_productos[:]
    with pytest.raises(ValueError):
        delete_product(lista_productos, "Gato")
    assert lista_original == lista_productos

@pytest.mark.parametrize("valor, error", [(123, TypeError), ("", ValueError), (" ", ValueError), (None, TypeError)])
def test_eliminar_productos_invalidos(valor, error, lista_productos):
    with pytest.raises(error):
        delete_product(lista_productos, valor)

def test_eliminar_productos_invalidos_lista():
    with pytest.raises(TypeError):
        delete_product("hola", "raton logitech")


def test_bajo_stock_retorna_umbral_3(lista_productos):
    lista_original = lista_productos[:]
    lista_nueva = get_low_stock_products(lista_productos)
    assert lista_productos == lista_original
    assert lista_nueva[0] is lista_productos[2]
    assert len(lista_nueva) == 1
    
    
@pytest.mark.parametrize("valor, error", [(-2, ValueError), (True, TypeError), (2.2, TypeError), ("hola", TypeError)])
def test_bajo_stock_umbral_invalido(lista_productos, valor, error):
    lista_original = lista_productos[:]
    with pytest.raises(error):
        get_low_stock_products(lista_productos, threshold=valor)
    assert lista_productos == lista_original
def test_bajo_stock_recibe_lista_invalida():
    with pytest.raises(TypeError):
        get_low_stock_products("algo")


@pytest.mark.parametrize("umbral, posiciones", [
    (0, []),
    (3, [2]),
    (5, [0, 2]),
    (10, [0, 1, 2, 3]),
])
def test_bajo_stock_umbral_personalizado(lista_productos, umbral, posiciones):
    lista_original = lista_productos[:]
    items = get_low_stock_products(lista_productos, threshold=umbral)
    lista_esperada = [lista_productos[indice] for indice in posiciones]
    assert lista_productos == lista_original
    assert len(lista_esperada) == len(items)
    for producto, esperado  in zip(items, lista_esperada):
        assert producto is esperado

def test_bajo_stock_recibe_lista_vacia():
    lista = get_low_stock_products([])
    assert lista == []

def test_valor_total(lista_productos):
    total = calculate_total_value(lista_productos)
    assert total == 7300

def test_valor_total_producto_decimal():
    productos = [
    Product("Mouse Logitech MX", 189.5, 5, "Tecnologia"),
    Product("Monitor Samsung 27\"", 899.75, 3, "Pantallas"),
    Product("Auriculares Sony WH‑CH720", 159.40, 8, "Audio")]
    total = calculate_total_value(productos)
    assert total == pytest.approx(4921.95)

def test_valor_total_lista_vacia():
    total = calculate_total_value([])
    assert total == 0

def test_valor_total_stock_0():
    productos = [
    Product("Impresora HP DeskJet", 350, 2, "Tecnologia"),
    Product("Tablet Lenovo M10", 600, 0, "Tecnologia"),   
    Product("Barra de sonido LG", 420, 4, "Audio")]
    total = calculate_total_value(productos)
    assert total == 2380

@pytest.mark.parametrize("valor, error", [(["hola"], TypeError), ("hola", TypeError), (True, TypeError)])
def test_valor_total_lista_invalida(valor, error):
    with pytest.raises(error):
        calculate_total_value(valor)



    
