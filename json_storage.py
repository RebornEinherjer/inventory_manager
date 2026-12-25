import json
import os
from product import Product, validate_product_list
from validation import validate_products as validate
from pathlib import Path

def save_products(products, path):
    """Save a list of products to a JSON file.

    Converts each Product to a dictionary with to_dict(), validates the
    data and writes it to a temporary file, which only replaces the
    original once writing has succeeded.

    Args:
        products (list[Product]): Products to save.
        path (str | Path): Path of the JSON file.

    Raises:
        TypeError: If the items are not Product instances or contain
            values of the wrong type.
        ValueError: If the products contain values that are not allowed
            or duplicate names.
        OSError: If the file cannot be written or replaced.

    Returns:
        None
    """
    data = []
    original_path = Path(path)
    temporary_path = original_path.with_name(original_path.name + ".tmp")
    validate_product_list(products)
    for product in products:
        item = product.to_dict() 
        data.append(item)
    validate(data)
    try:
        with open(temporary_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        os.replace(temporary_path, original_path)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise

def load_products_dicts(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    validate(data)
    return data    

def load_json_items(path):
    """Read a JSON file that contains a list, without checking its items."""
    with open(path, "r", encoding="utf-8") as f:
        items = json.load(f)
    if not isinstance(items, list):
        raise TypeError("The JSON file must contain a list of products")
    return items


def load_products_from_json(path):
    data = load_products_dicts(path)
    products = []
    for item in data:
        products.append(Product.from_dict(item))
    return products
