
import random

import pytest
from gestion import *
from producto import Producto

# FIXTURES

@pytest.fixture
def lista_productos():
    """
    Crea una lista de cuatro productos para reutilizar en las pruebas.
    Cada ejecución recibe una lista nueva con instancias independientes.
    """
    return [
        Producto("Raton Logitech", 180, 5, "Tecnologia"),
        Producto("Teclado Corsair", 250, 10, "Tecnologia"),
        Producto("Monitor Samsung", 900, 3, "Pantallas"),
        Producto("Auriculares Sony", 150, 8, "Audio")
    ]


@pytest.fixture
def producto_valido():
    """
    Crea un producto válido que puede utilizarse en las pruebas
    de inserción y actualización.
    """
    return Producto("Teclado Keychron", 100, 5, "tecnologia")


@pytest.fixture
def producto_existente():
    """
    Crea un producto cuyo nombre coincide con uno del inventario,
    aunque presenta diferencias de mayúsculas y espacios.
    Se utiliza para probar la detección de duplicados.
    """
    return Producto(" TeClado CorSAiR  ", 250, 10, "Tecnología")


@pytest.fixture
def producto_aleatorio_lista(lista_productos):
    """
    Selecciona y devuelve una instancia aleatoria de la lista.
    Permite comprobar que las funciones trabajan con referencias
    a los objetos originales.
    """
    return random.choice(lista_productos)


# PRUEBAS DE AGREGAR_PRODUCTO()

def test_añadir_modifica_lista(producto_valido, lista_productos):
    """
    Comprueba que agregar_producto() incorpora un producto válido
    y que conserva exactamente la instancia recibida.
    """
    longitud_inicial = len(lista_productos)

    agregar_producto(lista_productos, producto_valido)

    assert len(lista_productos) == longitud_inicial + 1
    assert lista_productos[-1] is producto_valido


def test_añadir_producto_existente(producto_existente, lista_productos):
    """
    Comprueba que no se permita añadir un producto cuyo nombre
    ya existe en el inventario, aunque cambien mayúsculas y espacios.
    """
    longitud_inicial = len(lista_productos)

    with pytest.raises(ValueError):
        agregar_producto(lista_productos, producto_existente)

    assert len(lista_productos) == longitud_inicial


def test_añadir_producto_invalido(lista_productos):
    """
    Comprueba que se rechace un objeto que no sea una instancia
    de Producto y que el inventario permanezca intacto.
    """
    copia = lista_productos[:]
    producto = "Soy un producto"

    with pytest.raises(TypeError):
        agregar_producto(lista_productos, producto)

    assert lista_productos == copia


def test_añadir_contenedor_invalido(producto_valido):
    """
    Comprueba que agregar_producto() rechace un contenedor
    que no sea una lista.
    """
    with pytest.raises(TypeError):
        agregar_producto("Esto no es una lista", producto_valido)


def test_rechazar_objeto_modificado_invalido(lista_productos, producto_valido):
    """
    Comprueba que un producto cuyos atributos dejan de ser válidos
    no pueda incorporarse al inventario.
    """
    longitud_inicial = len(lista_productos)
    producto_valido.precio = -100

    with pytest.raises(ValueError):
        agregar_producto(lista_productos, producto_valido)

    assert len(lista_productos) == longitud_inicial
    assert producto_valido not in lista_productos


def test_añadir_elemento_invalido(lista_productos, producto_valido):
    """
    Comprueba que se rechace una lista que contiene elementos
    que no son instancias de Producto y que no se modifique.
    """
    lista_productos.append("hola")
    copia = lista_productos[:]

    with pytest.raises(TypeError):
        agregar_producto(lista_productos, producto_valido)

    for original, elemento_copia in zip(lista_productos, copia):
        assert original is elemento_copia

    assert len(lista_productos) == len(copia)


