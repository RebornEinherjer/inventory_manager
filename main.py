import argparse
import sys

from inventario_json import cargar_productos_obj


def format_product(product):
    return f"{product.nombre} | {product.categoria} | price: {product.precio:.2f} | stock: {product.stock}"


def main(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--file", default="inventario.json", help="Path to the inventory JSON file")

    parser = argparse.ArgumentParser(description="Manage a product inventory stored in a JSON file")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", parents=[common], help="Show all products")
    args = parser.parse_args(argv)

    if args.command == "list":
        try:
            products = cargar_productos_obj(args.file)
        except FileNotFoundError:
            print(f"No inventory file found at {args.file}. Showing an empty inventory.", file=sys.stderr)
            products = []
        if not products:
            print("Inventory is empty.")
        for product in products:
            print(format_product(product))

    return 0


if __name__ == "__main__":
    sys.exit(main())