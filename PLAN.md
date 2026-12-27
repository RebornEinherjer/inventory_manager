# Inventory Manager — Project Plan

## v0.1 (released Dec 20, 2026)
Validation in `Producto.__init__`, data integrity (duplicate prevention and atomic saving),
product deletion, queries (low stock and total value), integration test,
English CLI built with argparse, English README, CI, LICENSE and the v0.1.0 tag.

## v0.2.0 (released Dec 25, 2026)
SQLite storage with constraints and transactions, one query per operation, prices in cents,
JSON import and export, recycle bin (delete, trash, restore) and all code in English.

## Status
- [x] Git, .gitignore, pytest.ini, GitHub repository
- [x] Shared `normalizar_texto` (collapses whitespace), used for searching and filtering
- [x] Duplicate product names rejected when loading and saving
- [x] Validation in `Producto.__init__`
- [x] Atomic saving (temporary file + `os.replace`), with failure tests using monkeypatch
- [x] `eliminar_producto`
- [x] `productos_bajo_stock` and `valor_total_inventario`
- [x] Shared `validar_lista_productos` (refactoring)
- [x] Docstrings for gestion.py
- [x] Integration test: load, operate, save and reload
- [x] CLI design
- [x] Error messages translated to English
- [x] CLI with argparse and its tests
- [x] README (EN), GitHub Actions, LICENSE, v0.1.0 tag, public repository
- [x] Verified by cloning into a clean folder

