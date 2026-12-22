from producto import Product, validate_product_list
from validaciones import normalize_text, validate_products

LOW_STOCK_THRESHOLD = 3
        
def find_product(products, name):
    """Find a product in the inventory by name.

    The search ignores case and extra whitespace, so the text does not need
    to match the stored name exactly. The first product whose normalized
    name matches is returned.

    Args:
        products (list[Product]): Inventory to search.
        name (str): Name of the product to find.

    Returns:
        Product | None: The product found, or None if there is no match.

    Raises:
        TypeError: If products is not a valid list or name is not a string.
        ValueError: If name is empty after normalizing it.
    """

    validate_product_list(products)
    name = normalize_text(name)
    if name == "":
        raise ValueError("Product name cannot be empty")
    for product in products:
        if normalize_text(product.nombre) == name:
            return product


def update_stock(product, quantity):
    """Update the stock of a product by adding a given quantity.

    The operation can increase or decrease the stock, as long as the result
    is not negative.

    Args:
        product (Product): Product whose stock will be modified.
        quantity (int): Quantity to add to the stock (can be negative).

    Returns:
        None: The product is modified in place.

    Raises:
        TypeError: If product is not a Product or quantity is not an integer.
        ValueError: If the resulting stock would be below zero.
    """
    if not isinstance(product, Product):
        raise TypeError("product must be a Product instance")
    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise TypeError("Quantity must be an integer")
    new_stock = product.stock + quantity
    if new_stock < 0:
        raise ValueError("Stock cannot go below 0")
    product.stock = new_stock
    

def filter_by_category(products, category):
    """Return the products that belong to a category.

    The comparison ignores case and extra whitespace. The result is a new
    list with the same instances as the inventory, in the same order; the
    original list is not modified.

    Args:
        products (list[Product]): Inventory to filter.
        category (str): Category to filter by.

    Returns:
        list[Product]: Products in that category; an empty list if there are none.

    Raises:
        TypeError: If products is not a list of Product or category is not a string.
        ValueError: If category is empty after normalizing it.
    """
    filtered_products = []
    if not isinstance(category, str):
        raise TypeError("Category must be a string")
    category = normalize_text(category)
    if category == "":
        raise ValueError("Category cannot be empty")
    validate_product_list(products)
    for item in products:
        if normalize_text(item.categoria) == category:
            filtered_products.append(item)    
    return filtered_products


def add_product(products, product):
    """Add a product to the inventory if no other product has the same name.

    The product is validated first. Then its normalized name is compared
    with the existing ones to detect duplicates.

    Args:
        products (list[Product]): Inventory the product will be added to.
        product (Product): Product to add.

    Returns:
        None: The inventory is modified in place.

    Raises:
        TypeError: If products is not a list of Product, or product is not a
            Product or contains a value of the wrong type.
        ValueError: If product contains a value that is not allowed, or a
            product with the same name already exists.
    """
    if not isinstance(product, Product):
        raise TypeError("product must be a Product instance")

    validate_product_list(products)
    validate_products([product.to_dict()])
    item = find_product(products, product.nombre)

    if item is not None:
        raise ValueError(f"A product named {item.nombre!r} already exists")
    products.append(product)

def delete_product(products, name):
    """Delete a product from the inventory by name.

    The search ignores case and extra whitespace, like find_product. The
    list is modified in place, and the exact object found is removed (by
    identity), not an equivalent one.

    Args:
        products (list[Product]): Inventory the product is removed from.
        name (str): Name of the product to delete.

    Returns:
        Product: The deleted product.

    Raises:
        TypeError: If products is not a list of Product or name is not a string.
        ValueError: If name is empty or no product has that name.
    """
    validate_product_list(products)
    if not isinstance(name, str):
        raise TypeError(f"Name must be a string, got {type(name).__name__}")
    name = normalize_text(name)
    if name == "":
        raise ValueError("Product name cannot be empty")
    product = find_product(products, name)
    if product is None:
        raise ValueError("Product not found")
    index_to_delete = next(index for index, item in enumerate(products) if item is product)
    del products[index_to_delete]

    return product

def get_low_stock_products(products, threshold=LOW_STOCK_THRESHOLD):
    """Return the products whose stock is at or below the threshold.

    The threshold is inclusive: with the default value (3), a product with
    exactly 3 units is considered low on stock. The result is a new list
    with the same instances as the inventory, in the same order; the
    original list is not modified.

    Args:
        products (list[Product]): Inventory to check.
        threshold (int, optional): Maximum number of units for a product to be
            considered low on stock. Defaults to LOW_STOCK_THRESHOLD.

    Returns:
        list[Product]: Products low on stock; an empty list if there are none.

    Raises:
        TypeError: If products is not a list of Product or threshold is not an integer.
        ValueError: If threshold is negative.
    """
    validate_product_list(products)
        
    if not isinstance(threshold, int) or isinstance(threshold, bool):
        raise TypeError("Threshold must be an integer")

    if threshold < 0:
        raise ValueError("Threshold must be 0 or greater")
    
    low_stock_products = [product for product in products if product.stock <= threshold]
    return low_stock_products

def calculate_total_value(products):
    """Calculate the total value of the inventory.

    Adds up price * stock for every product. The result is not rounded;
    formatting it is the responsibility of whoever displays it. An empty
    inventory is worth 0.

    Args:
        products (list[Product]): Inventory to value.

    Returns:
        float | int: Total value of the inventory.

    Raises:
        TypeError: If products is not a list of Product.
    """
    validate_product_list(products)
    return sum(product.precio * product.stock for product in products)
    
