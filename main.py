import argparse
import sys

from gestion import agregar_producto
from inventario_json import cargar_productos_obj, guardar_productos
from producto import Producto


def format_product(product):
    return f"{product.nombre} | {product.categoria} | price: {product.precio:.2f} | stock: {product.stock}"


def run_list(args):
    try:
        products = cargar_productos_obj(args.file)
    except FileNotFoundError:
        print(
            f"No inventory file found at {args.file}. Showing an empty inventory.",
            file=sys.stderr,
        )
        products = []
    if not products:
        print("Inventory is empty.")
    for product in products:
        print(format_product(product))
    return 0


def run_add(args):
    try:
        products = cargar_productos_obj(args.file)
    except FileNotFoundError:
        products = []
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
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", parents=[common], help="Show all products")
    add_parser = subparsers.add_parser(
        "add", parents=[common], help="Add an item to the inventory"
    )
    add_parser.add_argument("name")
    add_parser.add_argument("price", type=float)
    add_parser.add_argument("stock", type=int)
    add_parser.add_argument("category")
    args = parser.parse_args(argv)

    try:
        if args.command == "list":
            return run_list(args)
        elif args.command == "add":
            return run_add(args)
    except (ValueError, TypeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