## Decision log
| Date | Decision | Reason |
|---|---|---|
| Dec 16 | Validate in `__init__` and at the boundaries; properties deferred to v0.2 | Prevents invalid products from being created without rewriting the tests that mutate attributes |
| Dec 17 | Generic `normalizar_texto` in validaciones.py, collapsing internal whitespace | One definition of "the same text"; base module with no dependencies |
| Dec 17 | Duplicates raise ValueError instead of being silently removed | Never lose data without warning |
| Dec 17 | `from_dict` keeps its own validation | Only it can detect missing or extra keys |
| Dec 17 | Atomic saving; on failure the temporary file is removed and the error propagates | The CLI decides what to show |
| Dec 17 | `eliminar_producto` returns the removed product, raises ValueError if missing and removes by identity; confirmation belongs to the CLI | Separate logic from interface |
| Dec 17 | `productos_bajo_stock`: default threshold 3, inclusive (<=) | Business decision by the author |
| Dec 17 | `valor_total_inventario` sums without rounding; the CLI formats the result | float is already limited; Decimal is on the roadmap |
| Dec 18 | Stock movements log excluded from v0.1 | Needs a new model, data format and calculation; several days of work |
| Dec 18 | `validar_lista_productos` lives in producto.py | Imported by gestion and inventario_json without circular imports |
| Dec 18 | CLI with argparse subcommands: list, search, add, stock, delete, filter, low-stock, total-value | One command per function in gestion.py |
| Dec 18 | v0.1: CLI, error messages and README in English; internal code still in Spanish | Consistent user-facing language without risking the release |
| Dec 18 | Default file inventario.json; `--file` option | Tests always use tmp_path |
| Dec 18 | `delete` asks for confirmation; `--yes` skips it | Prevents human error; allows scripts and tests |
| Dec 18 | Missing file: `list` shows an empty inventory with a warning; `add` creates it. Corrupted JSON is always an error | Never overwrite recoverable data |
| Dec 18 | The CLI catches errors, shows a message and exits with code 1 | Readable for users, standard for scripts |
| Dec 19 | New code (main.py, its tests and docstrings) written in English | Avoid translating it again in v0.2 |
| Dec 19 | Shared `--file` option through a parent parser | Declared once for all eight commands |
| Dec 19 | One `run_<command>` function per command; `main` only dispatches | Readable and testable; errors handled in one place |
| Dec 19 | `load_products` helper; `add` loads without the missing-file warning | Avoid repeating the loading block; creating the file is normal for `add` |
| Dec 19 | The CLI formats products itself instead of using `__str__` | Output in English; display is the interface's job |
| Dec 19 | `search` and `stock` on a missing product raise an error (exit code 1) | Consistent with the rest of the error handling |
| Dec 19 | Cancelling `delete` returns exit code 0 | The user chose not to delete; it is not a failure |
| Dec 19 | `inventario.json` added to .gitignore | Local data must not be published |
| Dec 20 | Roadmap: SQLite (v0.2), FastAPI (v0.3), frontend (v0.4); JSON kept for import/export | Full backend project without discarding existing work |
| Dec 20 | MIT License | Standard permissive license for a portfolio project |
| Dec 20 | CI with GitHub Actions on Python 3.10–3.14 | Verifies the documented minimum Python version |
| Dec 20 | v0.1.0 released | Sprint goal met |
| Dec 22 | Internal code translated to English before adding SQLite | New code is written in English from the start; renaming is not mixed with behavior changes |
| Dec 22 | JSON keys stay in Spanish | They are part of the saved data: files created with v0.1 must still open. The format will be reviewed with `import`/`export` |
| Dec 23 | Prices stored as integer cents, converted with `round` | SQLite has no exact decimal type; integers can be summed exactly. `int` would truncate 19.99 to 1998 |
| Dec 23 | `name_key` column with UNIQUE, next to `name` | SQLite cannot call `normalize_text`; the original name is kept for display |
| Dec 23 | Separate `id` as primary key | The name can change; future tables need a stable reference |
| Dec 23 | Database functions receive the connection | Tests use `:memory:`; only the CLI opens a real file |
| Dec 23 | Recycle bin confirmed for v0.2; accent-insensitive names moved to Later | Accents are an uncommon case and do not block anything |
| Dec 24 | Every command except `add` and `import` fails if the file does not exist (replaces the Dec 18 decision) | A mistyped path must not create an empty database or look like lost data |
| Dec 24 | Low stock, total value and category filters run in SQL | Only the needed rows are read; Python does not build the whole inventory |
| Dec 24 | `category_key` column instead of `LOWER(category)` | `LOWER` ignores accented letters and repeated spaces |
| Dec 24 | In-memory functions from v0.1 (inventory.py) removed | Nothing used them after moving to SQL; they remain in the history and in the v0.1.0 tag |
| Dec 24 | `insert_product` validates the product again | Attributes can be changed after creating it; SQLite would accept a stock of 2.5 |
| Dec 24 | `export` asks before overwriting a file; `--yes` skips it | Never lose data without warning; same behavior as `delete` |
| Dec 24 | `import` keeps the valid products and reports every skipped one, with exit code 1 if any was skipped | One bad item should not block the rest, and nothing is dropped silently |
| Dec 24 | The CLI is kept after the web frontend, without new features beyond import/export and the recycle bin | Useful for backups and scripts; new work goes to the API |
| Dec 25 | Deleting sets `deleted_at` instead of removing the row | Mistakes can be undone; the row keeps its `id` and data |
| Dec 25 | Partial unique index on `name_key` for active products, instead of UNIQUE on the column | A deleted name can be used again, and the database still rejects active duplicates |
| Dec 25 | `restore` recovers the most recently deleted product with that name | Several deleted products can share a name; the last one is the likeliest mistake |
| Dec 25 | If the name is taken, `restore` fails and `--as` restores it under a new name | Nothing is overwritten and the user always has a way out |
| Dec 25 | Stricter model, ProductNotFound and single validation in `from_dict` moved to v0.2.1 | Internal improvements that users do not notice; releasing first |
| Dec 26 | v0.2.1 dropped: ProductNotFound moves to v0.3, properties and single validation in `from_dict` to Later (replaces the Dec 25 decision) | The API only needs ProductNotFound; the rest does not block it |
| Dec 26 | v0.3.0 covers listing, getting, adding, changing stock and deleting; category filter, low stock, total value and recycle bin endpoints are deferred | Smaller first release while learning FastAPI; the database functions already exist, so adding them later is quick |
| Dec 26 | Price and stock get a maximum, checked when adding a product and again on the result of a stock change | SQLite integers are limited to 64 bits: larger values crash `add`, and an overflow in `stock` breaks `list` for the whole inventory |
| Dec 26 | `ProductNotFound` inherits from `Exception`, not `ValueError` | A forgotten `except` fails loudly; as a `ValueError` it would be handled as invalid data without anyone noticing |
| Dec 26 | Target dates for v0.3.0 and v0.4 are indicative; if late, cut features or move the date, never tests or review | Quality comes before the date |
| Dec 26 | The API opens one database connection per request and closes it at the end, instead of sharing one | `sqlite3` connections cannot be used from another thread, and a shared one would mix transactions; opening it costs about 0.1 ms |