def test_añadir_a_lista_vacia(producto_valido):
    """
    Comprueba que se pueda añadir correctamente un producto
    a un inventario vacío.
    """
    lista = []

    agregar_producto(lista, producto_valido)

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
    """
    Comprueba que los nombres inválidos sean rechazados
    y que el inventario no se modifique cuando falla la validación.
    """
    producto_valido.nombre = valor
    copia = lista_productos[:]

    with pytest.raises(error):
        agregar_producto(lista_productos, producto_valido)

    for original, elemento_copia in zip(lista_productos, copia):
        assert original is elemento_copia

    assert len(lista_productos) == len(copia)

# PRUEBAS DE ACTUALIZAR_STOCK()

@pytest.mark.parametrize("valor", [3, -2])
def test_actualizar_stock(producto_valido, valor):
    """
    Comprueba que el stock se incremente o reduzca correctamente
    cuando se recibe una cantidad entera válida.
    """
    stock_inicial = producto_valido.stock

    actualizar_stock(producto_valido, valor)

    assert producto_valido.stock == stock_inicial + valor


def test_actualizar_stock_0(producto_valido):
    """
    Comprueba que se permita reducir el stock exactamente a cero.
    """
    actualizar_stock(producto_valido, -producto_valido.stock)

    assert producto_valido.stock == 0


def test_actualizar_stock_negativo(producto_valido):
    """
    Comprueba que no se permita dejar el stock por debajo de cero
    y que el valor original permanezca intacto.
    """
    stock_inicial = producto_valido.stock

    with pytest.raises(ValueError):
        actualizar_stock(producto_valido, -producto_valido.stock - 2)

    assert producto_valido.stock == stock_inicial


def test_actualizar_stock_tipo_invalido():
    """
    Comprueba que actualizar_stock() rechace un objeto
    que no sea una instancia de Producto.
    """
    with pytest.raises(TypeError):
        actualizar_stock("algo", 2)


@pytest.mark.parametrize("valor", [2.5, True, False, "hola"])
def test_actualizar_stock_cantidad_invalida(producto_valido, valor):
    """
    Comprueba que se rechacen cantidades que no sean enteros válidos
    y que el stock no se modifique.
    """
    stock_inicial = producto_valido.stock

    with pytest.raises(TypeError):
        actualizar_stock(producto_valido, valor)

    assert producto_valido.stock == stock_inicial

# PRUEBAS DE FILTRAR_POR_CATEGORIA()

def test_filtrar_devuelve_nueva_lista(lista_productos):
    """
    Comprueba que filtrar_por_categoria() devuelve una lista nueva
    y que los productos incluidos son las instancias originales.
    """
    nueva_lista = filtrar_por_categoria(lista_productos, "tecnologia")

    for elemento in nueva_lista:
        assert any(elemento is original for original in lista_productos)

    assert nueva_lista is not lista_productos


def test_modificar_lista_filtrada_modifica_original(lista_productos):
    """
    Comprueba que modificar un producto obtenido del filtro
    también modifica el objeto correspondiente del inventario original.
    """
    nueva_lista = filtrar_por_categoria(lista_productos, "Tecnologia")
    item = nueva_lista[0]
    item.stock = 1

    assert any(
        objeto is item and objeto.stock == 1
        for objeto in lista_productos
    )


def test_filtrar_categoria_inexistente(lista_productos):
    """
    Comprueba que una categoría sin coincidencias
    produzca una lista vacía.
    """
    nueva_lista = filtrar_por_categoria(lista_productos, "Jardineria")

    assert nueva_lista == []


@pytest.mark.parametrize(
    "valor, excepcion",
    [
        (123, TypeError),
        ("", ValueError),
        ("  ", ValueError)
    ])
def test_filtrar_categoria_invalida(lista_productos, valor, excepcion):
    """
    Comprueba que se rechacen categorías con tipos incorrectos
    o valores vacíos.
    """
    with pytest.raises(excepcion):
        filtrar_por_categoria(lista_productos, valor)


def test_filtrar_no_recibe_lista():
    """
    Comprueba que la función rechace un contenedor
    que no sea una lista.
    """
    with pytest.raises(TypeError):
        filtrar_por_categoria("algo", "Tecnologia")


