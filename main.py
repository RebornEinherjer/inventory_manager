import argparse
import sqlite3
import sys
from pathlib import Path

from database import (
    LOW_STOCK_THRESHOLD,
    DuplicateProduct,
    ProductNotFound,
    calculate_total_value,
    change_stock,
    delete_product,
    get_all_products,
    get_deleted_products,
    get_low_stock_products,
    get_product,
    get_products_by_category,
    insert_product,
    open_database,
    restore_product,
)
from json_storage import load_json_items, save_products
from product import Product


def format_product(product):
    return f"{product.name} | {product.category} | price: {product.price:.2f} | stock: {product.stock}"


def run_trash(connection):
    products = get_deleted_products(connection)
    if not products:
        print("Recycle bin is empty.")
    for product in products:
        print(format_product(product))
    return 0


def run_restore(connection, args):
    product = restore_product(connection, args.name, args.new_name)
    print(f"Restored: {format_product(product)}")
    return 0


def run_delete(connection, args):
    product = get_product(connection, args.name)
    if product is None:
        raise ProductNotFound(f"Product {args.name!r} not found")

    if not args.yes:
        answer = input(f"Delete {format_product(product)}? [y/N] ")
        if answer.strip().lower() not in ("y", "yes"):
            print("Cancelled.")
            return 0

    delete_product(connection, args.name)
    print(f"Deleted: {format_product(product)}")
    return 0


def run_stock(connection, args):
    change_stock(connection, args.name, args.quantity)
    product = get_product(connection, args.name)
    print(f"Updated: {format_product(product)}")
    return 0


def run_low_stock(connection, args):
    low_stock = get_low_stock_products(connection, args.threshold)
    if not low_stock:
        print("There are no products with stock at or below the threshold in the inventory")
    else:
        for product in low_stock:
            print(format_product(product))
    return 0


def run_total_value(connection):
    value = calculate_total_value(connection)
    print(f"Total inventory value: {value:.2f}")
    return 0


def run_filter(connection, args):
    filtered_list = get_products_by_category(connection, args.category)
    if not filtered_list:
        print(
            f"There are no products in the {args.category} category in the inventory."
        )
    else:
        for product in filtered_list:
            print(format_product(product))
    return 0


def run_search(connection, args):
    searched_product = get_product(connection, args.name)
    if searched_product is None:
        raise ProductNotFound(f"Product {args.name!r} not found")
    print(format_product(searched_product))
    return 0


def run_list(connection):
    products = get_all_products(connection)
    if not products:
        print("Inventory is empty.")
    for product in products:
        print(format_product(product))
    return 0


def run_add(connection, args):
    product = Product(args.name, args.price, args.stock, args.category)
    insert_product(connection, product)
    print(f"Added: {format_product(product)}")
    return 0


def run_export(connection, args):
    path = Path(args.path)
    if path.resolve() == Path(args.file).resolve():
        raise ValueError("Cannot export over the inventory database")

    if path.exists() and not args.yes:
        answer = input(f"{path} already exists. Overwrite it? [y/N] ")
        if answer.strip().lower() not in ("y", "yes"):
            print("Cancelled.")
            return 0

    products = get_all_products(connection)
    save_products(products, path)
    print(f"Exported {len(products)} product(s) to {path}")
    return 0


def run_import(connection, args):
    items = load_json_items(args.path)
    imported = 0
    for position, item in enumerate(items, start=1):
        try:
            insert_product(connection, Product.from_dict(item))
            imported += 1
        except (ValueError, TypeError, DuplicateProduct) as error:
            print(f"Skipped item {position}: {error}", file=sys.stderr)

    print(f"Imported {imported} of {len(items)} product(s)")
    return 0 if imported == len(items) else 1


def main(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--file", default="inventory.db", help="Path to the inventory database file"
    )

    parser = argparse.ArgumentParser(
        description="Manage a product inventory stored in a SQLite database"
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
        help="Show products at or below the stock threshold",
    )
    low_stock_parser.add_argument(
        "--threshold",
        type=int,
        default=LOW_STOCK_THRESHOLD,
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
    # Command export
    export_parser = subparsers.add_parser(
        "export", parents=[common], help="Export all products to a JSON file"
    )
    export_parser.add_argument("path", help="Path of the JSON file to create")
    export_parser.add_argument(
        "--yes",
        action="store_true",
        help="Overwrite an existing file without asking for confirmation",
    )
    # Command import
    import_parser = subparsers.add_parser(
        "import",
        parents=[common],
        help="Import products from a JSON file, skipping the ones that are not valid",
    )
    import_parser.add_argument("path", help="Path of the JSON file to read")
    # Command trash
    subparsers.add_parser("trash", parents=[common], help="Show deleted products")

    # Command restore
    restore_parser = subparsers.add_parser("restore", parents=[common], help="Restore a deleted product from the recycle bin")
    restore_parser.add_argument("name")
    restore_parser.add_argument("--as", dest="new_name", help="New name for the restored product")

    # Command arguments
    args = parser.parse_args(argv)
    if args.command == "import" and not Path(args.path).exists():
        print(f"Error: No JSON file found at {args.path}", file=sys.stderr)
        return 1
    if args.command not in ("add", "import") and not Path(args.file).exists():
        print(f"Error: No inventory file found at {args.file}", file=sys.stderr)
        return 1
    try:
        connection = open_database(args.file)
    except sqlite3.Error as error:
        print(f"Error: Could not open {args.file}: {error}", file=sys.stderr)
        return 1
    try:
        if args.command == "list":
            return run_list(connection)
        elif args.command == "add":
            return run_add(connection, args)
        elif args.command == "search":
            return run_search(connection, args)
        elif args.command == "filter":
            return run_filter(connection, args)
        elif args.command == "low-stock":
            return run_low_stock(connection, args)
        elif args.command == "total-value":
            return run_total_value(connection)
        elif args.command == "stock":
            return run_stock(connection, args)
        elif args.command == "delete":
            return run_delete(connection, args)
        elif args.command == "export":
            return run_export(connection, args)
        elif args.command == "import":
            return run_import(connection, args)
        elif args.command == "restore":
            return run_restore(connection, args)
        elif args.command == "trash":
            return run_trash(connection)

    except (ValueError, TypeError, OSError, sqlite3.Error, ProductNotFound, DuplicateProduct) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main())