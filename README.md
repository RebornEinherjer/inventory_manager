# Inventory Manager
[![Tests](https://github.com/RebornEinherjer/inventory_manager/actions/workflows/tests.yml/badge.svg)](https://github.com/RebornEinherjer/inventory_manager/actions/workflows/tests.yml)

**Status:** v0.3.0 released: a REST API built with FastAPI, on top of the command-line tool. Next: a web frontend (v0.4). See [PLAN.md](PLAN.md).

An inventory management tool written in Python, with a command-line interface and a REST API that share the same data and rules. It lets you track products, monitor stock levels and calculate inventory value, storing the data in a local SQLite database.

Built as a portfolio project to practice layered design, input validation, SQL storage, REST APIs and automated testing.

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

- **Input validation** — Rejects invalid product data: wrong types, empty names or categories, non-positive or non-finite prices (such as `NaN` or `inf`), negative stock, and prices above 1,000,000,000 or stock above 1,000,000.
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

## REST API

Start the server from the project folder:

```bash
python -m fastapi dev api.py
```

It uses the same `inventory.db` as the command-line tool. Open <http://127.0.0.1:8000/docs> to see and try every endpoint in the browser.

| Method | Path | What it does | Success | Errors |
|---|---|---|---|---|
| `GET` | `/products` | List all products | 200 | |
| `GET` | `/products/{name}` | Get one product | 200 | 404 |
| `POST` | `/products` | Add a product | 201 | 409, 422 |
| `PATCH` | `/products/{name}/stock` | Add to or subtract from the stock | 200 | 404, 422 |
| `DELETE` | `/products/{name}` | Move a product to the recycle bin and return it | 200 | 404 |

- **404** — The product does not exist.
- **409** — Another product already has that name.
- **422** — The data is not valid, such as a negative price or a sale larger than the stock.

For example, to sell two units:

```text
PATCH /products/Logitech Mouse/stock
{"quantity": -2}

200 OK
{"name": "Logitech Mouse", "price": 25.99, "stock": 10, "category": "Electronics"}
```

Every error explains the reason in `detail`:

```text
404 Not Found
{"detail": "Product 'Monitor' not found"}
```

**The API has no users or permissions yet.** It is meant to run on your own computer: anyone who can reach it can change or delete the products.

## Running the tests

```bash
python -m pytest
```

The suite covers the domain model, validation, database operations and constraints, JSON persistence (including simulated write failures), the CLI and the API.

## Project structure

```text
main.py               Command-line interface (argparse)
api.py                REST API (FastAPI)
database.py           SQLite storage: table, constraints and one function per operation
product.py            Product model and list validation
validation.py         Data validation and text normalization
json_storage.py       JSON files for import and export, with atomic saving
tests/                Unit, integration, CLI and API tests
requirements.txt      Dependencies for the API and the tests
```

The keys of the JSON file (`nombre`, `precio`, `stock`, `categoria`) are kept in Spanish so that inventories created with v0.1 can be imported with `python main.py import inventario.json`.

## Design decisions

- **Layered design.** The CLI and the API only receive requests and present results; `database.py` owns the SQL and `validation.py` the rules. Moving from JSON to SQLite changed where each command gets its data, not what the user sees, and the API was added on top of the same functions.
- **Two lines of defense.** Python validates first and gives clear messages; the table constraints (`UNIQUE`, `CHECK`, `NOT NULL`) guarantee that invalid data is never stored, whatever code writes to it.
- **One definition of "the same name".** A shared normalization function (case-insensitive, extra whitespace collapsed) produces the `name_key` and `category_key` columns, used for searching, filtering and duplicate detection. SQLite's own `LOWER` does not handle accented letters or repeated spaces.
- **Deleting is reversible.** `delete` stores the deletion date instead of removing the row. A partial unique index (`WHERE deleted_at IS NULL`) keeps names unique among active products only, so a deleted name can be used again.
- **The connection is a parameter.** Database functions receive an open connection instead of creating it, so tests use an in-memory database and the CLI a real file with the same code.
- **Stock changes, not final values.** The API receives `{"quantity": -2}` instead of the new stock, so two sales at the same time are both applied. The table constraint guarantees that stock never goes below zero.
- **One place for API errors.** Endpoints raise the same errors as the rest of the program, and exception handlers turn each type into its status code.
- **Testable CLI.** `main()` receives its arguments and returns an exit code, so the CLI is tested directly with pytest (`capsys`, `monkeypatch`, `tmp_path`) without spawning processes.

## Roadmap

- **v0.2** (released) — SQLite storage, JSON import/export, recycle bin, internal code translated to English
- **v0.3** (released) — REST API with FastAPI: list, get, add, change stock and delete products
- **v0.4** — Web frontend
- **v0.5** — Users, permissions and online deployment

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).