def test_filtrar_no_recibe_lista_con_productos():
    """
    Comprueba que la función rechace listas que contienen
    elementos que no son instancias de Producto.
    """
    with pytest.raises(TypeError):
        filtrar_por_categoria([1, 2], "Tecnologia")


def test_filtrar_devuelve_todas_las_coincidencias(lista_productos):
    """
    Comprueba que el filtro devuelva todos los productos
    cuya categoría coincide con la solicitada.
    """
    contenido = filtrar_por_categoria(lista_productos, "Tecnologia")

    lista_validada = []

    for item in lista_productos:
        if item.categoria.strip().lower() == "tecnologia":
            lista_validada.append(item)

    assert contenido == lista_validada

def test_filtra_item_con_2_espacios():
    lista = [
            Producto("Raton  Logitech", 180, 5, "Tecnologia"),
            Producto("Teclado Corsair", 250, 10, "Teclado  gamer")]
    lista_filtrada = filtrar_por_categoria(lista,"Teclado gamer")
    assert len(lista_filtrada) == 1
    assert lista_filtrada[0] is lista[1]

# PRUEBAS DE BUSCAR_PRODUCTO()

def test_buscar_producto_modifica_original(lista_productos, producto_aleatorio_lista):
    """
    Comprueba que buscar_producto() devuelve exactamente
    la instancia original y que modificarla afecta al inventario.
    """
    producto = buscar_producto(lista_productos,producto_aleatorio_lista.nombre)
    assert producto is producto_aleatorio_lista
    producto.stock = 15
    assert any(objeto is producto and objeto.stock == 15 for objeto in lista_productos)

def test_buscar_producto_inexistente(lista_productos):
    """
    Comprueba que buscar_producto() devuelva None
    cuando no encuentra el nombre solicitado.
    """
    producto = buscar_producto(lista_productos, "hola")

    assert producto is None

def test_buscar_rechaza_primer_argumento_invalido(producto_aleatorio_lista):
    with pytest.raises(TypeError):
        buscar_producto("no soy una lista", producto_aleatorio_lista.nombre)

@pytest.mark.parametrize("valor, error", [(123, TypeError), ("", ValueError), ("  ", ValueError), (True, TypeError)])
def test_buscar_rechaza_nombres_invalidos(valor, error, lista_productos):
    with pytest.raises(error):
        buscar_producto(lista_productos, valor)

def test_buscar_nombre_normalizar(lista_productos, producto_existente):
    item = buscar_producto(lista_productos, producto_existente.nombre)
    coincidencias = [producto for producto in lista_productos if producto.nombre.strip().lower() == "teclado corsair"]
    assert len(coincidencias) == 1
    assert item is coincidencias[0]

@pytest.mark.parametrize("lista", [[1], ["string"], [Producto("Raton Logitech", 180, 5, "Tecnologia"),
Producto("Teclado Corsair", 250, 10, "Tecnologia"), 1]])
def test_buscar_rechaza_lista_con_invalidos(lista, producto_valido):
    with pytest.raises(TypeError):
        buscar_producto(lista, producto_valido.nombre)


def test_buscar_lista_vacia():
    item = buscar_producto([], "Raton Logitech")
    assert item is None

def test_buscar_falla_si_hay_item_invalido():
    lista = [
        Producto("Raton Logitech", 180, 5, "Tecnologia"),
        Producto("Teclado Corsair", 250, 10, "Tecnologia"),1]

    with pytest.raises(TypeError):
        buscar_producto(lista, "Raton Logitech")

def test_buscar_nombre_con_2_espacios():
    lista = [
        Producto("Raton  Logitech", 180, 5, "Tecnologia"),
        Producto("Teclado Corsair", 250, 10, "Tecnologia")]
    assert buscar_producto(lista, "Raton Logitech") is lista[0]

@pytest.mark.parametrize("nombre_original, nombre_sin_formato", [("Raton Logitech",  "RAton Logitech"), ("Teclado Corsair", " Teclado  Corsair"),
    ("Monitor Samsung", "monitor  Samsung "), ("Auriculares Sony", "  auriculares  Sony  ")])