## Roadmap
### v0.2 — SQLite and a more robust model (1.5–2 weeks)
- [x] SQLite storage (sqlite3 module), one query per operation
- [x] Unique product names enforced with a UNIQUE constraint; atomic changes with transactions
- [x] CLI running on SQLite
- [x] JSON kept for import/export: new `import` and `export` commands
- [x] Migration of the existing JSON inventory with `import`
- [x] Translate internal code to English (names, modules, docstrings, tests)
- [x] Integer cents for prices
- [x] Recycle bin to restore deleted products
- [x] Error messages without "index 0" when validating a single product

### v0.3 — REST API with FastAPI (target: Dec 29)
Request validation, consistent error responses and tests with FastAPI's test client in every endpoint.
- [x] Custom ProductNotFound exception
- [ ] List all products
- [x] Get one product, with a 404 if it does not exist
- [ ] Add a product, with a maximum price and stock
- [ ] Change the stock, with a maximum for the result
- [ ] Delete a product
- [ ] README and v0.3.0 release

### v0.4 — Web frontend (target: Jan 3)
- Small, polished web page that uses the API (HTML, CSS and JavaScript)
- Search by filtering the list already loaded in the page (exception to the Dec 24 decision on SQL filters; to be logged when built)

### Later
- API endpoints for the category filter, low stock, total value and recycle bin
- Properties with setters or dataclasses
- Avoid double validation in `from_dict`
- Accent-insensitive matching with unicodedata
- Schema migrations for databases that already contain data
- Per-product minimum stock; stock movements log and reorder point
- Merge stock when adding an existing product# Inventory Manager — Project Plan

## v0.1 (released Dec 20, 2026)
Validation in `Producto.__init__`, data integrity (duplicate prevention and atomic saving),
product deletion, queries (low stock and total value), integration test,
English CLI built with argparse, English README, CI, LICENSE and the v0.1.0 tag.

## v0.2.0 (released Dec 25, 2026)
SQLite storage with constraints and transactions, one query per operation, prices in cents,
JSON import and export, recycle bin (delete, trash, restore) and all code in English.

## Status
- [x] Git, .gitignore, pytest.ini, GitHub repository
- [x] Shared `normalizar_texto` (collapses whitespace), used for searching and filtering
- [x] Duplicate product names rejected when loading and saving
- [x] Validation in `Producto.__init__`
- [x] Atomic saving (temporary file + `os.replace`), with failure tests using monkeypatch
- [x] `eliminar_producto`
- [x] `productos_bajo_stock` and `valor_total_inventario`
- [x] Shared `validar_lista_productos` (refactoring)
- [x] Docstrings for gestion.py
- [x] Integration test: load, operate, save and reload
- [x] CLI design
- [x] Error messages translated to English
- [x] CLI with argparse and its tests
- [x] README (EN), GitHub Actions, LICENSE, v0.1.0 tag, public repository
- [x] Verified by cloning into a clean folder

