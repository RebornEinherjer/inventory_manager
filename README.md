# Inventory Manager
[![Tests](https://github.com/RebornEinherjer/inventory_manager/actions/workflows/tests.yml/badge.svg)](https://github.com/RebornEinherjer/inventory_manager/actions/workflows/tests.yml)

**Status:** v0.2.0 released: SQLite storage, JSON import/export and a recycle bin. Next: a REST API with FastAPI (v0.3). See [PLAN.md](PLAN.md).

A command-line inventory management tool written in Python. It lets you track products, monitor stock levels and calculate inventory value, storing the data in a local SQLite database.

Built as a portfolio project to practice layered design, input validation, SQL storage and automated testing.

## Features

### Inventory management

- **`add`** — Add a new product with a name, price, stock quantity and category.
- **`list`** — Display all products in the inventory.
- **`search`** — Find a product by name.
- **`filter`** — Display the products in a given category.
- **`stock`** — Increase or decrease a product's stock quantity.
- **`delete`** — Move a product to the recycle bin.
- **`trash`** — Show the deleted products, most recent first.
- **`restore`** — Recover a deleted product, optionally under a new name (`--as`) if the old one is taken.
- **`low-stock`** — Show products at or below a configurable stock threshold.
- **`total-value`** — Calculate the total inventory value from product prices and stock quantities.
- **`export`** — Save all products to a JSON file, asking before overwriting an existing one.
- **`import`** — Add products from a JSON file, skipping duplicates and invalid items and reporting each one.

### Data integrity and reliability

- **Input validation** — Rejects invalid product data: wrong types, empty names or categories, non-positive or non-finite prices (such as `NaN` or `inf`), and negative stock.
- **Duplicate prevention** — Product names must be unique; names are compared ignoring case and extra whitespace.
- **Transactions and constraints** — Every change runs in a transaction, and the database itself rejects duplicate names, empty text, negative stock and non-positive prices.
- **Exact amounts** — Prices are stored as integer cents, so totals have no floating-point errors.
- **Deletion confirmation** — Asks for confirmation before removing a product, unless bypassed with `--yes`.
- **Clear error handling** — Shows a concise error message and exits with a non-zero status code when an operation fails.

## Requirements

- Python 3.11 or newer
- The command-line tool has no external dependencies; [FastAPI](https://fastapi.tiangolo.com) is needed for the API and [pytest](https://pytest.org) for the tests

## Installation

```bash
git clone https://github.com/RebornEinherjer/inventory_manager.git
cd inventory_manager
python -m pip install -r requirements.txt   # needed for the API and the tests
```

## Usage

All commands accept `--file PATH` to choose the inventory file (default: `inventory.db`). `add` and `import` create the file if it does not exist; every other command reports an error, so a mistyped path never creates an empty inventory.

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

$ python main.py trash
Desk Lamp | Home | price: 34.00 | stock: 7

$ python main.py restore "desk lamp"
Restored: Desk Lamp | Home | price: 34.00 | stock: 7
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

The suite covers the domain model, validation, database operations and constraints, JSON persistence (including simulated write failures) and the CLI.

## Project structure

```text
main.py               Command-line interface (argparse)
api.py                REST API (FastAPI), in progress
database.py           SQLite storage: table, constraints and one function per operation
product.py            Product model and list validation
validation.py         Data validation and text normalization
json_storage.py       JSON files for import and export, with atomic saving
tests/                Unit, integration, CLI and API tests
requirements.txt      Dependencies for the API and the tests
```

The keys of the JSON file (`nombre`, `precio`, `stock`, `categoria`) are kept in Spanish so that inventories created with v0.1 can be imported with `python main.py import inventario.json`.

## Design decisions

- **Layered design.** The CLI only parses arguments and displays results; `database.py` owns the SQL and `validation.py` the rules. Moving from JSON to SQLite changed where each command gets its data, not what the user sees, and the web API will reuse the same functions.
- **Two lines of defense.** Python validates first and gives clear messages; the table constraints (`UNIQUE`, `CHECK`, `NOT NULL`) guarantee that invalid data is never stored, whatever code writes to it.
- **One definition of "the same name".** A shared normalization function (case-insensitive, extra whitespace collapsed) produces the `name_key` and `category_key` columns, used for searching, filtering and duplicate detection. SQLite's own `LOWER` does not handle accented letters or repeated spaces.
- **Deleting is reversible.** `delete` stores the deletion date instead of removing the row. A partial unique index (`WHERE deleted_at IS NULL`) keeps names unique among active products only, so a deleted name can be used again.
- **The connection is a parameter.** Database functions receive an open connection instead of creating it, so tests use an in-memory database and the CLI a real file with the same code.
- **Testable CLI.** `main()` receives its arguments and returns an exit code, so the CLI is tested directly with pytest (`capsys`, `monkeypatch`, `tmp_path`) without spawning processes.

## Roadmap

- **v0.2** (released) — SQLite storage, JSON import/export, recycle bin, internal code translated to English
- **v0.3** (in progress) — REST API with FastAPI: list, get, add, change stock and delete products
- **v0.4** — Web frontend

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).