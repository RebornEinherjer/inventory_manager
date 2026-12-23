import math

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

        if not isinstance(item, dict):
            raise TypeError("Each item in the list must be a dictionary")

        unknown = item.keys() - allowed
        if unknown:
            raise ValueError(f"Unknown field(s) {unknown} at index {index}")

        missing = allowed - item.keys()
        if missing:
            raise ValueError(f"Missing required field(s) {missing} at index {index}")

        # Name
        if not isinstance(item["nombre"], str):
            raise TypeError(f"Name at index {index} must be a string")

        if item["nombre"].strip() == "":
            raise ValueError(f"Name at index {index} cannot be empty")

        # Price
        if not isinstance(item["precio"], (float, int)) or isinstance(item["precio"], bool):
            raise TypeError(f"Price at index {index} must be a number")
        
        if not math.isfinite(item["precio"]):
            raise ValueError(f"Price at index {index} must be a finite number")

        if item["precio"] <= 0:
            raise ValueError(f"Price at index {index} must be greater than 0")

        # Stock
        if not isinstance(item["stock"], int) or isinstance(item["stock"], bool):
            raise TypeError(f"Stock at index {index} must be an integer")

        if item["stock"] < 0:
            raise ValueError(f"Stock at index {index} must be 0 or greater")

        # Category
        if not isinstance(item["categoria"], str):
            raise TypeError(f"Category at index {index} must be a string")

        if item["categoria"].strip() == "":
            raise ValueError(f"Category at index {index} cannot be empty")

        normalized_name = normalize_text(item["nombre"])
        if normalized_name in seen:
            raise ValueError(f"Duplicate product {item['nombre']!r} at index {index}")
        seen.add(normalized_name)

    return True