## Decision log
| Date | Decision | Reason |
|---|---|---|
| Dec 16 | Validate in `__init__` and at the boundaries; properties deferred to v0.2 | Prevents invalid products from being created without rewriting the tests that mutate attributes |
| Dec 17 | Generic `normalizar_texto` in validaciones.py, collapsing internal whitespace | One definition of "the same text"; base module with no dependencies |
| Dec 17 | Duplicates raise ValueError instead of being silently removed | Never lose data without warning |
| Dec 17 | `from_dict` keeps its own validation | Only it can detect missing or extra keys |
| Dec 17 | Atomic saving; on failure the temporary file is removed and the error propagates | The CLI decides what to show |
| Dec 17 | `eliminar_producto` returns the removed product, raises ValueError if missing and removes by identity; confirmation belongs to the CLI | Separate logic from interface |
| Dec 17 | `productos_bajo_stock`: default threshold 3, inclusive (<=) | Business decision by the author |
| Dec 17 | `valor_total_inventario` sums without rounding; the CLI formats the result | float is already limited; Decimal is on the roadmap |
| Dec 18 | Stock movements log excluded from v0.1 | Needs a new model, data format and calculation; several days of work |
| Dec 18 | `validar_lista_productos` lives in producto.py | Imported by gestion and inventario_json without circular imports |
| Dec 18 | CLI with argparse subcommands: list, search, add, stock, delete, filter, low-stock, total-value | One command per function in gestion.py |
| Dec 18 | v0.1: CLI, error messages and README in English; internal code still in Spanish | Consistent user-facing language without risking the release |
| Dec 18 | Default file inventario.json; `--file` option | Tests always use tmp_path |
| Dec 18 | `delete` asks for confirmation; `--yes` skips it | Prevents human error; allows scripts and tests |
| Dec 18 | Missing file: `list` shows an empty inventory with a warning; `add` creates it. Corrupted JSON is always an error | Never overwrite recoverable data |
| Dec 18 | The CLI catches errors, shows a message and exits with code 1 | Readable for users, standard for scripts |
| Dec 19 | New code (main.py, its tests and docstrings) written in English | Avoid translating it again in v0.2 |
| Dec 19 | Shared `--file` option through a parent parser | Declared once for all eight commands |
| Dec 19 | One `run_<command>` function per command; `main` only dispatches | Readable and testable; errors handled in one place |
| Dec 19 | `load_products` helper; `add` loads without the missing-file warning | Avoid repeating the loading block; creating the file is normal for `add` |
| Dec 19 | The CLI formats products itself instead of using `__str__` | Output in English; display is the interface's job |
| Dec 19 | `search` and `stock` on a missing product raise an error (exit code 1) | Consistent with the rest of the error handling |
| Dec 19 | Cancelling `delete` returns exit code 0 | The user chose not to delete; it is not a failure |
| Dec 19 | `inventario.json` added to .gitignore | Local data must not be published |
| Dec 20 | Roadmap: SQLite (v0.2), FastAPI (v0.3), frontend (v0.4); JSON kept for import/export | Full backend project without discarding existing work |
| Dec 20 | MIT License | Standard permissive license for a portfolio project |
| Dec 20 | CI with GitHub Actions on Python 3.10–3.14 | Verifies the documented minimum Python version |
| Dec 20 | v0.1.0 released | Sprint goal met |
| Dec 22 | Internal code translated to English before adding SQLite | New code is written in English from the start; renaming is not mixed with behavior changes |
| Dec 22 | JSON keys stay in Spanish | They are part of the saved data: files created with v0.1 must still open. The format will be reviewed with `import`/`export` |
| Dec 23 | Prices stored as integer cents, converted with `round` | SQLite has no exact decimal type; integers can be summed exactly. `int` would truncate 19.99 to 1998 |
| Dec 23 | `name_key` column with UNIQUE, next to `name` | SQLite cannot call `normalize_text`; the original name is kept for display |
| Dec 23 | Separate `id` as primary key | The name can change; future tables need a stable reference |
| Dec 23 | Database functions receive the connection | Tests use `:memory:`; only the CLI opens a real file |
| Dec 23 | Recycle bin confirmed for v0.2; accent-insensitive names moved to Later | Accents are an uncommon case and do not block anything |
| Dec 24 | Every command except `add` and `import` fails if the file does not exist (replaces the Dec 18 decision) | A mistyped path must not create an empty database or look like lost data |
| Dec 24 | Low stock, total value and category filters run in SQL | Only the needed rows are read; Python does not build the whole inventory |
| Dec 24 | `category_key` column instead of `LOWER(category)` | `LOWER` ignores accented letters and repeated spaces |
| Dec 24 | In-memory functions from v0.1 (inventory.py) removed | Nothing used them after moving to SQL; they remain in the history and in the v0.1.0 tag |
| Dec 24 | `insert_product` validates the product again | Attributes can be changed after creating it; SQLite would accept a stock of 2.5 |
| Dec 24 | `export` asks before overwriting a file; `--yes` skips it | Never lose data without warning; same behavior as `delete` |
| Dec 24 | `import` keeps the valid products and reports every skipped one, with exit code 1 if any was skipped | One bad item should not block the rest, and nothing is dropped silently |
| Dec 24 | The CLI is kept after the web frontend, without new features beyond import/export and the recycle bin | Useful for backups and scripts; new work goes to the API |
| Dec 25 | Deleting sets `deleted_at` instead of removing the row | Mistakes can be undone; the row keeps its `id` and data |
| Dec 25 | Partial unique index on `name_key` for active products, instead of UNIQUE on the column | A deleted name can be used again, and the database still rejects active duplicates |
| Dec 25 | `restore` recovers the most recently deleted product with that name | Several deleted products can share a name; the last one is the likeliest mistake |
| Dec 25 | If the name is taken, `restore` fails and `--as` restores it under a new name | Nothing is overwritten and the user always has a way out |
| Dec 25 | Stricter model, ProductNotFound and single validation in `from_dict` moved to v0.2.1 | Internal improvements that users do not notice; releasing first |
| Dec 26 | v0.2.1 dropped: ProductNotFound moves to v0.3, properties and single validation in `from_dict` to Later (replaces the Dec 25 decision) | The API only needs ProductNotFound; the rest does not block it |
| Dec 26 | v0.3.0 covers listing, getting, adding, changing stock and deleting; category filter, low stock, total value and recycle bin endpoints are deferred | Smaller first release while learning FastAPI; the database functions already exist, so adding them later is quick |
| Dec 26 | Price and stock get a maximum, checked when adding a product and again on the result of a stock change | SQLite integers are limited to 64 bits: larger values crash `add`, and an overflow in `stock` breaks `list` for the whole inventory |
| Dec 26 | `ProductNotFound` inherits from `Exception`, not `ValueError` | A forgotten `except` fails loudly; as a `ValueError` it would be handled as invalid data without anyone noticing |
| Dec 26 | Target dates for v0.3.0 and v0.4 are indicative; if late, cut features or move the date, never tests or review | Quality comes before the date |
| Dec 26 | The API opens one database connection per request and closes it at the end, instead of sharing one | `sqlite3` connections cannot be used from another thread, and a shared one would mix transactions; opening it costs about 0.1 ms |
| Dec 27 | Python 3.10 dropped; the minimum is now 3.11 (replaces the Dec 20 decision) | It no longer receives security fixes and current FastAPI versions require 3.11 |
| Dec 27 | The API uses English field names | It is a new interface; the Spanish keys only exist to open v0.1 files |

