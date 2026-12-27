import math

MAX_PRICE = 1_000_000_000
MAX_STOCK = 1_000_000


def normalize_text(text):
    if not isinstance(text, str):
        raise TypeError(f"Text to normalize must be a string, got {type(text).__name__}")
    return " ".join(text.lower().split())


def validate_products(data):
    allowed = {"nombre", "precio", "stock", "categoria"}

    if not isinstance(data, list):
        raise TypeError("Product data must be a list")

    seen = set()
    for index, item in enumerate(data):
        # The position only helps when there is more than one item
        where = f" at index {index}" if len(data) > 1 else ""

        if not isinstance(item, dict):
            raise TypeError("Each item in the list must be a dictionary")

        unknown = item.keys() - allowed
        if unknown:
            raise ValueError(f"Unknown field(s) {unknown}{where}")

        missing = allowed - item.keys()
        if missing:
            raise ValueError(f"Missing required field(s) {missing}{where}")

        # Name
        if not isinstance(item["nombre"], str):
            raise TypeError(f"Name{where} must be a string")

        if item["nombre"].strip() == "":
            raise ValueError(f"Name{where} cannot be empty")

        # Price
        if not isinstance(item["precio"], (float, int)) or isinstance(item["precio"], bool):
            raise TypeError(f"Price{where} must be a number")
        
        if not math.isfinite(item["precio"]):
            raise ValueError(f"Price{where} must be a finite number")

        if item["precio"] <= 0:
            raise ValueError(f"Price{where} must be greater than 0")

        if item["precio"] > MAX_PRICE:
            raise ValueError(f"Price{where} must be {MAX_PRICE} or less")

        # Stock
        if not isinstance(item["stock"], int) or isinstance(item["stock"], bool):
            raise TypeError(f"Stock{where} must be an integer")

        if item["stock"] < 0:
            raise ValueError(f"Stock{where} must be 0 or greater")

        if item["stock"] > MAX_STOCK:
            raise ValueError(f"Stock{where} must be {MAX_STOCK} or less")

        # Category
        if not isinstance(item["categoria"], str):
            raise TypeError(f"Category{where} must be a string")

        if item["categoria"].strip() == "":
            raise ValueError(f"Category{where} cannot be empty")

        normalized_name = normalize_text(item["nombre"])
        if normalized_name in seen:
            raise ValueError(f"Duplicate product {item['nombre']!r}{where}")
        seen.add(normalized_name)

    return True