def test_eliminar_producto_elimina_item_correcto(lista_productos, nombre_original, nombre_sin_formato):
    lista_original = lista_productos[:]
    item_por_eliminar = buscar_producto(lista_productos, nombre_original)
    item_eliminado = eliminar_producto(lista_productos,nombre_sin_formato)
    assert item_por_eliminar not in lista_productos
    assert item_por_eliminar is item_eliminado
    assert len(lista_original) == len(lista_productos) + 1

def test_eliminar_producto_no_modifica_recibiendo_nombre_invalido(lista_productos):
    lista_original = lista_productos[:]
    with pytest.raises(ValueError):
        eliminar_producto(lista_productos, "Gato")
    assert lista_original == lista_productos

@pytest.mark.parametrize("valor, error", [(123, TypeError), ("", ValueError), (" ", ValueError), (None, TypeError)])
def test_eliminar_productos_invalidos(valor, error, lista_productos):
    with pytest.raises(error):
        eliminar_producto(lista_productos, valor)

def test_eliminar_productos_invalidos_lista():
    with pytest.raises(TypeError):
        eliminar_producto("hola", "raton logitech")


def test_bajo_stock_retorna_umbral_3(lista_productos):
    lista_original = lista_productos[:]
    lista_nueva = productos_bajo_stock(lista_productos)
    assert lista_productos == lista_original
    assert lista_nueva[0] is lista_productos[2]
    assert len(lista_nueva) == 1
    
    
@pytest.mark.parametrize("valor, error", [(-2, ValueError), (True, TypeError), (2.2, TypeError), ("hola", TypeError)])
def test_bajo_stock_umbral_invalido(lista_productos, valor, error):
    lista_original = lista_productos[:]
    with pytest.raises(error):
        productos_bajo_stock(lista_productos, umbral=valor)
    assert lista_productos == lista_original
def test_bajo_stock_recibe_lista_invalida():
    with pytest.raises(TypeError):
        productos_bajo_stock("algo")


@pytest.mark.parametrize("umbral, posiciones", [
    (0, []),
    (3, [2]),
    (5, [0, 2]),
    (10, [0, 1, 2, 3]),
])
def test_bajo_stock_umbral_personalizado(lista_productos, umbral, posiciones):
    lista_original = lista_productos[:]
    items = productos_bajo_stock(lista_productos, umbral=umbral)
    lista_esperada = [lista_productos[indice] for indice in posiciones]
    assert lista_productos == lista_original
    assert len(lista_esperada) == len(items)
    for producto, esperado  in zip(items, lista_esperada):
        assert producto is esperado

def test_bajo_stock_recibe_lista_vacia():
    lista = productos_bajo_stock([])
    assert lista == []

def test_valor_total(lista_productos):
    total = valor_total_inventario(lista_productos)
    assert total == 7300

def test_valor_total_producto_decimal():
    productos = [
    Producto("Mouse Logitech MX", 189.5, 5, "Tecnologia"),
    Producto("Monitor Samsung 27\"", 899.75, 3, "Pantallas"),
    Producto("Auriculares Sony WH‑CH720", 159.40, 8, "Audio")]
    total = valor_total_inventario(productos)
    assert total == pytest.approx(4921.95)

def test_valor_total_lista_vacia():
    total = valor_total_inventario([])
    assert total == 0

def test_valor_total_stock_0():
    productos = [
    Producto("Impresora HP DeskJet", 350, 2, "Tecnologia"),
    Producto("Tablet Lenovo M10", 600, 0, "Tecnologia"),   
    Producto("Barra de sonido LG", 420, 4, "Audio")]
    total = valor_total_inventario(productos)
    assert total == 2380

@pytest.mark.parametrize("valor, error", [(["hola"], TypeError), ("hola", TypeError), (True, TypeError)])
def test_valor_total_lista_invalida(valor, error):
    with pytest.raises(error):
        valor_total_inventario(valor)



    