## Roadmap
### v0.2 — SQLite and a more robust model (1.5–2 weeks)
- [x] SQLite storage (sqlite3 module), one query per operation
- [x] Unique product names enforced with a UNIQUE constraint; atomic changes with transactions
- [x] CLI running on SQLite
- [x] JSON kept for import/export: new `import` and `export` commands
- [x] Migration of the existing JSON inventory with `import`
- [x] Translate internal code to English (names, modules, docstrings, tests)
- [x] Integer cents for prices
- [x] Recycle bin to restore deleted products
- [x] Error messages without "index 0" when validating a single product

### v0.3 — REST API with FastAPI (target: Dec 29)
Request validation, consistent error responses and tests with FastAPI's test client in every endpoint.
- [x] Custom ProductNotFound exception
- [x] List all products
- [ ] Get one product, with a 404 if it does not exist
- [ ] Add a product, with a maximum price and stock
- [ ] Change the stock, with a maximum for the result
- [ ] Delete a product
- [ ] README and v0.3.0 release

### v0.4 — Web frontend (target: Jan 3)
- Small, polished web page that uses the API (HTML, CSS and JavaScript)
- Search by filtering the list already loaded in the page (exception to the Dec 24 decision on SQL filters; to be logged when built)

### Later
- API endpoints for the category filter, low stock, total value and recycle bin
- Properties with setters or dataclasses
- Avoid double validation in `from_dict`
- Accent-insensitive matching with unicodedata
- Schema migrations for databases that already contain data
- Per-product minimum stock; stock movements log and reorder point
- Merge stock when adding an existing product
- `--dry-run` option for commands that modify the inventory
- Unique temporary file names (tempfile); .bak backup copies

## Next projects
- Sales analysis (Pandas, SQL and data visualization)
- Network monitor (sockets, DNS, ICMP, history and alerts)
- `--dry-run` option for commands that modify the inventory
- Unique temporary file names (tempfile); .bak backup copies

## Next projects
- Sales analysis (Pandas, SQL and data visualization)
- Network monitor (sockets, DNS, ICMP, history and alerts)