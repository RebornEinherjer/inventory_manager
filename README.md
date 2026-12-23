# Inventory Manager
[![Tests](https://github.com/RebornEinherjer/inventory_manager/actions/workflows/tests.yml/badge.svg)](https://github.com/RebornEinherjer/inventory_manager/actions/workflows/tests.yml)

**Status:** v0.1.0 released. v0.2 (SQLite storage) in progress. See [PLAN.md](PLAN.md).

A command-line inventory management tool written in Python. It lets you track products, monitor stock levels and calculate inventory value, storing the data in a local JSON file.

Built as a portfolio project to practice layered design, input validation, safe file handling and automated testing.

## Features

### Inventory management

- **`add`** — Add a new product with a name, price, stock quantity and category.
- **`list`** — Display all products in the inventory.
- **`search`** — Find a product by name.
- **`filter`** — Display the products in a given category.
- **`stock`** — Increase or decrease a product's stock quantity.
- **`delete`** — Remove a product from the inventory.
- **`low-stock`** — Show products at or below a configurable stock threshold.
- **`total-value`** — Calculate the total inventory value from product prices and stock quantities.

### Data integrity and reliability

- **Input validation** — Rejects invalid product data: wrong types, empty names or categories, non-positive or non-finite prices (such as `NaN` or `inf`), and negative stock.
- **Duplicate prevention** — Product names must be unique; names are compared ignoring case and extra whitespace.
- **Atomic saving** — Changes are written to a temporary file that replaces the original only once writing has succeeded, so a failed save never leaves the inventory corrupted.
- **Deletion confirmation** — Asks for confirmation before removing a product, unless bypassed with `--yes`.
- **Clear error handling** — Shows a concise error message and exits with a non-zero status code when an operation fails.

## Requirements

- Python 3.10 or newer
- No external dependencies to run the tool; [pytest](https://pytest.org) is only needed to run the tests

## Installation

```bash
git clone https://github.com/RebornEinherjer/inventory_manager.git
cd inventory_manager
python -m pip install pytest   # only needed to run the tests
```

## Usage

All commands accept `--file PATH` to choose the inventory file (default: `inventario.json`). If the file does not exist, read-only commands show an empty inventory and `add` creates it.

```console
$ python main.py add "Logitech Mouse" 25.99 12 Electronics
Added: Logitech Mouse | Electronics | price: 25.99 | stock: 12

$ python main.py add "Mechanical Keyboard" 89.5 3 Electronics
Added: Mechanical Keyboard | Electronics | price: 89.50 | stock: 3

$ python main.py add "Desk Lamp" 34 2 Home
Added: Desk Lamp | Home | price: 34.00 | stock: 2

$ python main.py list
Logitech Mouse | Electronics | price: 25.99 | stock: 12
Mechanical Keyboard | Electronics | price: 89.50 | stock: 3
Desk Lamp | Home | price: 34.00 | stock: 2

$ python main.py search "logitech mouse"
Logitech Mouse | Electronics | price: 25.99 | stock: 12

$ python main.py filter electronics
Logitech Mouse | Electronics | price: 25.99 | stock: 12
Mechanical Keyboard | Electronics | price: 89.50 | stock: 3

$ python main.py stock "desk lamp" 5
Updated: Desk Lamp | Home | price: 34.00 | stock: 7

$ python main.py low-stock            # default threshold: 3 (use --threshold N)
Mechanical Keyboard | Electronics | price: 89.50 | stock: 3

$ python main.py total-value
Total inventory value: 818.38

$ python main.py delete "desk lamp"   # asks for confirmation; use --yes to skip it
Delete Desk Lamp | Home | price: 34.00 | stock: 7? [y/N] y
Deleted: Desk Lamp | Home | price: 34.00 | stock: 7
```

Errors are reported on standard error with a non-zero exit code:

```console
$ python main.py add "logitech  mouse" 10 1 Electronics
Error: A product named 'Logitech Mouse' already exists
```

Run `python main.py --help` or `python main.py <command> --help` for all options.

## Running the tests

```bash
python -m pytest
```

The suite contains 157 tests covering the domain model, validation, inventory operations, JSON persistence (including simulated write failures), an end-to-end integration flow and the CLI.

## Project structure

```text
main.py               Command-line interface (argparse)
inventory.py          Inventory operations: add, search, filter, update stock, delete, queries
product.py            Product model and list validation
validation.py         Data validation and text normalization
json_storage.py       JSON persistence with atomic saving
tests/                Unit, integration and CLI tests
```

The keys of the JSON file (`nombre`, `precio`, `stock`, `categoria`) are kept in Spanish so that inventories created with v0.1 can still be opened.

## Design decisions

- **Layered design.** The CLI only parses arguments and displays results; business rules live in `inventory.py` and persistence in `json_storage.py`. This keeps the planned move to SQLite and a web API away from the interface and the validation rules.
- **Validation in a single place.** Product data is validated when a product is created, when the inventory is loaded and before it is saved, always with the same rules.
- **One definition of "the same name".** A shared normalization function (case-insensitive, extra whitespace collapsed) is used for searching, filtering and duplicate detection, so these operations can never disagree.
- **Safe saving.** The inventory is written to a temporary file and only replaces the original once writing succeeds. A corrupted file is reported as an error and never silently treated as an empty inventory, so existing data is not overwritten.
- **Testable CLI.** `main()` receives its arguments and returns an exit code, so the CLI is tested directly with pytest (`capsys`, `monkeypatch`, `tmp_path`) without spawning processes.

## Roadmap

- **v0.2** — SQLite storage (JSON kept for import/export), internal code translated to English, stricter product model, recycle bin for deleted products
- **v0.3** — REST API with FastAPI
- **v0.4** — Web frontend

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
