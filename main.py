import argparse
import sys

from gestion import (
    UMBRAL_STOCK_BAJO,
    actualizar_stock,
    agregar_producto,
    buscar_producto,
    eliminar_producto,
    filtrar_por_categoria,
    productos_bajo_stock,
    valor_total_inventario,
)
from inventario_json import cargar_productos_obj, guardar_productos
from producto import Producto


def format_product(product):
    return f"{product.nombre} | {product.categoria} | price: {product.precio:.2f} | stock: {product.stock}"


def load_products(path, warn=True):
    try:
        products = cargar_productos_obj(path)
    except FileNotFoundError:
        if warn:
            print(
                f"No inventory file found at {path}. Showing an empty inventory.",
                file=sys.stderr,
            )
        products = []
    return products


def run_delete(args):
    products = load_products(args.file)
    product = buscar_producto(products, args.name)
    if product is None:
        raise ValueError(f"Product {args.name!r} not found")

    if not args.yes:
        answer = input(f"Delete {format_product(product)}? [y/N] ")
        if answer.strip().lower() not in ("y", "yes"):
            print("Cancelled.")
            return 0

    eliminar_producto(products, args.name)
    guardar_productos(products, args.file)
    print(f"Deleted: {format_product(product)}")
    return 0

def run_stock(args):    
    products = load_products(args.file)
    to_update = buscar_producto(products, args.name)
    if to_update is None:
        raise ValueError(f"Product {args.name!r} not found.")
    actualizar_stock(to_update, args.quantity)
    guardar_productos(products, args.file)
    print(f"Updated: {format_product(to_update)}")

    return 0


def run_low_stock(args):
    products = load_products(args.file)
    low_stock = productos_bajo_stock(products, args.threshold)
    if not low_stock:
        print("There are no products with stock below the threshold in the inventory")
    else:
        for product in low_stock:
            print(format_product(product))
    return 0


def run_total_value(args):
    products = load_products(args.file)
    value = valor_total_inventario(products)
    print(f"Total inventory value: {value:.2f}")
    return 0


def run_filter(args):
    products = load_products(args.file)
    filtered_list = filtrar_por_categoria(products, args.category)
    if not filtered_list:
        print(
            f"There are no products in the {args.category} category in the inventory."
        )
    else:
        for product in filtered_list:
            print(format_product(product))
    return 0


def run_search(args):
    products = load_products(args.file)
    searched_product = buscar_producto(products, args.name)
    if searched_product is None:
        raise ValueError(f"Product {args.name!r} not found")
    print(format_product(searched_product))
    return 0


def run_list(args):
    products = load_products(args.file)
    if not products:
        print("Inventory is empty.")
    for product in products:
        print(format_product(product))
    return 0


def run_add(args):
    products = load_products(args.file, warn=False)
    product = Producto(args.name, args.price, args.stock, args.category)
    agregar_producto(products, product)
    guardar_productos(products, args.file)
    print(f"Added: {format_product(product)}")
    return 0


def main(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--file", default="inventario.json", help="Path to the inventory JSON file"
    )

    parser = argparse.ArgumentParser(
        description="Manage a product inventory stored in a JSON file"
    )
    # Command list
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", parents=[common], help="Show all products")
    # Command add
    add_parser = subparsers.add_parser(
        "add", parents=[common], help="Add an item to the inventory"
    )
    add_parser.add_argument("name")
    add_parser.add_argument("price", type=float)
    add_parser.add_argument("stock", type=int)
    add_parser.add_argument("category")
    # Command search
    search_parser = subparsers.add_parser(
        "search", parents=[common], help="Search for a product by name"
    )
    search_parser.add_argument("name")

    # Command filter
    filter_parser = subparsers.add_parser(
        "filter", parents=[common], help="Filter products by category"
    )
    filter_parser.add_argument("category")

    # Command low_stock
    low_stock_parser = subparsers.add_parser(
        "low-stock",
        parents=[common],
        help="Search for any item whose inventory is below the threshold",
    )
    low_stock_parser.add_argument(
        "--threshold",
        type=int,
        default=UMBRAL_STOCK_BAJO,
        help="Stock threshold for the low-stock command",
    )

    # Command total_value
    subparsers.add_parser(
        "total-value", parents=[common], help="Show the total value of the inventory"
    )

    # Command stock
    stock_parser = subparsers.add_parser(
        "stock",
        parents=[common],
        help="Modify stock values for a product in the inventory",
    )
    stock_parser.add_argument("name")
    stock_parser.add_argument("quantity", type=int)

    # Command delete
    delete_parser = subparsers.add_parser(
        "delete", parents=[common], help="Delete a product from the inventory"
    )
    delete_parser.add_argument("name")
    delete_parser.add_argument("--yes", action="store_true", help="Delete without asking for confirmation")
    # Command arguments
    args = parser.parse_args(argv)
    try:
        if args.command == "list":
            return run_list(args)
        elif args.command == "add":
            return run_add(args)
        elif args.command == "search":
            return run_search(args)
        elif args.command == "filter":
            return run_filter(args)
        elif args.command == "low-stock":
            return run_low_stock(args)
        elif args.command == "total-value":
            return run_total_value(args)
        elif args.command == "stock":
            return run_stock(args)
        elif args.command == "delete":
            return run_delete(args)

    except (ValueError, TypeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
